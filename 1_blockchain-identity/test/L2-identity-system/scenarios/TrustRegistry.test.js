const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 0.6 (idea P7): TRQP-shaped trust registry (SOURCES S70 ToIP TRQP v2.0, S71 EBSI TIR)
// and the X1 toll corridor reading issuer trust from the registry (CVINTollCorridorTR).

const b32 = (s) => ethers.encodeBytes32String(s);
const FW_WA = b32("WA-DOL-2026");
const FW_BC = b32("BC-ICBC-2026");
const FW_OTHER = b32("OTHER-FW");
const TITLE = b32("TITLE_HISTORY");
const REG = b32("REGISTRATION");
const ENDORSE = b32("ENDORSE_CORRIDOR");
const VIN_RES = b32("vehicle-records");
const CORRIDOR = b32("I-5-CORRIDOR");
const DAY = 86400;

const CLASS_CAR = 1;
const FEE_CAR = 2_500_000n;
const CODE = { OK: 0, UNTRUSTED_ISSUER: 5 };
const ENDORSEMENT_TYPES = {
  Endorsement: [
    { name: "subject", type: "address" },
    { name: "vehicleClass", type: "uint8" },
    { name: "validUntil", type: "uint64" },
    { name: "credentialHash", type: "bytes32" },
  ],
};
const TICKET_TYPES = {
  TollTicket: [
    { name: "identity", type: "address" },
    { name: "gantry", type: "address" },
    { name: "nonce", type: "uint64" },
    { name: "maxFee", type: "uint128" },
    { name: "deadline", type: "uint64" },
    { name: "endorsementHash", type: "bytes32" },
  ],
};

async function until(ttl = DAY) {
  return BigInt((await time.latest()) + ttl);
}

describe("P7 trust registry: TRQP-shaped isAuthorized, scoped federation, corridor-TR", function () {
  let owner, waGov, bcGov, otherGov, issuer, issuer2, outsider, gantry, vehicle;
  let wa, bc, ab;

  beforeEach(async function () {
    [owner, waGov, bcGov, otherGov, issuer, issuer2, outsider, gantry, vehicle] = await ethers.getSigners();
    const F = await ethers.getContractFactory("CVINTrustRegistry");
    wa = await F.deploy();
    bc = await F.deploy();
    ab = await F.deploy();
    await wa.setGovernor(FW_WA, waGov.address, true);
    await wa.setGovernor(FW_OTHER, otherGov.address, true);
    await bc.setGovernor(FW_WA, bcGov.address, true); // BC participates under the shared framework id
    await ab.setGovernor(FW_WA, otherGov.address, true);
  });

  describe("local grants", function () {
    it("grant -> authorized for that exact (action, resource, framework) only; emits Granted", async function () {
      const vu = await until();
      await expect(wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, vu))
        .to.emit(wa, "Granted").withArgs(issuer.address, TITLE, VIN_RES, FW_WA, vu, waGov.address);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(true);
      expect(await wa.isAuthorized(issuer.address, REG, VIN_RES, FW_WA)).to.equal(false);
      expect(await wa.isAuthorized(issuer.address, TITLE, b32("other-res"), FW_WA)).to.equal(false);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_OTHER)).to.equal(false);
      expect(await wa.isAuthorized(issuer2.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
    });

    it("revoke -> not authorized; emits Revoked", async function () {
      await wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, await until());
      await expect(wa.connect(waGov).revoke(issuer.address, TITLE, VIN_RES, FW_WA))
        .to.emit(wa, "Revoked").withArgs(issuer.address, TITLE, VIN_RES, FW_WA, waGov.address);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      expect(await wa.grantUntil(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(0n);
    });

    it("expiry: authorized at validUntil, not one second after; a past expiry is rejected", async function () {
      const vu = await until(100);
      await wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, vu);
      await time.setNextBlockTimestamp(Number(vu));
      await ethers.provider.send("evm_mine", []);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(true);
      await ethers.provider.send("evm_mine", []);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      await expect(wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, BigInt(await time.latest())))
        .to.be.revertedWithCustomError(wa, "BadExpiry");
    });
  });

  describe("write access (attacks that must fail)", function () {
    it("a non-governor cannot grant, revoke, recognise or appoint governors", async function () {
      await expect(wa.connect(outsider).grant(outsider.address, TITLE, VIN_RES, FW_WA, await until()))
        .to.be.revertedWithCustomError(wa, "NotGovernor").withArgs(FW_WA);
      await wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, await until());
      await expect(wa.connect(outsider).revoke(issuer.address, TITLE, VIN_RES, FW_WA))
        .to.be.revertedWithCustomError(wa, "NotGovernor");
      await expect(wa.connect(outsider).recognise(await bc.getAddress(), FW_WA, TITLE))
        .to.be.revertedWithCustomError(wa, "NotGovernor");
      await expect(wa.connect(outsider).setGovernor(FW_WA, outsider.address, true))
        .to.be.revertedWithCustomError(wa, "NotOwner");
      await expect(wa.connect(waGov).setGovernor(FW_WA, outsider.address, true))
        .to.be.revertedWithCustomError(wa, "NotOwner");
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(true);
      expect(await wa.isAuthorized(outsider.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
    });

    it("the governor of framework A cannot write framework B", async function () {
      await expect(wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_OTHER, await until()))
        .to.be.revertedWithCustomError(wa, "NotGovernor").withArgs(FW_OTHER);
      await wa.connect(otherGov).grant(issuer.address, TITLE, VIN_RES, FW_OTHER, await until());
      await expect(wa.connect(waGov).revoke(issuer.address, TITLE, VIN_RES, FW_OTHER))
        .to.be.revertedWithCustomError(wa, "NotGovernor").withArgs(FW_OTHER);
      await expect(wa.connect(waGov).recognise(await bc.getAddress(), FW_OTHER, TITLE))
        .to.be.revertedWithCustomError(wa, "NotGovernor").withArgs(FW_OTHER);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_OTHER)).to.equal(true);
    });

    it("a removed governor loses write access; GovernorSet is emitted", async function () {
      await expect(wa.setGovernor(FW_WA, waGov.address, false))
        .to.emit(wa, "GovernorSet").withArgs(FW_WA, waGov.address, false);
      await expect(wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, await until()))
        .to.be.revertedWithCustomError(wa, "NotGovernor");
    });
  });

  describe("scoped federation", function () {
    beforeEach(async function () {
      // BC grants the same issuer both actions in BC's registry.
      await bc.connect(bcGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, await until());
      await bc.connect(bcGov).grant(issuer.address, REG, VIN_RES, FW_WA, await until());
    });

    it("WA recognises BC for TITLE_HISTORY but NOT REGISTRATION", async function () {
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      await expect(wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE))
        .to.emit(wa, "Recognised").withArgs(await bc.getAddress(), FW_WA, TITLE, waGov.address);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(true);
      expect(await wa.isAuthorized(issuer.address, REG, VIN_RES, FW_WA)).to.equal(false);
      expect(await wa.isAuthorizedLocal(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      expect(await wa.isAuthorized(issuer2.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      // A recognition under one framework does not leak into another.
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_OTHER)).to.equal(false);
    });

    it("a revocation in the recognised registry propagates on the next query", async function () {
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      await bc.connect(bcGov).revoke(issuer.address, TITLE, VIN_RES, FW_WA);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
    });

    it("no transitive recognition beyond depth 1 (WA -> BC -> AB does not reach AB)", async function () {
      await ab.connect(otherGov).grant(issuer2.address, TITLE, VIN_RES, FW_WA, await until());
      await bc.connect(bcGov).recognise(await ab.getAddress(), FW_WA, TITLE);
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      expect(await bc.isAuthorized(issuer2.address, TITLE, VIN_RES, FW_WA)).to.equal(true); // BC trusts AB directly
      expect(await wa.isAuthorized(issuer2.address, TITLE, VIN_RES, FW_WA)).to.equal(false); // WA does not inherit it
    });

    it("mutual recognition cannot loop; self-recognition and duplicates are rejected", async function () {
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      await bc.connect(bcGov).recognise(await wa.getAddress(), FW_WA, TITLE);
      expect(await wa.isAuthorized(outsider.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      expect(await bc.isAuthorized(outsider.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      await expect(wa.connect(waGov).recognise(await wa.getAddress(), FW_WA, TITLE))
        .to.be.revertedWithCustomError(wa, "SelfRecognition");
      await expect(wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE))
        .to.be.revertedWithCustomError(wa, "AlreadyRecognised");
    });

    it("recognition revoked -> federated grant no longer counts", async function () {
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      await expect(wa.connect(waGov).unrecognise(await bc.getAddress(), FW_WA, TITLE))
        .to.emit(wa, "RecognitionRevoked").withArgs(await bc.getAddress(), FW_WA, TITLE, waGov.address);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      expect(await wa.recognisedRegistries(FW_WA, TITLE)).to.deep.equal([]);
      await expect(wa.connect(waGov).unrecognise(await bc.getAddress(), FW_WA, TITLE))
        .to.be.revertedWithCustomError(wa, "NotRecognised");
    });

    it("a non-conforming recognised registry is treated as 'no', and the list is capped", async function () {
      const junk = await (await ethers.getContractFactory("CVINTestStable")).deploy(); // no isAuthorizedLocal
      await wa.connect(waGov).recognise(await junk.getAddress(), FW_WA, TITLE);
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      expect(await wa.isAuthorized(issuer.address, TITLE, VIN_RES, FW_WA)).to.equal(true);
      expect(await wa.isAuthorized(outsider.address, TITLE, VIN_RES, FW_WA)).to.equal(false);
      const cap = Number(await wa.MAX_RECOGNISED());
      for (let i = 2; i < cap; i++) await wa.connect(waGov).recognise(ethers.Wallet.createRandom().address, FW_WA, TITLE);
      await expect(wa.connect(waGov).recognise(ethers.Wallet.createRandom().address, FW_WA, TITLE))
        .to.be.revertedWithCustomError(wa, "TooManyRecognised");
    });
  });

  describe("corridor-TR: X1 issuer trust read from the registry", function () {
    let didReg, stable, x1, ctr, domX1, domTR;

    beforeEach(async function () {
      didReg = await (await ethers.getContractFactory("EthereumDIDRegistry")).deploy();
      stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
      x1 = await (await ethers.getContractFactory("CVINTollCorridor"))
        .deploy(await stable.getAddress(), await didReg.getAddress());
      ctr = await (await ethers.getContractFactory("CVINTollCorridorTR"))
        .deploy(await stable.getAddress(), await didReg.getAddress(), await wa.getAddress(), FW_WA, CORRIDOR);
      const { chainId } = await ethers.provider.getNetwork();
      domX1 = { name: "CVINTollCorridor", version: "1", chainId, verifyingContract: await x1.getAddress() };
      domTR = { name: "CVINTollCorridorTR", version: "1", chainId, verifyingContract: await ctr.getAddress() };
      await x1.setIssuer(issuer.address, true);
      await wa.connect(waGov).grant(issuer.address, ENDORSE, CORRIDOR, FW_WA, await until());
      for (const c of [x1, ctr]) {
        await c.setGantry(gantry.address, true);
        await c.setFee(CLASS_CAR, FEE_CAR);
        await stable.mint(vehicle.address, 50_000_000n);
        await stable.connect(vehicle).approve(await c.getAddress(), ethers.MaxUint256);
        await c.connect(vehicle).deposit(vehicle.address, 20_000_000n);
      }
    });

    let nonce = 1n;
    async function bundle(dom, signer = issuer) {
      const e = {
        subject: vehicle.address, vehicleClass: CLASS_CAR, validUntil: await until(),
        credentialHash: ethers.keccak256(ethers.toUtf8Bytes(`vc:${vehicle.address}`)),
      };
      const esig = await signer.signTypedData(dom, ENDORSEMENT_TYPES, e);
      const t = {
        identity: vehicle.address, gantry: gantry.address, nonce: nonce++, maxFee: 10_000_000n,
        deadline: await until(60), endorsementHash: ethers.TypedDataEncoder.hash(dom, ENDORSEMENT_TYPES, e),
      };
      const tsig = await vehicle.signTypedData(dom, TICKET_TYPES, t);
      return [e, esig, t, tsig];
    }

    it("admits a ministry-authorised issuer and settles the toll", async function () {
      expect(await ctr.trustedIssuer(issuer.address)).to.equal(true);
      const b = await bundle(domTR);
      expect((await ctr.checkTicket(...b, gantry.address))[0]).to.equal(CODE.OK);
      await expect(ctr.connect(gantry).payToll(...b)).to.emit(ctr, "TollPaid");
      expect(await ctr.escrowOf(vehicle.address)).to.equal(20_000_000n - FEE_CAR);
    });

    it("rejects after the registry revokes the grant, with X1's reason code (5)", async function () {
      const b = await bundle(domTR);
      await wa.connect(waGov).revoke(issuer.address, ENDORSE, CORRIDOR, FW_WA);
      expect((await ctr.checkTicket(...b, gantry.address))[0]).to.equal(CODE.UNTRUSTED_ISSUER);
      expect(Number(await x1.E_UNTRUSTED_ISSUER())).to.equal(CODE.UNTRUSTED_ISSUER);
      await expect(ctr.connect(gantry).payToll(...b))
        .to.be.revertedWithCustomError(ctr, "TicketRejected").withArgs(CODE.UNTRUSTED_ISSUER);
    });

    it("rejects an issuer authorised for another corridor, or only via an unrecognised registry", async function () {
      await wa.connect(waGov).grant(issuer2.address, ENDORSE, b32("OTHER-CORRIDOR"), FW_WA, await until());
      await bc.connect(bcGov).grant(issuer2.address, ENDORSE, CORRIDOR, FW_WA, await until());
      const b = await bundle(domTR, issuer2);
      expect((await ctr.checkTicket(...b, gantry.address))[0]).to.equal(CODE.UNTRUSTED_ISSUER);
      // Recognising BC for the endorsement action admits the issuer (federated hit).
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, ENDORSE);
      expect((await ctr.checkTicket(...b, gantry.address))[0]).to.equal(CODE.OK);
    });

    it("corridor-TR recovers stranded tokens only: the surplus above escrow + treasury (P5.3 finding)", async function () {
      const b = await bundle(domTR);
      await ctr.connect(gantry).payToll(...b);
      const owed = (await ctr.escrowOf(vehicle.address)) + (await ctr.treasury());
      expect(await ctr.liabilities()).to.equal(owed);
      await stable.connect(vehicle).transfer(await ctr.getAddress(), 3_000_000n);
      expect(await ctr.strandedBalance()).to.equal(3_000_000n);
      await expect(ctr.connect(outsider).recoverStranded(outsider.address)).to.be.revertedWithCustomError(ctr, "NotAuthority");
      await expect(ctr.recoverStranded(outsider.address)).to.emit(ctr, "StrandedRecovered").withArgs(outsider.address, 3_000_000n);
      expect(await stable.balanceOf(outsider.address)).to.equal(3_000_000n);
      expect(await stable.balanceOf(await ctr.getAddress())).to.equal(owed);
      await expect(ctr.recoverStranded(outsider.address)).to.emit(ctr, "StrandedRecovered").withArgs(outsider.address, 0n);
      expect(await stable.balanceOf(await ctr.getAddress())).to.equal(owed);
    });

    it("gas profile: isAuthorized (local hit, federated hit, miss) and payToll TR vs X1", async function () {
      await wa.connect(waGov).recognise(await bc.getAddress(), FW_WA, TITLE);
      await wa.connect(waGov).grant(issuer.address, TITLE, VIN_RES, FW_WA, await until());
      await bc.connect(bcGov).grant(issuer2.address, TITLE, VIN_RES, FW_WA, await until());
      const g = {
        localHit: await wa.isAuthorized.estimateGas(issuer.address, TITLE, VIN_RES, FW_WA),
        federatedHit: await wa.isAuthorized.estimateGas(issuer2.address, TITLE, VIN_RES, FW_WA),
        missWith1Recognised: await wa.isAuthorized.estimateGas(outsider.address, TITLE, VIN_RES, FW_WA),
        missNoRecognition: await wa.isAuthorized.estimateGas(outsider.address, REG, VIN_RES, FW_WA),
      };
      const bx = await bundle(domX1);
      const rx = await (await x1.connect(gantry).payToll(...bx)).wait();
      const bt = await bundle(domTR);
      const rt = await (await ctr.connect(gantry).payToll(...bt)).wait();
      const rows = Object.fromEntries(Object.entries(g).map(([k, v]) => [k, Number(v)]));
      rows.payTollX1 = Number(rx.gasUsed);
      rows.payTollTR = Number(rt.gasUsed);
      rows.payTollDelta = rows.payTollTR - rows.payTollX1;
      console.log("      P7 gas:", JSON.stringify(rows));
      // Shape checks (not pinned values): a federated hit costs more than a local hit, TR costs more than X1.
      expect(rows.federatedHit).to.be.greaterThan(rows.localHit);
      expect(rows.missWith1Recognised).to.be.greaterThan(rows.missNoRecognition);
      expect(rows.payTollDelta).to.be.greaterThan(0);
    });
  });
});
