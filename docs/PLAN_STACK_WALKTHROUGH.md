# Plan — The Stack Walkthrough: Running the Whole Implementation and Explaining Every Part of It

**Author:** Nikhil Prakash (MASc, UBC ECE)
**Written:** 2026-12-12, before any build work (after-action report 51). **Binds:** `docs/STYLE_AND_RIGOUR_GUIDE.md`.
**Brief (the author, 2026-12-12):** show the entire stack actually running and simulating, locally if needed; discuss
every piece of the architecture at length at every layer and algorithm, centred on a visual of *our* stack, with an
identifier that leads from each part on the visual to what is written about it; for each part: what it is, why it is
secure, why it is needed, why our choice or the standard choice, the consequences of a **standard** build (good and
bad), everything about our build with respect to the standard, security and the research questions, then more
detail, then actual runs and reporting, and the ability for someone else to run it with different settings. Plan
first; execute Phase 1; stop and come back.

## 1. What exists already, and what this plan adds

The repository already has three views of the system and one runner, none of which is what the brief asks for:

| Exists | What it is | Why it is not the walkthrough |
|---|---|---|
| `sandbox/grand/run.py all` | one runner over the Hardhat tree, the Python suites and the demos; writes `GRAND_REPORT.md` | it runs the *tests*, not the stack as a system; no simulation, no layer 5, no settings, no narrative |
| `docs/blueprints/` (24 sheets) | engineering drawings of the mechanisms, data-bound through `data.py` | drawings of parts; no running, no "standard build vs ours" argument, no runs section |
| `docs/roots/phase2/60_R6_full_stack_atlas/` | the eight-layer stack LH, L0 to L7 with a register of every implementation (`IMP-`), protocol and algorithm | a survey register across the field, not an operating manual of this implementation |
| `docs/tdp/` | specification, verification matrix, FMECA, drawings | programme-office register; no runs, no per-part narrative |

This plan adds one thing with three faces, under `stack/` (executable) and `docs/stack/` (documents):

1. **A model of our stack** (`stack/stack.yaml`): every part of the implementation as a component with an id, its
   layer, the standard it implements, its code, its tests, the producers that measure it, its result files and
   register rows, and the existing drawings and atlas rows that describe it. Nothing is copied; everything points.
2. **A runner** (`stack/run_stack.py`) that runs the stack end to end as a system, layer by layer, under a named
   settings profile, on this machine or the author's, and writes a dated run report with an environment header.
3. **A dossier per component** (`docs/stack/W-nn_*.md`) in one fixed section order (section 4), and **one map**
   (`docs/stack/STACK_MAP.svg`) generated from the model, where each component carries its id and the id leads to its
   dossier. The index (`docs/stack/README.md`) is generated from the same model.

The layer numbering is the atlas's (L1 primitives, L2 data and storage, L3 agreement, L4 economics and governance,
L5 ledger semantics and contracts, L6 identity, L7 application), so one vocabulary serves the survey and the
operating manual. Components are numbered `W-01` onward ("W" for walkthrough; the prefix collides with nothing in the
repository).

## 2. Principles that bound the work

1. **No new number by hand.** A dossier quotes a figure only with its register row (status V) or reads it from a
   result file through a committed generator. Run reports hold the figures of their run and say so; they are
   **reproductions**, compared with the results of record, and never replace them (decision ST-1, section 6).
2. **The runner does not edit the repository.** A stage that rewrites a tracked file (the nine-standard benchmark,
   the L1 report) is run, its output is compared with the committed file, the verdict (identical or moved) is written
   in the report, and the committed file is restored. `--keep-results` is the only way to leave a change behind.
3. **Settings are declared.** Every knob a stage accepts (vehicles, duration, seed, runs, k, scenario, arm) is a
   profile field with a default equal to the result of record's, so a reader can change one thing and see what moves.
4. **Standard build before our build.** Each dossier states what the *standard* implementation is and what follows
   from building the standard as written, good and bad, before it states what this repository changed and why.
   Where the repository is byte-faithful to upstream (the ERC-1056 registry), the dossier says so and the
   consequences are the standard's.
5. **Security first, then need, then choice.** The order of a dossier's main section is fixed (section 4).
6. **Generated where structured.** The map, the index, the component status table and each dossier's "runs" table
   are generated from the model and the latest committed run; the prose is written by hand and scanned by the
   stale-figure checker like every other document.
7. **Process rules unchanged.** After-action report first; commit at step boundaries; author-only commits with no
   co-author trailer and no assistant or model identifier in any tracked file; nothing under `docs/thesis/` is
   edited (the freeze); `cv2x-testbed/cav/engine.py`, the scenarios and the networks are not edited (hand-off pack
   §3.5): the runner *calls* them.

## 3. The component model (32 components)

| Id | Layer | Component | Standard it implements or approximates |
|---|---|---|---|
| W-01 | L7 | V2V message path: SUMO-style simulation, PKI and SSI layers, freshness, injected attacks | SAE J2735 BSM at 10 Hz; IEEE 1609.2-style signing (baseline) |
| W-02 | L7 | Infrastructure messaging: RSU, signal controller, TMC, verifier v3 | SAE J2735 SPaT/MAP; IEEE 1609.2 application certificates (model) |
| W-03 | L7 | CAV scenario suite: six applications on real SUMO traffic | SAE J2945/1, J2735; budgets per application (`REQUIREMENTS.md`) |
| W-04 | L7 | Lifecycle use cases (12) and lifecycle backends with parity | MOBI VID II event set |
| W-05 | L7 | Identity providers and the comparison framework (`erc1056_provider`, `mobi_vid_provider`, `lifecycle_backends`) | thesis-defined provider interface |
| W-06 | L7 | Baselines: IEEE 1609.2-style PKI and the centralised registry | IEEE 1609.2 / X.509; a plain database |
| W-07 | L7 | The Steward: agent-wrapped identity (policy, kernel, leakage audit, delegation) | thesis-defined |
| W-08 | L7 | Freshness-k: state re-check policy, replay cache, message freshness window | thesis-defined; bounds revocation lag |
| W-09 | L6 | DID resolver: did:ethr, did:nft, did:key, did:mobi; external W3C DID test suite | W3C DID Core v1.0; did:ethr method spec |
| W-10 | L6 | Verifiable credentials: issuer, holder, seven-stage verifier, revocation registry, ten schemas | W3C VC Data Model v2.0; Data Integrity; SD-JWT-style disclosure |
| W-11 | L6 | MOBI VID I birth certificate and VID II lifecycle events (Python layer; AES-256-GCM VIN cipher) | MOBI VID I and II |
| W-12 | L6 | W3C compliance checker (executable, 44 checks) | W3C DID Core v1.0, VC DM v2.0 |
| W-13 | L6 | ZK-VIN: the circuit, Groth16 setup, `zkid` sigma protocols | Groth16; Poseidon; thesis-defined statement |
| W-14 | L5 | ERC-1056 registry (`EthereumDIDRegistry`, upstream-faithful) and the vehicle profile (`CVINVehicleDIDRegistry`) | ERC-1056 / DIF ethr-did-registry |
| W-15 | L5 | CVIN-Combined hybrid (`CVINCombinedIdentity`) | ERC-1056 identity + ERC-735 claims, thesis-defined |
| W-16 | L5 | ERC-721 vehicle NFT (`CVINVehicleNFT`, thin and monolithic variants) | ERC-721 |
| W-17 | L5 | ERC-725 proxy account (`CVIN_DID_ERC725`) | ERC-725 (2018 proxy form) |
| W-18 | L5 | ERC-725 X/Y account (`CVINVehicleERC725XY`) | ERC-725X executor + ERC-725Y data store |
| W-19 | L5 | ERC-735 claim holder (`CVINVehicleClaimHolder`) | ERC-735 |
| W-20 | L5 | ERC-1155 soulbound credential (`CVINVehicleCredential1155`) | ERC-1155 |
| W-21 | L5 | ERC-4337 vehicle account and minimal EntryPoint | ERC-4337 (representative EntryPoint) |
| W-22 | L5 | LSP8 identifiable digital asset (`CVINVehicleLSP8`) | LUKSO LSP8 (representative) |
| W-23 | L5 | MOBI VID registries V1 and V2 (`attestEvent` with ecrecover, found-and-fixed) and the ERC-1056 copy | MOBI VID I/II on chain |
| W-24 | L5 | ZkVinGate and the generated Groth16 verifier | Groth16 on-chain verification; IDTx admission |
| W-25 | L5 | IDTx prototype: `IdtxExecutor`, identity commitments (Phase 2 F1) | thesis-defined identity-dependent transaction |
| W-26 | L1 | Cryptographic primitives and their libraries: secp256k1 ECDSA, keccak-256, EIP-191, P-256, AES-GCM, Poseidon | SEC 2, EIP-191, FIPS 186, NIST SP 800-38D |
| W-27 | L3–L5 | Chain and execution environment: Hardhat network, EVM `cancun`, solc 0.8.24, gas schedule, block gas limit; Besu as designed | Ethereum yellow paper; EIP-1559 fee market (not modelled) |
| W-28 | L2 | Authenticated data and storage: the event log and `changed` list, mappings, the bounded replay cache, the revocation registry | Ethereum receipts and logs; thesis-defined caches |
| W-29 | cross | Gas benchmark and metrics harness (nine-standard table, 18-operation catalogue, scaling, pseudonym pool) | thesis-defined measurement method |
| W-30 | cross | Security harness (54 cells) and the threat model | thesis-defined; Dolev–Yao adversary |
| W-31 | cross | Grand sandbox: manifests, adapters, L1 mechanisms, demos | thesis-defined |
| W-32 | cross | Reproducibility machinery: run stamps, the determinism seed, registers, guards, CI | thesis-defined |

The model holds, per component, the fields listed in section 1 item 1. The map draws L7 at the top and L1 at the
bottom, the cross-cutting components as a column at the right, and each box carries its id.

## 4. The dossier: one fixed section order

Every `docs/stack/W-nn_*.md` has these sections, in this order, with these titles. A section that does not apply
says so in one line rather than being dropped.

1. **What it is.** One paragraph a reader outside the field can follow, then the precise statement.
2. **Why it is secure.** The guarantee, what it rests on (the primitive, the ledger property, the check), and where
   the guarantee stops. Threat-model goals (G1 to G8) and adversaries (A1 to A4) named.
3. **Why it is needed.** The requirement in the vehicle setting that this part meets, and what breaks without it.
4. **Why this choice.** Why the standard was chosen, or why the thesis defined its own; the alternatives considered.
5. **The standard build and its consequences.** What a build that follows the standard as written does, and what
   follows from that, good and bad, each consequence as a row: consequence, direction, evidence or source.
6. **Our build against the standard.** What this repository keeps, changes, adds or omits, with the file and line,
   and what each departure buys and costs. Security and research-question relevance (RQ1 to RQ4, H1 to H5) stated.
7. **Detail.** Algorithms, data structures, digests, state, gas-relevant layout; drawings (`BP-`), atlas rows
   (`IMP-`, `SCF-`), defects (`D-`) cross-referenced.
8. **Runs and reporting.** Which runner stages exercise it, what they measure, the results of record (register
   rows), and the latest committed reproduction's verdict against them. The table is generated.
9. **Running it yourself, with other settings.** The commands, the profile fields that apply, what each changes,
   and what a reader should expect to move and not to move.
10. **Open items.** Decisions pending, defects open, caveats carried.

## 5. Phases

| Phase | Deliverable | Gate | Session |
|---|---|---|---|
| **0** | This plan; after-action report 51 opened | both committed before any build file | 2026-12-12 (done) |
| **1** | `stack/stack.yaml` (32 components); `stack/make_stack_map.py` → `docs/stack/STACK_MAP.svg` and `docs/stack/README.md` with `--check`; `stack/run_stack.py` with profiles `quick` and `standard`; one committed `quick` run under `stack/runs/`; `docs/stack/TEMPLATE.md`; the exemplar dossier **W-14** (ERC-1056); the map check added to `tools/prepush_check.sh` and CI; the run-report folder added to the stale-figure checker's history globs | runner exits 0 on `quick` here; `--check` clean; `tools/prepush_check.sh` clean; Hardhat tree and Python suites still green | 2026-12-12 (this session; stop after) |
| **2** | Dossiers for the ledger layer, W-15 to W-25, and the substrate, W-26 to W-28 | each dossier has all ten sections; every number carries a row; stale-figure check clean | next |
| **3** | Dossiers for the identity layer, W-09 to W-13 | same | next + 1 |
| **4** | Dossiers for the application layer, W-01 to W-08; profile `sweep` (vehicles, duration, k, scenario arms) and the sweep report | same; a sweep run committed | next + 2 |
| **5** | Dossiers W-29 to W-32; the map gains an instrument strip (one measured headline per component, read through `docs/blueprints/data.py`); each dossier's section 8 table generated from the model and the latest run | generator `--check` for the dossier tables | next + 3 |
| **6** | The `full` profile (grand runner, CAV arms, layer 5 bench) run on a clean tree; the walkthrough built as linked pages (as `docs/handoff/pack_2026-12-06/build_pages.py` does) and published privately; a local-run guide tried on a second machine; review against the rigour guide | run exits 0; pages built from the Markdown of record; review findings logged | next + 4 |

Phases 2 to 4 can run in any order; each is one session. Phase 5 needs 2 to 4. Phase 6 is last.

## 6. Decisions for the author (defaults in bold)

| Id | Question | Default |
|---|---|---|
| ST-1 | Do runner reports ever become results of record? | **No.** They are reproductions with their own environment header, compared with the record. A reproduction that disagrees is a finding for the defect log, not a replacement. |
| ST-2 | Where do the dossiers live, given the thesis freeze? | **`docs/stack/` in this repository.** They are documentation of the implementation, not thesis text; the hub imports what it wants. |
| ST-3 | Is the walkthrough published as a page? | **Yes, privately, at Phase 6**, like the hand-off pack. |
| ST-4 | Does the map use the atlas's layer numbers or the blueprints' ladder? | **The atlas's L1 to L7.** The blueprints' BP-001 ladder is cross-referenced, not replaced. |
| ST-5 | The level of detail in section 7 of each dossier | **As deep as the code goes**: every digest, every state variable, every check, with the line. The author asked for length. |

## 7. What this plan does not do

No contract, script, test or result file is changed. No register row is added (the runner re-executes existing
producers and compares). No SUMO network or scenario is edited. No Sepolia. Nothing under `docs/thesis/`.

## 8. Revisions

- 2026-12-12, Rev A: initial issue, after-action report 51.
