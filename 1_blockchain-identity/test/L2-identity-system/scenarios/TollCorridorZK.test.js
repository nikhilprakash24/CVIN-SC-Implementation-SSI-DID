const { expect } = require("chai");
const { ethers } = require("hardhat");
const path = require("path");
const { loadFixture } = require("@nomicfoundation/hardhat-network-helpers");

// WP 2.1 (idea P5): unlinkable toll passage, docs/research-expansion/results/P2.1.md.
// Verifies COMMITTED Groth16 proofs (5_zkp-agent-identity/fixtures/toll_passage_zk.json) with the committed
// TollPassageGroth16Verifier; no proving here. The keys come from a single-party, fixed-entropy setup: INSECURE.

const FX = require(path.resolve(__dirname, "../../../../5_zkp-agent-identity/fixtures/toll_passage_zk.json"));
const CLASS = { CAR: 1, EV: 2 };
const FEE = { [CLASS.CAR]: 2_500_000n, [CLASS.EV]: 1_250_000n };
const CODE = {
  OK: 0, GANTRY: 1, UNKNOWN_CLASS: 2, CORRIDOR: 3, EPOCH: 4, ID_ROOT: 5, NOTE_ROOT: 6,
  NULLIFIER_USED: 7, NOTE_SPENT: 8, BAD_PROOF: 9, FIELD: 10,
};
const R = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;
const H8_GAS = 1_106_000n;

// snarkjs proof -> Solidity calldata (b is given with its coordinates swapped).
function toProof(p) {
  return {
    a: [p.pi_a[0], p.pi_a[1]],
    b: [[p.pi_b[0][1], p.pi_b[0][0]], [p.pi_b[1][1], p.pi_b[1][0]]],
    c: [p.pi_c[0], p.pi_c[1]],
  };
}
// fixture trip -> Passage struct (public signals: nullifier, noteNullifier, idRoot, noteRoot, corridorId, epoch, ticketHash)
function toPassage(t, over = {}) {
  const s = t.publicSignals;
  return {
    vehicleClass: t.vehicleClass, corridorId: s[4], epoch: s[5], tripSalt: t.tripSalt,
    idRoot: s[2], noteRoot: s[3], nullifier: s[0], noteNullifier: s[1], ...over,
  };
}

describe("P5 unlinkable toll corridor (ZK): group membership + nullifier + prepaid credit", function () {
  async function deploy() {
    const [authority, gantryA, gantryB, payer, payer2, outsider] = await ethers.getSigners();
    const stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
    const verifier = await (await ethers.getContractFactory("TollPassageGroth16Verifier")).deploy();
    const zk = await (await ethers.getContractFactory("CVINTollCorridorZK"))
      .deploy(await stable.getAddress(), await verifier.getAddress());
    await zk.setGantry(gantryA.address, true);
    await zk.setGantry(gantryB.address, true);
    for (const c of [1, 2, 3]) await zk.setCorridor(c, true);
    for (const [c, f] of Object.entries(FEE)) await zk.setFee(Number(c), f);
    await zk.setIdRoot(CLASS.CAR, FX.idRoots.CAR[0]);
    await zk.setIdRoot(CLASS.EV, FX.idRoots.EV[0]);
    for (const p of [payer, payer2]) {
      await stable.mint(p.address, 100_000_000n);
      await stable.connect(p).approve(await zk.getAddress(), ethers.MaxUint256);
    }
    // Deposit window for epochs 100 and 101 (leaves in fixture order), then the authority publishes the roots.
    const buy = async (cls, epoch, set, who) => zk.connect(who).buyCredit(cls, epoch, FX.credit[set].commitments);
    await zk.setEpoch(100);
    await buy(CLASS.CAR, 100, "car100", payer);   // two notes of the vehicle V1 and one of car-2, in one call here
    await buy(CLASS.CAR, 101, "car101", payer2);
    await buy(CLASS.EV, 100, "ev100", payer2);
    await zk.setCreditRoot(CLASS.CAR, 100, FX.credit.car100.root);
    await zk.setCreditRoot(CLASS.CAR, 101, FX.credit.car101.root);
    await zk.setCreditRoot(CLASS.EV, 100, FX.credit.ev100.root);
    return { authority, gantryA, gantryB, payer, payer2, outsider, stable, verifier, zk };
  }

  const gantryOf = (env, t) => (t.gantry === env.gantryA.address ? env.gantryA : env.gantryB);
  async function check(env, t, over = {}, g) {
    const [code] = await env.zk.checkPassage(toPassage(t, over), toProof(t.proof), (g ?? gantryOf(env, t)).address);
    return Number(code);
  }
  async function pay(env, t, over = {}, g) {
    return env.zk.connect(g ?? gantryOf(env, t)).payTollZK(toPassage(t, over), toProof(t.proof));
  }

  it("fixture is bound to this network: Hardhat gantry accounts and chain id", async function () {
    const env = await loadFixture(deploy);
    expect(env.gantryA.address).to.equal(FX.gantries.A);
    expect(env.gantryB.address).to.equal(FX.gantries.B);
    expect((await ethers.provider.getNetwork()).chainId).to.equal(BigInt(FX.chainId));
    for (const t of Object.values(FX.trips)) {
      const th = await env.zk.ticketHash(t.gantry, toPassage(t));
      expect(th.toString()).to.equal(t.publicSignals[6]);
    }
  });

  it("buyCredit charges k x fee, locks the epoch price and rejects empty or past-epoch deposits", async function () {
    const env = await loadFixture(deploy);
    expect(await env.zk.notesSold(CLASS.CAR, 100)).to.equal(3n);
    expect(await env.zk.creditPool()).to.equal(3n * FEE[CLASS.CAR] + 2n * FEE[CLASS.CAR] + FEE[CLASS.EV]);
    await env.zk.setFee(CLASS.CAR, 9n);
    expect(await env.zk.notePriceOf(CLASS.CAR, 100)).to.equal(FEE[CLASS.CAR]);
    await expect(env.zk.connect(env.payer).buyCredit(CLASS.CAR, 100, [])).to.be.revertedWithCustomError(env.zk, "BadDeposit");
    await env.zk.setEpoch(101);
    await expect(env.zk.connect(env.payer).buyCredit(CLASS.CAR, 100, [1n])).to.be.revertedWithCustomError(env.zk, "BadDeposit");
  });

  it("a valid proof settles: read says OK, nullifiers are recorded, one prepaid unit moves to the treasury", async function () {
    const env = await loadFixture(deploy);
    const t = FX.trips.trip1;
    expect(await check(env, t)).to.equal(CODE.OK);
    const pool = await env.zk.creditPool();
    await expect(pay(env, t)).to.emit(env.zk, "TollPaidZK").withArgs(
      env.gantryA.address, CLASS.CAR, 1n, 100n, FEE[CLASS.CAR], t.publicSignals[0], t.publicSignals[1], t.publicSignals[6]);
    expect(await env.zk.nullifierUsed(t.publicSignals[0])).to.equal(true);
    expect(await env.zk.noteSpent(t.publicSignals[1])).to.equal(true);
    expect(await env.zk.creditPool()).to.equal(pool - FEE[CLASS.CAR]);
    expect(await env.zk.treasury()).to.equal(FEE[CLASS.CAR]);
  });

  it("nullifier reuse is blocked: a second passage in the same corridor and epoch, even with a fresh note", async function () {
    const env = await loadFixture(deploy);
    await pay(env, FX.trips.trip1);
    const t = FX.trips.replay;
    expect(t.publicSignals[0]).to.equal(FX.trips.trip1.publicSignals[0]);
    expect(await check(env, t)).to.equal(CODE.NULLIFIER_USED);
    await expect(pay(env, t)).to.be.revertedWithCustomError(env.zk, "PassageRejected").withArgs(CODE.NULLIFIER_USED);
    // the same proof resubmitted verbatim is blocked the same way
    await expect(pay(env, FX.trips.trip1)).to.be.revertedWithCustomError(env.zk, "PassageRejected").withArgs(CODE.NULLIFIER_USED);
  });

  it("credit exhaustion: k = 2 units pay two corridors; a third passage reusing a spent note fails", async function () {
    const env = await loadFixture(deploy);
    await pay(env, FX.trips.trip1);       // note V1-a, corridor 1
    await pay(env, FX.trips.corridor2);   // note V1-b, corridor 2
    const t = FX.trips.exhausted;         // corridor 3: fresh passage nullifier, but note V1-a again
    expect(await env.zk.nullifierUsed(t.publicSignals[0])).to.equal(false);
    expect(await check(env, t)).to.equal(CODE.NOTE_SPENT);
    await expect(pay(env, t)).to.be.revertedWithCustomError(env.zk, "PassageRejected").withArgs(CODE.NOTE_SPENT);
  });

  it("a proof for class EV cannot pay as class CAR (with EV roots, or with CAR roots substituted)", async function () {
    const env = await loadFixture(deploy);
    const t = FX.trips.ev;
    expect(await check(env, t, { vehicleClass: CLASS.CAR })).to.equal(CODE.ID_ROOT);
    const asCar = { vehicleClass: CLASS.CAR, idRoot: FX.idRoots.CAR[0], noteRoot: FX.credit.car100.root };
    expect(await check(env, t, asCar)).to.equal(CODE.BAD_PROOF);
    await expect(pay(env, t, asCar)).to.be.revertedWithCustomError(env.zk, "PassageRejected").withArgs(CODE.BAD_PROOF);
    // the same proof as class EV settles at the EV price
    await expect(pay(env, t)).to.emit(env.zk, "TollPaidZK");
    expect(await env.zk.treasury()).to.equal(FEE[CLASS.EV]);
  });

  it("a stale or unknown Merkle root fails; the previous root keeps a one-update grace", async function () {
    const env = await loadFixture(deploy);
    const t = FX.trips.trip1;
    expect(await check(env, t, { idRoot: 12345n })).to.equal(CODE.ID_ROOT);
    expect(await check(env, t, { noteRoot: FX.credit.car101.root })).to.equal(CODE.NOTE_ROOT);
    await env.zk.setIdRoot(CLASS.CAR, FX.idRoots.CAR[1]);
    expect(await check(env, t)).to.equal(CODE.OK); // previous root, still in grace
    await env.zk.setIdRoot(CLASS.CAR, FX.idRoots.CAR[2]);
    expect(await check(env, t)).to.equal(CODE.ID_ROOT); // stale now
    await expect(pay(env, t)).to.be.revertedWithCustomError(env.zk, "PassageRejected").withArgs(CODE.ID_ROOT);
  });

  it("a tampered public signal or ticket field fails verification", async function () {
    const env = await loadFixture(deploy);
    const t = FX.trips.trip1;
    const s = t.publicSignals;
    expect(await check(env, t, { nullifier: BigInt(s[0]) + 1n })).to.equal(CODE.BAD_PROOF);
    expect(await check(env, t, { noteNullifier: BigInt(s[1]) + 1n })).to.equal(CODE.BAD_PROOF);
    expect(await check(env, t, { tripSalt: BigInt(t.tripSalt) + 1n })).to.equal(CODE.BAD_PROOF);
    expect(await check(env, t, {}, env.gantryB)).to.equal(CODE.BAD_PROOF); // ticket bound to gantry A
    expect(await check(env, t, { nullifier: BigInt(s[0]) + R })).to.equal(CODE.FIELD); // non-canonical alias
    const bad = toProof(t.proof);
    bad.a[0] = (BigInt(bad.a[0]) + 1n).toString();
    const [code] = await env.zk.checkPassage(toPassage(t), bad, env.gantryA.address);
    expect(Number(code)).to.equal(CODE.BAD_PROOF);
  });

  it("gate checks: unregistered gantry, disabled corridor, wrong epoch, unknown class", async function () {
    const env = await loadFixture(deploy);
    const t = FX.trips.trip1;
    expect(await check(env, t, {}, env.outsider)).to.equal(CODE.GANTRY);
    await env.zk.setCorridor(1, false);
    expect(await check(env, t)).to.equal(CODE.CORRIDOR);
    await env.zk.setCorridor(1, true);
    expect(await check(env, t, { vehicleClass: 7 })).to.equal(CODE.UNKNOWN_CLASS);
    await env.zk.setEpoch(101);
    expect(await check(env, t)).to.equal(CODE.EPOCH);
    await expect(env.zk.connect(env.payer).setEpoch(5)).to.be.revertedWithCustomError(env.zk, "NotAuthority");
  });

  it("unlinkability: no on-chain field is equal across two trips of the same vehicle in different epochs", async function () {
    const env = await loadFixture(deploy);
    const t1 = FX.trips.trip1, t2 = FX.trips.trip2; // same vehicle V1, epochs 100 and 101, gantries A and B
    const r1 = await (await pay(env, t1)).wait();
    await env.zk.setEpoch(101);
    const r2 = await (await pay(env, t2)).wait();

    // Fields equal for EVERY vehicle of the class by design, excluded explicitly (not silently):
    const CLASS_COMMON = new Set(["vehicleClass", "fee", "corridorId", "idRoot"]);
    function fields(t, rc) {
      const out = {};
      for (const log of rc.logs) {
        const ev = env.zk.interface.parseLog(log);
        ev.fragment.inputs.forEach((inp, i) => { out[`event.${ev.name}.${inp.name}`] = [inp.name, ev.args[i].toString()]; });
        log.topics.slice(1).forEach((tp, i) => { out[`topic.${i}`] = ["topic", BigInt(tp).toString()]; });
      }
      const p = toPassage(t);
      for (const [k, v] of Object.entries(p)) out[`calldata.${k}`] = [k, v.toString()];
      out["storage.nullifierUsed.key"] = ["nullifier", t.publicSignals[0]];
      out["storage.noteSpent.key"] = ["noteNullifier", t.publicSignals[1]];
      return out;
    }
    const f1 = fields(t1, r1), f2 = fields(t2, r2);
    const v2 = new Set(Object.values(f2).filter(([n]) => !CLASS_COMMON.has(n)).map(([, v]) => v));
    const shared = Object.entries(f1).filter(([, [n, v]]) => !CLASS_COMMON.has(n) && v2.has(v)).map(([k]) => k);
    expect(Object.keys(f1).length).to.be.greaterThan(12);
    expect(shared, `linkable fields: ${shared.join(", ")}`).to.deep.equal([]);
    // and the transaction senders are the gantries, not the vehicle
    expect(r1.from).to.equal(env.gantryA.address);
    expect(r2.from).to.equal(env.gantryB.address);
  });

  it("cross-deployment replay: an unbound proof settles on a twin deployment; bindDeployment rejects the proof (P2.1 caveat)", async function () {
    const A = await deploy();
    const B = await deploy();   // same gantries, corridors, epoch and roots at another address
    const C = await deploy();
    expect(await B.zk.getAddress()).to.not.equal(await A.zk.getAddress());
    const t = FX.trips.trip1;
    await pay(A, t);
    // the defect: with the default (unbound) ticketHash the proof made for A is also valid on B
    expect(await B.zk.deploymentBound()).to.equal(false);
    expect(await check(B, t)).to.equal(CODE.OK);
    // the fix: only the authority binds, once
    await expect(C.zk.connect(C.outsider).bindDeployment()).to.be.revertedWithCustomError(C.zk, "NotAuthority");
    const { chainId } = await ethers.provider.getNetwork();
    await expect(C.zk.bindDeployment()).to.emit(C.zk, "DeploymentBound").withArgs(chainId, await C.zk.getAddress());
    await expect(C.zk.bindDeployment()).to.be.revertedWithCustomError(C.zk, "AlreadyBound");
    expect(await C.zk.deploymentBound()).to.equal(true);
    // bound ticketHash = keccak256(chainid, address(this), gantry, corridorId, epoch, class, tripSalt) >> 8
    const p = toPassage(t);
    const bound = (zkAddr) => BigInt(ethers.keccak256(ethers.AbiCoder.defaultAbiCoder().encode(
      ["uint256", "address", "address", "uint256", "uint256", "uint8", "uint256"],
      [chainId, zkAddr, t.gantry, p.corridorId, p.epoch, p.vehicleClass, p.tripSalt]))) >> 8n;
    const thC = await C.zk.ticketHash(t.gantry, p);
    expect(thC).to.equal(bound(await C.zk.getAddress()));
    expect(thC).to.be.lessThan(R);
    expect(thC.toString()).to.not.equal(t.publicSignals[6]);
    expect(thC).to.not.equal(bound(await A.zk.getAddress())); // two bound deployments never share a ticketHash
    // the proof that settled on A is rejected on the bound deployment, on the read and on the write path
    expect(await check(C, t)).to.equal(CODE.BAD_PROOF);
    await expect(pay(C, t)).to.be.revertedWithCustomError(C.zk, "PassageRejected").withArgs(CODE.BAD_PROOF);
    expect(await C.zk.nullifierUsed(t.publicSignals[0])).to.equal(false);
    expect(await C.zk.noteSpent(t.publicSignals[1])).to.equal(false);
    expect(await C.zk.treasury()).to.equal(0n);
  });

  it("stranded tokens: the authority recovers only the surplus above creditPool + treasury (P5.3 finding)", async function () {
    const env = await loadFixture(deploy);
    const zkAddr = await env.zk.getAddress();
    await pay(env, FX.trips.trip1);
    const owed = (await env.zk.creditPool()) + (await env.zk.treasury());
    expect(await env.stable.balanceOf(zkAddr)).to.equal(owed);
    expect(await env.zk.strandedBalance()).to.equal(0n);
    await env.stable.connect(env.payer).transfer(zkAddr, 4_000_000n);
    expect(await env.zk.strandedBalance()).to.equal(4_000_000n);
    await expect(env.zk.connect(env.outsider).recoverStranded(env.outsider.address))
      .to.be.revertedWithCustomError(env.zk, "NotAuthority");
    await expect(env.zk.recoverStranded(env.outsider.address))
      .to.emit(env.zk, "StrandedRecovered").withArgs(env.outsider.address, 4_000_000n);
    expect(await env.stable.balanceOf(env.outsider.address)).to.equal(4_000_000n);
    await expect(env.zk.recoverStranded(env.outsider.address))
      .to.emit(env.zk, "StrandedRecovered").withArgs(env.outsider.address, 0n);
    expect(await env.stable.balanceOf(zkAddr)).to.equal(owed);
    expect((await env.zk.creditPool()) + (await env.zk.treasury())).to.equal(owed);
    // the treasury still sweeps in full afterwards
    await env.zk.sweep(env.authority.address);
    expect(await env.stable.balanceOf(zkAddr)).to.equal(await env.zk.creditPool());
  });

  it("gas profile (N = 10 settlements): verifier, payTollZK and proof size; H8-gas computed", async function () {
    const trips = ["trip1", "corridor2", "ev", "trip1", "corridor2", "ev", "trip1", "corridor2", "ev", "trip1"];
    const settle = [];
    for (const name of trips) {
      const env = await loadFixture(deploy);
      const t = FX.trips[name];
      if (name === "corridor2") await pay(env, FX.trips.trip1); // not measured; keeps a realistic warm state
      const rc = await (await pay(env, t)).wait();
      settle.push(rc.gasUsed);
    }
    const env = await loadFixture(deploy);
    const t = FX.trips.trip1;
    const pf = toProof(t.proof);
    const verifyGas = await env.verifier.verifyProof.estimateGas(pf.a, pf.b, pf.c, t.publicSignals);
    const sorted = [...settle].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    const median = (sorted[4] + sorted[5]) / 2n;
    const proofBytes = 8 * 32;           // Groth16 on BN254: a (2), b (4), c (2) field elements
    const passageBytes = 8 * 32;         // the Passage struct, ABI-encoded
    const h8 = median <= H8_GAS ? "PASS" : "FAIL";
    console.log(`      [P5 gas] payTollZK median ${median} (min ${sorted[0]}, max ${sorted[9]}), N=${settle.length}; ` +
      `verifyProof estimateGas ${verifyGas} (incl. 21000 base + calldata); proof ${proofBytes} B + passage ${passageBytes} B; ` +
      `X1 payToll 110,560 -> ratio ${(Number(median) / 110560).toFixed(2)}x; H8-gas (<= ${H8_GAS}) ${h8}`);
    expect(median).to.be.greaterThan(0n);
    expect(verifyGas).to.be.lessThan(median + 21000n);
  });
});
