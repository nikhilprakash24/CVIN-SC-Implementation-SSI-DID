const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 3.2 (scenario X2): rental handoff. CVINCarControl is reachable only through the car's
// CVINVehicleAccountHardened, so a renter acts through a capped, expiring session key. CVINRentalEscrow pays
// the deposit on 2 of 3 approvals (owner, renter, insurer), to the destination a co-attested MOBI INSPECTION
// implies. The credential side (licence, selective disclosure, status list) is in
// cv2x-testbed/tests/test_x2_rental_handoff.py. Results note: docs/research-expansion/results/P3.2.md.

const V2_FQN = "contracts/MOBI/MOBIVIDRegistryV2.sol:MOBIVIDRegistryV2";
const DAY = 86400;
const CUSD = 1_000_000n;
const CAP = 20n * CUSD;
const DEPOSIT = 300n * CUSD;
const GAS_LIMITS = ethers.toBeHex((300000n << 128n) | 300000n, 32);
const INSPECTION = 4;
const ROLE = { INSPECTION_STATION: 7, OWNER: 8 };
const sel = (s) => ethers.id(s).slice(0, 10);

describe("Scenario X2 rental handoff (WP 3.2): car control, session key, deposit escrow", function () {
  let ep, account, pm, control, stable, mobi, escrow;
  let deployer, car, fleet, insurer, inspector, renter, bundler, manufacturer, outsider, sessionKey;
  let returnTime, rentalStart;
  const gas = {};

  async function sessionOp(target, data, { key = sessionKey, sponsored = true } = {}) {
    const sender = await account.getAddress();
    const op = {
      sender, nonce: await ep.nonces(sender), initCode: "0x",
      callData: account.interface.encodeFunctionData("execute", [target, 0n, data]),
      accountGasLimits: GAS_LIMITS, preVerificationGas: 21000n, gasFees: ethers.ZeroHash,
      paymasterAndData: sponsored ? await pm.getAddress() : "0x", signature: "0x",
    };
    const sig = await key.signMessage(ethers.getBytes(await ep.getUserOpHash(op)));
    op.signature = ethers.concat([key.address, sig]);
    return ep.connect(bundler).handleOp(op);
  }

  async function attest(signer, eventId) {
    const inner = ethers.solidityPackedKeccak256(["address", "uint256", "address", "bytes32"],
      [await mobi.getAddress(), (await ethers.provider.getNetwork()).chainId, car.address, eventId]);
    return mobi.connect(signer).attestEvent(eventId, car.address, await signer.signMessage(ethers.getBytes(inner)));
  }

  async function inspect(damage, { coattest = true } = {}) {
    const reportHash = ethers.id(`report:${damage}:${Math.random()}`);
    const dataHash = await escrow.inspectionDataHash(damage, reportHash);
    const rc = await (await mobi.connect(inspector).recordLifecycleEvent(
      car.address, INSPECTION, 0, dataHash, reportHash, "BC-CAN")).wait();
    const eventId = rc.logs.map((l) => { try { return mobi.interface.parseLog(l); } catch (_) { return null; } })
      .find((p) => p && p.name === "LifecycleEventRecorded").args.eventId;
    await attest(inspector, eventId);
    if (coattest) await attest(renter, eventId);
    return { eventId, reportHash };
  }

  beforeEach(async function () {
    [deployer, fleet, insurer, inspector, renter, bundler, manufacturer, outsider] = await ethers.getSigners();
    car = ethers.Wallet.createRandom().connect(ethers.provider);
    sessionKey = ethers.Wallet.createRandom();
    await deployer.sendTransaction({ to: car.address, value: ethers.parseEther("10") });

    ep = await (await ethers.getContractFactory("CVINMinimalEntryPointPM")).deploy();
    account = await (await ethers.getContractFactory("CVINVehicleAccountHardened")).deploy(
      await ep.getAddress(), car.address, [fleet.address, insurer.address, manufacturer.address], 2, 2 * DAY, 7 * DAY);
    pm = await (await ethers.getContractFactory("CVINSponsorPaymaster")).deploy(await ep.getAddress(), fleet.address);
    await pm.connect(fleet).setSponsorship(await account.getAddress(), true, 5_000_000n);
    control = await (await ethers.getContractFactory("CVINCarControl")).deploy(await account.getAddress());
    stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
    await stable.mint(await account.getAddress(), 100n * CUSD);
    await stable.mint(renter.address, 1000n * CUSD);

    mobi = await (await ethers.getContractFactory(V2_FQN)).deploy();
    await mobi.authorizeManufacturer(manufacturer.address);
    await mobi.connect(manufacturer).registerVehicleBirth(
      car.address, ethers.id(`vin:${car.address}`), "enc", ethers.id("birth"), car.address, "0x");
    await mobi.authorizeIssuer(car.address, ROLE.OWNER);
    await mobi.authorizeIssuer(inspector.address, ROLE.INSPECTION_STATION);
    await mobi.authorizeIssuer(renter.address, ROLE.OWNER);
    const VERIKEY = ethers.encodeBytes32String("veriKey");
    await mobi.connect(car).addDelegate(car.address, VERIKEY, inspector.address, 365 * DAY);
    await mobi.connect(car).addDelegate(car.address, VERIKEY, renter.address, 4 * DAY);

    returnTime = (await time.latest()) + 3 * DAY;
    const rc = await (await account.connect(car).addSessionKey(sessionKey.address, {
      targets: [await control.getAddress(), await stable.getAddress()],
      selectors: [sel("unlock()"), sel("drive()"), sel("lock()"), sel("approve(address,uint256)")],
      spendCapPerDay: CAP, validUntil: returnTime, spendToken: await stable.getAddress(),
    })).wait();
    gas.installSessionKey = Number(rc.gasUsed);

    rentalStart = await time.latest();
    escrow = await (await ethers.getContractFactory("CVINRentalEscrow")).deploy(
      await stable.getAddress(), await mobi.getAddress(), car.address, fleet.address, renter.address,
      insurer.address, inspector.address, DEPOSIT, rentalStart);
    await stable.connect(renter).approve(await escrow.getAddress(), DEPOSIT);
    await escrow.connect(renter).fund();
  });

  after(function () {
    console.log(`        gas(X2): ${JSON.stringify(gas)}`);
  });

  describe("car control through the session key", function () {
    it("sponsored session-key UserOp unlocks, starts and locks the car (gas recorded)", async function () {
      const unlock = await (await sessionOp(await control.getAddress(), sel("unlock()"))).wait();
      gas.unlockSponsored = Number(unlock.gasUsed);
      expect(await control.unlocked()).to.equal(true);
      await (await sessionOp(await control.getAddress(), sel("drive()"))).wait();
      expect(await control.ignitions()).to.equal(1n);
      await (await sessionOp(await control.getAddress(), sel("lock()"))).wait();
      expect(await control.unlocked()).to.equal(false);
      expect(await control.engineOn()).to.equal(false);
    });

    it("rejects a direct call from anyone but the car's account", async function () {
      await expect(control.connect(outsider).unlock()).to.be.revertedWith("CarControl: not vehicle account");
      await expect(control.connect(car).unlock()).to.be.revertedWith("CarControl: not vehicle account");
    });

    it("refuses ignition while locked", async function () {
      await expect(sessionOp(await control.getAddress(), sel("drive()"))).to.be.revertedWith("CarControl: locked");
    });

    it("rejects the session key after the return time (expired)", async function () {
      await time.increaseTo(returnTime + 1);
      await expect(sessionOp(await control.getAddress(), sel("unlock()"))).to.be.revertedWith("Hardened: session key expired");
    });

    it("rejects the session key once revoked at a refused ignition", async function () {
      await account.connect(car).revokeSessionKey(sessionKey.address);
      await expect(sessionOp(await control.getAddress(), sel("drive()"))).to.be.revertedWith("Hardened: unknown session key");
    });

    it("rejects spend over the 20 cUSD daily cap", async function () {
      const left = DAY - ((await time.latest()) % DAY);
      if (left < 600) await time.increase(left + 1); // keep both ops on one UTC day
      const spender = await escrow.getAddress();
      const approve = (n) => stable.interface.encodeFunctionData("approve", [spender, n]);
      await (await sessionOp(await stable.getAddress(), approve(15n * CUSD))).wait();
      await expect(sessionOp(await stable.getAddress(), approve(6n * CUSD))).to.be.revertedWith("Hardened: daily cap exceeded");
    });

    it("rejects a non-allowed target", async function () {
      await expect(sessionOp(await mobi.getAddress(), "0x")).to.be.revertedWith("Hardened: target not allowed");
    });
  });

  describe("2-of-3 deposit escrow", function () {
    it("releases to the renter on a co-attested no-damage inspection (gas recorded)", async function () {
      const { eventId, reportHash } = await inspect(false);
      await escrow.connect(renter).approveRelease(eventId, false, reportHash);
      await escrow.connect(fleet).approveRelease(eventId, false, reportHash);
      const before = await stable.balanceOf(renter.address);
      const rc = await (await escrow.connect(outsider).release(eventId, false, reportHash)).wait();
      gas.escrowRelease = Number(rc.gasUsed);
      expect(await stable.balanceOf(renter.address) - before).to.equal(DEPOSIT);
    });

    it("releases to the owner on a co-attested damage inspection", async function () {
      const { eventId, reportHash } = await inspect(true);
      await escrow.connect(fleet).approveRelease(eventId, true, reportHash);
      await escrow.connect(insurer).approveRelease(eventId, true, reportHash);
      const before = await stable.balanceOf(fleet.address);
      await escrow.release(eventId, true, reportHash);
      expect(await stable.balanceOf(fleet.address) - before).to.equal(DEPOSIT);
    });

    it("refuses a release with only one approval", async function () {
      const { eventId, reportHash } = await inspect(false);
      await escrow.connect(renter).approveRelease(eventId, false, reportHash);
      await expect(escrow.release(eventId, false, reportHash)).to.be.revertedWith("Escrow: need 2 of 3");
    });

    it("refuses a double release and a duplicate approval", async function () {
      const { eventId, reportHash } = await inspect(false);
      await escrow.connect(renter).approveRelease(eventId, false, reportHash);
      await expect(escrow.connect(renter).approveRelease(eventId, false, reportHash))
        .to.be.revertedWith("Escrow: already approved");
      await escrow.connect(insurer).approveRelease(eventId, false, reportHash);
      await escrow.release(eventId, false, reportHash);
      await expect(escrow.release(eventId, false, reportHash)).to.be.revertedWith("Escrow: already released");
    });

    it("refuses a renter release-to-self after damage was attested", async function () {
      const { eventId, reportHash } = await inspect(true);
      await expect(escrow.connect(renter).approveRelease(eventId, false, reportHash))
        .to.be.revertedWith("Escrow: decision does not match inspection");
      await expect(escrow.connect(insurer).approveRelease(eventId, false, reportHash))
        .to.be.revertedWith("Escrow: decision does not match inspection");
    });

    it("refuses an inspection the renter did not co-attest, and a non-party approver", async function () {
      const { eventId, reportHash } = await inspect(false, { coattest: false });
      await expect(escrow.connect(fleet).approveRelease(eventId, false, reportHash))
        .to.be.revertedWith("Escrow: inspection not co-attested");
      await expect(escrow.connect(outsider).approveRelease(eventId, false, reportHash))
        .to.be.revertedWith("Escrow: not a party");
    });

    it("refuses an event that is not the inspector's INSPECTION", async function () {
      const rc = await (await mobi.connect(car).recordLifecycleEvent(
        car.address, 0, 0, await escrow.inspectionDataHash(false, ethers.ZeroHash), ethers.ZeroHash, "BC-CAN")).wait();
      const eventId = rc.logs.map((l) => { try { return mobi.interface.parseLog(l); } catch (_) { return null; } })
        .find((p) => p && p.name === "LifecycleEventRecorded").args.eventId;
      await expect(escrow.connect(fleet).approveRelease(eventId, false, ethers.ZeroHash))
        .to.be.revertedWith("Escrow: not an inspection");
    });
  });
});
