const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 3.1 (idea P8): hardened ERC-4337 vehicle account. m-of-n guardian recovery with timelock and
// owner veto, policy-bound session keys checked in validateUserOp, and a sponsoring paymaster on an EntryPoint
// variant with paymasterAndData. The existing CVINVehicleAccount / CVINMinimalEntryPoint are only deployed here
// as the gas baseline. Results note: docs/research-expansion/results/P3.1.md (proposed register #82).

const DAY = 86400;
const TIMELOCK = 2 * DAY;
const TTL = 7 * DAY;
const VGL = 300000n; // verificationGasLimit
const CGL = 300000n; // callGasLimit
const PVG = 21000n; // preVerificationGas
const GAS_LIMITS = ethers.toBeHex((VGL << 128n) | CGL, 32);
const MAX_GAS = VGL + CGL + PVG;

const gas = {};
const record = (k, v) => { gas[k] = Number(v); };

async function gasOf(txPromise) {
  const tx = await txPromise;
  return (await tx.wait()).gasUsed;
}

describe("CVINVehicleAccountHardened (WP 3.1, P8)", function () {
  let ep, epPM, account, legacy, paymaster, token;
  let ownerWallet, sessionWallet, bundler, g1, g2, g3, outsider, newOwner, dmv, payee;
  let iface;

  async function signOp(entry, op, wallet, sessionKey) {
    const h = await entry.getUserOpHash(op);
    const sig = await wallet.signMessage(ethers.getBytes(h));
    op.signature = sessionKey ? ethers.concat([sessionKey, sig]) : sig;
    return op;
  }

  async function buildOp(entry, acct, callData, { wallet, session = false, pm = "0x", nonce } = {}) {
    const sender = await acct.getAddress();
    const op = {
      sender,
      nonce: nonce !== undefined ? nonce : await entry.nonces(sender),
      initCode: "0x",
      callData,
      accountGasLimits: GAS_LIMITS,
      preVerificationGas: PVG,
      gasFees: ethers.ZeroHash,
      paymasterAndData: pm,
      signature: "0x",
    };
    const w = wallet || ownerWallet;
    return signOp(entry, op, w, session ? w.address : null);
  }

  const execData = (target, value, data) => iface.encodeFunctionData("execute", [target, value, data]);

  beforeEach(async function () {
    [bundler, g1, g2, g3, outsider, newOwner, dmv, payee] = await ethers.getSigners();
    ownerWallet = ethers.Wallet.createRandom().connect(ethers.provider);
    sessionWallet = ethers.Wallet.createRandom().connect(ethers.provider);
    await bundler.sendTransaction({ to: ownerWallet.address, value: ethers.parseEther("1") });

    epPM = await (await ethers.getContractFactory("CVINMinimalEntryPointPM")).deploy();
    ep = await (await ethers.getContractFactory("CVINMinimalEntryPoint")).deploy();
    const Hardened = await ethers.getContractFactory("CVINVehicleAccountHardened");
    iface = Hardened.interface;
    account = await Hardened.deploy(
      await epPM.getAddress(), ownerWallet.address, [g1.address, g2.address, g3.address], 2, TIMELOCK, TTL
    );
    record("create_hardened_2of3", (await account.deploymentTransaction().wait()).gasUsed);
    legacy = await (await ethers.getContractFactory("CVINVehicleAccount")).deploy(await ep.getAddress(), ownerWallet.address);
    record("create_legacy", (await legacy.deploymentTransaction().wait()).gasUsed);
    paymaster = await (await ethers.getContractFactory("CVINSponsorPaymaster")).deploy(await epPM.getAddress(), dmv.address);
    token = await (await ethers.getContractFactory("CVINTestStable")).deploy();
    await token.mint(await account.getAddress(), 1_000_000_000n);
    await bundler.sendTransaction({ to: await account.getAddress(), value: ethers.parseEther("1") });
    await bundler.sendTransaction({ to: await legacy.getAddress(), value: ethers.parseEther("1") });
  });

  describe("m-of-n guardian recovery with timelock and owner veto", function () {
    it("guardian-minority takeover fails: one guardian of 2-of-3 cannot arm or execute", async function () {
      await account.connect(g1).proposeRecovery(outsider.address);
      const id = await account.proposalId(outsider.address);
      const p = await account.proposals(id);
      expect(p.approvals).to.equal(1n);
      expect(p.readyAt).to.equal(0n);
      await time.increase(TIMELOCK + 1);
      await expect(account.executeRecovery(id)).to.be.revertedWith("Hardened: threshold not reached");
      await expect(account.connect(outsider).approveRecovery(id)).to.be.revertedWith("Hardened: not guardian");
      await expect(account.connect(outsider).proposeRecovery(outsider.address)).to.be.revertedWith("Hardened: not guardian");
      expect(await account.owner()).to.equal(ownerWallet.address);
    });

    it("m-of-n recovery succeeds only after the timelock", async function () {
      const gp = await gasOf(account.connect(g1).proposeRecovery(newOwner.address));
      const id = await account.proposalId(newOwner.address);
      const ga = await gasOf(account.connect(g2).approveRecovery(id));
      await expect(account.executeRecovery(id)).to.be.revertedWith("Hardened: timelock active");
      await time.increase(TIMELOCK - 10);
      await expect(account.executeRecovery(id)).to.be.revertedWith("Hardened: timelock active");
      await time.increase(20);
      const ge = await gasOf(account.executeRecovery(id));
      expect(await account.owner()).to.equal(newOwner.address);
      record("recovery_hardened_propose", gp);
      record("recovery_hardened_approve", ga);
      record("recovery_hardened_execute", ge);
      record("recovery_hardened_total_2of3", gp + ga + ge);
      // executed proposal cannot run again (nonce moved)
      await expect(account.executeRecovery(id)).to.be.revertedWith("Hardened: no live proposal");

      await legacy.connect(ownerWallet).setGuardian(g1.address);
      record("recovery_legacy_recoverOwner", await gasOf(legacy.connect(g1).recoverOwner(newOwner.address)));
      expect(await legacy.owner()).to.equal(newOwner.address);
    });

    it("owner veto during the timelock cancels the recovery", async function () {
      await account.connect(g1).proposeRecovery(outsider.address);
      const id = await account.proposalId(outsider.address);
      await account.connect(g2).approveRecovery(id);
      // guardian-gated veto (R-4): one guardian backs it, then the owner cancels
      await account.connect(g3).backVeto();
      // veto through the 4337 path (owner-signed UserOp calling cancelRecovery on self)
      const op = await buildOp(epPM, account, iface.encodeFunctionData("cancelRecovery", [id]));
      await expect(epPM.handleOp(op)).to.emit(account, "RecoveryCancelled").withArgs(id);
      await time.increase(TIMELOCK + 1);
      await expect(account.executeRecovery(id)).to.be.revertedWith("Hardened: no live proposal");
      await expect(account.connect(g3).approveRecovery(id)).to.be.revertedWith("Hardened: no live proposal");
      expect(await account.owner()).to.equal(ownerWallet.address);
    });

    it("other owner actions (key rotation, guardian change) also void pending proposals", async function () {
      await account.connect(g1).proposeRecovery(outsider.address);
      const id = await account.proposalId(outsider.address);
      await account.connect(g3).backVeto();
      await account.connect(ownerWallet).setGuardians([g1.address, g2.address, g3.address], 2);
      await expect(account.connect(g2).approveRecovery(id)).to.be.revertedWith("Hardened: no live proposal");
    });

    it("an expired proposal cannot be approved or executed", async function () {
      await account.connect(g1).proposeRecovery(newOwner.address);
      const id = await account.proposalId(newOwner.address);
      await time.increase(TTL + 1);
      await expect(account.connect(g2).approveRecovery(id)).to.be.revertedWith("Hardened: proposal expired");
      // armed late: threshold reached at TTL - TIMELOCK/2, so readyAt falls after expiry
      await account.connect(g1).proposeRecovery(payee.address);
      const id2 = await account.proposalId(payee.address);
      await time.increase(TTL - TIMELOCK / 2);
      await account.connect(g2).approveRecovery(id2);
      await time.increase(TIMELOCK);
      await expect(account.executeRecovery(id2)).to.be.revertedWith("Hardened: proposal expired");
      expect(await account.owner()).to.equal(ownerWallet.address);
    });

    it("replayed approvals fail: same guardian twice, and old approvals after a veto", async function () {
      await account.connect(g1).proposeRecovery(outsider.address);
      const id = await account.proposalId(outsider.address);
      await expect(account.connect(g1).approveRecovery(id)).to.be.revertedWith("Hardened: already approved");
      await expect(account.connect(g1).proposeRecovery(outsider.address)).to.be.revertedWith("Hardened: proposal exists");
      expect((await account.proposals(id)).approvals).to.equal(1n);
      await account.connect(g3).backVeto();
      await account.connect(ownerWallet).cancelRecovery(id);
      // a fresh proposal for the same key has a new id; g1's old approval does not carry over
      await account.connect(g2).proposeRecovery(outsider.address);
      const id2 = await account.proposalId(outsider.address);
      expect(id2).to.not.equal(id);
      expect(await account.approvedBy(id2, g1.address)).to.equal(false);
      expect((await account.proposals(id2)).approvals).to.equal(1n);
    });
  });

  describe("guardian-gated owner veto (P3.1 decision 1, ruling R-4)", function () {
    const GATE = "Hardened: veto needs guardian";

    it("a stolen owner key alone cannot veto, rotate or change guardians while a recovery is pending", async function () {
      await account.connect(g1).proposeRecovery(newOwner.address);
      const id = await account.proposalId(newOwner.address);
      expect(await account.recoveryPending()).to.equal(true);
      // direct calls with the owner key
      await expect(account.connect(ownerWallet).cancelRecovery(id)).to.be.revertedWith(GATE);
      await expect(account.connect(ownerWallet).transferOwnership(outsider.address)).to.be.revertedWith(GATE);
      await expect(account.connect(ownerWallet).setGuardians([], 0)).to.be.revertedWith(GATE);
      await expect(account.connect(ownerWallet).setGuardians([outsider.address], 1)).to.be.revertedWith(GATE);
      // the same through an owner-signed UserOp, and through execute on self
      const op = await buildOp(epPM, account, iface.encodeFunctionData("cancelRecovery", [id]));
      await expect(epPM.handleOp(op)).to.be.reverted;
      const self = execData(await account.getAddress(), 0n, iface.encodeFunctionData("cancelRecovery", [id]));
      await expect(account.connect(ownerWallet).execute(await account.getAddress(), 0n,
        iface.encodeFunctionData("cancelRecovery", [id]))).to.be.revertedWith(GATE);
      await expect(epPM.handleOp(await buildOp(epPM, account, self))).to.be.reverted;
      // nothing was voided: the recovery arms, waits out the timelock and replaces the stolen key
      expect(await account.proposalId(newOwner.address)).to.equal(id);
      await account.connect(g2).approveRecovery(id);
      await time.increase(TIMELOCK + 1);
      await expect(account.connect(ownerWallet).cancelRecovery(id)).to.be.revertedWith(GATE);
      await account.executeRecovery(id);
      expect(await account.owner()).to.equal(newOwner.address);
      expect(await account.recoveryPending()).to.equal(false);
    });

    it("backVeto is guardian-only, needs a pending recovery, and is spent by the veto it backs", async function () {
      await expect(account.connect(g1).backVeto()).to.be.revertedWith("Hardened: no pending recovery");
      await account.connect(g1).proposeRecovery(outsider.address);
      const id = await account.proposalId(outsider.address);
      await expect(account.connect(outsider).backVeto()).to.be.revertedWith("Hardened: not guardian");
      await expect(account.connect(ownerWallet).backVeto()).to.be.revertedWith("Hardened: not guardian");
      const nonce = await account.recoveryNonce();
      await expect(account.connect(g3).backVeto()).to.emit(account, "VetoBacked").withArgs(nonce, g3.address);
      expect(await account.vetoBackedBy(nonce)).to.equal(g3.address);
      await account.connect(ownerWallet).cancelRecovery(id);
      expect(await account.recoveryNonce()).to.equal(nonce + 1n);
      expect(await account.recoveryPending()).to.equal(false);
      // a new proposal round is gated again: the old backing does not carry over
      await account.connect(g2).proposeRecovery(outsider.address);
      const id2 = await account.proposalId(outsider.address);
      expect(await account.vetoBackedBy(nonce + 1n)).to.equal(ethers.ZeroAddress);
      await expect(account.connect(ownerWallet).cancelRecovery(id2)).to.be.revertedWith(GATE);
    });

    it("with no pending recovery the owner acts alone, and the gate lifts when the proposal expires", async function () {
      expect(await account.recoveryPending()).to.equal(false);
      await account.connect(ownerWallet).cancelRecovery(ethers.ZeroHash);
      await account.connect(ownerWallet).setGuardians([g1.address, g2.address, g3.address], 2);
      await account.connect(g1).proposeRecovery(outsider.address);
      await expect(account.connect(ownerWallet).transferOwnership(payee.address)).to.be.revertedWith(GATE);
      await time.increase(TTL + 1);
      expect(await account.recoveryPending()).to.equal(false);
      await expect(account.connect(g2).backVeto()).to.be.revertedWith("Hardened: no pending recovery");
      await account.connect(ownerWallet).transferOwnership(payee.address);
      expect(await account.owner()).to.equal(payee.address);
    });
  });

  describe("session keys enforced in validateUserOp", function () {
    const policyNative = (until, targets, selectors, cap) => ({
      targets, selectors, spendCapPerDay: cap, validUntil: until, spendToken: ethers.ZeroAddress,
    });

    async function installNativeKey(cap = ethers.parseEther("0.02")) {
      const until = (await time.latest()) + 10 * DAY;
      await account.connect(ownerWallet).addSessionKey(
        sessionWallet.address, policyNative(until, [payee.address, await token.getAddress()], ["0x00000000", token.interface.getFunction("approve").selector], cap)
      );
      return until;
    }

    it("session key outside the target or selector policy fails", async function () {
      await installNativeKey();
      const bad1 = await buildOp(epPM, account, execData(outsider.address, 1n, "0x"), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(bad1)).to.be.revertedWith("Hardened: target not allowed");
      const mintData = token.interface.encodeFunctionData("transfer", [outsider.address, 5n]);
      const bad2 = await buildOp(epPM, account, execData(await token.getAddress(), 0n, mintData), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(bad2)).to.be.revertedWith("Hardened: selector not allowed");
      const selfCall = execData(await account.getAddress(), 0n, iface.encodeFunctionData("transferOwnership", [outsider.address]));
      const bad3 = await buildOp(epPM, account, selfCall, { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(bad3)).to.be.revertedWith("Hardened: session self-call");
      const direct = iface.encodeFunctionData("transferOwnership", [outsider.address]);
      const bad4 = await buildOp(epPM, account, direct, { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(bad4)).to.be.revertedWith("Hardened: session op not execute");
      expect(await account.owner()).to.equal(ownerWallet.address);
    });

    it("a forged session signature is rejected", async function () {
      await installNativeKey();
      const op = await buildOp(epPM, account, execData(payee.address, 1n, "0x"), { wallet: ethers.Wallet.createRandom() });
      op.signature = ethers.concat([sessionWallet.address, ethers.getBytes(op.signature)]);
      await expect(epPM.handleOp(op)).to.be.revertedWith("CVINEntryPointPM: signature validation failed");
    });

    it("over the daily cap fails; the next UTC day passes", async function () {
      const cap = ethers.parseEther("0.02");
      await installNativeKey(cap);
      // start of a fresh UTC day + 1h so the whole sequence stays inside one day
      const now = await time.latest();
      await time.increaseTo(Math.floor(now / DAY) * DAY + DAY + 3600);
      const op1 = await buildOp(epPM, account, execData(payee.address, ethers.parseEther("0.015"), "0x"), { wallet: sessionWallet, session: true });
      await epPM.handleOp(op1);
      expect(await account.remainingToday(sessionWallet.address)).to.equal(ethers.parseEther("0.005"));
      const op2 = await buildOp(epPM, account, execData(payee.address, ethers.parseEther("0.01"), "0x"), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(op2)).to.be.revertedWith("Hardened: daily cap exceeded");
      await time.increase(DAY);
      const op3 = await buildOp(epPM, account, execData(payee.address, ethers.parseEther("0.01"), "0x"), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(op3)).to.emit(account, "SessionSpend");
      expect(await account.remainingToday(sessionWallet.address)).to.equal(ethers.parseEther("0.01"));
    });

    it("token-denominated cap counts approve amounts (toll top-up shape)", async function () {
      const until = (await time.latest()) + 10 * DAY;
      const approveSel = token.interface.getFunction("approve").selector;
      await account.connect(ownerWallet).addSessionKey(sessionWallet.address, {
        targets: [await token.getAddress()], selectors: [approveSel], spendCapPerDay: 20_000_000n, validUntil: until, spendToken: await token.getAddress(),
      });
      const now = await time.latest();
      await time.increaseTo(Math.floor(now / DAY) * DAY + DAY + 3600);
      const ok = token.interface.encodeFunctionData("approve", [payee.address, 15_000_000n]);
      await epPM.handleOp(await buildOp(epPM, account, execData(await token.getAddress(), 0n, ok), { wallet: sessionWallet, session: true }));
      const over = token.interface.encodeFunctionData("approve", [payee.address, 6_000_000n]);
      await expect(epPM.handleOp(await buildOp(epPM, account, execData(await token.getAddress(), 0n, over), { wallet: sessionWallet, session: true })))
        .to.be.revertedWith("Hardened: daily cap exceeded");
      await expect(epPM.handleOp(await buildOp(epPM, account, execData(await token.getAddress(), 1n, ok), { wallet: sessionWallet, session: true })))
        .to.be.revertedWith("Hardened: native value with token cap");
    });

    it("expired and revoked session keys fail", async function () {
      const until = await installNativeKey();
      await time.increaseTo(until + 1);
      const op = await buildOp(epPM, account, execData(payee.address, 1n, "0x"), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(op)).to.be.revertedWith("Hardened: session key expired");
      await installNativeKey();
      await account.connect(ownerWallet).revokeSessionKey(sessionWallet.address);
      const op2 = await buildOp(epPM, account, execData(payee.address, 1n, "0x"), { wallet: sessionWallet, session: true });
      await expect(epPM.handleOp(op2)).to.be.revertedWith("Hardened: unknown session key");
    });

    it("measures execute gas: legacy vs hardened owner vs hardened session key", async function () {
      await installNativeKey();
      const v = 1000n;
      // warm the payee and the day slot once so the three measured ops compare like for like
      await epPM.handleOp(await buildOp(epPM, account, execData(payee.address, v, "0x"), { wallet: sessionWallet, session: true }));
      await ep.handleOp(await buildOp(ep, legacy, execData(payee.address, v, "0x")));
      record("execute_legacy_4337", await gasOf(ep.handleOp(await buildOp(ep, legacy, execData(payee.address, v, "0x")))));
      record("execute_hardened_owner_4337", await gasOf(epPM.handleOp(await buildOp(epPM, account, execData(payee.address, v, "0x")))));
      record("execute_hardened_session_4337", await gasOf(epPM.handleOp(await buildOp(epPM, account, execData(payee.address, v, "0x"), { wallet: sessionWallet, session: true }))));
      record("session_validate_overhead", gas.execute_hardened_session_4337 - gas.execute_hardened_owner_4337);
      expect(gas.execute_hardened_session_4337).to.be.greaterThan(gas.execute_hardened_owner_4337);
    });
  });

  describe("sponsoring paymaster (allow-list + per-account gas budget)", function () {
    let pmData;
    beforeEach(async function () { pmData = await paymaster.getAddress(); });

    it("happy path: a sponsored UserOp executes and is charged to the budget", async function () {
      await paymaster.connect(dmv).setSponsorship(await account.getAddress(), true, 5_000_000n);
      const v = 1000n;
      await epPM.handleOp(await buildOp(epPM, account, execData(payee.address, v, "0x"))); // warm
      const plain = await gasOf(epPM.handleOp(await buildOp(epPM, account, execData(payee.address, v, "0x"))));
      const op = await buildOp(epPM, account, execData(payee.address, v, "0x"), { pm: pmData });
      const before = await ethers.provider.getBalance(payee.address);
      const tx = await epPM.handleOp(op);
      const rcpt = await tx.wait();
      await expect(tx).to.emit(paymaster, "Sponsored");
      expect(await ethers.provider.getBalance(payee.address)).to.equal(before + v);
      const left = await paymaster.gasBudget(await account.getAddress());
      expect(left).to.be.lessThan(5_000_000n);
      expect(left).to.be.greaterThan(5_000_000n - MAX_GAS);
      record("execute_hardened_owner_unsponsored", plain);
      record("execute_hardened_owner_sponsored", rcpt.gasUsed);
      record("paymaster_overhead_per_op", rcpt.gasUsed - plain);
      record("paymaster_budget_charged", 5_000_000n - left);
    });

    it("paymaster drain attempts fail: non-allow-listed account, over budget, direct calls", async function () {
      const op = await buildOp(epPM, account, execData(payee.address, 1n, "0x"), { pm: pmData });
      await expect(epPM.handleOp(op)).to.be.revertedWith("Paymaster: account not sponsored");
      await paymaster.connect(dmv).setSponsorship(await account.getAddress(), true, MAX_GAS - 1n);
      await expect(epPM.handleOp(op)).to.be.revertedWith("Paymaster: budget exceeded");
      expect(await paymaster.gasBudget(await account.getAddress())).to.equal(MAX_GAS - 1n);
      await expect(paymaster.connect(outsider).setSponsorship(outsider.address, true, 10n ** 9n)).to.be.revertedWith("Paymaster: not sponsor");
      await expect(paymaster.connect(outsider).validatePaymasterUserOp(op, ethers.ZeroHash, 1n)).to.be.revertedWith("Paymaster: not entryPoint");
      await expect(paymaster.connect(outsider).postOp(ethers.AbiCoder.defaultAbiCoder().encode(["address", "uint256"], [outsider.address, 10n ** 9n]), 0n))
        .to.be.revertedWith("Paymaster: not entryPoint");
      // a bundler cannot spend an allowed account's budget with a forged op: account validation fails first
      await paymaster.connect(dmv).setSponsorship(await account.getAddress(), true, 5_000_000n);
      const forged = await buildOp(epPM, account, execData(outsider.address, 1n, "0x"), { pm: pmData, wallet: ethers.Wallet.createRandom() });
      await expect(epPM.handleOp(forged)).to.be.revertedWith("CVINEntryPointPM: signature validation failed");
      expect(await paymaster.gasBudget(await account.getAddress())).to.equal(5_000_000n);
    });
  });

  after(function () {
    if (Object.keys(gas).length) console.log("       P3.1 gas (proposed register #82):", JSON.stringify(gas));
  });
});
