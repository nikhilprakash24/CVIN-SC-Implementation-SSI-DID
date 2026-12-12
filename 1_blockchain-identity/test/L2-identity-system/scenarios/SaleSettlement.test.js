const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 1.4 (scenario X3): atomic used-car sale. Oracle check + stablecoin payment +
// ERC-1056 changeOwnerSigned + DMV RegistrationCredential digest, all in one transaction.
// Python scenario and consistency engine: cv2x-testbed/scenarios/used_car_sale.py.

const REPORT_TYPES = {
  VINReport: [
    { name: "vinCommitment", type: "bytes32" },
    { name: "decodedHash", type: "bytes32" },
    { name: "titleBrand", type: "uint8" },
    { name: "lastOdometer", type: "uint32" },
    { name: "observedAt", type: "uint64" },
    { name: "sourceId", type: "bytes32" },
  ],
};
const SALE_TYPES = {
  Sale: [
    { name: "identity", type: "address" },
    { name: "seller", type: "address" },
    { name: "buyer", type: "address" },
    { name: "price", type: "uint256" },
    { name: "vinCommitment", type: "bytes32" },
    { name: "declaredOdometer", type: "uint32" },
    { name: "minObservedAt", type: "uint64" },
    { name: "acceptedBrands", type: "uint8" },
    { name: "deadline", type: "uint64" },
    { name: "nonce", type: "uint256" },
  ],
};
const GRANT_TYPES = { RegistrationGrant: [{ name: "saleDigest", type: "bytes32" }, { name: "credentialHash", type: "bytes32" }] };
const BRAND = { CLEAN: 0, SALVAGE: 1, REBUILT: 2, FLOOD: 3, JUNK: 4, THEFT: 5 };
const ONLY_CLEAN = 1 << BRAND.CLEAN;
const PRICE = 18_500_000_000n; // 18,500 cUSD (6 decimals)
const SALT = ethers.keccak256(ethers.toUtf8Bytes("x3-hardhat-salt"));
const SOURCE = ethers.keccak256(ethers.toUtf8Bytes("fixtures:vpic-DecodeVinValues+nmvtis-synthetic:v1"));
// Synthetic fixtures of cv2x-testbed/oracle/fixtures (WP 1.3): VIN, decode, worst brand, highest odometer.
const CAR = {
  clean: ["1HGCV1F3XPA012345", "HONDA|ACCORD|2023", BRAND.CLEAN, 38902],
  rollback: ["2T1BURHE1JC054321", "TOYOTA|COROLLA|2018", BRAND.CLEAN, 88300],
  washed: ["1FTFW1E54LF077777", "FORD|F-150|2020", BRAND.SALVAGE, 71030],
  cloned: ["5YJ3E1EA9KF031337", "TESLA|MODEL 3|2019", BRAND.THEFT, 63500],
};
const commitment = (vin) => ethers.keccak256(ethers.concat([SALT, ethers.toUtf8Bytes(vin)]));

describe("X3 used-car sale: atomic oracle-checked settlement with ERC-1056 transfer", function () {
  let gov, dmv, rogueDmv, buyer, relayer, n1, n2, n3;
  let seller, vehicle, registry, stable, oracle, sale, saleDomain, oracleDomain, nonce;

  async function postReport(key, signers = [n1, n2], over = {}) {
    const [vin, dec, brand, odo] = CAR[key];
    const r = {
      vinCommitment: commitment(vin), decodedHash: ethers.keccak256(ethers.toUtf8Bytes(dec)),
      titleBrand: brand, lastOdometer: odo, observedAt: await time.latest(), sourceId: SOURCE, ...over,
    };
    const sigs = await Promise.all(signers.map((s) => s.signTypedData(oracleDomain, REPORT_TYPES, r)));
    await oracle.submitReport(r, sigs);
    return r;
  }

  async function ownerSig(identity, signerWallet, newOwner) {
    const n = await registry.nonce(await registry.identityOwner(identity));
    const h = ethers.keccak256(ethers.solidityPacked(
      ["bytes1", "bytes1", "address", "uint256", "address", "string", "address"],
      ["0x19", "0x00", await registry.getAddress(), n, identity, "changeOwner", newOwner]));
    const sig = ethers.Signature.from(signerWallet.signingKey.sign(h));
    return { v: sig.v, r: sig.r, s: sig.s };
  }

  async function terms(key, over = {}) {
    const [vin, , , odo] = CAR[key];
    return {
      identity: vehicle.address, seller: seller.address, buyer: buyer.address, price: PRICE,
      vinCommitment: commitment(vin), declaredOdometer: odo + 150, minObservedAt: (await time.latest()) - 600,
      acceptedBrands: ONLY_CLEAN, deadline: (await time.latest()) + 3600, nonce: nonce++, ...over,
    };
  }

  // Everything a relayer needs; `opts` swaps one party's signature to model an attack.
  async function bundle(s, opts = {}) {
    const digest = await sale.hashSale(s);
    const credentialHash = opts.credentialHash || ethers.keccak256(ethers.toUtf8Bytes(`RegistrationCredential:${digest}`));
    return {
      args: [
        s,
        await (opts.sellerSigner || seller).signTypedData(saleDomain, SALE_TYPES, opts.sellerTerms || s),
        await (opts.buyerSigner || buyer).signTypedData(saleDomain, SALE_TYPES, opts.buyerTerms || s),
        credentialHash,
        await (opts.dmvSigner || dmv).signTypedData(saleDomain, GRANT_TYPES, { saleDigest: digest, credentialHash }),
        opts.owner || await ownerSig(s.identity, seller, s.buyer),
      ],
      digest, credentialHash,
    };
  }

  async function snapshot() {
    return {
      buyer: await stable.balanceOf(buyer.address), seller: await stable.balanceOf(seller.address),
      owner: await registry.identityOwner(vehicle.address),
    };
  }

  beforeEach(async function () {
    [gov, dmv, rogueDmv, buyer, relayer, n1, n2, n3] = await ethers.getSigners();
    seller = ethers.Wallet.createRandom().connect(ethers.provider);
    vehicle = ethers.Wallet.createRandom().connect(ethers.provider);
    await gov.sendTransaction({ to: seller.address, value: ethers.parseEther("1") });
    await gov.sendTransaction({ to: vehicle.address, value: ethers.parseEther("1") });
    registry = await (await ethers.getContractFactory("EthereumDIDRegistry")).deploy();
    stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
    oracle = await (await ethers.getContractFactory("CVINVINOracle")).deploy([n1.address, n2.address, n3.address], 2, 3600);
    sale = await (await ethers.getContractFactory("CVINSaleSettlement")).deploy(
      await stable.getAddress(), await registry.getAddress(), await oracle.getAddress(), dmv.address);
    const { chainId } = await ethers.provider.getNetwork();
    oracleDomain = { name: "CVINVINOracle", version: "1", chainId, verifyingContract: await oracle.getAddress() };
    saleDomain = { name: "CVINSaleSettlement", version: "1", chainId, verifyingContract: await sale.getAddress() };
    // The vehicle identity's first owner hands it to the seller (a previous sale or the dealer).
    await registry.connect(vehicle).changeOwner(vehicle.address, seller.address);
    await stable.mint(buyer.address, 100_000_000_000n);
    nonce = 1;
  });

  describe("happy path", function () {
    it("settles a clean car atomically: pays seller, moves the DID, emits the DMV credential digest", async function () {
      await postReport("clean");
      await stable.connect(buyer).approve(await sale.getAddress(), PRICE);
      const b = await bundle(await terms("clean"));
      const before = await snapshot();
      await expect(sale.connect(relayer).settle(...b.args))
        .to.emit(sale, "RegistrationCredentialIssued").withArgs(vehicle.address, buyer.address, b.credentialHash)
        .and.to.emit(sale, "SaleSettled")
        .and.to.emit(registry, "DIDOwnerChanged");
      const after = await snapshot();
      expect(after.buyer).to.equal(before.buyer - PRICE);
      expect(after.seller).to.equal(before.seller + PRICE);
      expect(after.owner).to.equal(buyer.address);
    });

    it("settles with the buyer's EIP-2612 permit in the same transaction (no prior approve)", async function () {
      await postReport("clean");
      const b = await bundle(await terms("clean"));
      const deadline = (await time.latest()) + 3600;
      const { chainId } = await ethers.provider.getNetwork();
      const sig = ethers.Signature.from(await buyer.signTypedData(
        { name: "CVIN Test Stable", version: "1", chainId, verifyingContract: await stable.getAddress() },
        { Permit: [{ name: "owner", type: "address" }, { name: "spender", type: "address" }, { name: "value", type: "uint256" },
          { name: "nonce", type: "uint256" }, { name: "deadline", type: "uint256" }] },
        { owner: buyer.address, spender: await sale.getAddress(), value: PRICE, nonce: await stable.nonces(buyer.address), deadline }));
      await sale.connect(relayer).settleWithPermit(...b.args, deadline, { v: sig.v, r: sig.r, s: sig.s });
      expect(await registry.identityOwner(vehicle.address)).to.equal(buyer.address);
      expect(await stable.balanceOf(seller.address)).to.equal(PRICE);
    });

    it("a buyer who knowingly accepts a SALVAGE brand can buy the washed-title car", async function () {
      await postReport("washed");
      await stable.connect(buyer).approve(await sale.getAddress(), PRICE);
      const b = await bundle(await terms("washed", { acceptedBrands: ONLY_CLEAN | (1 << BRAND.SALVAGE) }));
      await sale.settle(...b.args);
      expect(await registry.identityOwner(vehicle.address)).to.equal(buyer.address);
    });
  });

  describe("fraud matrix (each blocked with a specific reason, nothing moves)", function () {
    async function expectBlocked(b, reason, ...withArgs) {
      const before = await snapshot();
      const call = sale.connect(relayer).settle(...b.args);
      if (withArgs.length) await expect(call).to.be.revertedWithCustomError(sale, reason).withArgs(...withArgs);
      else await expect(call).to.be.revertedWithCustomError(sale, reason);
      expect(await snapshot()).to.deep.equal(before);
    }

    beforeEach(async function () {
      await stable.connect(buyer).approve(await sale.getAddress(), PRICE);
    });

    it("odometer rollback: declared reading below the highest on record", async function () {
      await postReport("rollback");
      await expectBlocked(await bundle(await terms("rollback", { declaredOdometer: 52010 })), "OdometerBelowRecord", 52010, 88300);
    });

    it("washed title: oracle reports SALVAGE, buyer accepts CLEAN only", async function () {
      await postReport("washed");
      await expectBlocked(await bundle(await terms("washed")), "BrandNotAccepted", BRAND.SALVAGE);
    });

    it("cloned VIN: active theft record gives THEFT, refused even if the buyer accepts every brand", async function () {
      await postReport("cloned");
      await expectBlocked(await bundle(await terms("cloned", { acceptedBrands: 0xff })), "BrandNotAccepted", BRAND.THEFT);
    });

    it("oracle quorum-1: a single node's report is not accepted, so the sale has no report", async function () {
      const [vin, dec, , odo] = CAR.clean;
      const r = { vinCommitment: commitment(vin), decodedHash: ethers.keccak256(ethers.toUtf8Bytes(dec)),
        titleBrand: BRAND.CLEAN, lastOdometer: odo, observedAt: await time.latest(), sourceId: SOURCE };
      await expect(oracle.submitReport(r, [await n1.signTypedData(oracleDomain, REPORT_TYPES, r)]))
        .to.be.revertedWithCustomError(oracle, "InsufficientQuorum").withArgs(1, 2);
      await expectBlocked(await bundle(await terms("clean")), "NoOracleReport");
    });

    it("stale oracle report: observed before the buyer's freshness bound", async function () {
      await postReport("clean");
      await time.increase(7200);
      await expectBlocked(await bundle(await terms("clean", { minObservedAt: (await time.latest()) - 600 })), "OracleReportTooOld");
    });

    it("buyer underpays (allowance below price): the stablecoin pull reverts the whole sale", async function () {
      await postReport("clean");
      await stable.connect(buyer).approve(await sale.getAddress(), PRICE - 1n);
      const b = await bundle(await terms("clean"));
      const before = await snapshot();
      await expect(sale.settle(...b.args)).to.be.revertedWithCustomError(stable, "ERC20InsufficientAllowance");
      expect(await snapshot()).to.deep.equal(before);
    });

    it("buyer underpays (signs a lower price than the seller): seller signature does not cover the terms", async function () {
      await postReport("clean");
      const full = await terms("clean");
      const cheap = { ...full, price: PRICE / 2n };
      await expectBlocked(await bundle(cheap, { sellerTerms: full }), "BadSellerSignature");
    });

    it("deadline passed", async function () {
      await postReport("clean");
      const b = await bundle(await terms("clean", { deadline: (await time.latest()) + 60 }));
      await time.increase(120);
      await expectBlocked(b, "DeadlinePassed");
    });

    it("replayed sale: the same signed sale cannot settle twice, even after the car returns to the seller", async function () {
      await postReport("clean");
      await stable.connect(buyer).approve(await sale.getAddress(), 2n * PRICE);
      const b = await bundle(await terms("clean"));
      await sale.settle(...b.args);
      await registry.connect(buyer).changeOwner(vehicle.address, seller.address); // car comes back
      await expectBlocked(b, "SaleReplayed");
    });

    it("seller not identity owner: an impostor signs as seller of someone else's DID", async function () {
      await postReport("clean");
      const impostor = ethers.Wallet.createRandom();
      const s = await terms("clean", { seller: impostor.address });
      const b = await bundle(s, { sellerSigner: impostor, owner: await ownerSig(vehicle.address, impostor, buyer.address) });
      await expectBlocked(b, "SellerNotIdentityOwner", seller.address);
    });

    it("registration grant not signed by the DMV", async function () {
      await postReport("clean");
      await expectBlocked(await bundle(await terms("clean"), { dmvSigner: rogueDmv }), "BadDmvSignature");
    });

    it("partial-failure atomicity: the last step (DID transfer) fails after payment; balances AND owner unchanged", async function () {
      await postReport("clean");
      const s = await terms("clean");
      // Owner signature consumed by an unrelated signed operation: the registry nonce moved on.
      const stale = await ownerSig(vehicle.address, seller, buyer.address);
      const other = await ownerSig(vehicle.address, seller, seller.address);
      await registry.changeOwnerSigned(vehicle.address, other.v, other.r, other.s, seller.address);
      const b = await bundle(s, { owner: stale });
      const before = await snapshot();
      await expect(sale.settle(...b.args)).to.be.revertedWith("DIDRegistry: invalid signature");
      expect(await snapshot()).to.deep.equal(before);
      expect(await sale.nonceUsed(seller.address, s.nonce)).to.equal(false);
    });
  });

  describe("gas: atomic sale vs the sum of its separate steps", function () {
    it("measures settle() against transfer + changeOwner + anchorRegistration", async function () {
      await postReport("clean");
      await stable.connect(buyer).approve(await sale.getAddress(), PRICE);
      const b = await bundle(await terms("clean"));
      const atomic = (await (await sale.connect(relayer).settle(...b.args)).wait()).gasUsed;

      // Separate, unchecked steps for a second car and a fresh seller, so storage starts in the
      // same state as for the atomic sale (seller token balance zero -> non-zero, owner slot set).
      const v2 = ethers.Wallet.createRandom().connect(ethers.provider);
      const seller2 = ethers.Wallet.createRandom().connect(ethers.provider);
      for (const w of [v2, seller2]) await gov.sendTransaction({ to: w.address, value: ethers.parseEther("1") });
      await registry.connect(v2).changeOwner(v2.address, seller2.address);
      const g1 = (await (await stable.connect(buyer).transfer(seller2.address, PRICE)).wait()).gasUsed;
      const g2 = (await (await registry.connect(seller2).changeOwner(v2.address, buyer.address)).wait()).gasUsed;
      const g3 = (await (await sale.connect(dmv).anchorRegistration(v2.address, buyer.address, b.credentialHash)).wait()).gasUsed;
      const sum = g1 + g2 + g3;
      console.log(`      X3 gas: atomic settle ${atomic}; separate transfer ${g1} + changeOwner ${g2} + anchor ${g3} = ${sum}; atomic/sum ${(Number(atomic) / Number(sum)).toFixed(3)}`);
      expect(atomic).to.be.greaterThan(0n);
      expect(sum).to.be.greaterThan(0n);
      expect(await registry.identityOwner(v2.address)).to.equal(buyer.address);
    });
  });
});
