const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 4.2 (idea P15): Merkle batch anchoring at the RSU (CVINAnchorLog).
// The JS tree below mirrors cv2x-testbed/anchoring/merkle.py: double-hashed leaves,
// sorted-pair keccak inner nodes (OZ 5.0.2 MerkleProof), odd last node carried up.

const coder = ethers.AbiCoder.defaultAbiCoder();
const b32 = (s) => ethers.encodeBytes32String(s);
const leafHash = (rec) => ethers.keccak256(ethers.keccak256(coder.encode(["bytes32"], [rec])));
const hashPair = (a, b) => (BigInt(a) < BigInt(b) ? ethers.keccak256(ethers.concat([a, b])) : ethers.keccak256(ethers.concat([b, a])));
const record = (tag, i) => ethers.keccak256(coder.encode(["string", "uint256"], [tag, i]));

function buildTree(records) {
  const levels = [records.map(leafHash)];
  let cur = levels[0];
  while (cur.length > 1) {
    const nxt = [];
    for (let i = 0; i + 1 < cur.length; i += 2) nxt.push(hashPair(cur[i], cur[i + 1]));
    if (cur.length % 2) nxt.push(cur[cur.length - 1]);
    levels.push(nxt);
    cur = nxt;
  }
  const proof = (index) => {
    const out = [];
    for (const level of levels.slice(0, -1)) {
      const sib = index ^ 1;
      if (sib < level.length) out.push(level[sib]);
      index = Math.floor(index / 2);
    }
    return out;
  };
  return { root: cur[0], levels, proof };
}

async function nowMinute() {
  return BigInt(Math.floor((await time.latest()) / 60));
}

describe("P15 anchor log: per-minute Merkle roots at the RSU", function () {
  let gov, rsu, rsu2, outsider, log;

  beforeEach(async function () {
    [gov, rsu, rsu2, outsider] = await ethers.getSigners();
    const F = await ethers.getContractFactory("CVINAnchorLog");
    log = await F.deploy(ethers.ZeroAddress, ethers.ZeroHash, ethers.ZeroHash, ethers.ZeroHash);
    await log.setAnchorer(rsu.address, true);
  });

  it("anchors a root and verifies a valid inclusion proof for every record", async function () {
    const recs = Array.from({ length: 7 }, (_, i) => record("verif", i));
    const t = buildTree(recs);
    const m = (await nowMinute()) - 1n;
    await expect(log.connect(rsu).anchor(t.root, m, recs.length)).to.emit(log, "Anchored").withArgs(rsu.address, m, t.root, recs.length);
    expect(await log.rootOf(rsu.address, m)).to.equal(t.root);
    for (let i = 0; i < recs.length; i++) {
      expect(await log.leafOf(recs[i])).to.equal(leafHash(recs[i]));
      expect(await log.verifyInclusion(rsu.address, m, recs[i], t.proof(i))).to.equal(true);
    }
  });

  it("a wrong leaf with a valid proof does not verify", async function () {
    const recs = Array.from({ length: 8 }, (_, i) => record("verif", i));
    const t = buildTree(recs);
    const m = (await nowMinute()) - 1n;
    await log.connect(rsu).anchor(t.root, m, 8);
    expect(await log.verifyInclusion(rsu.address, m, record("verif", 99), t.proof(3))).to.equal(false);
    expect(await log.verifyInclusion(rsu.address, m, recs[4], t.proof(3))).to.equal(false);
  });

  it("a proof against another minute's root does not verify (wrong minute, wrong anchorer, empty minute)", async function () {
    const m = (await nowMinute()) - 2n;
    const a = buildTree(Array.from({ length: 5 }, (_, i) => record("minA", i)));
    const b = buildTree(Array.from({ length: 5 }, (_, i) => record("minB", i)));
    await log.connect(rsu).anchor(a.root, m, 5);
    await log.connect(rsu).anchor(b.root, m + 1n, 5);
    expect(await log.verifyInclusion(rsu.address, m, record("minA", 2), a.proof(2))).to.equal(true);
    expect(await log.verifyInclusion(rsu.address, m + 1n, record("minA", 2), a.proof(2))).to.equal(false);
    expect(await log.verifyInclusion(rsu2.address, m, record("minA", 2), a.proof(2))).to.equal(false);
    expect(await log.verifyInclusion(rsu.address, m - 5n, record("minA", 2), a.proof(2))).to.equal(false);
  });

  it("rejects a non-authorised anchorer, and the governor alone manages anchorers", async function () {
    const m = (await nowMinute()) - 1n;
    await expect(log.connect(outsider).anchor(b32("r"), m, 1)).to.be.revertedWithCustomError(log, "NotAnchorer");
    await expect(log.connect(outsider).setAnchorer(outsider.address, true)).to.be.revertedWithCustomError(log, "NotGovernor");
    await log.setAnchorer(rsu.address, false);
    await expect(log.connect(rsu).anchor(b32("r"), m, 1)).to.be.revertedWithCustomError(log, "NotAnchorer");
  });

  it("rejects a duplicate root for the same (anchorer, minute), but two RSUs may share a minute", async function () {
    const m = (await nowMinute()) - 1n;
    await log.setAnchorer(rsu2.address, true);
    await log.connect(rsu).anchor(b32("first"), m, 3);
    await expect(log.connect(rsu).anchor(b32("second"), m, 3)).to.be.revertedWithCustomError(log, "AlreadyAnchored");
    await log.connect(rsu2).anchor(b32("other-rsu"), m, 3);
    expect(await log.rootOf(rsu.address, m)).to.equal(b32("first"));
  });

  it("rejects a future minute, a zero root and a zero count", async function () {
    const cur = await nowMinute();
    await expect(log.connect(rsu).anchor(b32("r"), cur + 5n, 1)).to.be.revertedWithCustomError(log, "FutureMinute");
    await expect(log.connect(rsu).anchor(ethers.ZeroHash, cur - 1n, 1)).to.be.revertedWithCustomError(log, "ZeroRoot");
    await expect(log.connect(rsu).anchor(b32("r"), cur - 1n, 0)).to.be.revertedWithCustomError(log, "ZeroCount");
    // the current minute itself is allowed
    await log.connect(rsu).anchor(b32("r"), await log.currentMinute(), 1);
  });

  it("maximum anchoring delay: disabled by default, governor-set, rejects minutes older than K (P4.2 decision 3)", async function () {
    expect(await log.maxAnchorDelay()).to.equal(0n);
    // disabled (0): an old minute is accepted, as before
    const cur0 = await nowMinute();
    await log.connect(rsu).anchor(b32("old"), cur0 - 10_000n, 1);
    // only the governor sets the bound
    await expect(log.connect(rsu).setMaxAnchorDelay(5)).to.be.revertedWithCustomError(log, "NotGovernor");
    await expect(log.setMaxAnchorDelay(5)).to.emit(log, "MaxAnchorDelaySet").withArgs(5);
    expect(await log.maxAnchorDelay()).to.equal(5n);
    // pin the block time to the start of a minute so the boundary is exact
    const m = (await nowMinute()) + 2n;
    await time.setNextBlockTimestamp(m * 60n);
    await expect(log.connect(rsu).anchor(b32("r"), m - 6n, 1))
      .to.be.revertedWithCustomError(log, "StaleMinute").withArgs(m - 6n, m - 5n);
    // a staged late anchor (the X8 staged-crash case) is refused; the boundary minute and the current one pass
    await expect(log.connect(rsu).anchor(b32("r"), m - 5_000n, 1)).to.be.revertedWithCustomError(log, "StaleMinute");
    await log.connect(rsu).anchor(b32("edge"), m - 5n, 1);
    await log.connect(rsu).anchor(b32("now"), await log.currentMinute(), 1);
    await expect(log.connect(rsu).anchor(b32("r"), (await log.currentMinute()) + 1n, 1))
      .to.be.revertedWithCustomError(log, "FutureMinute");
    // the root anchored before the bound was set still verifies; 0 disables the bound again
    expect(await log.rootOf(rsu.address, cur0 - 10_000n)).to.equal(b32("old"));
    await log.setMaxAnchorDelay(0);
    await log.connect(rsu).anchor(b32("old2"), cur0 - 9_999n, 1);
  });

  it("second-preimage attack: an inner node offered as a record fails (double-hashed leaves)", async function () {
    const recs = Array.from({ length: 4 }, (_, i) => record("sp", i));
    const t = buildTree(recs);
    const m = (await nowMinute()) - 1n;
    await log.connect(rsu).anchor(t.root, m, 4);
    const inner = t.levels[1][0];
    const innerProof = [t.levels[1][1]];
    // Without domain separation the forgery would work: inner node + its sibling hashes to the root.
    expect(hashPair(inner, innerProof[0])).to.equal(t.root);
    expect(await log.verifyInclusion(rsu.address, m, inner, innerProof)).to.equal(false);
    expect(await log.verifyInclusion(rsu.address, m, t.levels[0][0], t.proof(1).slice(1))).to.equal(false);
  });

  it("anchorer authority can come from the P7 trust registry, and a revoked grant stops anchoring", async function () {
    const FW = b32("CVIN-RSU-2026"), ACT = b32("ANCHOR"), RES = b32("rsu-anchor-log");
    const reg = await (await ethers.getContractFactory("CVINTrustRegistry")).deploy();
    await reg.setGovernor(FW, gov.address, true);
    const L = await (await ethers.getContractFactory("CVINAnchorLog")).deploy(await reg.getAddress(), ACT, RES, FW);
    const m = (await nowMinute()) - 1n;
    await expect(L.connect(rsu2).anchor(b32("r"), m, 1)).to.be.revertedWithCustomError(L, "NotAnchorer");
    await reg.grant(rsu2.address, ACT, RES, FW, BigInt((await time.latest()) + 86400));
    expect(await L.isAnchorer(rsu2.address)).to.equal(true);
    await L.connect(rsu2).anchor(b32("r"), m, 1);
    await reg.revoke(rsu2.address, ACT, RES, FW);
    await expect(L.connect(rsu2).anchor(b32("r2"), m - 1n, 1)).to.be.revertedWithCustomError(L, "NotAnchorer");
  });

  it("gas per anchored item for N = 1, 10, 100, 1000; proof size and verifyInclusion gas vs log2 N", async function () {
    const rows = [];
    let m = (await nowMinute()) - 10n;
    for (const N of [1, 10, 100, 1000]) {
      const recs = Array.from({ length: N }, (_, i) => record(`gas-${N}`, i));
      const t = buildTree(recs);
      const rc = await (await log.connect(rsu).anchor(t.root, m, N)).wait();
      const anchorGas = Number(rc.gasUsed);
      const idx = 0; // the first leaf has the deepest path in this shape: ceil(log2 N) siblings
      const proof = t.proof(idx);
      expect(await log.verifyInclusion(rsu.address, m, recs[idx], proof)).to.equal(true);
      const vGas = Number(await log.verifyInclusion.estimateGas(rsu.address, m, recs[idx], proof));
      expect(proof.length).to.equal(Math.ceil(Math.log2(N)));
      rows.push({ N, anchorGas, gasPerItem: +(anchorGas / N).toFixed(2), proofLen: proof.length, proofBytes: 32 * proof.length, log2N: +Math.log2(N).toFixed(2), verifyEstimateGas: vGas });
      m += 1n;
    }
    // anchoring cost is flat in N (one slot per minute); only calldata zero bytes of `count` differ
    const g = rows.map((r) => r.anchorGas);
    expect(Math.max(...g) - Math.min(...g)).to.be.lessThan(100);
    // per-proof-element verify cost grows with the proof, not with N directly
    expect(rows[3].verifyEstimateGas).to.be.greaterThan(rows[0].verifyEstimateGas);
    console.log("       P4.2 gas (proposed register #87):", JSON.stringify(rows));
  });
});
