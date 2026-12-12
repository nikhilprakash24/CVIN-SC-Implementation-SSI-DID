# Chapter 6 — Discussion

## 6.1 The frontier, and what sits on it

The thesis expected (H5) that no single standard would dominate and that a hybrid would sit on the frontier. The first
half is borne out by every table in Chapter 5. The standards cheapest to instantiate (ERC-1056, CVIN-Combined) are the
most exposed to Sybil enrolment because an identity costs nothing; the issuer-gated standards resist it at a higher
creation cost; only ERC-4337 recovers a compromised key on-chain and it pays 46,830 gas per operation for the account
indirection; the standards with the richest on-chain record (ERC-735, MOBI VID V2) are the dearest to live with. No
total order exists on the security axis, and the cost axis reverses between creation and lifetime.

The second half depends on the plane. On the two axes the backend sweep measures, fidelity to MOBI VID against gas,
CVIN-Combined is the cheapest backend to reach full fidelity, and that is a fact about it. On the six criteria the
dominance analysis declares (#36), it is dominated by ERC-4337 on every one and by five substrates on cost alone. The
six-criterion result is the stronger one because it includes what the two-axis plane cannot see: a vehicle that stores
its safety-critical claims on-chain pays the claim price for every one of them, and its lifetime cost (9,831,477 gas)
is seven times the event-log standard's. The hybrid's real property is tunability: its lifetime cost moves between the
ERC-1056 and ERC-735 profiles as the fraction of events recorded as claims moves from zero to one. That is a design
lever, not a point on a frontier, and H5's second half is reported as not supported.

## 6.2 Which standard, when

The results support a decision procedure rather than a winner.

- **An event-log registry (ERC-1056) when the workload is history.** It is the cheapest to create, the cheapest over a
  lifetime by 2.6× to 8× (#30, Table 5.8), writes one storage slot per attribute, and resolves to a `did:ethr` with a
  standard resolver. Its costs are elsewhere: Sybil resistance must come from admission control because gas provides
  none; a third-party attestation is off-chain; the read path grows linearly in history (112 RPC calls at fifty
  entries, #31), so verifiers cache, and the cache is the revocation exposure of §6.4.
- **A soulbound credential token (ERC-1155) when the identity must not move and issuers must be able to re-bind it.**
  Second cheapest over a lifetime, non-transferable by the holder, with issuer-mediated recovery. It has no delegate
  primitive and stores the VIN in plaintext as built.
- **A smart account (ERC-4337) when recovery matters more than per-operation cost.** The only on-chain key recovery
  in the set, the only column on which every mapped operation is native (#54), the fixed 46,830-gas indirection on
  every write, and the open question of guardian permanence (D15).
- **A claim holder (ERC-735) or the MOBI profile when a contract, not a verifier, must read the attestation.** Native
  multi-party attestation, constant-time on-chain reads, and the highest cost on every axis.
- **Not a transferable NFT (ERC-721, LSP8) for the identity itself.** The token moves the identity and the VIN with
  it; the transfer costs 174,670 gas; the natural uses of the token (royalties, tolls) are the features that carry
  twenty of the first twenty-six latent defects (§6.3).

The infrastructure experiments add a corollary: a roadside unit's identity on ERC-1056 costs 0 to create, 52,606 to
anchor a key, 34,050 for a service endpoint and 35,062 to revoke a key (#47), so the administrative side of a
signalised corridor is priced in tens of thousands of gas per station, and its hot path costs 0.805 ms of cryptography
end to end (#48).

## 6.3 Feature asymmetry: the union against the intersection

The comparison measures an intersection: six operations every standard can perform. The sandbox makes the union
explicit. The declared union is 13 options × 14 capability families; the exercised surface is 92 demos covering every
public function of every contract. MOBI VID V2 exposes 54 public functions, the ERC-721 stack 52, ERC-1155 29, and the
ERC-1056 registry 16, performing its most important act, bringing an identity into existence, with no function at all.
The six operations touch between 1 and 7 of each option's fourteen families; the rest is surface the comparison never
priced.

Three axes organise the asymmetry. **Creation** is implicit, minted or deployed, and the word names three trust models
as well as three cost classes. **Veracity** is on-chain or off-chain: five options hold claims a contract can read and
enforce who writes them (MOBI VID's 11 × 9 issuer matrix is checked in 88 demo steps); the other four rely on
credentials that are true only when a verifier runs, and the sandbox showed what that means when a verifier trusted
the key inside the message (D11, fixed). **Cryptography is a design surface**: signed off-chain execution exists on
four options and uses three incompatible signing conventions (raw digest, EIP-191, UserOperation hash), so the two
claim contracts cannot accept each other's claims (D25b); hashing choices range from keccak attribute keys to salted
SHA-256 with AES-GCM; and a VIN that is case-sensitive on three token options mints a second identity from a lower-cased
string (D13, fixed). The baselines add the curve: P-256 signs a BSM in 0.054 ms and secp256k1 in 0.401 ms, a sevenfold
difference on the hot path that follows from choosing Ethereum's curve, not from blockchain as such.

The asymmetry has a budget. Capability the vehicle never uses on the V2V path is paid for in deployment size (ERC-721
2,787,288 gas; MOBI VID V2 4,370,866) and in attack surface: of the first 26 latent defects the demos and verification
passes found, 20 lived in features outside the measured intersection and six were rated high because they touched a
thesis claim. Implemented surface is not free even when it is never called. The recommendation of Chapter 7 is stated
on the three axes for that reason: choose the creation class the deployment can afford, the veracity model the
verifiers can run, and one signature scheme across every contract the vehicle will meet.

## 6.4 The cost of knowing: revocation freshness

Every sub-millisecond figure in §5.4 rests on a cache, and the cache is where the risk sits. The thesis measured the
same quantity four ways and they agree. In milliseconds, re-checking the registry on every message costs forty times
the cached path (14.284 against 0.346 ms, #32), and a one-call probe cuts the chain part from 18.80 to 5.85 ms (#55).
In messages, a verifier that re-checks every k-th message accepts at most k − 1 after a revocation, and reaches the
bound in the worst run (I3, #46; H-5, #65: 24 messages at k = 30, 4 at k = 5, 0 at k = 1). In seconds on a real
platoon, 24 messages is 0.80 s. In traffic outcomes, a receiver that already trusts a revoked member goes on trusting
it to the end of the run on both layers unless it re-checks (H-6b, 157 and 180 trusting receivers, 0 refusals, #68),
while a receiver that meets it for the first time refuses it (22 of 22).

The engineering consequence is a parameter, not a mechanism. The identity layer does not express the cache lifetime;
it is chosen by the deployment, and the CAV suite prices the choice: a re-check every second costs 6.4 % of headroom in
the densest scenario (H-9), a re-check on every platoon-control message costs half of it, and a status check that adds
10 ms to every first contact leaves a platoon with no headroom at all. The PKI baseline has the same exposure in a
different shape (it refuses a revoked vehicle at its next new certificate and never again once the pool has been
seen), which the suite reports and does not test. The pre-registered I1 result, a SPaT verification at 1.197× a BSM
verification, says the additional binding checks of a role credential cost a fifth more than a plain signature check
and no more; the hardening of verifier v3 did not move it out of its band.

## 6.5 The identity-dependent transaction

Four of the taxonomy's 26 gates are exercised on-chain in this repository, and each has a measured price. An
authentication gate (owner or delegate) is a storage read and costs what the operation behind it costs. An
authorisation gate (issuer role) adds a mapping read and the 11 × 9 matrix check. A status gate (revocation, the
`revoked` flag with `previousChange`) adds a flag and the resolver's walk. A knowledge gate, the ZK-VIN `admit`, costs
301,660 gas and is the only one a contract could not otherwise check: the contract learns that the sender knows the
opening of a commitment without learning the opening. The found-and-fixed `attestEvent` is the cautionary case: an
authorisation gate stood where an authentication gate was needed, and the fix (recover the signer, bind the digest,
once per event) cost 77,584 execution gas over the unverified version. Gates compose, and each one a transaction
crosses is a line in its gas.

## 6.6 What the V2V results do and do not say

They say that verifying a pre-issued credential against cached state costs a seventh of a millisecond per message on a
2 GHz core, that it is 1.6× PKI, that on real SUMO traffic the identity path never exceeds 7.3 % of an application's
budget, and that in every scenario with a headroom above ten an on-board unit ten times slower than the host still
meets the budget. They do not say that a ledger belongs on the message path: nothing here reads a chain per message,
and the one experiment that did (k = 1) costs forty times the cached path. They do not say anything about radio, medium
access or queueing beyond the verifier's own queue. And they do not transfer across hosts: the two arms run twice
differed by up to 40 % in headroom between sessions, which is the size of the host effect and the reason the latency
charter forbids cross-host comparison. H3 is supported at the verification-step scope and no wider.

## 6.7 The W3C score as a structural measure

A 94.3 % self-score and 335 of 336 on the external DID suite show that the identities of nine contracts can be expressed
in DID documents and VC 2.0 credentials through one resolver and one issuer. They are a measure of expressibility. The
three deviations (canonical JSON, a thesis-defined cryptosuite, a thesis-defined status list) are each the simplest
thing that could work on an EVM key, and each is counted against the score or named beside it. The resolver of record
synthesises documents without reading chain state, so the score is silent on whether a document tracks a rotation or a
deactivation, which is the property the hub's specification chapters find every option must supply by construction.
H2 is supported in that narrower sense.

## 6.8 The ZK tier and the agent that operates it

Zero-knowledge vehicle identity is feasible where the budgets allow it and infeasible where they do not, and the
boundary falls where H6 predicted: registration (one 301,660-gas admit, about six ERC-1056 key writes) and session time
(18 ms to verify) are in budget; per message is not (18.42 ms against 0.142 ms). The proof's one public output, a scoped
nullifier, is what makes the tier a privacy tier rather than a pseudonym pool: stable within a scope, unlinkable across
scopes, and uncorrelatable with the salted on-chain hash. The unsalted hash a naive design would store is reversed in
3.58 s on one core (#60), which is why the MOBI profile salts it.

The Steward is the thesis's constructive evidence on agents. It holds the vehicle's secrets, compiles verifier requests
into proofs, and bounds what a verifier can learn by asking; its own authority is a delegation credential on the same
identity stack it serves. Against the pre-registered narrowing attack it holds leakage to 3.0 bits on every run,
including 30 insider runs added post hoc, and it fails its honest-service level on 25 of 60 runs. That failure is
informative: the static cap that serves everyone loses the secret to a Sybil split of the verifier (5.0 bits), and the
adaptive budget that keeps the secret refuses too many honest requests. The trade is real, it is measured, and it is
the custodian's to make. What transfers to agents in general is the interface and the delegation chain; what does not
transfer is the registration authority that roots a vehicle's chain and the physical singularity that makes a vehicle
countable, which no agent registry supplies.

## 6.9 On-chain reality

Two findings of the implementation side are easy to miss from the specification side. First, unit-precise gas moves
for reasons that have nothing to do with the operation: a comments-only NatSpec pass moved ERC-735 creation by +12 and
two deployments by −12 through the metadata hash; an unpinned Hardhat moved two cells by +12 and +25; calldata zero
bytes move 27 of 110 harness cells by multiples of 12 as generated addresses change. Every figure therefore names its
commit and its toolchain, and a reader who meets a figure 12 gas away from one here is probably reading the same
measurement. Second, the defects were in the research code, not the standards, and they were found by exercising
surface: an unreachable birth record (D18), a severed change list (D21, D22), an impostor-accepting verifier (D11), a
stored but unverified signature (the `attestEvent` of §5.6.3), a verifier that accepted another intersection's SPaT
(D28). A standard that specifies less has less surface to get wrong, and that is a security property of ERC-1056 as
much as its gas is.
