# W-25 — IDTx prototype (IdtxExecutor)

**Layer:** L5 — Ledger semantics: the contracts · **Kind:** contract
**Standard:** thesis-defined (Phase 2 focus F1): an identity-dependent transaction against the unmodified ERC-1056 registry · **Code:** `phase2/idtx/contracts/IdtxExecutor.sol` (holds `IdentityCommitments` and `IdtxExecutor`); config `1_blockchain-identity/hardhat.phase2.config.js`; tests `phase2/idtx/test/idtx.test.js`; probe `phase2/idtx/mutate_idtx.sh` · **Register rows:** none (Phase 2 principle 4: no number from this prototype is a result) · **Drawings:** none · **Atlas:** IMP-L6.3-02 · **Defects:** none logged
**Runner stages:** `idtx-tests` (`standard`, `full`) · **Author:** Nikhil Prakash (MASc, UBC ECE) · **Written:** 2026-12-12 (after-action report 52)

## 1. What it is

Most transactions ask one question: did the right key sign this? An identity-dependent transaction asks a second:
is some fact about an identity the transaction names true *at the moment it executes*? A toll gate may release a
car only if the named vehicle's current owner is the account that pre-paid; a service centre may log work only
while it holds a valid delegation from the owner; a registrar may accept a document only if its digest was
registered by the owner and has not expired. This prototype builds that second question on the ledger, reading the
identity's state from the ERC-1056 registry as it stands in the same block, and shows that an action deferred to a
later transaction is re-checked when it runs, so nothing decided earlier can be stale.

Precisely (`IdtxExecutor.sol:4–36`): an IDTx is a transaction whose admissibility or effect is a function of the
state of an identity it names, evaluated during execution from ledger state or from a proof the transaction carries.
Three dependency kinds (`enum Kind { Owner, Delegate, Commitment }`, `:154`): `Owner` holds when
`registry.identityOwner(identity) == party`; `Delegate` when `registry.validDelegate(identity, key, party)`;
`Commitment` when `IdentityCommitments.valueOf(identity, key)` is non-zero and equals `expected` (`holds`, `:210`).
Two continuations: `execute(dep, action)` in the same transaction (`:221`), and `createIntent` / `fulfil`, where a
keeper fulfils later and the predicate is re-evaluated at fulfilment (`:231`, `:241–245`). `IdentityCommitments`
(`:65–135`) is a small store the owner writes because ERC-1056 keeps attributes in events, which no contract can
read (W-14 §5 S4; register #49): `setCommitment(identity, key, commitment, until)` by the current owner, `setBy`
recorded, and `valueOf` returning zero once expired or once the setter no longer owns the identity (AR-6, `:130`).
The caller is deliberately not part of the predicate: a keeper, an insurer or a toll system may submit (AR-4).

## 2. Why it is secure

**The guarantee.** `Executed` is emitted only if the named identity's state, as the ERC-1056 registry and the
commitment store report it in the executing block, satisfies the dependency; a deferred intent is executed only if
the dependency still holds when it is fulfilled and its deadline has not passed.

**What it rests on.**

- *The registry's state is the truth (G1, G4).* `holds` reads `identityOwner` and `validDelegate` from the
  unmodified Phase 1 `EthereumDIDRegistry` through a minimal interface (`:41–52`); the guarantees of W-14 §2
  carry over, including delegate expiry on chain time.
- *No time-of-check to time-of-use gap on chain.* `fulfil` re-evaluates `holds(it.dep)` (`:245`); an ownership
  transfer, a delegate revocation or a commitment revocation between `createIntent` and `fulfil` makes fulfilment
  fail (`idtx.test.js:113–127`).
- *Commitments bound to the owner who set them (AR-6).* `valueOf` returns zero when `registry.identityOwner(identity)
  != setBy[identity][key]` (`:130`), so a buyer does not inherit the seller's registered digests (`test:85`).
- *Only the current owner writes the store.* `onlyIdentityOwner` on `setCommitment` and `revokeCommitment`
  (`:94–95`; `test:95`).
- *No reentrancy surface.* Actions are events only: no external call, no value transfer.
- *Five mutants* (`holds` always true, no re-check at fulfil, commitment validity ignored, commitment setter ignored,
  deadline ignored) are each caught by the behaviour suite (`mutate_idtx.sh`), and CI runs the probe
  (`.github/workflows/test-contracts.yml`, step "Phase 2 F1 IDTx gate mutants").

**Where the guarantee stops.**

| Boundary | What it means | Where |
|---|---|---|
| A commitment proves registration, not knowledge | the Commitment kind shows that the owner registered a digest; it shows nothing about who knows the value behind it (AR-5); W-24 is the knowledge-of-opening counterpart | `:25–29` |
| The action is an event | nothing is moved or called; a real action would add its own surface | `:221–227` |
| Anyone may create intents | the intent list can be spammed; the spammer pays the storage | `:231` |
| Delegate semantics are ERC-1056's | `validDelegate` is `validTo > block.timestamp`; W-14's boundaries (no chain id in signed ops, D52; no recovery) apply to the identity it reads | W-14 §2 |
| No number is a result | the prototype is a feasibility step; its measurement plan is F1's, not run | `:35–36`; `docs/phase2/README.md` §2 principle 4 |

## 3. Why it is needed

1. **A link between identity state and transaction effect (RQ2).** Phase 1 measured identity operations as
   transactions that *administer* an identity; nothing in it made a transaction's effect depend on an identity's
   state. The vehicle use cases (tolls, insurance, service authorisation; W-04) need exactly that.
2. **The storage choice's consequence made concrete (W-14 §5 S4; W-28).** ERC-1056 exposes no attribute getter, so
   an on-chain dependency on an attribute is impossible without a readable store; the test
   "ERC-1056 exposes no function that returns an attribute value" (`test:138`) demonstrates it, and
   `IdentityCommitments` is the minimal remedy.
3. **The deferred case (W-07).** An agent that fulfils an owner's intent later needs the chain to re-check, not the
   agent; `fulfil`'s re-evaluation is that guarantee.

## 4. Why this choice

The design follows the academic review of the F1 focus (`docs/phase2/reviews/ACADEMIC_REVIEW_F1-F3.md`, items
AR-4, AR-5, AR-6, applied 2026-10-14): the caller is excluded from the predicate so that any party may submit;
the Commitment kind is named for what it proves; a commitment stops counting when its setter no longer owns the
identity. Building on the unmodified registry, rather than forking ERC-1056 to add readable attributes, keeps
Phase 1's results of record untouched (`docs/phase2/README.md` §1) and keeps the prototype honest about what the
standard allows. The alternative with a proof instead of a plaintext dependency is W-24.

## 5. The standard build and its consequences

There is no published standard for an identity-dependent transaction. The standard build is the ordinary one: a
transaction authenticated by its sender's signature, with any identity check done off chain by the sender before
sending. What follows from that:

| # | Consequence of the standard build | Direction | Evidence or source |
|---|---|---|---|
| S1 | **The chain checks the sender, not the subject.** Whether the vehicle's owner is who the sender believes is decided off chain, from a possibly stale read. | bad for correctness under change | the TOCTOU tests exist precisely because the standard build has the gap (`test:113–135`) |
| S2 | **Delegation is invisible to the transaction.** A service centre's authority is checked by convention. | bad | `validDelegate` is a view; nothing calls it unless an executor does |
| S3 | **Attributes are unreadable on chain** (ERC-1056). A dependency on an attribute needs an indexer or a store. | bad for composability | `test:138`; W-14 §5 S4 |
| S4 | **Deferred actions trust the agent.** An agent that acts later re-checks only if it chooses to. | bad | `fulfil` moves the re-check to the chain |
| S5 | **It is cheap.** No extra reads, no extra storage. | good | the IDTx adds one or two external views and, for Commitment, a store |
| S6 | **Anyone can be a keeper only by holding the key.** A third party cannot submit on the owner's behalf without a meta-transaction scheme. | bad for automation | AR-4: the IDTx makes the caller irrelevant |

## 6. Our build against the standard

### 6.1 Kept, changed, added, omitted

| Kept / changed / added / omitted | What | Where | Buys | Costs |
|---|---|---|---|---|
| kept | the Phase 1 registry unmodified; a minimal `IERC1056` interface | `:41–52` | Phase 1 results of record untouched | the registry's boundaries carry over |
| added | `holds` with three kinds; `execute` | `:210–227` | an on-chain identity predicate; any submitter | one or two external views per execution |
| added | `createIntent` / `fulfil` with deadline and re-check | `:231–251` | no TOCTOU gap for deferred actions | intent storage; spam possible |
| added | `IdentityCommitments` with `setBy` and expiry | `:65–135` | a readable, owner-bound digest the registry cannot hold | the digest is public; no knowledge proof |
| omitted | a real action (call or transfer), meta-transactions, a measurement | — | a prototype that answers the feasibility question only | no gas figure of record |

### 6.2 Security goals, this build

| Goal | Met? | Evidence |
|---|---|---|
| G1 authenticity | met: dependency on registry state | `holds` |
| G2 non-forgeability | not applicable (no claims) | — |
| G3 replay | met for intents (`done`, deadline) | `:243–244` |
| G4 authorisation integrity | met: owner-only store; setter-bound commitments | `:94`, `:130` |
| G5, G6 | not applicable (inherit W-14) | — |
| G7 PII confidentiality | not met for the Commitment kind beyond hashing (the digest is public; AR-5) | `:25–29` |
| G8 theft resistance | partial: follows the registry's owner | — |

### 6.3 Research questions and hypotheses

| Question | What this component contributes | Rows |
|---|---|---|
| RQ2 security | a correctness property (no on-chain TOCTOU) shown by test and by mutation | 20 cases in `idtx.test.js`; 5 mutants |
| RQ1, RQ3, RQ4 | nothing measured by design (Phase 2 principle 4) | — |
| H5 | a design point for the discussion: what the substrate choice allows a transaction to depend on | `docs/phase2/focus/F1_onchain_storage_idtx/ANALYSIS.md` |

## 7. Detail

### 7.1 `holds`

```
Owner:      registry.identityOwner(d.identity) == d.party
Delegate:   registry.validDelegate(d.identity, d.key, d.party)
Commitment: v = commitments.valueOf(d.identity, d.key); v != 0 && v == d.expected
```

`:210–219`; `msg.sender` is never read.

### 7.2 `valueOf`

Returns `bytes32(0)` if `validUntil[identity][key] <= block.timestamp` or if
`registry.identityOwner(identity) != setBy[identity][key]`; otherwise `_value[identity][key]` (`:130–135`).
`setCommitment` requires a non-zero commitment and `until > block.timestamp` (`:108–109`); `revokeCommitment`
deletes all three entries (`:119`).

### 7.3 Intents

`Intent { Dependency dep; bytes32 action; uint64 deadline; address creator; bool done }` (`:166–172`);
`createIntent` requires `deadline > block.timestamp` and returns the index (`:231–239`); `fulfil(id)` requires
`!done`, `block.timestamp <= deadline`, `holds(dep)`, sets `done`, emits `IntentFulfilled` and `Executed`
(`:241–251`); an out-of-range id panics 0x32 (`:148`).

### 7.4 Test coverage

`idtx.test.js`: 20 cases in three groups: same-transaction (owner; third-party caller, AR-4; delegate with revocation
and expiry; commitment over a plaintext and over a ciphertext digest; AR-6; owner-only store), next-transaction
(fulfil; failure after transfer, after revocation, after expiry), and the storage link (no attribute getter in
ERC-1056).

## 8. Runs and reporting

| Stage | What it measures here | Result of record | Latest reproduction |
|---|---|---|---|
| `idtx-tests` (`standard`, `full`) | the 20 behaviour cases against the compiled Phase 1 registry | CI step "Phase 2 F1 IDTx prototype"; no register row by design | **not in the committed `quick` run** (`stack/runs/2026-12-12T09-09-10Z_quick/`); run `standard` to add it |
| mutation probe (CI) | `mutate_idtx.sh`: 5 mutants | each must be caught | CI step "Phase 2 F1 IDTx gate mutants"; not a runner stage |

## 9. Running it yourself, with other settings

```bash
python3 stack/run_stack.py --profile standard --only compile,idtx-tests
cd 1_blockchain-identity && npx hardhat compile && npx hardhat --config hardhat.phase2.config.js test
bash phase2/idtx/mutate_idtx.sh                                                  # 5 mutants, each must be killed
```

| Setting | Effect | Expect to move | Expect not to move |
|---|---|---|---|
| the host | — | wall time | the 20 verdicts |
| the registry artifact | `hardhat compile` in `1_blockchain-identity` must precede the tests (they load the Phase 1 artifact) | nothing once compiled | — |

No profile setting reaches this component; it has no sizes.

## 10. Open items

- Phase 2 decisions P2-D1 and D-13 (`docs/handoff/pack_2026-12-06/03_FURTHER_STEPS.md` E-3 to E-5): the build waves
  that would put an IDTx into traffic wait for the defence.
- The measurement plan of F1 (`docs/phase2/focus/F1_onchain_storage_idtx/`) has not run; this dossier quotes no gas.
- A real action, meta-transactions and intent-list bounds are out of the prototype's scope.
