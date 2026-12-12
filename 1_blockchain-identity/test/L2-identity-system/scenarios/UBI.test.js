const { expect } = require("chai");
const { ethers } = require("hardhat");
const path = require("path");
const { loadFixture } = require("@nomicfoundation/hardhat-network-helpers");

// WP 6.2 (idea M4): zero-knowledge usage-based insurance, docs/research-expansion/results/P6.2.md.
// Verifies COMMITTED Groth16 proofs (5_zkp-agent-identity/fixtures/ubi_distance_zk.json) with the committed
// UBIGroth16Verifier; no proving here. Statement: over 600 committed 1 Hz samples (10 minutes), distance < D and
// no sample above the limit + 20 km/h. Keys come from a single-party, fixed-entropy setup: INSECURE.

const FX = require(path.resolve(__dirname, "../../../../5_zkp-agent-identity/fixtures/ubi_distance_zk.json"));
const ZERO = ethers.ZeroHash;
const R = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;

function toProof(p) {
  return {
    a: [p.pi_a[0], p.pi_a[1]],
    b: [[p.pi_b[0][1], p.pi_b[0][0]], [p.pi_b[1][1], p.pi_b[1][0]]],
    c: [p.pi_c[0], p.pi_c[1]],
  };
}
const asBytes32 = (x) => ethers.toBeHex(BigInt(x), 32);

describe("M4 zero-knowledge usage-based insurance: distance and speed-cap proofs over anchored telemetry", function () {
  async function deploy() {
    const [governor, ecuV1, ecuV2] = await ethers.getSigners();
    const verifier = await (await ethers.getContractFactory("UBIGroth16Verifier")).deploy();
    // The EDR anchors its Poseidon window root on the X8 anchor log (WP 4.2 contract, reused unchanged),
    // under the window's last minute; count = number of samples.
    const log = await (await ethers.getContractFactory("CVINAnchorLog")).deploy(ethers.ZeroAddress, ZERO, ZERO, ZERO);
    await log.setAnchorer(ecuV1.address, true);
    await log.setAnchorer(ecuV2.address, true);
    const endMinute = FX.windowStartMinute + FX.minutes - 1;
    await log.connect(ecuV1).anchor(asBytes32(FX.proofs.V1.publicSignals[0]), endMinute, FX.samples);
    await log.connect(ecuV2).anchor(asBytes32(FX.proofs.V2.publicSignals[0]), endMinute, FX.samples);
    return { verifier, log, ecuV1, ecuV2, endMinute };
  }
  // Insurer-side rule: the proof's root must be the root the vehicle's ECU anchored for the window.
  async function accept({ verifier, log }, ecu, endMinute, proof, signals) {
    const anchored = await log.rootOf(ecu, endMinute);
    if (anchored !== asBytes32(signals[0])) return false;
    const p = toProof(proof);
    return verifier.verifyProof(p.a, p.b, p.c, signals);
  }

  it("accepts each committed honest proof against the root its ECU anchored", async function () {
    const env = await loadFixture(deploy);
    expect(FX.publicSignalOrder).to.deep.equal(["telemetryRoot", "windowStartMinute", "maxDistanceCm", "speedLimitKmh", "periodId"]);
    for (const [v, ecu] of [["V1", env.ecuV1], ["V2", env.ecuV2]]) {
      const { proof, publicSignals, distanceCm } = FX.proofs[v];
      expect(publicSignals[1]).to.equal(String(FX.windowStartMinute));
      expect(BigInt(distanceCm)).to.be.lessThan(BigInt(publicSignals[2]));
      expect(await accept(env, ecu.address, env.endMinute, proof, publicSignals)).to.equal(true);
    }
  });

  it("rejects a proof presented against a different root (another vehicle's anchor)", async function () {
    const env = await loadFixture(deploy);
    const { proof, publicSignals } = FX.proofs.V1;
    const swapped = [FX.proofs.V2.publicSignals[0], ...publicSignals.slice(1)];
    const p = toProof(proof);
    expect(await env.verifier.verifyProof(p.a, p.b, p.c, swapped)).to.equal(false);
    // and the insurer rule rejects V1's honest proof against V2's ECU anchor
    expect(await accept(env, env.ecuV2.address, env.endMinute, proof, publicSignals)).to.equal(false);
  });

  it("rejects tampered public inputs (period id, distance bound, speed limit, window start)", async function () {
    const env = await loadFixture(deploy);
    const { proof, publicSignals } = FX.proofs.V1;
    const p = toProof(proof);
    for (const i of [1, 2, 3, 4]) {
      const t = [...publicSignals];
      t[i] = String(BigInt(t[i]) + 1n);
      expect(await env.verifier.verifyProof(p.a, p.b, p.c, t), `index ${i}`).to.equal(false);
    }
    // a period id from another billing period (V2's proof's) does not transfer
    const other = [...publicSignals.slice(0, 4), FX.proofs.V2.publicSignals[4]];
    expect(await env.verifier.verifyProof(p.a, p.b, p.c, other)).to.equal(false);
    // a non-canonical encoding (x + r) is rejected by the verifier's field check
    const nc = [...publicSignals]; nc[4] = String(BigInt(nc[4]) + R);
    expect(await env.verifier.verifyProof(p.a, p.b, p.c, nc)).to.equal(false);
  });

  it("records that no proof exists for an over-limit or over-distance trace (witness generation failed)", async function () {
    const im = FX.impossible;
    expect(im.overLimit.speedKmh).to.be.greaterThan(im.overLimit.capKmh);
    expect(im.overLimit.speedCms * 36).to.be.greaterThan((FX.speedLimitKmh + 20) * 1000);
    expect(im.overLimit.witness).to.equal("FAILED");
    expect(im.overLimit.error).to.match(/assert/i);
    expect(im.overDistance.distanceCm).to.be.greaterThan(im.overDistance.maxDistanceCm);
    expect(im.overDistance.witness).to.equal("FAILED");
    expect(im.wrongRoot.witness).to.equal("FAILED");
    // and no committed proof carries the over-limit trace's root
    for (const v of Object.values(FX.proofs)) expect(v.publicSignals[0]).to.not.equal(im.overLimit.telemetryRoot);
  });

  it("verification gas for one proof (5 public inputs) is recorded", async function () {
    const env = await loadFixture(deploy);
    const { proof, publicSignals } = FX.proofs.V1;
    const p = toProof(proof);
    const gas = await env.verifier.verifyProof.estimateGas(p.a, p.b, p.c, publicSignals);
    console.log(`      UBIGroth16Verifier.verifyProof gas (estimate, incl. 21000 base): ${gas}`);
    expect(gas).to.be.lessThan(300_000n);
  });
});
