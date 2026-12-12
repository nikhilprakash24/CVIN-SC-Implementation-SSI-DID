const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

// Work package 6.4 (X10): ERC-8004-shaped agent registry (SOURCES S83). Identity entry for a
// robotaxi DID, a wallet binding proven by the robotaxi key, and ride-receipt-gated reputation.

const RECEIPT_TYPES = {
  RideReceipt: [
    { name: "agentId", type: "uint256" },
    { name: "passenger", type: "address" },
    { name: "rideId", type: "bytes32" },
    { name: "fare", type: "uint128" },
    { name: "endedAt", type: "uint64" },
  ],
};
const WALLET_TYPES = {
  WalletBinding: [
    { name: "agentId", type: "uint256" },
    { name: "wallet", type: "address" },
    { name: "deadline", type: "uint64" },
  ],
};

describe("X10 CVINAgentRegistry (ERC-8004-shaped, ride-gated reputation)", function () {
  let reg, operator, robotaxi, passenger, outsider, domain, agentId;

  async function receipt(p = passenger, rideId = ethers.id("ride-1"), signer = robotaxi) {
    const r = { agentId, passenger: p.address, rideId, fare: 12_000_000n, endedAt: BigInt(await time.latest()) };
    return { r, sig: await signer.signTypedData(domain, RECEIPT_TYPES, r) };
  }

  beforeEach(async function () {
    [operator, robotaxi, passenger, outsider] = await ethers.getSigners();
    reg = await (await ethers.getContractFactory("CVINAgentRegistry")).deploy();
    domain = { name: "CVINAgentRegistry", version: "1", chainId: (await ethers.provider.getNetwork()).chainId,
               verifyingContract: await reg.getAddress() };
    await reg.connect(operator).register(`did:ethr:0x7a69:${robotaxi.address}`);
    agentId = 1n;
    const deadline = BigInt(await time.latest()) + 600n;
    const sig = await robotaxi.signTypedData(domain, WALLET_TYPES, { agentId, wallet: robotaxi.address, deadline });
    await reg.connect(operator).setAgentWallet(agentId, robotaxi.address, deadline, sig);
  });

  it("registers the robotaxi DID and binds its wallet with the wallet's own signature", async function () {
    const [owner, wallet, uri] = await reg.agentOf(agentId);
    expect(owner).to.equal(operator.address);
    expect(wallet).to.equal(robotaxi.address);
    expect(uri).to.equal(`did:ethr:0x7a69:${robotaxi.address}`);
  });

  it("rejects a wallet binding not signed by the wallet, and metadata from a non-owner", async function () {
    const deadline = BigInt(await time.latest()) + 600n;
    const sig = await operator.signTypedData(domain, WALLET_TYPES, { agentId, wallet: outsider.address, deadline });
    await expect(reg.connect(operator).setAgentWallet(agentId, outsider.address, deadline, sig))
      .to.be.revertedWithCustomError(reg, "BadWalletSignature");
    await expect(reg.connect(outsider).setMetadata(agentId, "modelHash", "0x01"))
      .to.be.revertedWithCustomError(reg, "NotAgentOwner");
  });

  it("accepts feedback from the passenger on a receipt the agent signed", async function () {
    const { r, sig } = await receipt();
    await expect(reg.connect(passenger).giveFeedback(r, sig, 5, 0, "ride", "", ethers.ZeroHash))
      .to.emit(reg, "NewFeedback");
    const [count, sum] = await reg.getSummary(agentId);
    expect(count).to.equal(1n);
    expect(sum).to.equal(5n);
  });

  it("rejects feedback from a non-passenger (outsider replays the passenger's receipt)", async function () {
    const { r, sig } = await receipt();
    await expect(reg.connect(outsider).giveFeedback(r, sig, -5, 0, "ride", "", ethers.ZeroHash))
      .to.be.revertedWithCustomError(reg, "NotPassenger");
  });

  it("rejects a receipt not signed by the agent wallet (self-made receipt)", async function () {
    const { r, sig } = await receipt(outsider, ethers.id("fake"), outsider);
    await expect(reg.connect(outsider).giveFeedback(r, sig, -5, 0, "ride", "", ethers.ZeroHash))
      .to.be.revertedWithCustomError(reg, "BadReceipt");
  });

  it("rates one ride once; only the author revokes", async function () {
    const { r, sig } = await receipt();
    await reg.connect(passenger).giveFeedback(r, sig, 4, 0, "ride", "", ethers.ZeroHash);
    await expect(reg.connect(passenger).giveFeedback(r, sig, 4, 0, "ride", "", ethers.ZeroHash))
      .to.be.revertedWithCustomError(reg, "RideAlreadyRated");
    await expect(reg.connect(outsider).revokeFeedback(agentId, 0)).to.be.revertedWithCustomError(reg, "NotFeedbackAuthor");
    await reg.connect(passenger).revokeFeedback(agentId, 0);
    const [count] = await reg.getSummary(agentId);
    expect(count).to.equal(0n);
  });
});
