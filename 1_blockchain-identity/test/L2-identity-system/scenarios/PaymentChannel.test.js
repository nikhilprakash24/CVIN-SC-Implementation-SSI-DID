const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 4.3 (X6): sovereign Plug & Charge payment channel (SOURCES S37, S38, S42, S43).
// Unidirectional channel, EIP-712 cumulative vouchers every 0.1 kWh, payee close, payer timeout.

const VERIKEY = ethers.encodeBytes32String("veriKey");
const HOUR = 3600;
const PRICE_PER_STEP = 35_000n; // 0.035 cUSD per 0.1 kWh (0.35 cUSD/kWh), synthetic
const DEPOSIT = 10_000_000n; // 10 cUSD

const VOUCHER_TYPES = {
  Voucher: [
    { name: "channelId", type: "bytes32" },
    { name: "cumulativeAmount", type: "uint128" },
    { name: "sequence", type: "uint64" },
  ],
};
const OPEN_TYPES = {
  OpenChannel: [
    { name: "payer", type: "address" },
    { name: "identity", type: "address" },
    { name: "payee", type: "address" },
    { name: "signer", type: "address" },
    { name: "amount", type: "uint128" },
    { name: "challengePeriod", type: "uint64" },
    { name: "salt", type: "bytes32" },
    { name: "deadline", type: "uint64" },
  ],
};
const PERMIT_TYPES = {
  Permit: [
    { name: "owner", type: "address" }, { name: "spender", type: "address" },
    { name: "value", type: "uint256" }, { name: "nonce", type: "uint256" },
    { name: "deadline", type: "uint256" },
  ],
};

describe("X6 payment channel: open, cumulative vouchers, payee close, payer timeout", function () {
  let owner, vehicle, charger, otherCharger, pseudonym, stranger;
  let registry, stable, channel, domain, addr;

  beforeEach(async function () {
    [owner, vehicle, charger, otherCharger, pseudonym, stranger] = await ethers.getSigners();
    registry = await (await ethers.getContractFactory("EthereumDIDRegistry")).deploy();
    stable = await (await ethers.getContractFactory("CVINTestStable")).deploy();
    channel = await (await ethers.getContractFactory("CVINPaymentChannel"))
      .deploy(await stable.getAddress(), await registry.getAddress());
    addr = await channel.getAddress();
    domain = { name: "CVINPaymentChannel", version: "1",
               chainId: (await ethers.provider.getNetwork()).chainId, verifyingContract: addr };
    await stable.mint(vehicle.address, 100_000_000n);
    await stable.connect(vehicle).approve(addr, ethers.MaxUint256);
  });

  async function openChannel(salt = ethers.id("s1"), payee = charger, signer = vehicle, amount = DEPOSIT) {
    await channel.connect(vehicle).open(vehicle.address, payee.address, signer.address, amount, HOUR, salt);
    return channel.channelIdOf(vehicle.address, payee.address, salt);
  }

  async function voucher(channelId, steps, signer = vehicle) {
    const v = { channelId, cumulativeAmount: PRICE_PER_STEP * BigInt(steps), sequence: steps };
    return { ...v, sig: await signer.signTypedData(domain, VOUCHER_TYPES, v) };
  }

  describe("happy paths", function () {
    it("open, 0.1 kWh vouchers, close with the latest: payee paid, remainder refunded", async function () {
      const id = await openChannel();
      let last;
      for (let i = 1; i <= 50; i++) last = await voucher(id, i); // 5 kWh
      const before = await stable.balanceOf(vehicle.address);
      expect(await channel.checkVoucher(id, last.cumulativeAmount, last.sequence, last.sig)).to.equal(0);
      await expect(channel.connect(charger).close(id, last.cumulativeAmount, last.sequence, last.sig))
        .to.emit(channel, "ChannelClosed").withArgs(id, last.cumulativeAmount, DEPOSIT - last.cumulativeAmount, 50);
      expect(await stable.balanceOf(charger.address)).to.equal(last.cumulativeAmount);
      expect(await stable.balanceOf(vehicle.address)).to.equal(before + DEPOSIT - last.cumulativeAmount);
      expect(await stable.balanceOf(addr)).to.equal(0);
    });

    it("gasless open: the charger relays the payer's OpenChannel request and EIP-2612 permit", async function () {
      await stable.connect(vehicle).approve(addr, 0);
      const deadline = BigInt((await time.latest()) + 600);
      const req = { payer: vehicle.address, identity: vehicle.address, payee: charger.address,
                    signer: vehicle.address, amount: DEPOSIT, challengePeriod: HOUR,
                    salt: ethers.id("permit"), deadline };
      const reqSig = await vehicle.signTypedData(domain, OPEN_TYPES, req);
      const pDomain = { name: "CVIN Test Stable", version: "1", chainId: domain.chainId,
                        verifyingContract: await stable.getAddress() };
      const p = ethers.Signature.from(await vehicle.signTypedData(pDomain, PERMIT_TYPES, {
        owner: vehicle.address, spender: addr, value: DEPOSIT, nonce: await stable.nonces(vehicle.address), deadline }));
      await channel.connect(charger).openWithPermit(req, reqSig, deadline, p.v, p.r, p.s);
      const id = await channel.channelIdOf(vehicle.address, charger.address, req.salt);
      expect((await channel.channels(id)).deposit).to.equal(DEPOSIT);
    });

    it("an ERC-1056 veriKey delegate can be the voucher signer (pinned at open)", async function () {
      await registry.connect(vehicle).addDelegate(vehicle.address, VERIKEY, pseudonym.address, 300);
      const id = await openChannel(ethers.id("d"), charger, pseudonym);
      const v = await voucher(id, 10, pseudonym);
      await time.increase(400); // the delegate has expired; the pinned signer still settles
      await channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig);
      expect(await stable.balanceOf(charger.address)).to.equal(v.cumulativeAmount);
    });

    it("timeout griefing: payer starts the timeout, payee still closes inside the window", async function () {
      const id = await openChannel();
      const v = await voucher(id, 20);
      await channel.connect(vehicle).startTimeout(id);
      await time.increase(HOUR - 60);
      await channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig);
      await time.increase(120);
      await expect(channel.connect(vehicle).reclaim(id)).to.be.revertedWithCustomError(channel, "AlreadyClosed");
      expect(await stable.balanceOf(charger.address)).to.equal(v.cumulativeAmount);
    });

    it("payee never closes: payer reclaims the full deposit after the challenge period", async function () {
      const id = await openChannel();
      const before = await stable.balanceOf(vehicle.address);
      await channel.connect(vehicle).startTimeout(id);
      await time.increase(HOUR + 1);
      await expect(channel.connect(vehicle).reclaim(id)).to.emit(channel, "Reclaimed").withArgs(id, DEPOSIT);
      expect(await stable.balanceOf(vehicle.address)).to.equal(before + DEPOSIT);
    });
  });

  describe("negative paths", function () {
    it("old voucher: payee may close with a lower voucher, loses the difference; payer never overpays", async function () {
      const id = await openChannel();
      const old = await voucher(id, 10);
      const latest = await voucher(id, 30);
      const before = await stable.balanceOf(vehicle.address);
      await channel.connect(charger).close(id, old.cumulativeAmount, old.sequence, old.sig);
      expect(await stable.balanceOf(charger.address)).to.equal(old.cumulativeAmount);
      expect(await stable.balanceOf(vehicle.address)).to.equal(before + DEPOSIT - old.cumulativeAmount);
      // The latest voucher can no longer be used: the channel is closed.
      await expect(channel.connect(charger).close(id, latest.cumulativeAmount, latest.sequence, latest.sig))
        .to.be.revertedWithCustomError(channel, "AlreadyClosed");
    });

    it("voucher over the deposit reverts (the payer cannot be charged above what it locked)", async function () {
      const id = await openChannel();
      const steps = Number(DEPOSIT / PRICE_PER_STEP) + 1;
      const v = await voucher(id, steps);
      expect(await channel.checkVoucher(id, v.cumulativeAmount, v.sequence, v.sig)).to.equal(3);
      await expect(channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig))
        .to.be.revertedWithCustomError(channel, "VoucherOverDeposit");
    });

    it("voucher for another channel does not verify", async function () {
      const idA = await openChannel(ethers.id("a"));
      const idB = await openChannel(ethers.id("b"));
      const vA = await voucher(idA, 5);
      expect(await channel.checkVoucher(idB, vA.cumulativeAmount, vA.sequence, vA.sig)).to.equal(4);
      await expect(channel.connect(charger).close(idB, vA.cumulativeAmount, vA.sequence, vA.sig))
        .to.be.revertedWithCustomError(channel, "BadSignature");
    });

    it("forged payer signature (a key that is not the pinned signer) is rejected", async function () {
      const id = await openChannel();
      const forged = await voucher(id, 20, charger);
      await expect(channel.connect(charger).close(id, forged.cumulativeAmount, forged.sequence, forged.sig))
        .to.be.revertedWithCustomError(channel, "BadSignature");
      const v = await voucher(id, 20);
      await expect(channel.connect(charger).close(id, v.cumulativeAmount + 1n, v.sequence, v.sig))
        .to.be.revertedWithCustomError(channel, "BadSignature"); // amount edited after signing
    });

    it("only the payee closes; another charger with a valid voucher cannot", async function () {
      const id = await openChannel();
      const v = await voucher(id, 5);
      await expect(channel.connect(otherCharger).close(id, v.cumulativeAmount, v.sequence, v.sig))
        .to.be.revertedWithCustomError(channel, "NotPayee");
    });

    it("timeout reclaim before expiry, without a timeout, or by a stranger reverts", async function () {
      const id = await openChannel();
      await expect(channel.connect(vehicle).reclaim(id)).to.be.revertedWithCustomError(channel, "TimeoutNotStarted");
      await expect(channel.connect(stranger).startTimeout(id)).to.be.revertedWithCustomError(channel, "NotPayer");
      await channel.connect(vehicle).startTimeout(id);
      await time.increase(HOUR - 60);
      await expect(channel.connect(vehicle).reclaim(id)).to.be.revertedWithCustomError(channel, "TimeoutNotExpired");
      await time.increase(120);
      await expect(channel.connect(stranger).reclaim(id)).to.be.revertedWithCustomError(channel, "NotPayer");
    });

    it("double close reverts", async function () {
      const id = await openChannel();
      const v = await voucher(id, 5);
      await channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig);
      await expect(channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig))
        .to.be.revertedWithCustomError(channel, "AlreadyClosed");
    });

    it("open rejects a signer that is neither the DID owner nor a live veriKey delegate", async function () {
      await expect(channel.connect(vehicle).open(vehicle.address, charger.address, stranger.address, DEPOSIT, HOUR, ethers.id("x")))
        .to.be.revertedWithCustomError(channel, "BadSigner");
    });

    it("open rejects a too-short challenge period, a zero deposit and a reused channel id", async function () {
      await expect(channel.connect(vehicle).open(vehicle.address, charger.address, vehicle.address, DEPOSIT, 60, ethers.id("x")))
        .to.be.revertedWithCustomError(channel, "ChallengeTooShort");
      await expect(channel.connect(vehicle).open(vehicle.address, charger.address, vehicle.address, 0, HOUR, ethers.id("x")))
        .to.be.revertedWithCustomError(channel, "ZeroDeposit");
      await openChannel(ethers.id("x"));
      await expect(openChannel(ethers.id("x"))).to.be.revertedWithCustomError(channel, "ChannelExists");
    });

    it("a relayer cannot redirect a permit-funded open to another payee", async function () {
      await stable.connect(vehicle).approve(addr, 0);
      const deadline = BigInt((await time.latest()) + 600);
      const req = { payer: vehicle.address, identity: vehicle.address, payee: charger.address,
                    signer: vehicle.address, amount: DEPOSIT, challengePeriod: HOUR, salt: ethers.id("r"), deadline };
      const reqSig = await vehicle.signTypedData(domain, OPEN_TYPES, req);
      const pDomain = { name: "CVIN Test Stable", version: "1", chainId: domain.chainId,
                        verifyingContract: await stable.getAddress() };
      const p = ethers.Signature.from(await vehicle.signTypedData(pDomain, PERMIT_TYPES, {
        owner: vehicle.address, spender: addr, value: DEPOSIT, nonce: await stable.nonces(vehicle.address), deadline }));
      const redirected = { ...req, payee: otherCharger.address };
      await expect(channel.connect(otherCharger).openWithPermit(redirected, reqSig, deadline, p.v, p.r, p.s))
        .to.be.revertedWithCustomError(channel, "BadSignature");
    });
  });

  describe("gas profile (proposed register #88)", function () {
    it("records open / openWithPermit / close gas and the break-even against X1 per-event settlement", async function () {
      const rows = {};
      let rc = await (await channel.connect(vehicle).open(vehicle.address, charger.address, vehicle.address,
        DEPOSIT, HOUR, ethers.id("g1"))).wait();
      rows.open = Number(rc.gasUsed);
      const id = await channel.channelIdOf(vehicle.address, charger.address, ethers.id("g1"));
      const v = await voucher(id, 200); // 20 kWh
      rc = await (await channel.connect(charger).close(id, v.cumulativeAmount, v.sequence, v.sig)).wait();
      rows.close = Number(rc.gasUsed);

      await stable.connect(vehicle).approve(addr, 0);
      const deadline = BigInt((await time.latest()) + 600);
      const req = { payer: vehicle.address, identity: vehicle.address, payee: charger.address,
                    signer: vehicle.address, amount: DEPOSIT, challengePeriod: HOUR, salt: ethers.id("g2"), deadline };
      const reqSig = await vehicle.signTypedData(domain, OPEN_TYPES, req);
      const pDomain = { name: "CVIN Test Stable", version: "1", chainId: domain.chainId,
                        verifyingContract: await stable.getAddress() };
      const p = ethers.Signature.from(await vehicle.signTypedData(pDomain, PERMIT_TYPES, {
        owner: vehicle.address, spender: addr, value: DEPOSIT, nonce: await stable.nonces(vehicle.address), deadline }));
      rc = await (await channel.connect(charger).openWithPermit(req, reqSig, deadline, p.v, p.r, p.s)).wait();
      rows.openWithPermit = Number(rc.gasUsed);

      const PAY_TOLL = 110_560; // X1 register row #63 (upper end of 110,548-110,560)
      const lifecycle = rows.openWithPermit + rows.close;
      const breakEvenEvents = Math.ceil(lifecycle / PAY_TOLL);
      console.log("      X6 gas:", JSON.stringify({ ...rows, lifecycle, breakEvenEvents }));
      expect(rows.close).to.be.lessThan(PAY_TOLL);
      expect(breakEvenEvents).to.be.lessThan(10); // a channel beats per-event settlement within 1 kWh
    });
  });
});
