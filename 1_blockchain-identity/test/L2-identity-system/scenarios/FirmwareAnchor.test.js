const { expect } = require("chai");
const { ethers } = require("hardhat");

// Work package 5.1 (scenario X7): per-release anchoring of Uptane Targets metadata
// (CVINFirmwareAnchor). The Python side is cv2x-testbed/ota/uptane_lite.py and
// cv2x-testbed/scenarios/recall_ota.py.

const h = (s) => ethers.keccak256(ethers.toUtf8Bytes(s));

describe("X7 firmware anchor: per-release Targets metadata hash", function () {
  let gov, oem, oem2, outsider, fa;
  const HW = h("hw:brake-ecu-v2");

  beforeEach(async function () {
    [gov, oem, oem2, outsider] = await ethers.getSigners();
    const F = await ethers.getContractFactory("CVINFirmwareAnchor");
    fa = await F.deploy();
    await fa.setPublisher(oem.address, true);
  });

  it("anchors a release and reports it anchored only for the exact hashes and version", async function () {
    const rid = h("rel-1"), th = h("targets-1"), rh = h("root-1");
    await expect(fa.connect(oem).anchorRelease(rid, HW, th, rh, 3))
      .to.emit(fa, "ReleaseAnchored").withArgs(rid, oem.address, HW, th, rh, 3);
    expect(await fa.isAnchored(rid, th, rh, 3)).to.equal(true);
    expect(await fa.isAnchored(rid, h("targets-x"), rh, 3)).to.equal(false);
    expect(await fa.isAnchored(rid, th, h("root-x"), 3)).to.equal(false);
    expect(await fa.isAnchored(rid, th, rh, 2)).to.equal(false);
    expect(await fa.isAnchored(h("rel-unknown"), th, rh, 3)).to.equal(false);
    const r = await fa.releaseOf(rid);
    expect(r.publisher).to.equal(oem.address);
    expect(await fa.latestVersion(oem.address, HW)).to.equal(3n);
  });

  it("rejects a non-publisher and a non-governor setPublisher", async function () {
    await expect(fa.connect(outsider).anchorRelease(h("r"), HW, h("t"), h("o"), 1))
      .to.be.revertedWithCustomError(fa, "NotPublisher").withArgs(outsider.address);
    await expect(fa.connect(oem).setPublisher(outsider.address, true)).to.be.revertedWithCustomError(fa, "NotGovernor");
  });

  it("rejects zero hashes, version 0 and a second anchor for the same release id", async function () {
    await expect(fa.connect(oem).anchorRelease(ethers.ZeroHash, HW, h("t"), h("o"), 1)).to.be.revertedWithCustomError(fa, "ZeroHash");
    await expect(fa.connect(oem).anchorRelease(h("r"), HW, ethers.ZeroHash, h("o"), 1)).to.be.revertedWithCustomError(fa, "ZeroHash");
    await expect(fa.connect(oem).anchorRelease(h("r"), HW, h("t"), ethers.ZeroHash, 1)).to.be.revertedWithCustomError(fa, "ZeroHash");
    await expect(fa.connect(oem).anchorRelease(h("r"), HW, h("t"), h("o"), 0)).to.be.revertedWithCustomError(fa, "ZeroVersion");
    await fa.connect(oem).anchorRelease(h("r"), HW, h("t"), h("o"), 1);
    await expect(fa.connect(oem).anchorRelease(h("r"), h("hw2"), h("t2"), h("o"), 5))
      .to.be.revertedWithCustomError(fa, "AlreadyAnchored").withArgs(h("r"));
  });

  it("rollback guard: the Targets version must strictly increase per (publisher, hardwareId)", async function () {
    await fa.connect(oem).anchorRelease(h("r5"), HW, h("t5"), h("o"), 5);
    await expect(fa.connect(oem).anchorRelease(h("r4"), HW, h("t4"), h("o"), 4))
      .to.be.revertedWithCustomError(fa, "VersionNotIncreasing").withArgs(HW, 4, 5);
    await expect(fa.connect(oem).anchorRelease(h("r5b"), HW, h("t5b"), h("o"), 5))
      .to.be.revertedWithCustomError(fa, "VersionNotIncreasing");
    await fa.connect(oem).anchorRelease(h("rhw2"), h("hw2"), h("tx"), h("o"), 1);   // other hardware: own counter
    await fa.setPublisher(oem2.address, true);
    await fa.connect(oem2).anchorRelease(h("r-oem2"), HW, h("ty"), h("o"), 1);       // other publisher: own counter
    await fa.connect(oem).anchorRelease(h("r6"), HW, h("t6"), h("o"), 6);
    expect(await fa.latestVersion(oem.address, HW)).to.equal(6n);
  });

  it("revocation: only the release's publisher; a revoked release is no longer anchored", async function () {
    await fa.setPublisher(oem2.address, true);
    await fa.connect(oem).anchorRelease(h("r"), HW, h("t"), h("o"), 1);
    await expect(fa.connect(oem2).revokeRelease(h("r")))
      .to.be.revertedWithCustomError(fa, "NotReleasePublisher").withArgs(h("r"), oem2.address);
    await expect(fa.connect(oem).revokeRelease(h("nope"))).to.be.revertedWithCustomError(fa, "UnknownRelease");
    await expect(fa.connect(oem).revokeRelease(h("r"))).to.emit(fa, "ReleaseRevoked").withArgs(h("r"), oem.address);
    expect(await fa.isAnchored(h("r"), h("t"), h("o"), 1)).to.equal(false);
  });

  it("prints anchoring gas per release (proposed register #90)", async function () {
    const gas = [];
    for (let v = 1; v <= 3; v++) {
      const rc = await (await fa.connect(oem).anchorRelease(h(`rel-${v}`), HW, h(`t-${v}`), h("root"), v)).wait();
      gas.push(Number(rc.gasUsed));
    }
    const est = await fa.isAnchored.estimateGas(h("rel-3"), h("t-3"), h("root"), 3);
    console.log(`      P5.1 gas (proposed register #90): anchorRelease first=${gas[0]} next=${gas.slice(1).join(",")} isAnchored estimate=${est}`);
    expect(gas[0]).to.be.greaterThan(21000);
  });
});
