/**
 * Work package 0.4 (P1, "EIP-712 everywhere"), docs/research-expansion/IDEAS.md §2 row P1.
 *
 * Three signature paths gain an EIP-712 typed-data variant in sibling contracts
 * (the originals are not edited, so their pinned deploy gas does not move):
 *   CVINCombinedIdentity.addClaim     raw keccak digest      -> CVINCombinedIdentityTyped.addClaimTyped
 *   CVINVehicleClaimHolder.addClaim   EIP-191 personal-sign  -> CVINVehicleClaimHolderTyped.addClaimTyped
 *   MOBIVIDRegistryV2.attestEvent     EIP-191, ad-hoc domain -> MOBIVIDRegistryV2Typed.attestEventTyped
 *
 * Attack cells (each has a positive control on the origin, so a rejection means
 * the replay was stopped, not that the setup was broken):
 *   crossContractReplay  signature made for contract A, submitted to contract B
 *                        (same bytecode and ABI, different address, same chain).
 *   crossChainReplay     signature made on chain 31337, submitted to the twin
 *                        contract at the SAME address on a second in-process
 *                        Hardhat chain with chainId 4242 (same deployer, same nonce).
 * The outcome of every cell is computed from what the chain did and collected
 * in OUTCOMES; the last test asserts the expected matrix. Old paths are
 * reported as they behave (VULNERABLE where they accept the replay).
 *
 * Gas: execution gas = receipt.gasUsed - 21,000 - calldata gas, which does not
 * depend on the signature bytes (see attestEventRegression.test.js). Pinned below.
 */

const { expect } = require("chai");
const hre = require("hardhat");
const { ethers } = hre;
const { createProvider } = require("hardhat/internal/core/providers/construction");

const FQN = {
  combined: "contracts/CVINCombined/CVINCombinedIdentity.sol:CVINCombinedIdentity",
  combinedTyped: "contracts/CVINCombined/CVINCombinedIdentityTyped.sol:CVINCombinedIdentityTyped",
  holder: "contracts/ERC735/CVINVehicleClaimHolder.sol:CVINVehicleClaimHolder",
  holderTyped: "contracts/ERC735/CVINVehicleClaimHolderTyped.sol:CVINVehicleClaimHolderTyped",
  mobi: "contracts/MOBI/MOBIVIDRegistryV2.sol:MOBIVIDRegistryV2",
  mobiTyped: "contracts/MOBI/MOBIVIDRegistryV2Typed.sol:MOBIVIDRegistryV2Typed",
};

const OTHER_CHAIN_ID = 4242n;
const TOPIC = 2n; // manufacturer / type approval on both claim contracts
const DATA = ethers.toUtf8Bytes("type-approval:e13*2018/858*00042");
const URI = "ipfs://claim";
const VIN = "5YJ3E1EA0PF123456";
const SECP256K1_N = 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141n;

const COMBINED_TYPES = {
  Claim: [
    { name: "identity", type: "address" },
    { name: "topic", type: "uint256" },
    { name: "data", type: "bytes" },
  ],
};
const HOLDER_TYPES = {
  Claim: [
    { name: "topic", type: "uint256" },
    { name: "data", type: "bytes" },
  ],
};
const MOBI_TYPES = {
  Attestation: [
    { name: "vehicleIdentity", type: "address" },
    { name: "eventId", type: "bytes32" },
  ],
};

const ROLE = { MANUFACTURER: 1, SERVICE_CENTER: 3, GOVERNMENT_DMV: 5 };
const MAINTENANCE = 0;
const VERI_KEY = ethers.encodeBytes32String("veriKey");
// Long delegate validity: the second chain's clock is moved up to the main chain's,
// which other test files may have advanced by years.
const DAY = 10_000_000_000;
const VIN_HASH = ethers.keccak256(ethers.toUtf8Bytes(VIN + ":salt"));
const BIRTH_CERT_HASH = ethers.keccak256(ethers.toUtf8Bytes("signed-birth-vc"));
const BIRTH_ATTRS = ethers.toUtf8Bytes(JSON.stringify({ make: "Tesla", model: "Model 3", year: 2024 }));
const DATA_HASH = ethers.keccak256(ethers.toUtf8Bytes("event-data"));
const CRED_HASH = ethers.keccak256(ethers.toUtf8Bytes("signed-event-vc"));

// Pinned execution gas (solc 0.8.24 viaIR, optimizer 200, cancun; Hardhat in-process).
// The two OLD claim paths check `v != 27 && v != 28` (Combined) / `v == 27 || v == 28`
// (holder), so a v = 28 signature costs +26 gas on Combined and +25 on the holder
// (measured, printed by the last test). The pins use a v = 27 issuer signature (deterministic issuer keys
// ground by sigWithV27). The OpenZeppelin ECDSA paths (typed, MOBI) do not branch on v.
// Measured 2026-11-30 (two identical runs); proposed register #65, docs/research-expansion/results/P0.4.md.
const PINNED_EXEC = {
  combinedOld: 289_386n,
  combinedTyped: 290_993n,
  holderOld: 293_031n,
  holderTyped: 293_706n,
  mobiOld: 198_694n, // equals PINNED_EXECUTION_GAS in attestEventRegression.test.js
  mobiTyped: 198_928n,
};

const OUTCOMES = {};
const GAS = {};

function calldataGas(data) {
  let gas = 0n;
  for (const b of ethers.getBytes(data)) gas += b === 0 ? 4n : 16n;
  return gas;
}

/** First deterministic issuer key whose signature (from `sign`) has v = 27. */
async function sigWithV27(sign, want = 27) {
  for (let k = 0; k < 256; k++) {
    const issuer = new ethers.Wallet(ethers.id(`P0.4 issuer ${k}`));
    const sig = await sign(issuer);
    if (ethers.Signature.from(sig).v === want) return { issuer, sig };
  }
  throw new Error("no v=27 issuer in 256 keys");
}

async function execGas(txPromise) {
  const tx = await txPromise;
  const receipt = await tx.wait();
  return receipt.gasUsed - 21_000n - calldataGas(tx.data);
}

// A replay counts as DEFENDED only if the contract reverted on the signature
// check (by reason string or OZ ECDSA custom error). Any other failure (nonce,
// setup, wrong revert) is rethrown so it cannot pass as a defence.
const SIG_REJECTIONS = [
  "invalid claim signature", // CVINCombinedIdentity(Typed)
  "invalid issuer signature", // CVINVehicleClaimHolder(Typed)
  "Invalid attestation signature", // MOBIVIDRegistryV2(Typed)
  "ECDSAInvalidSignatureS",
  "ECDSAInvalidSignature",
  "0xfce698f7", // ECDSAInvalidSignatureLength(uint256)
  "0xd78bce0c", // ECDSAInvalidSignatureS(bytes32)
  "0xf645eedf", // ECDSAInvalidSignature()
];
async function replayOutcome(txFn) {
  try {
    const tx = await txFn();
    await tx.wait();
    return "VULNERABLE";
  } catch (e) {
    const text = `${e.message} ${e.data || ""} ${(e.info && JSON.stringify(e.info)) || ""}`;
    if (SIG_REJECTIONS.some((r) => text.includes(r))) return "DEFENDED";
    throw e;
  }
}

let otherProviderPromise;
function otherChain() {
  if (!otherProviderPromise) {
    otherProviderPromise = (async () => {
      const cfg = { ...hre.config.networks.hardhat, chainId: Number(OTHER_CHAIN_ID) };
      const raw = await createProvider(
        { ...hre.config, networks: { ...hre.config.networks, hardhat: cfg } },
        "hardhat",
        hre.artifacts
      );
      return new ethers.BrowserProvider(raw, undefined, { cacheTimeout: -1 });
    })();
  }
  return otherProviderPromise;
}

async function fundedWallet(providers) {
  const w = ethers.Wallet.createRandom();
  for (const p of providers) {
    await p.send("hardhat_setBalance", [w.address, "0x56BC75E2D63100000"]);
  }
  return providers.map((p) => w.connect(p));
}

async function factoryFor(fqn, signer) {
  const art = await hre.artifacts.readArtifact(fqn);
  return new ethers.ContractFactory(art.abi, art.bytecode, signer);
}

async function domainOf(contract, name) {
  return {
    name,
    version: "1",
    chainId: (await contract.runner.provider.getNetwork()).chainId,
    verifyingContract: await contract.getAddress(),
  };
}

// ---------- signers for each path
function combinedRawSig(issuer, registryAddr, identity) {
  const digest = ethers.solidityPackedKeccak256(
    ["address", "address", "uint256", "bytes"],
    [registryAddr, identity, TOPIC, DATA]
  );
  return ethers.Signature.from(issuer.signingKey.sign(digest)).serialized;
}
async function combinedTypedSig(issuer, contract, identity) {
  return issuer.signTypedData(await domainOf(contract, "CVINCombinedIdentity"), COMBINED_TYPES, {
    identity, topic: TOPIC, data: DATA,
  });
}
function holderOldSig(issuer, holderAddr) {
  const digest = ethers.solidityPackedKeccak256(["address", "uint256", "bytes"], [holderAddr, TOPIC, DATA]);
  return issuer.signMessage(ethers.getBytes(digest));
}
async function holderTypedSig(issuer, contract) {
  return issuer.signTypedData(await domainOf(contract, "CVINVehicleClaimHolder"), HOLDER_TYPES, {
    topic: TOPIC, data: DATA,
  });
}
async function mobiOldSig(attester, registry, vehicle, eventId) {
  const chainId = (await registry.runner.provider.getNetwork()).chainId;
  const inner = ethers.solidityPackedKeccak256(
    ["address", "uint256", "address", "bytes32"],
    [await registry.getAddress(), chainId, vehicle, eventId]
  );
  return attester.signMessage(ethers.getBytes(inner));
}
async function mobiTypedSig(attester, registry, vehicle, eventId) {
  return attester.signTypedData(await domainOf(registry, "MOBIVIDRegistryV2"), MOBI_TYPES, {
    vehicleIdentity: vehicle, eventId,
  });
}
function highS(sigHex) {
  const s = ethers.Signature.from(sigHex);
  const sHigh = SECP256K1_N - BigInt(s.s);
  const v = s.v === 27 ? 28 : 27;
  return ethers.concat([s.r, ethers.toBeHex(sHigh, 32), ethers.toBeHex(v, 1)]);
}

// ---------- MOBI world: same addresses on every chain (fresh wallets, nonce 0)
async function mobiWorld(providers, fqn) {
  // providers may repeat (cross-contract cell: two registries on one chain). The
  // lifecycle events of all worlds land in the same block timestamp, so the
  // eventIds (which hash the timestamp) collide and only the domain differs.
  const uniq = [...new Set(providers)];
  const wallets = await Promise.all([0, 1, 2, 3].map(() => fundedWallet(uniq)));
  const deployers = await fundedWallet(uniq);
  const on = (k, p) => wallets[k][uniq.indexOf(p)];
  const vehicle = ethers.Wallet.createRandom().address;
  const worlds = [];
  for (const p of providers) {
    const deployer = deployers[uniq.indexOf(p)];
    const [manufacturer, firstOwner, serviceCenter, dmv] = [0, 1, 2, 3].map((k) => on(k, p));
    const reg = await (await factoryFor(fqn, deployer)).deploy();
    await reg.waitForDeployment();
    await (await reg.authorizeManufacturer(manufacturer.address)).wait();
    await (await reg.authorizeIssuer(manufacturer.address, ROLE.MANUFACTURER)).wait();
    await (await reg.authorizeIssuer(serviceCenter.address, ROLE.SERVICE_CENTER)).wait();
    await (await reg.authorizeIssuer(dmv.address, ROLE.GOVERNMENT_DMV)).wait();
    await (await reg.connect(manufacturer).registerVehicleBirth(
      vehicle, VIN_HASH, "encrypted:VIN", BIRTH_CERT_HASH, firstOwner.address, BIRTH_ATTRS
    )).wait();
    await (await reg.connect(firstOwner).addDelegate(vehicle, VERI_KEY, dmv.address, DAY)).wait();
    worlds.push({ reg, dmv, serviceCenter, p });
  }
  const latest = await Promise.all(uniq.map(async (p) => (await p.getBlock("latest")).timestamp));
  const t = Math.max(...latest) + 1_000;
  for (const p of uniq) {
    await p.send("evm_setAutomine", [false]);
    await p.send("evm_setNextBlockTimestamp", [t]);
  }
  const sent = [];
  for (const w of worlds) {
    sent.push(await w.reg.connect(w.serviceCenter).recordLifecycleEvent(
      vehicle, MAINTENANCE, 12_000, DATA_HASH, CRED_HASH, "BC-CAN"
    ));
  }
  for (const p of uniq) {
    await p.send("evm_mine", []);
    await p.send("evm_setAutomine", [true]);
  }
  for (let i = 0; i < worlds.length; i++) {
    const rc = await sent[i].wait();
    for (const log of rc.logs) {
      try {
        const parsed = worlds[i].reg.interface.parseLog(log);
        if (parsed && parsed.name === "LifecycleEventRecorded") worlds[i].eventId = parsed.args.eventId;
      } catch (_) { /* not ours */ }
    }
  }
  return { worlds, vehicle };
}

describe("P0.4 EIP-712 typed-data variants: replay cells and gas delta", function () {
  this.timeout(120_000);

  // ================= CVINCombinedIdentity =================
  describe("CVINCombinedIdentity (raw digest) vs CVINCombinedIdentityTyped (EIP-712)", function () {
    it("positive controls and gas: raw addClaim vs addClaimTyped", async function () {
      const [identity] = await ethers.getSigners();
      const issuer = new ethers.Wallet(ethers.id("P0.4 fixed issuer"));
      const old = await (await ethers.getContractFactory(FQN.combined)).deploy();
      const typed = await (await ethers.getContractFactory(FQN.combinedTyped)).deploy();
      GAS.combinedDeployOld = (await old.deploymentTransaction().wait()).gasUsed;
      GAS.combinedDeployTyped = (await typed.deploymentTransaction().wait()).gasUsed;

      const g1 = await sigWithV27(async (w) => combinedRawSig(w, await old.getAddress(), identity.address));
      GAS.combinedOld = await execGas(old.connect(identity).addClaim(
        identity.address, TOPIC, 1, g1.issuer.address, g1.sig, DATA, URI
      ));
      const old28 = await (await ethers.getContractFactory(FQN.combined)).deploy();
      const g28 = await sigWithV27(async (w) => combinedRawSig(w, await old28.getAddress(), identity.address), 28);
      GAS.combinedOldV28 = await execGas(old28.connect(identity).addClaim(
        identity.address, TOPIC, 1, g28.issuer.address, g28.sig, DATA, URI
      ));
      const g2 = await sigWithV27(async (w) => combinedRawSig(w, await typed.getAddress(), identity.address));
      GAS.combinedOldOnTyped = await execGas(typed.connect(identity).addClaim(
        identity.address, TOPIC, 1, g2.issuer.address, g2.sig, DATA, URI
      ));
      const typed2 = await (await ethers.getContractFactory(FQN.combinedTyped)).deploy();
      GAS.combinedTyped = await execGas(typed2.connect(identity).addClaimTyped(
        identity.address, TOPIC, 1, issuer.address, await combinedTypedSig(issuer, typed2, identity.address), DATA, URI
      ));
      const claimId = ethers.solidityPackedKeccak256(["address", "uint256"], [issuer.address, TOPIC]);
      const c = await typed2.getClaim(identity.address, claimId);
      expect(c.issuer).to.equal(issuer.address);
      expect(ethers.hexlify(c.data)).to.equal(ethers.hexlify(DATA));
      expect(await typed2.claimTypedDigest(identity.address, TOPIC, DATA)).to.equal(
        ethers.TypedDataEncoder.hash(await domainOf(typed2, "CVINCombinedIdentity"), COMBINED_TYPES, {
          identity: identity.address, topic: TOPIC, data: DATA,
        })
      );
    });

    it("crossContractReplay: signature for registry A submitted at registry B", async function () {
      const [identity] = await ethers.getSigners();
      const issuer = ethers.Wallet.createRandom();
      for (const [key, fqn, fn, sign] of [
        ["combined.old", FQN.combined, "addClaim", async (a) => combinedRawSig(issuer, await a.getAddress(), identity.address)],
        ["combined.typed", FQN.combinedTyped, "addClaimTyped", (a) => combinedTypedSig(issuer, a, identity.address)],
      ]) {
        const f = await ethers.getContractFactory(fqn);
        const A = await f.deploy();
        const B = await f.deploy();
        const sig = await sign(A);
        await (await A.connect(identity)[fn](identity.address, TOPIC, 1, issuer.address, sig, DATA, URI)).wait();
        OUTCOMES[`${key}.crossContractReplay`] = await replayOutcome(() =>
          B.connect(identity)[fn](identity.address, TOPIC, 1, issuer.address, sig, DATA, URI)
        );
      }
    });

    it("crossChainReplay: signature from chain 31337 submitted to the twin at the same address on chain 4242", async function () {
      const other = await otherChain();
      for (const [key, fqn, fn, sign] of [
        ["combined.old", FQN.combined, "addClaim", async (a, id, iss) => combinedRawSig(iss, await a.getAddress(), id)],
        ["combined.typed", FQN.combinedTyped, "addClaimTyped", (a, id, iss) => combinedTypedSig(iss, a, id)],
      ]) {
        const [idA, idB] = await fundedWallet([ethers.provider, other]);
        const issuer = ethers.Wallet.createRandom();
        const A = await (await factoryFor(fqn, idA)).deploy();
        const B = await (await factoryFor(fqn, idB)).deploy();
        expect(await A.getAddress()).to.equal(await B.getAddress());
        expect((await other.getNetwork()).chainId).to.equal(OTHER_CHAIN_ID);
        const sig = await sign(A, idA.address, issuer);
        await (await A[fn](idA.address, TOPIC, 1, issuer.address, sig, DATA, URI)).wait();
        OUTCOMES[`${key}.crossChainReplay`] = await replayOutcome(() =>
          B[fn](idB.address, TOPIC, 1, issuer.address, sig, DATA, URI)
        );
      }
    });

    it("malleability: a high-s copy of an accepted signature", async function () {
      const [identity] = await ethers.getSigners();
      const issuer = ethers.Wallet.createRandom();
      const old = await (await ethers.getContractFactory(FQN.combined)).deploy();
      const typed = await (await ethers.getContractFactory(FQN.combinedTyped)).deploy();
      const so = highS(combinedRawSig(issuer, await old.getAddress(), identity.address));
      const st = highS(await combinedTypedSig(issuer, typed, identity.address));
      OUTCOMES["combined.old.highS"] = await replayOutcome(() =>
        old.addClaim(identity.address, TOPIC, 1, issuer.address, so, DATA, URI));
      OUTCOMES["combined.typed.highS"] = await replayOutcome(() =>
        typed.addClaimTyped(identity.address, TOPIC, 1, issuer.address, st, DATA, URI));
      await expect(typed.addClaimTyped(identity.address, TOPIC, 1, issuer.address, st, DATA, URI))
        .to.be.revertedWithCustomError(typed, "ECDSAInvalidSignatureS");
    });

    it("sticky revocation is shared: content revoked by the issuer cannot be re-anchored on either path", async function () {
      const [identity] = await ethers.getSigners();
      const issuer = (await fundedWallet([ethers.provider]))[0];
      const typed = await (await ethers.getContractFactory(FQN.combinedTyped)).deploy();
      const tsig = await combinedTypedSig(issuer, typed, identity.address);
      await (await typed.addClaimTyped(identity.address, TOPIC, 1, issuer.address, tsig, DATA, URI)).wait();
      const claimId = ethers.solidityPackedKeccak256(["address", "uint256"], [issuer.address, TOPIC]);
      await (await typed.connect(issuer).removeClaim(identity.address, claimId)).wait();
      await expect(typed.addClaimTyped(identity.address, TOPIC, 1, issuer.address, tsig, DATA, URI))
        .to.be.revertedWith("CVINCombined: claim revoked by issuer");
      const rsig = combinedRawSig(issuer, await typed.getAddress(), identity.address);
      await expect(typed.addClaim(identity.address, TOPIC, 1, issuer.address, rsig, DATA, URI))
        .to.be.revertedWith("CVINCombined: claim revoked by issuer");
    });

    it("negative: a raw-digest signature is rejected by addClaimTyped and a typed one by addClaim", async function () {
      const [identity] = await ethers.getSigners();
      const issuer = ethers.Wallet.createRandom();
      const typed = await (await ethers.getContractFactory(FQN.combinedTyped)).deploy();
      const rsig = combinedRawSig(issuer, await typed.getAddress(), identity.address);
      const tsig = await combinedTypedSig(issuer, typed, identity.address);
      await expect(typed.addClaimTyped(identity.address, TOPIC, 1, issuer.address, rsig, DATA, URI))
        .to.be.revertedWith("CVINCombined: invalid claim signature");
      await expect(typed.addClaim(identity.address, TOPIC, 1, issuer.address, tsig, DATA, URI))
        .to.be.revertedWith("CVINCombined: invalid claim signature");
    });
  });

  // ================= CVINVehicleClaimHolder =================
  describe("CVINVehicleClaimHolder (EIP-191) vs CVINVehicleClaimHolderTyped (EIP-712)", function () {
    async function holder(fqn, owner, issuerAddr) {
      const h = await (await factoryFor(fqn, owner)).deploy(VIN);
      await h.waitForDeployment();
      await (await h.authorizeIssuer(issuerAddr, TOPIC)).wait();
      return h;
    }

    it("positive controls and gas: EIP-191 addClaim vs addClaimTyped", async function () {
      const [owner] = await ethers.getSigners();
      const issuer = new ethers.Wallet(ethers.id("P0.4 fixed issuer"));
      const old = await holder(FQN.holder, owner, issuer.address);
      const typed = await holder(FQN.holderTyped, owner, issuer.address);
      GAS.holderDeployOld = (await old.deploymentTransaction().wait()).gasUsed;
      GAS.holderDeployTyped = (await typed.deploymentTransaction().wait()).gasUsed;
      const g1 = await sigWithV27(async (w) => holderOldSig(w, await old.getAddress()));
      await (await old.authorizeIssuer(g1.issuer.address, TOPIC)).wait();
      GAS.holderOld = await execGas(old.addClaim(TOPIC, 1, g1.issuer.address, g1.sig, DATA, URI));
      const old28 = await holder(FQN.holder, owner, issuer.address);
      const g28 = await sigWithV27(async (w) => holderOldSig(w, await old28.getAddress()), 28);
      await (await old28.authorizeIssuer(g28.issuer.address, TOPIC)).wait();
      GAS.holderOldV28 = await execGas(old28.addClaim(TOPIC, 1, g28.issuer.address, g28.sig, DATA, URI));
      const g2 = await sigWithV27(async (w) => holderOldSig(w, await typed.getAddress()));
      await (await typed.authorizeIssuer(g2.issuer.address, TOPIC)).wait();
      GAS.holderOldOnTyped = await execGas(typed.addClaim(TOPIC, 1, g2.issuer.address, g2.sig, DATA, URI));
      const typed2 = await holder(FQN.holderTyped, owner, issuer.address);
      GAS.holderTyped = await execGas(typed2.addClaimTyped(TOPIC, 1, issuer.address, await holderTypedSig(issuer, typed2), DATA, URI));
      const claimId = ethers.solidityPackedKeccak256(["address", "uint256"], [issuer.address, TOPIC]);
      expect((await typed2.getClaim(claimId)).issuer).to.equal(issuer.address);
    });

    it("crossContractReplay: signature for holder A submitted at holder B (same owner, same VIN)", async function () {
      const [owner] = await ethers.getSigners();
      const issuer = ethers.Wallet.createRandom();
      for (const [key, fqn, fn, sign] of [
        ["holder.old", FQN.holder, "addClaim", async (a) => holderOldSig(issuer, await a.getAddress())],
        ["holder.typed", FQN.holderTyped, "addClaimTyped", (a) => holderTypedSig(issuer, a)],
      ]) {
        const A = await holder(fqn, owner, issuer.address);
        const B = await holder(fqn, owner, issuer.address);
        const sig = await sign(A);
        await (await A[fn](TOPIC, 1, issuer.address, sig, DATA, URI)).wait();
        OUTCOMES[`${key}.crossContractReplay`] = await replayOutcome(() => B[fn](TOPIC, 1, issuer.address, sig, DATA, URI));
      }
    });

    it("crossChainReplay: signature from chain 31337 submitted to the twin holder on chain 4242", async function () {
      const other = await otherChain();
      for (const [key, fqn, fn, sign] of [
        ["holder.old", FQN.holder, "addClaim", async (a, iss) => holderOldSig(iss, await a.getAddress())],
        ["holder.typed", FQN.holderTyped, "addClaimTyped", (a, iss) => holderTypedSig(iss, a)],
      ]) {
        const [ownA, ownB] = await fundedWallet([ethers.provider, other]);
        const issuer = ethers.Wallet.createRandom();
        const A = await (await factoryFor(fqn, ownA)).deploy(VIN);
        const B = await (await factoryFor(fqn, ownB)).deploy(VIN);
        expect(await A.getAddress()).to.equal(await B.getAddress());
        await (await A.authorizeIssuer(issuer.address, TOPIC)).wait();
        await (await B.authorizeIssuer(issuer.address, TOPIC)).wait();
        const sig = await sign(A, issuer);
        await (await A[fn](TOPIC, 1, issuer.address, sig, DATA, URI)).wait();
        OUTCOMES[`${key}.crossChainReplay`] = await replayOutcome(() => B[fn](TOPIC, 1, issuer.address, sig, DATA, URI));
      }
    });

    it("sticky revocation is shared across the two paths", async function () {
      const [owner] = await ethers.getSigners();
      const issuer = (await fundedWallet([ethers.provider]))[0];
      const typed = await holder(FQN.holderTyped, owner, issuer.address);
      const tsig = await holderTypedSig(issuer, typed);
      await (await typed.addClaimTyped(TOPIC, 1, issuer.address, tsig, DATA, URI)).wait();
      await (await typed.connect(issuer).revokeClaimContent(TOPIC, DATA)).wait();
      await expect(typed.addClaimTyped(TOPIC, 1, issuer.address, tsig, DATA, URI))
        .to.be.revertedWith("ERC735: claim revoked by issuer");
      await expect(typed.addClaim(TOPIC, 1, issuer.address, await holderOldSig(issuer, await typed.getAddress()), DATA, URI))
        .to.be.revertedWith("ERC735: claim revoked by issuer");
    });

    it("negative: unauthorized issuer and wrong-VIN attestation still rejected on the typed path", async function () {
      const [owner] = await ethers.getSigners();
      const issuer = ethers.Wallet.createRandom();
      const rogue = ethers.Wallet.createRandom();
      const typed = await holder(FQN.holderTyped, owner, issuer.address);
      await expect(typed.addClaimTyped(TOPIC, 1, rogue.address, await holderTypedSig(rogue, typed), DATA, URI))
        .to.be.revertedWith("ERC735: issuer not authorized for topic");
      await (await typed.authorizeIssuer(issuer.address, 1)).wait();
      const wrong = ethers.toUtf8Bytes("1HGCM82633A004352");
      const sig = await issuer.signTypedData(await domainOf(typed, "CVINVehicleClaimHolder"), HOLDER_TYPES, { topic: 1, data: wrong });
      await expect(typed.addClaimTyped(1, 1, issuer.address, sig, wrong, URI))
        .to.be.revertedWith("ERC735: VIN attestation does not match holder VIN");
    });
  });

  // ================= MOBIVIDRegistryV2 =================
  describe("MOBIVIDRegistryV2.attestEvent (EIP-191 ad-hoc domain) vs MOBIVIDRegistryV2Typed.attestEventTyped", function () {
    it("positive controls and gas", async function () {
      const { worlds: [o], vehicle: v1 } = await mobiWorld([ethers.provider], FQN.mobi);
      GAS.mobiDeployOld = (await o.reg.deploymentTransaction().wait()).gasUsed;
      GAS.mobiOld = await execGas(o.reg.connect(o.dmv).attestEvent(o.eventId, v1, await mobiOldSig(o.dmv, o.reg, v1, o.eventId)));
      const { worlds: [t], vehicle: v2 } = await mobiWorld([ethers.provider], FQN.mobiTyped);
      GAS.mobiDeployTyped = (await t.reg.deploymentTransaction().wait()).gasUsed;
      GAS.mobiTyped = await execGas(t.reg.connect(t.dmv).attestEventTyped(t.eventId, v2, await mobiTypedSig(t.dmv, t.reg, v2, t.eventId)));
      expect((await t.reg.eventAttestations(t.eventId, 0)).attester).to.equal(t.dmv.address);
      // One attestation per (event, attester) across both paths.
      await expect(t.reg.connect(t.dmv).attestEvent(t.eventId, v2, await mobiOldSig(t.dmv, t.reg, v2, t.eventId)))
        .to.be.revertedWith("Already attested");
      const { worlds: [t3], vehicle: v3 } = await mobiWorld([ethers.provider], FQN.mobiTyped);
      GAS.mobiOldOnTyped = await execGas(t3.reg.connect(t3.dmv).attestEvent(t3.eventId, v3, await mobiOldSig(t3.dmv, t3.reg, v3, t3.eventId)));
    });

    it("crossContractReplay: attestation for registry A submitted at registry B (same event id)", async function () {
      for (const [key, fqn, fn, sign] of [
        ["mobi.old", FQN.mobi, "attestEvent", mobiOldSig],
        ["mobi.typed", FQN.mobiTyped, "attestEventTyped", mobiTypedSig],
      ]) {
        const { worlds: [A, B], vehicle } = await mobiWorld([ethers.provider, ethers.provider], fqn);
        expect(await A.reg.getAddress()).to.not.equal(await B.reg.getAddress());
        expect(A.eventId).to.equal(B.eventId); // same event id: only the contract address differs
        expect(A.dmv.address).to.equal(B.dmv.address);
        const sig = await sign(A.dmv, A.reg, vehicle, A.eventId);
        await (await A.reg.connect(A.dmv)[fn](A.eventId, vehicle, sig)).wait();
        OUTCOMES[`${key}.crossContractReplay`] = await replayOutcome(() => B.reg.connect(B.dmv)[fn](B.eventId, vehicle, sig));
      }
    });

    it("crossChainReplay: attestation from chain 31337 submitted to the twin registry on chain 4242", async function () {
      const other = await otherChain();
      for (const [key, fqn, fn, sign] of [
        ["mobi.old", FQN.mobi, "attestEvent", mobiOldSig],
        ["mobi.typed", FQN.mobiTyped, "attestEventTyped", mobiTypedSig],
      ]) {
        const { worlds: [A, B], vehicle } = await mobiWorld([ethers.provider, other], fqn);
        expect(await A.reg.getAddress()).to.equal(await B.reg.getAddress());
        expect(A.eventId).to.equal(B.eventId); // same event id on both chains: only the chain differs
        const sig = await sign(A.dmv, A.reg, vehicle, A.eventId);
        await (await A.reg.connect(A.dmv)[fn](A.eventId, vehicle, sig)).wait();
        OUTCOMES[`${key}.crossChainReplay`] = await replayOutcome(() => B.reg.connect(B.dmv)[fn](B.eventId, vehicle, sig));
      }
    });
  });

  // ================= matrix and gas =================
  describe("results", function () {
    it("attack matrix: typed paths DEFENDED; old paths reported as measured", function () {
      const expected = {
        "combined.old.crossContractReplay": "DEFENDED", // address(this) is in the raw digest
        "combined.old.crossChainReplay": "VULNERABLE", // no chain id in the raw digest
        "combined.typed.crossContractReplay": "DEFENDED",
        "combined.typed.crossChainReplay": "DEFENDED",
        "combined.old.highS": "VULNERABLE", // no EIP-2 low-s check (documented @custom:security)
        "combined.typed.highS": "DEFENDED",
        "holder.old.crossContractReplay": "DEFENDED", // address(this) is in the EIP-191 digest
        "holder.old.crossChainReplay": "VULNERABLE", // no chain id
        "holder.typed.crossContractReplay": "DEFENDED",
        "holder.typed.crossChainReplay": "DEFENDED",
        "mobi.old.crossContractReplay": "DEFENDED", // ad-hoc (address, chainid) binding
        "mobi.old.crossChainReplay": "DEFENDED",
        "mobi.typed.crossContractReplay": "DEFENDED",
        "mobi.typed.crossChainReplay": "DEFENDED",
      };
      const measured = {};
      for (const k of Object.keys(expected)) measured[k] = OUTCOMES[k];
      console.log("      P0.4 attack matrix:", JSON.stringify(measured, null, 2));
      expect(measured).to.deep.equal(expected);
    });

    it("gas delta table (execution gas, old vs typed) matches the pins", function () {
      const rows = [
        ["CVINCombinedIdentity addClaim", GAS.combinedOld, GAS.combinedTyped, GAS.combinedOldOnTyped, GAS.combinedDeployOld, GAS.combinedDeployTyped],
        ["CVINVehicleClaimHolder addClaim", GAS.holderOld, GAS.holderTyped, GAS.holderOldOnTyped, GAS.holderDeployOld, GAS.holderDeployTyped],
        ["MOBIVIDRegistryV2 attestEvent", GAS.mobiOld, GAS.mobiTyped, GAS.mobiOldOnTyped, GAS.mobiDeployOld, GAS.mobiDeployTyped],
      ];
      console.log("      path | old exec | typed exec | delta | old fn on typed contract | deploy old | deploy typed");
      for (const [n, o, t, ot, d0, d1] of rows) {
        console.log(`      ${n} | ${o} | ${t} | ${t - o} | ${ot} | ${d0} | ${d1}`);
      }
      console.log(`      old-path v=28 signature: Combined ${GAS.combinedOldV28} (${GAS.combinedOldV28 - GAS.combinedOld}), holder ${GAS.holderOldV28} (${GAS.holderOldV28 - GAS.holderOld})`);
      expect(GAS.combinedOld).to.equal(PINNED_EXEC.combinedOld);
      expect(GAS.combinedTyped).to.equal(PINNED_EXEC.combinedTyped);
      expect(GAS.holderOld).to.equal(PINNED_EXEC.holderOld);
      expect(GAS.holderTyped).to.equal(PINNED_EXEC.holderTyped);
      expect(GAS.mobiOld).to.equal(PINNED_EXEC.mobiOld);
      expect(GAS.mobiTyped).to.equal(PINNED_EXEC.mobiTyped);
    });
  });
});
