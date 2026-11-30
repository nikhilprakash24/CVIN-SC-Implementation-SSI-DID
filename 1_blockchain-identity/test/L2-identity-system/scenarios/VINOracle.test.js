const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 1.3 (idea P9): quorum VIN oracle, m-of-n EIP-712 reports over a SALTED VIN commitment.
// Off-chain node simulator and fixtures: cv2x-testbed/oracle/ (pytest cv2x-testbed/tests/test_vin_oracle.py).

const TYPES = {
  VINReport: [
    { name: "vinCommitment", type: "bytes32" },
    { name: "decodedHash", type: "bytes32" },
    { name: "titleBrand", type: "uint8" },
    { name: "lastOdometer", type: "uint32" },
    { name: "observedAt", type: "uint64" },
    { name: "sourceId", type: "bytes32" },
  ],
};
const BRAND = { CLEAN: 0, SALVAGE: 1, REBUILT: 2, FLOOD: 3, JUNK: 4, THEFT: 5 };
const MAX_AGE = 3600;
const VIN = "1FTFW1E54LF077777"; // synthetic fixture "washed"
const SALT = ethers.keccak256(ethers.toUtf8Bytes("hardhat-test-salt"));

const commitment = (salt, vin) => ethers.keccak256(ethers.concat([salt, ethers.toUtf8Bytes(vin)]));

describe("P9 VIN oracle: m-of-n EIP-712 reports, salted commitment, staleness, replay", function () {
  let gov, outsider, nodes, oracle, domain;

  async function report(over = {}) {
    return {
      vinCommitment: commitment(SALT, VIN),
      decodedHash: ethers.keccak256(ethers.toUtf8Bytes("FORD|F-150|2020")),
      titleBrand: BRAND.SALVAGE,
      lastOdometer: 71030,
      observedAt: await time.latest(),
      sourceId: ethers.keccak256(ethers.toUtf8Bytes("fixtures:vpic-DecodeVinValues+nmvtis-synthetic:v1")),
      ...over,
    };
  }
  const sign = (signers, r) => Promise.all(signers.map((s) => s.signTypedData(domain, TYPES, r)));

  beforeEach(async function () {
    const all = await ethers.getSigners();
    [gov, outsider] = all;
    nodes = all.slice(2, 7); // n = 5
    const F = await ethers.getContractFactory("CVINVINOracle");
    oracle = await F.deploy(nodes.map((n) => n.address), 3, MAX_AGE); // m = 3
    domain = { name: "CVINVINOracle", version: "1", chainId: (await ethers.provider.getNetwork()).chainId, verifyingContract: await oracle.getAddress() };
  });

  it("quorum met: 3 of 5 signatures -> report stored and readable by commitment", async function () {
    const r = await report();
    await expect(oracle.submitReport(r, await sign(nodes.slice(0, 3), r))).to.emit(oracle, "ReportAccepted");
    const got = await oracle.getReport(r.vinCommitment);
    expect(got.titleBrand).to.equal(BRAND.SALVAGE);
    expect(got.lastOdometer).to.equal(71030n);
    expect(await oracle.hasReport(r.vinCommitment)).to.equal(true);
  });

  it("quorum-1: 2 of 5 signatures is rejected (InsufficientQuorum 2/3)", async function () {
    const r = await report();
    await expect(oracle.submitReport(r, await sign(nodes.slice(0, 2), r)))
      .to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(2, 3);
    expect(await oracle.hasReport(r.vinCommitment)).to.equal(false);
  });

  it("duplicate signer counted once: one node's signature three times does not make a quorum", async function () {
    const r = await report();
    const [a, b] = await sign(nodes.slice(0, 2), r);
    expect(await oracle.countValid(r, [a, a, a, b])).to.equal(2n);
    await expect(oracle.submitReport(r, [a, a, a, b])).to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(2, 3);
  });

  it("non-oracle signer adds nothing: 2 oracle + 2 outsider signatures are rejected", async function () {
    const r = await report();
    const sigs = [...(await sign(nodes.slice(0, 2), r)), ...(await sign([outsider, gov], r))];
    await expect(oracle.submitReport(r, sigs)).to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(2, 3);
  });

  it("signatures over a different report (lying minority edits a field) do not count", async function () {
    const r = await report();
    const lie = { ...r, titleBrand: BRAND.CLEAN };
    const sigs = [...(await sign(nodes.slice(0, 2), r)), ...(await sign(nodes.slice(2, 4), lie))];
    await expect(oracle.submitReport(lie, sigs)).to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(2, 3);
  });

  it("stale report (observedAt older than maxAge) is rejected; a future one too", async function () {
    const r = await report({ observedAt: (await time.latest()) - MAX_AGE - 10 });
    await expect(oracle.submitReport(r, await sign(nodes, r))).to.be.revertedWithCustomError(oracle, "StaleReport");
    const f = await report({ observedAt: (await time.latest()) + 3600 });
    await expect(oracle.submitReport(f, await sign(nodes, f))).to.be.revertedWithCustomError(oracle, "FutureReport");
  });

  it("replayed report is rejected; an older report cannot overwrite a newer one", async function () {
    const r = await report();
    const sigs = await sign(nodes.slice(0, 3), r);
    await oracle.submitReport(r, sigs);
    await expect(oracle.submitReport(r, sigs)).to.be.revertedWithCustomError(oracle, "Replayed");
    const older = { ...r, observedAt: r.observedAt - 5, lastOdometer: 1 };
    await expect(oracle.submitReport(older, await sign(nodes.slice(0, 3), older)))
      .to.be.revertedWithCustomError(oracle, "OlderThanStored");
  });

  it("out-of-range title brand is rejected", async function () {
    const r = await report({ titleBrand: 6 });
    await expect(oracle.submitReport(r, await sign(nodes, r))).to.be.revertedWithCustomError(oracle, "BadBrand");
  });

  it("governor-only signer changes: outsider cannot add or remove; governor can, and a removed node no longer counts", async function () {
    await expect(oracle.connect(outsider).setSigner(outsider.address, true)).to.be.revertedWithCustomError(oracle, "NotGovernor");
    await expect(oracle.connect(outsider).setSigner(nodes[0].address, false)).to.be.revertedWithCustomError(oracle, "NotGovernor");
    await expect(oracle.connect(outsider).setGovernor(outsider.address)).to.be.revertedWithCustomError(oracle, "NotGovernor");
    await oracle.setSigner(nodes[0].address, false);
    expect(await oracle.isSigner(nodes[0].address)).to.equal(false);
    const r = await report();
    await expect(oracle.submitReport(r, await sign(nodes.slice(0, 3), r)))
      .to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(2, 3);
    await oracle.setSigner(outsider.address, true);
    await oracle.submitReport(r, await sign([nodes[1], nodes[2], outsider], r));
    expect(await oracle.hasReport(r.vinCommitment)).to.equal(true);
  });

  it("threshold change: governor-only, bounded by 1..n, and enforced on the next report", async function () {
    await expect(oracle.connect(outsider).setThreshold(1)).to.be.revertedWithCustomError(oracle, "NotGovernor");
    await expect(oracle.setThreshold(0)).to.be.revertedWithCustomError(oracle, "BadThreshold");
    await expect(oracle.setThreshold(6)).to.be.revertedWithCustomError(oracle, "BadThreshold");
    await oracle.setThreshold(5);
    const r = await report();
    await expect(oracle.submitReport(r, await sign(nodes.slice(0, 4), r)))
      .to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(4, 5);
    await oracle.submitReport(r, await sign(nodes, r));
    // with m = n, removing a signer would leave the quorum unreachable
    await expect(oracle.setSigner(nodes[0].address, false)).to.be.revertedWithCustomError(oracle, "BadThreshold");
  });

  it("salted commitment: the same VIN under two salts gives unrelated keys; the unsalted hash is neither", async function () {
    const other = ethers.keccak256(ethers.toUtf8Bytes("another-sale"));
    const plain = ethers.keccak256(ethers.toUtf8Bytes(VIN));
    expect(commitment(SALT, VIN)).to.not.equal(commitment(other, VIN));
    expect(plain).to.not.equal(commitment(SALT, VIN));
  });
});
