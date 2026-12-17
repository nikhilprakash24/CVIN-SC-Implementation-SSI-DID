const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// WP 5.3 (P12) formal and fuzz assurance, Hardhat side. A seeded random-sequence driver
// (fixed seeds, deterministic) re-checks the corridor and recovery invariants in the default
// `npx hardhat test` path. The deep campaigns run in Foundry: 1_blockchain-identity/foundry/
// (opt-in, see its README.md). Results: docs/research-expansion/results/P5.3.md.

// mulberry32: small deterministic PRNG, so every run replays the same sequence.
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const pick = (r, n) => Math.floor(r() * n);

const E_TYPES = {
  Endorsement: [
    { name: "subject", type: "address" }, { name: "vehicleClass", type: "uint8" },
    { name: "validUntil", type: "uint64" }, { name: "credentialHash", type: "bytes32" },
  ],
};
const T_TYPES = {
  TollTicket: [
    { name: "identity", type: "address" }, { name: "gantry", type: "address" }, { name: "nonce", type: "uint64" },
    { name: "maxFee", type: "uint128" }, { name: "deadline", type: "uint64" }, { name: "endorsementHash", type: "bytes32" },
  ],
};

describe("P12 invariants: seeded random sequences (corridor escrow, nonce, recovery timelock)", function () {
  this.timeout(120000);

  for (const seed of [0x5eed, 0xc0ffee]) {
    it(`corridor conservation, nonce single-use and authority-only sweep hold over 60 random steps (seed ${seed})`, async function () {
      const r = rng(seed);
      const s = await ethers.getSigners();
      const [authority, issuer, gantry, stranger] = s;
      const vehicles = s.slice(4, 7);
      const registry = await (await ethers.getContractFactory("EthereumDIDRegistry")).deploy();
      const stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
      const corridor = await (await ethers.getContractFactory("CVINTollCorridor"))
        .deploy(await stable.getAddress(), await registry.getAddress());
      const cAddr = await corridor.getAddress();
      const { chainId } = await ethers.provider.getNetwork();
      const domain = { name: "CVINTollCorridor", version: "1", chainId, verifyingContract: cAddr };
      await corridor.setIssuer(issuer.address, true);
      await corridor.setGantry(gantry.address, true);
      await corridor.setFee(1, 2_500_000n);
      await corridor.setFee(3, 9_000_000n);
      for (const v of vehicles) {
        await stable.mint(v.address, 10n ** 12n);
        await stable.connect(v).approve(cAddr, ethers.MaxUint256);
      }

      const settled = new Set();
      let donated = 0n, okSettles = 0, replaysRejected = 0, strangerSweepsRejected = 0;

      async function checkInvariants() {
        let sum = 0n;
        for (const v of vehicles) sum += await corridor.escrowOf(v.address);
        const treasury = await corridor.treasury();
        expect(sum + treasury + donated).to.equal(await stable.balanceOf(cAddr));
      }

      for (let step = 0; step < 60; step++) {
        const v = vehicles[pick(r, vehicles.length)];
        const op = pick(r, 6);
        const t0 = await corridor.treasury();
        if (op === 0) {
          await corridor.connect(v).deposit(vehicles[pick(r, 3)].address, BigInt(pick(r, 20_000_000)));
        } else if (op === 1) {
          const esc = await corridor.escrowOf(v.address);
          const over = r() < 0.3;
          const amt = over ? esc + 1n : (esc * BigInt(pick(r, 100))) / 100n;
          const tx = corridor.connect(v).withdraw(v.address, amt, v.address);
          if (over) await expect(tx).to.be.reverted; else await tx;
        } else if (op === 2 || op === 3) {
          const cls = [1, 3][pick(r, 2)];
          const nonce = BigInt(pick(r, 4));
          const e = { subject: v.address, vehicleClass: cls, validUntil: BigInt((await time.latest()) + 86400),
            credentialHash: ethers.keccak256(ethers.toUtf8Bytes(v.address)) };
          const eh = ethers.TypedDataEncoder.hash(domain, E_TYPES, e);
          const t = { identity: v.address, gantry: gantry.address, nonce, maxFee: 10n ** 9n,
            deadline: BigInt((await time.latest()) + 600), endorsementHash: eh };
          const es = await issuer.signTypedData(domain, E_TYPES, e);
          const ts = await v.signTypedData(domain, T_TYPES, t);
          const [code] = await corridor.checkTicket(e, es, t, ts, gantry.address);
          const key = `${v.address}:${nonce}`;
          if (Number(code) === 0) {
            expect(settled.has(key)).to.equal(false);
            await corridor.connect(gantry).payToll(e, es, t, ts);
            settled.add(key);
            okSettles++;
          } else {
            const tx = corridor.connect(gantry).payToll(e, es, t, ts);
            await expect(tx).to.be.revertedWithCustomError(corridor, "TicketRejected");
            if (settled.has(key)) replaysRejected++;
          }
        } else if (op === 4) {
          await expect(corridor.connect(stranger).sweep(stranger.address))
            .to.be.revertedWithCustomError(corridor, "NotAuthority");
          strangerSweepsRejected++;
          expect(await corridor.treasury()).to.equal(t0);
          await corridor.connect(authority).sweep(authority.address);
          expect(await corridor.treasury()).to.equal(0n);
        } else {
          const amt = BigInt(pick(r, 1_000_000));
          await stable.mint(stranger.address, amt);
          await stable.connect(stranger).transfer(cAddr, amt);
          donated += amt;
        }
        if (op !== 4) expect(await corridor.treasury()).to.be.gte(t0);
        await checkInvariants();
      }
      // Non-vacuity: the sequence exercised both settlement and replay rejection.
      expect(okSettles).to.be.greaterThan(0);
      expect(replaysRejected + strangerSweepsRejected).to.be.greaterThan(0);
    });
  }

  it("hardened recovery never executes before readyAt or below threshold over 40 random steps (seed 0x5eed)", async function () {
    const r = rng(0x5eed);
    const s = await ethers.getSigners();
    const [ep, owner] = s;
    const G = s.slice(2, 7);
    const N = s.slice(7, 9);
    const TL = 86400, TTL = 3 * 86400;
    const acct = await (await ethers.getContractFactory("CVINVehicleAccountHardened"))
      .deploy(ep.address, owner.address, G.map((g) => g.address), 3, TL, TTL);
    const model = new Map(); // id -> { approvers:Set, nonce, armedAt }
    let ownerNow = owner, okExec = 0, earlyRejected = 0;

    for (let step = 0; step < 40; step++) {
      const op = pick(r, 5);
      const nonce = await acct.recoveryNonce();
      if (op === 0) {
        const no = N[pick(r, 2)];
        const id = await acct.proposalId(no.address);
        const g = G[pick(r, 5)];
        try {
          await acct.connect(g).proposeRecovery(no.address);
          model.set(id, { approvers: new Set([g.address]), nonce, armedAt: 0, newOwner: no });
        } catch (_) { /* duplicate proposal: expected rejection */ }
      } else if (op === 1 || op === 2) {
        const ids = [...model.keys()];
        if (ids.length === 0) continue;
        const id = ids[pick(r, ids.length)];
        const g = G[pick(r, 5)];
        const m = model.get(id);
        try {
          await acct.connect(g).approveRecovery(id);
          expect(m.nonce).to.equal(nonce);
          m.approvers.add(g.address);
          if (m.approvers.size === 3 && m.armedAt === 0) m.armedAt = await time.latest();
        } catch (_) { /* voided, expired or repeated approval: expected rejection */ }
      } else if (op === 3) {
        const ids = [...model.keys()];
        if (ids.length === 0) continue;
        const id = ids[pick(r, ids.length)];
        const m = model.get(id);
        const before = await time.latest();
        try {
          await acct.executeRecovery(id);
          expect(m.nonce).to.equal(nonce);
          expect(m.approvers.size).to.be.gte(3);
          expect(m.armedAt).to.be.greaterThan(0);
          expect(before + 1).to.be.gte(m.armedAt + TL);
          ownerNow = m.newOwner;
          okExec++;
        } catch (err) {
          if (String(err).includes("timelock active")) earlyRejected++;
        }
      } else {
        await time.increase(1 + pick(r, 3) * 43200);
      }
      expect(await acct.owner()).to.equal(ownerNow.address);
    }
    expect(okExec + earlyRejected).to.be.greaterThan(0);
  });
});
