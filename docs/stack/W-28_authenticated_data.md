# W-28 — Authenticated data and storage

**Layer:** L1 to L4 — Primitives, authenticated data, agreement, execution (this dossier: L2) · **Kind:** data
**Standard:** Ethereum receipts, logs and storage tries (the state and receipts roots over every slot and event); thesis-defined structures on top · **Code:** `1_blockchain-identity/contracts/ERC1056/EthereumDIDRegistry.sol` (the `changed` list), `cv2x-testbed/identity/freshness.py` (the replay cache), `2_w3c-ssi-layer/verifiable-credentials/vc_issuer.py` (the revocation registry), `cv2x-testbed/identity/lifecycle_backends.py` and `phase2/backends/sqlite_lifecycle.py` (the lifecycle stores), `5_zkp-agent-identity/circuits/zkvin.circom` (the Merkle allowlist) · **Register rows:** #29, #30, #31, #35, #45, #49, #51, #56 · **Drawings:** BP-103, BP-201 · **Atlas:** ALG-18, IMP-L2.1-02, IMP-L2.1-03, IMP-L2.1-04, IMP-L2.2-01, IMP-L2.2-03, IMP-L2.3-01, IMP-L2.3-04, IMP-L2.3-05, IMP-L2.3-06 · **Defects:** D21, D22 (fixed), D29 (fixed), D16 rest, D22 rest (open)
**Runner stages:** `hardhat-tree` (and `v2v-sim`, `cav-run`, `use-cases` for the off-chain structures) · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

A signature proves who said something; a data structure decides whether what was said can be found again,
in order, unchanged. This component is the set of structures the stack keeps identity data in: on the chain, the
storage slots and the event log that the EVM commits to in every block header; beside the chain, the structures
the thesis built so that a verifier can work from a cache, a credential can be revoked, a vehicle's life can be
replayed, and a manufacturer list can be proved in zero knowledge.

Precisely:

| Structure | Holds | Authenticated by | Where |
|---|---|---|---|
| contract storage (mappings) | `owners`, `changed`, `nonce`, `delegates` (W-14); `revoked`, `vehicleBirths` and the rest of W-23; `nullifierUsed` (W-24) | the state root (Merkle-Patricia trie) | `EthereumDIDRegistry.sol:88–98`; atlas IMP-L2.1-03 |
| the event log with a per-identity linked list | every change of an ERC-1056 identity as an event carrying `previousChange`, the head in `changed[identity]` | the receipts root; the contract's discipline in setting `changed` | `EthereumDIDRegistry.sol:47–98`; atlas IMP-L2.1-02, -04 |
| the replay cache | `(receiver, sender) → sha256(signed bytes) → expiry`, bounded, insertion-ordered | nothing beyond the process; sized by rate × window | `freshness.py:148`, `:165–209` |
| the credential revocation registry | `credential id → {revokedAt, reason}`, in memory or a JSON file, bound to one issuer DID | the file's host; the issuer binding checked by the verifier | `vc_issuer.py:108–175` |
| the lifecycle backends | a vehicle's birth, events and transfers: in a Python dict (centralised), on `MOBIVIDRegistryV2` (chain), or in an append-only SQLite journal with a hash chain (database) | nothing; the chain; a SHA-256 chain with no published head | `lifecycle_backends.py:58–254`; `sqlite_lifecycle.py:1–30` |
| the manufacturer allowlist | world-manufacturer identifiers as leaves of a depth-4 Poseidon Merkle tree whose root is a public input of the ZK-VIN proof | the root, checked inside the circuit | `zkvin.circom:28–45`; atlas IMP-L2.3-04 |

## 2. Why it is secure

**The guarantee.** On the chain, every slot and every event is committed to by a root in the block header, so a
client that trusts the header can verify any value it reads; the ledger's immutability (T1) then makes the history
unrewritable. Off the chain, each structure gives exactly the property it was built for and no more: the replay
cache rejects a duplicate inside the window, the revocation registry answers "revoked or not" for one issuer, the
journal detects edits inside itself, the Merkle root fixes a set.

**What it rests on.**

- *keccak-256 and the tries (L1 → L2).* The state and receipts roots are Merkle-Patricia tries over keccak-256
  (atlas ALG-18). In this programme that proof is **never exercised**: Hardhat state is read over JSON-RPC, which
  returns values, not proofs; a resolver replaying events trusts that its logs are those under the receipts root
  (atlas §L2 header). `eth_getProof` light verification is implicit, not used.
- *Contract discipline for the linked list.* The list is only as good as every function that writes `changed` and
  emits `previousChange` together. Two breaks were found and fixed: the vehicle-profile registry's `DIDRevoked`
  carried no `previousChange` and severed the list (D21, high); the hybrid's claim operations bumped `changed`
  without an ERC-1056 event and cut the list at every claim (D22, high). Both fixed (`65a143f`; atlas IMP-L2.1-04
  "not cut on this tree").
- *The replay cache's key.* The key is the SHA-256 of the signed bytes, not of the signature, so ECDSA malleability
  does not make a new message (`freshness.py:18–21`, `:166`); `accept` is called only after the signature
  verified, so a forged packet cannot pre-poison the cache (`:124–126`); the key is per receiver (D29 fix), so a
  replay to another receiver is caught there.
- *The revocation registry's binding.* Each registry has a unique id and is bound to one issuer; the verifier looks
  the registry up by the credential's `statusListCredential` and accepts it only if it is bound to the credential's
  issuer, so "not in this registry" cannot be mistaken for "not revoked" (`vc_issuer.py:115–124`, `:159–166`;
  review 02 S-2; W-10 stage 4 fails closed).
- *The journal's hash chain.* Each row stores `sha256(previous ‖ handle ‖ kind ‖ body)`; UPDATE and DELETE on the
  journal are refused by triggers; the current owner is derived from the journal, so it is covered by the chain;
  the VIN is a keyed HMAC-SHA-256 (`sqlite_lifecycle.py:9–20`, `:54`, `:83–84`).

Threat-model goals: G3 (replay) through the cache, against A1; G2 and G4 through the revocation registry's
issuer binding, against A2; G1 through the chain's commitment to the record, against A1 and A2. T1 (chain
integrity) is the trust assumption every on-chain structure rests on.

**Where the guarantee stops.**

| Boundary | What it means | Where it is recorded |
|---|---|---|
| No Merkle proof is ever checked | a lying RPC node could serve a false value; the stack trusts its node | atlas §L2 header, ALG-18 "never proved against" |
| Logs are invisible to contracts | an attribute that exists only as an event cannot be read on chain; W-25 keeps a commitment store beside the registry | `EthereumDIDRegistry.sol:30`; `IdtxExecutor.sol` |
| The replay cache is bounded | when full of live entries the oldest is evicted and `evicted_live` counts it; a replay of an evicted message inside the window would pass; size for rate × window | `freshness.py:40–48`, `:205–209`; the quick run's V2V output records `evicted_live 0` |
| A fresh message relayed to a receiver that never heard it is not a replay | by design: the cache catches duplicates, not forwarding | D29 residual |
| The revocation registry is a file | no anchoring; the host that serves it is trusted; a stale copy answers "not revoked" | atlas IMP-L2.3-01; the chain-anchored status of MOBI VID is the alternative (W-11, W-23) |
| The journal's head is not published | deleting tail rows, or re-deriving every later hash, is undetectable without an anchor outside the file | `sqlite_lifecycle.py:13–17`, `:22–26` |
| The lifecycle backend discards the body | only the hash of a lifecycle record goes on chain; there is no IPFS or content store in the repository | atlas IMP-L2.3-05 ("no IPFS anywhere"); `lifecycle_backends.py:191–195` |
| Chain reads are not free | a resolution walks the list event by event: 112 RPC calls and 87 KB at 50 changes | #31, #51 |

## 3. Why it is needed

1. **A document that can be rebuilt by anyone (RQ3, H2).** The DID document of W-14 is nothing but the event log
   read through the `changed` list; without the list a resolver would scan the chain. The list is what makes
   `did:ethr` resolution a bounded walk (BP-201).
2. **A verify path that does not touch the chain (RQ4, H3).** The receiver keeps the sender's key and status in a
   cache and re-reads the chain every k messages (W-08). The cache and the replay structure are what turn a
   14.284 ms chain-backed verify (k = 1) into a 0.346 ms cached one (k = ∞) while bounding staleness at k − 1
   messages (#32).
3. **Revocation with no issuer online (RQ2).** A verifier must be able to refuse a revoked credential from the
   data it holds; the registry, bound to its issuer, is the minimum structure for that.
4. **A life that can be replayed (H4).** The MOBI VID lifecycle is a sequence; parity between a dict, a chain and
   a journal (W-04) is only measurable if each keeps the same sequence with the same interface.

What breaks without them: resolution becomes a chain scan; every message costs a chain read; revocation becomes a
phone call; the lifecycle is whatever the last writer says.

## 4. Why this choice

- **The event log over storage for identity data** is ERC-1056's choice and the thesis adopted it first: an
  attribute write is one SSTORE (the `changed` head) and 288 bytes of log on ERC-1056, against 4 SSTOREs on
  ERC-721 and 13 on ERC-735 (#49). The whole cost argument of H1 is this choice.
- **A bounded insertion-ordered cache** rather than a Bloom filter or an unbounded set: exact rejection inside the
  window, a hard memory bound, and an eviction counter that makes the bound's failure visible in the result files
  (`freshness.py:43–48`).
- **A file-backed revocation registry** as the minimum that gives `credentialStatus` a meaning, with the
  chain-anchored MOBI VID registry as the stronger alternative measured beside it (W-23). Bitstring status lists
  and accumulators are design options, not built (atlas IMP-L2.3-02, -03).
- **An append-only journal with a hash chain** as the third point between a dict and a chain, so that Phase 2 can
  separate what a chain contributes (public verifiability, consensus, availability) from what a careful database
  already gives (persistence, tamper evidence inside the file) (`sqlite_lifecycle.py:5–9`, `:22–26`).
- **A depth-4 Poseidon Merkle tree** for the manufacturer allowlist because membership must be proved inside the
  circuit, where Poseidon is cheap and keccak is not (atlas ALG-09, IMP-L2.3-04).

## 5. The standard build and its consequences

The standard build is Ethereum's: a state trie over storage slots and a receipts trie over logs, both committed
in the header; everything else is the application's.

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **Every value is provable against a header.** Light clients can verify a slot or a log without trusting the node. | good; **unused here** | atlas ALG-18 |
| S2 | **Storage is expensive and readable; logs are cheap and unreadable.** An application must choose per datum. | depends: ERC-1056 chose logs for attributes, storage for delegates (`validDelegate` must answer on chain) | `EthereumDIDRegistry.sol:88–98`; #49 |
| S3 | **Logs have no index of their own.** Finding an identity's events means filtering by topic across blocks; an application-level pointer is needed for a bounded walk. | bad unless the application adds a list | the `changed`/`previousChange` list (W-14 §7.3); #31 (112 calls at h = 50) |
| S4 | **Read cost grows with history for a log-based record.** | bad for the uncached read path; cached verification is the answer | #31; #32 |
| S5 | **A zero-to-nonzero write is the unit of cost.** Clearing a slot later refunds, but the lifecycle count is of writes, not net state. | depends | §5.B of the register (`zeroToNonzeroSstores`); #30 (8 / 92 / 83) |
| S6 | **Nothing off the chain is authenticated by it unless anchored.** A cache, a file, a database are the operator's word. | bad unless a hash is anchored | the lifecycle backend anchors a content hash; the revocation file anchors nothing |
| S7 | **A content hash on chain needs a body somewhere.** | bad: the repository has no content store; bodies are discarded or held by the client | atlas IMP-L2.3-05 |
| S8 | **State is public.** Any mapping value is readable by A4; privacy is the application's (salted hashes, ciphertexts, commitments). | bad for a plaintext VIN | W-14 §6.2; W-11 |

## 6. Our build against the standard

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the state trie and the receipts trie as the only on-chain authentication; no proofs checked | — | nothing to build | S1 unused: the node is trusted |
| kept | ERC-1056's per-identity linked list through `previousChange` | `EthereumDIDRegistry.sol:47–98` | bounded resolution | a discipline every extension must keep (D21, D22) |
| fixed | the two breaks of the list in the thesis's own extensions | `MOBI/ERC1056Registry.sol:18`, `:47`; `CVINCombinedIdentity.sol:121–123` | resolution correctness on the vehicle profile and the hybrid | the hybrid's claim events now carry `previousChange` (`DIDClaimChanged`) |
| added | a bounded, insertion-ordered, per-receiver replay cache keyed by the SHA-256 of the signed bytes | `freshness.py:148`, `:165–209` | exact duplicate rejection inside the window; malleability-proof key; visible eviction | memory per receiver; a residual for forwarded messages (D29) |
| added | an issuer-bound revocation registry with a unique id per registry | `vc_issuer.py:108–175` | fail-closed status checks (W-10 stage 4) | a file, unanchored |
| added | three lifecycle backends with one interface, one of them a hash-chained append-only journal with a keyed VIN hash | `lifecycle_backends.py`; `sqlite_lifecycle.py` | parity measurements (W-04, #33) and the F2 separation of chain from database | the journal's head is unpublished; the chain backend keeps only hashes |
| added | a depth-4 Poseidon Merkle allowlist inside the ZK-VIN statement | `zkvin.circom:28–45` | manufacturer membership proved without naming the manufacturer | a fixed depth (16 leaves) for the research circuit |
| omitted | IPFS or any content-addressed store; bitstring status lists; accumulators; `eth_getProof` | — | — | bodies live with the client; revocation privacy is not herd-private; no light verification |

### 6.1 Security goals, this build

| Goal | Met? | Evidence |
|---|---|---|
| G1 authenticity of the record | yes on chain (T1); no off chain unless anchored | inheritance document §2 |
| G3 replay | yes inside the window, per receiver; 30/30 runs for the infrastructure checks, 1 replay rejected per stack in the quick V2V run | #45 (I2); `stack/runs/2026-12-12T09-09-10Z_quick/v2v-sim/v2v.json` (`freshness.pki_rejected_replay`, `ssi_rejected_replay`) |
| G2, G4 (revocation status answered for the right issuer) | yes | `vc_issuer.py:159–166`; W-10 negative tests |
| G7 confidentiality | storage is public; the journal keys the VIN; the chain backend stores hashes | `sqlite_lifecycle.py:83–84`; W-11 |
| G8 theft resistance | not a data-structure property | — |

### 6.2 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ1 cost (H1) | the slot-against-log choice is the cost ranking: zero-to-nonzero SSTOREs 8 / 92 / 83 over a 17-event lifecycle on ERC-1056 / ERC-721 / ERC-725; U3 on ERC-1056 is 1 SSTORE and 288 B of log | #30, #35, #49 |
| RQ4 real-time V2V (H3) | the cache is what makes the warm path 0.142 ms and the re-check bound k − 1; the read cost of the uncached path grows with history (112 RPC calls at h = 50) | #27, #32, #31, #51 |
| RQ2 security | replay rejection and fail-closed revocation; the two found-and-fixed breaks of the resolution list | #45, D21, D22 |
| H4 MOBI VID generalises | the same lifecycle interface over three stores with parity | #33 (W-04) |
| H5 frontier | the read-path criteria of the dominance analysis (R3 RPC calls at h = 50, R3 latency after the lifecycle) are properties of these structures | #36, #51 |

## 7. Detail

### 7.1 The linked list, exactly

Every mutator of W-14's registry ends with `changed[identity] = block.number` and emits an event whose last
field is the previous value of `changed[identity]` (`EthereumDIDRegistry.sol:47–98`, each function). A resolver
reads `changed[identity]` (one `eth_call`), fetches the identity's events in that block (`eth_getLogs` filtered by
the indexed identity), reads `previousChange` from them, and repeats while it points strictly backwards
(`did_resolver.py`, `ERC1056Reader`; W-09). Cost at history h: 14 / 32 / 112 RPC calls and 10,005 / 24,153 /
87,033 bytes at h = 1 / 10 / 50 for the pure registry; 6 / 15 / 55 calls for the wrapper (#51). After the
17-event lifecycle, R3 is 22 calls and 21.893 ms median on ERC-1056 against 7 calls and 9.057 ms on ERC-721,
whose document is state, not log (#31).

### 7.2 The replay cache, exactly

```
key(signer, payload) = (str(signer), sha256(payload))                         freshness.py:165-167
check(ts, signer, payload):                                                    :169-190
    reject "stale" if now − t > max_age_s (1.0 s default)
    reject "future" if t − now > max_future_s (0.1 s default)
    reject "replay" if key in _seen
accept(signer, payload, ts):                                                   :192-209
    expiry = t + max_age_s + max_future_s
    drop expired entries from the front; insert; if len > size: pop oldest, count evicted_live if still live
```

Default size 65,536 (`:63`). The docstring sizes it as "about 650 senders at 10 Hz for 1.1 s, with a margin of
ten"; the atlas re-derives 5,958 senders at 10 Hz × 1.1 s and flags the docstring (atlas IMP-L2.3-06, R9 CA-08):
the discrepancy is recorded, not resolved, here. The cache is instantiated per receiver in the V2V layers
(`sumo_identity_integration.py`, `PKIIdentityLayer`, `SSIIdentityLayer`; `replay_cache_size_for(num_vehicles)` at
`:160`).

### 7.3 The revocation registry, exactly

`registry_id` defaults to `<CVIN context>/status/<uuid4>`; `revoke(id, reason)` records `revokedAt` and persists
if a path is set; `bind_issuer` refuses a second issuer; `status_entry(id)` is the `credentialStatus` object with
`type: CvinRevocationRegistry2024` and `statusListCredential: registry_id` (`vc_issuer.py:126–175`). The verifier
holds registries by id and checks the binding before it trusts an answer (W-10 stage 4).

### 7.4 The three lifecycle stores side by side

| | centralised dict | MOBI VID V2 on chain | SQLite journal |
|---|---|---|---|
| persistence | none | the chain | a file |
| tamper evidence | none | the chain's | inside the journal (hash chain); not at the tail |
| public verifiability | none | anyone with a node | none (head unpublished) |
| body of a record | kept | hash only (`lifecycle_backends.py:191–195`) | kept |
| VIN | plaintext | salted hash and ciphertext (W-11; D64 narrows) | HMAC-SHA-256 |
| measured | #33 (parity, latencies) | #33; gas #30, #35 | parity tests only; not timed (`sqlite_lifecycle.py:28–30`) |

### 7.5 Defects in this component

| Defect | What | Status |
|---|---|---|
| D21 | `DIDRevoked` without `previousChange` severed the list on the vehicle profile | fixed `65a143f` |
| D22 | the hybrid's claim operations cut the list | fixed `65a143f` (`DIDClaimChanged` with `previousChange`) |
| D29 | replay inside the window accepted | fixed `f1f9e37` (per-receiver cache); residual by design for forwarding |
| D16 rest, D22 rest | dead `nonce` state on the MOBI registries; `revokeDelegate` storing a timestamp on the hybrid | open, low |

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `hardhat-tree` | the list's integrity under every option (the L1 `resolve` mechanism walks it; the lifecycle-history demos walk five events), the hybrid's claim events | `sandbox/grand/report/L1-asymmetry.json` (`resolve` ok on all 11 options) | `stack/runs/2026-12-12T09-09-10Z_quick`: identical in every cell |
| `v2v-sim` | replay and freshness rejections, cache evictions | #27 (210 injected attacks rejected) | same run: `replay_pki_rejected`, `replay_ssi_rejected` true; `pki_rejected_replay 1`, `ssi_rejected_replay 1`; `evicted_live 0` |
| `cav-run` | the per-receiver cache under real traffic; `replay_cache_evicted_live` | #64 (5,438,171 of 5,438,171 attacks refused over the suite) | same run: C2, 5,354 of 5,354 SSI safety messages accepted |
| `use-cases`, `vc-suite` | the revocation registry's binding and fail-closed behaviour | 12/12 use cases; the VC negative tests | same run: 12/12; 118 passed |
| `testbed-tests` (`standard`, `full`) | lifecycle parity across the stores; the journal's tamper tests | #33 | passing counts in the run report |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile quick --only v2v-sim --set vehicles=200 --set duration=30     # push the cache: watch evicted_live
python3 stack/run_stack.py --profile standard --only testbed-tests                                   # parity and the journal's limits
python3 cv2x-testbed/sumo/sumo_identity_integration.py --simulate --vehicles 50 --duration 10 --refresh-k 10 --results /tmp/v.json
cd 1_blockchain-identity && npx hardhat run ../sandbox/options/erc-1056-uport/demos/lifecycle-history.js   # the five-event walk
python3 -m pytest -q phase2/backends/test_sqlite_lifecycle.py                                        # the hash chain and what it cannot detect
```

What moves: latencies; `evicted_live` once senders × rate × window exceeds the cache size. What must not move:
rejection verdicts; RPC call and byte counts of a resolution for a given chain state (#51 notes `readBytes` can
move by a byte with chain height).

## 10. Open items

- No Merkle proof is checked anywhere; the node is trusted (a light-client mode is design only).
- The revocation file is unanchored; the journal's head is unpublished (anchoring is the F2 plan's next step).
- The replay-cache sizing note in the docstring disagrees with the atlas's re-derivation (R9 CA-08); not resolved here.
- D16 rest, D22 rest.
