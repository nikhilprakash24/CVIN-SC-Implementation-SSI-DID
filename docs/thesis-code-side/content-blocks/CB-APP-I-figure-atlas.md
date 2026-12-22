---
id: CB-APP-I-figure-atlas
kind: appendix
extends: App. A; every chapter's figure list
sources: [docs/blueprints/INTEGRATION.md, docs/visual/FIGURES.md, docs/phase2/focus/FIGURES.md, docs/idtx_core/FIGURES*.md, docs/roots/phase2/figures/FIGURES_INDEX_v0-2.md, docs/figures/x_series/README.md, docs/tdp/README.md]
status: drafted
generated_by: tools/thesis_code_side/make_figure_appendix.py
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 1
---

# Appendix I — Figure atlas: every committed visual, where it comes from and where it goes

Generated from the tree; do not edit. One row per visual committed under `docs/`, grouped by the family that produces it,
with the generator that draws it, the manifest that captions it, the chapter the family's own integration notes send it to,
and whether a chapter may cite it. Titles are taken from the family's manifest where one names the file; numbers in
captions stay in the manifests, which carry their own register rows. The rule of §3.2 applies to figures as to tables:
a chapter cites a figure only if every value drawn in it is a register row of status V or a result file of record.

**191 visuals in 14 families.** Visual-trace figures illustrate one seed and are not evidence; X-series items are
exploratory and not citable until promoted; everything else is generated from results of record and guarded by a `--check`.

## I.0 Families

| Family | Items | Generator | Chapter home | May a chapter cite it? |
|---|---:|---|---|---|
| BP Blueprint set (author-directed) | 45 | `docs/blueprints/make_blueprints.py (SVG), render_png.js (PNG)` | Ch. 1 (BP-001); Ch. 3 (BP-401, 104, 106, 102); Ch. 4 (BP-101, 103, 105, 201–205, 601); Ch. 5 (BP-501–503, 403); Ch. 6 (BP-402, 302, 304); appendix: full set | citable: every value read from the results of record; `make_blueprints.py --check` in CI |
| DWG Technical data package drawings | 7 | `docs/tdp/make_blueprints.py` | Ch. 4 (general arrangement, substrate assembly, verification engine, freshness governor, evidence line); Ch. 3 (threat envelope); Ch. 4 §4.7 (ZK-VIN gate and Steward) | citable: generated from code; `make_blueprints.py --check` in prepush |
| FOCUS Phase 2 focus figures | 4 | `docs/phase2/focus/make_focus_figures.py` | Ch. 5 §5.2.3 (state vs lifetime gas), §5.7 (read cost vs history), §5.3 (lifecycle parity) | citable: register rows named in the manifest; `--check` in prepush |
| CAV CAV scenario suite figures | 2 | `docs/cav-scenarios/make_atlas.py` | Ch. 5 §5.4.4 (headroom by scenario; C4 preemption arms) | citable: drawn from `cv2x-testbed/cav/results`; atlas `--check` in prepush |
| PRES Presentation figures | 8 | `docs/presentation/make_presentation.py` | Ch. 5 (create gas, lifetime, V2V latency, freshness-k, I1 per run, I3 bound); Ch. 3 (register); defence | citable: from the results of record; `--check` in prepush |
| DASH Dashboards and review figures | 15 | `docs/figures/make_dashboard_data.py, make_verification_figure.py, make_review_figures.py, make_result_cards.py` | Appendix A (verification dashboard); internal review record | dashboards citable (register-driven); review figures descriptive |
| IDTX IDTx / identity-function-set figures | 17 | `docs/idtx_core/figures/make_idtx_figures.py, make_p2…p6_figures.py` | Ch. 2 §2.7 (taxonomy, primitive stack); Ch. 6 §6.5 (gates, cost vs coverage, compound scenarios) | citable where the manifest names a register row; taxonomy figures are conceptual |
| ROOTS2 Roots thread, phase 2 | 18 | `docs/roots/phase2/figures/make_phase2_figures_v0-2.py` | Ch. 2 (full-stack atlas, secured-by chains); Ch. 6 §6.9 (measured vs designed, coverage matrix, V2X bottleneck, revocation tail) | v0-2 files current; un-suffixed files are the v0-1 history |
| ROOTS1 Roots thread, phase 1 (R3 breaking points) | 6 | `see `docs/roots/phase1/README.md`` | Ch. 2 §2.4 (stack requirements, breaking-point heatmap, trilemma, HAA-1 trust boundary, three flows) | conceptual; cite the R3 document, not a number |
| VIS Visual traces: road frames, contact matrices, attack board, replay | 43 | `cv2x-testbed/sumo/viz/thesis_figures.py, sumo_views.py` | Ch. 4 §4.4.2 (message path, V-1 to V-4); Ch. 5 §5.4 (V-5 to V-16) | illustrative: one seed from a named trace; the evidence is the 30-run statistics (#27, #44–#48). Captions say so. |
| ILL Illustrations and poster | 6 | `docs/visual/illustrations/make_diagrams.py; docs/visual/poster/build_poster.py` | Ch. 4 (message path, rotation vs DID, verification paths); defence poster | conceptual diagrams; the poster quotes register rows |
| DECK Defence deck renders | 12 | `docs/visual/deck/build_deck.js` | defence (`CB-TALK-1`) | renders of slides; not cited in chapters |
| X X-series (exploratory, Claude-initiated) | 7 | `docs/figures/x_series/make_x_series.py` | none until promoted | **not citable** in a chapter until the author promotes an item into an author-directed series |
| TCS Implementation-side draft figures | 1 | `tools/thesis_code_side/make_decision_matrix.py` | Ch. 6 §6.2 (`CB-06-ALT-1`) | citable: cells read from the security matrix and register |

⟦AUTHOR: which families enter the thesis volume at full size (default: blueprints BP-000 first, as `INTEGRATION.md` says),
which are cited by reference only, and whether any X-series item is promoted.⟧

## I.BP Blueprint set (author-directed)

Generator: `docs/blueprints/make_blueprints.py (SVG), render_png.js (PNG)`. Chapter home: Ch. 1 (BP-001); Ch. 3 (BP-401, 104, 106, 102); Ch. 4 (BP-101, 103, 105, 201–205, 601); Ch. 5 (BP-501–503, 403); Ch. 6 (BP-402, 302, 304); appendix: full set. Citable: every value read from the results of record; `make_blueprints.py --check` in CI. Per `docs/blueprints/INTEGRATION.md`. Sheets carry a programme-style title block that is the thesis's own.

Caption source: `docs/blueprints/PLAN_1_BLUEPRINT_PROGRAMME.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/blueprints/sheets/BP-000` | svg | Drawing index, legend and how to read a sheet |
| `docs/blueprints/sheets/BP-001` | svg | General arrangement — the layer ladder, inboard profile |
| `docs/blueprints/sheets/BP-100` | svg | Primitive and function atlas |
| `docs/blueprints/sheets/BP-101` | svg | Cryptographic primitive library — parts list |
| `docs/blueprints/sheets/BP-102` | svg | EVM primitives and the gas schedule the registries pay |
| `docs/blueprints/sheets/BP-103` | svg | ERC-1056 registry — section through the engine |
| `docs/blueprints/sheets/BP-104` | svg | The basic digital-ID set — IMinimalSSI F1–F12 and the catalogue ops |
| `docs/blueprints/sheets/BP-105` | svg | CVIN-Combined hybrid — section through the thesis's own engine |
| `docs/blueprints/sheets/BP-106` | svg | Nine substrates — comparative sections, state model and create gas |
| `docs/blueprints/sheets/BP-107` | svg | ERC-721 vehicle NFT — section |
| `docs/blueprints/sheets/BP-108` | svg | ERC-725 basic proxy — section |
| `docs/blueprints/sheets/BP-109` | svg | ERC-725 X+Y smart account — section |
| `docs/blueprints/sheets/BP-110` | svg | ERC-735 claim holder — section |
| `docs/blueprints/sheets/BP-111` | svg | ERC-1155 soulbound credentials — section |
| `docs/blueprints/sheets/BP-112` | svg | ERC-4337 account + minimal EntryPoint — section |
| `docs/blueprints/sheets/BP-113` | svg | LSP8 identifiable asset (minimal) — section |
| `docs/blueprints/sheets/BP-201` | svg | DID resolution assembly — did:ethr event walk to DID document |
| `docs/blueprints/sheets/BP-202` | svg | Verifiable credential — structure and the six-stage verify pipeline |
| `docs/blueprints/sheets/BP-203` | svg | Selective disclosure and presentation — challenge and domain binding |
| `docs/blueprints/sheets/BP-204` | svg | MOBI VID I birth certificate — VIN privacy data flow |
| `docs/blueprints/sheets/BP-205` | svg | MOBI VID II lifecycle event and on-chain attestation (found-and-fixed) |
| `docs/blueprints/sheets/BP-301` | svg | Sequence — vehicle birth registration |
| `docs/blueprints/sheets/BP-302` | svg | Sequence — V2V BSM verification at 10 Hz with freshness-k cache |
| `docs/blueprints/sheets/BP-303` | svg | Sequence — ownership transfer and key rotation |
| `docs/blueprints/sheets/BP-304` | svg | State machine — vehicle identity over its life (17 events, roles) |
| `docs/blueprints/sheets/BP-305` | svg | Sequence — regular maintenance (use case 2) |
| `docs/blueprints/sheets/BP-306` | svg | Sequence — insurance claim after an accident (use case 4) |
| `docs/blueprints/sheets/BP-307` | svg | Sequence — manufacturer recall across a fleet (use case 5) |
| `docs/blueprints/sheets/BP-308` | svg | Sequence — cross-border import with presentation (use case 6) |
| `docs/blueprints/sheets/BP-309` | svg | Sequence — fleet management (use case 7) |
| `docs/blueprints/sheets/BP-310` | svg | Sequence — emissions testing and registration renewal (use case 8) |
| `docs/blueprints/sheets/BP-311` | svg | Sequence — theft and recovery (use case 9) |
| `docs/blueprints/sheets/BP-312` | svg | Sequence — autonomous-vehicle data sharing (use case 10) |
| `docs/blueprints/sheets/BP-313` | svg | Sequence — dealership trade-in and certified resale (use case 11) |
| `docs/blueprints/sheets/BP-314` | svg | Sequence — end-of-life decommission (use case 12) |
| `docs/blueprints/sheets/BP-401` | svg | Threat model — adversaries, trust bulkheads, security goals |
| `docs/blueprints/sheets/BP-402` | svg | Security-guarantee inheritance — what the ledger gives, what the application adds |
| `docs/blueprints/sheets/BP-403` | svg | Attack matrix — 54 cells, 43/43 applicable defended |
| `docs/blueprints/sheets/BP-501` | svg | Gas ladder — create-identity cost across the ten substrates |
| `docs/blueprints/sheets/BP-502` | svg | Latency budget — J2945/1 100 ms, P*(f), the freshness-k curve |
| `docs/blueprints/sheets/BP-503` | svg | CAV scenario instruments — headroom and verdicts |
| `docs/blueprints/sheets/BP-601` | svg | Deployment and test harness — the shipyard |
| `docs/blueprints/sheets/BP-701` | svg | Consensus and finality — deck L2 |
| `docs/blueprints/sheets/BP-702` | svg | Network and people — deck L1 |
| `docs/blueprints/sheets/BP-703` | svg | Compute, keys and energy — deck L0 |

## I.DWG Technical data package drawings

Generator: `docs/tdp/make_blueprints.py`. Chapter home: Ch. 4 (general arrangement, substrate assembly, verification engine, freshness governor, evidence line); Ch. 3 (threat envelope); Ch. 4 §4.7 (ZK-VIN gate and Steward). Citable: generated from code; `make_blueprints.py --check` in prepush.

Caption source: `docs/tdp/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/tdp/drawings/DWG-001` | svg | SIDE ELEVATION — the seven planes of the testbed, Phase 1 code per plane; a plane depends  |
| `docs/tdp/drawings/DWG-002` | svg | EXPLODED VIEW — ten substrate cylinders between the JS adapter manifold (benchmarks) and t |
| `docs/tdp/drawings/DWG-003` | svg | PROCESS FLOW — the message verification engine: eight stations in series; every rejection  |
| `docs/tdp/drawings/DWG-004` | svg | MECHANISM — the freshness governor: a per-sender message counter that forces a chain re-ch |
| `docs/tdp/drawings/DWG-005` | svg | PROCESS LINE — how a number travels from a producer to a document, and the inspection stat |
| `docs/tdp/drawings/DWG-006` | svg | ENVELOPE — adversaries A1-A4 against goals G1-G8 (docs/THREAT_MODEL.md), the lens that tes |
| `docs/tdp/drawings/DWG-007` | svg | PROCESS FLOW — layer 5: a vehicle proves a VIN predicate without the VIN (ZK-VIN) and a bo |

## I.FOCUS Phase 2 focus figures

Generator: `docs/phase2/focus/make_focus_figures.py`. Chapter home: Ch. 5 §5.2.3 (state vs lifetime gas), §5.7 (read cost vs history), §5.3 (lifecycle parity). Citable: register rows named in the manifest; `--check` in prepush.

Caption source: `docs/phase2/focus/FIGURES.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/phase2/focus/figures/f1_read_cost_vs_history` | svg | F1-2 Read cost against history |
| `docs/phase2/focus/figures/f1_state_vs_gas` | svg | F1-1 State written and lifetime gas |
| `docs/phase2/focus/figures/f2_lifecycle_parity` | svg | F2-1 Lifecycle operations, centralized vs on chain |
| `docs/phase2/focus/figures/f3_write_paths` | svg | F3-1 Direct and relayed writes |

## I.CAV CAV scenario suite figures

Generator: `docs/cav-scenarios/make_atlas.py`. Chapter home: Ch. 5 §5.4.4 (headroom by scenario; C4 preemption arms). Citable: drawn from `cv2x-testbed/cav/results`; atlas `--check` in prepush.

Caption source: `docs/cav-scenarios/CAV_SCENARIO_ATLAS.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/cav-scenarios/figures/c4_preemption_arms` | svg | Preemption arms |
| `docs/cav-scenarios/figures/headroom_by_scenario` | svg | Headroom by scenario |

## I.PRES Presentation figures

Generator: `docs/presentation/make_presentation.py`. Chapter home: Ch. 5 (create gas, lifetime, V2V latency, freshness-k, I1 per run, I3 bound); Ch. 3 (register); defence. Citable: from the results of record; `--check` in prepush.

Caption source: `docs/presentation/make_presentation.py`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/presentation/figures/f1_create_gas` | png | Create-identity gas, sorted |
| `docs/presentation/figures/f2_lifetime` | png | Lifetime cost ranking with its sensitivity band |
| `docs/presentation/figures/f3_v2v_latency` | png | Verification latency with confidence intervals |
| `docs/presentation/figures/f4_freshness_k` | png | Verify cost falls steeply from k = 1 to k = 5; the one-call probe cuts the k = 1 cost |
| `docs/presentation/figures/f5_i1_per_run` | png | I1 per run: the hardened SPaT path sits about 10 % above the BSM path in every run |
| `docs/presentation/figures/f6_i3_bound` | png | I3: per-run maxima never exceed the pre-registered bound k − 1; it is reached in the worst |
| `docs/presentation/figures/f7_register` | png | The claim register over WM-1 and its audit: five new verified rows (infrastructure), one r |
| `docs/presentation/figures/f8_review` | png | What the adversarial review found, by reviewer and severity |

## I.DASH Dashboards and review figures

Generator: `docs/figures/make_dashboard_data.py, make_verification_figure.py, make_review_figures.py, make_result_cards.py`. Chapter home: Appendix A (verification dashboard); internal review record. Dashboards citable (register-driven); review figures descriptive.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/figures/contribution_record` | html | contribution record (from the file name) |
| `docs/figures/master_atlas` | html | master atlas (from the file name) |
| `docs/figures/result_cards` | html | result cards (from the file name) |
| `docs/figures/results_dashboard` | html | results dashboard (from the file name) |
| `docs/figures/review_architecture` | png | review architecture (from the file name) |
| `docs/figures/review_criteria_matrix` | png | review criteria matrix (from the file name) |
| `docs/figures/review_roadmap_timeline` | png | review roadmap timeline (from the file name) |
| `docs/figures/verification_dashboard` | html, png, svg | verification dashboard (from the file name) |
| `docs/figures/x_series/X-01_operation_gas_heatmap` | png | X 01 operation gas heatmap (from the file name) |
| `docs/figures/x_series/X-02_fleet_amortisation` | png | X 02 fleet amortisation (from the file name) |
| `docs/figures/x_series/X-03_rank_reversal_create_vs_lifetime` | png | X 03 rank reversal create vs lifetime (from the file name) |
| `docs/figures/x_series/X-04_security_cost_frontier` | png | X 04 security cost frontier (from the file name) |
| `docs/figures/x_series/X-05_freshness_tradeoff` | png | X 05 freshness tradeoff (from the file name) |
| `docs/figures/x_series/X-06_read_path_calls_vs_latency` | png | X 06 read path calls vs latency (from the file name) |
| `docs/figures/x_series/X-07_state_vs_history` | png | X 07 state vs history (from the file name) |

## I.IDTX IDTx / identity-function-set figures

Generator: `docs/idtx_core/figures/make_idtx_figures.py, make_p2…p6_figures.py`. Chapter home: Ch. 2 §2.7 (taxonomy, primitive stack); Ch. 6 §6.5 (gates, cost vs coverage, compound scenarios). Citable where the manifest names a register row; taxonomy figures are conceptual.

Caption source: `docs/idtx_core/FIGURES.md`, `docs/idtx_core/figures/FIGURES_P2.md`, `docs/idtx_core/figures/FIGURES_P4.md`, `docs/idtx_core/figures/FIGURES_P5.md`, `docs/idtx_core/figures/FIGURES_P6.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/idtx_core/figures/p1_1_lifecycle_ring` | svg | Lifecycle ring |
| `docs/idtx_core/figures/p1_2_primitive_stack` | svg | Primitive stack |
| `docs/idtx_core/figures/p1_3_three_axis_taxonomy` | svg | IDTx three-axis taxonomy |
| `docs/idtx_core/figures/p1_4_three_worlds` | svg | Same decision, three worlds |
| `docs/idtx_core/figures/p1_5_inventory_funnel` | svg | Inventory funnel |
| `docs/idtx_core/figures/p1_6_minimal_to_full` | svg | Minimal set to full SSI |
| `docs/idtx_core/figures/p2_1_function_system_heatmap` | svg | Function x system heat map |
| `docs/idtx_core/figures/p2_2_tradeoff_profile` | svg | Trade-off profile |
| `docs/idtx_core/figures/p4_1_agent_idtx_taxonomy` | svg | Agent-IDTx classes on the taxonomy |
| `docs/idtx_core/figures/p4_2_ac3_ordering_race` | svg | AC3 revoke-agent-mid-task ordering race |
| `docs/idtx_core/figures/p4_3_two_objects` | svg | Two objects: alignment vs mechanism performance |
| `docs/idtx_core/figures/p5_1_cost_vs_coverage` | svg | Cost vs coverage scatter |
| `docs/idtx_core/figures/p5_2_footprint_vs_read` | svg | Footprint vs read-path tradeoff |
| `docs/idtx_core/figures/p5_3_cost_ranking` | svg | Lifetime-gas cost ranking |
| `docs/idtx_core/figures/p6_1_single_idtx_atoms` | svg | The six single-IDTx atoms on the taxonomy |
| `docs/idtx_core/figures/p6_2_c3_split_brain_platoon` | svg | C3 split-brain platoon: non-uniform revocation-visibility |
| `docs/idtx_core/figures/p6_3_compound_scenario_map` | svg | The compound scenario map (7 compounds) |

## I.ROOTS2 Roots thread, phase 2

Generator: `docs/roots/phase2/figures/make_phase2_figures_v0-2.py`. Chapter home: Ch. 2 (full-stack atlas, secured-by chains); Ch. 6 §6.9 (measured vs designed, coverage matrix, V2X bottleneck, revocation tail). V0-2 files current; un-suffixed files are the v0-1 history. Figures FIG-R15 and FIG-R16 take every number from `r7_calc_v0-2.py`.

Caption source: `docs/roots/phase2/figures/FIGURES_INDEX_v0-2.md`, `docs/roots/phase2/figures/FIGURES_INDEX.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/roots/phase2/figures/FIG-R10_reverse_anchor_categories` | svg | Reverse-anchor categories: where each RV category starts and which layers its rows anchor  |
| `docs/roots/phase2/figures/FIG-R10_reverse_anchor_categories_v0-2` | svg | Reverse-anchor categories: where each RV category starts and which layers its rows anchor  |
| `docs/roots/phase2/figures/FIG-R11_coverage_matrix` | svg | Coverage matrix: 19 RV categories × 22 measurement dimensions |
| `docs/roots/phase2/figures/FIG-R11_coverage_matrix_v0-2` | svg | Coverage matrix: 19 RV categories × 22 measurement dimensions (four-state, PN-27) |
| `docs/roots/phase2/figures/FIG-R12_anchor_chain_revocation_v0-2` | svg | Lead anchor chain: revokeCredential and the revocation window W |
| `docs/roots/phase2/figures/FIG-R12_anchor_chain_vc_endorsement` | svg | Anchor chain (a): VC endorsement — licence class upgrade (class 7 → class 5) |
| `docs/roots/phase2/figures/FIG-R13_new_breaking_points_heatmap` | svg | New breaking points by sub-layer × attack class (extends Phase 1 FIG-R2) |
| `docs/roots/phase2/figures/FIG-R13_new_breaking_points_heatmap_v0-2` | svg | New breaking points by sub-layer × attack class (extends Phase 1 FIG-R2) |
| `docs/roots/phase2/figures/FIG-R14_phase1_phase2_map` | svg | Phase 1 to Phase 2 map: documents, directions and tag ownership |
| `docs/roots/phase2/figures/FIG-R14_phase1_phase2_map_v0-2` | svg | Phase 1 to Phase 2 map: documents, directions and tag ownership (all R1–R9 issued) |
| `docs/roots/phase2/figures/FIG-R15_v2x_bottleneck_v0-2` | svg | V2X safety-message path: verification load vs neighbours — hardware and airtime bind befor |
| `docs/roots/phase2/figures/FIG-R16_revocation_tail_v0-2` | svg | Revocation latency W with intermittent RSU backhaul: mean vs tail quantiles |
| `docs/roots/phase2/figures/FIG-R7_full_stack_atlas` | svg | Full-stack atlas: LH + L0.1–L7.3 with key IMP/PRO/ALG/HW/SCF items |
| `docs/roots/phase2/figures/FIG-R7_full_stack_atlas_v0-2` | svg | Full-stack atlas: LH + L0.1–L7.3 with key IMP/PRO/ALG/HW/SCF items |
| `docs/roots/phase2/figures/FIG-R8_measured_vs_designed` | svg | Measured vs designed — the honesty map, one row per sub-layer |
| `docs/roots/phase2/figures/FIG-R8_measured_vs_designed_v0-2` | svg | Measured vs designed — the honesty map, one row per sub-layer |
| `docs/roots/phase2/figures/FIG-R9_secured_by_chains` | svg | Secured-by chains: four vertical traces from function or message to silicon |
| `docs/roots/phase2/figures/FIG-R9_secured_by_chains_v0-2` | svg | Secured-by chains: four vertical traces from function or message to silicon |

## I.ROOTS1 Roots thread, phase 1 (R3 breaking points)

Generator: `see `docs/roots/phase1/README.md``. Chapter home: Ch. 2 §2.4 (stack requirements, breaking-point heatmap, trilemma, HAA-1 trust boundary, three flows). Conceptual; cite the R3 document, not a number.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R1_stack_requirements` | svg | The eight-layer stack with the I2I and identity requirements (R3 Part I) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R2_breaking_point_heatmap` | svg | Breaking-point heat-map: layers × attack classes (R3 Part II) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R3_trilemma_solutions` | svg | The trilemma as a cost surface, with the programme's solutions placed (R3 Part III) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R4_HAA1_trust_boundary` | svg | HAA-1 hybrid anchored architecture with the trust boundaries drawn (R3 Part III, P3 §2) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R5_three_flows` | svg | Three identity flows traced down the stack (R3 Part IV) |
| `docs/roots/phase1/30_R3_stack_breaking_points/figures/FIG-R6_secured_by_graph` | svg | Who secures whom: the dependency graph from an I2I transaction down to the roots (R3 Part  |

## I.VIS Visual traces: road frames, contact matrices, attack board, replay

Generator: `cv2x-testbed/sumo/viz/thesis_figures.py, sumo_views.py`. Chapter home: Ch. 4 §4.4.2 (message path, V-1 to V-4); Ch. 5 §5.4 (V-5 to V-16). Illustrative: one seed from a named trace; the evidence is the 30-run statistics (#27, #44–#48). Captions say so..

Caption source: `docs/visual/FIGURES.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/figures/packet_anatomy/F7_packet_anatomy` | png, svg | One message, anatomised |
| `docs/visual/figures/pairs/pair_t010` | png | pair t010 (from the file name) |
| `docs/visual/figures/pairs/pair_t020` | png | pair t020 (from the file name) |
| `docs/visual/figures/pairs/pair_t030` | png | SUMO beside the identity layer |
| `docs/visual/figures/pairs/pair_t040` | png | pair t040 (from the file name) |
| `docs/visual/figures/replay/replay_rogue_t12` | png | replay rogue t12 (from the file name) |
| `docs/visual/figures/replay/replay_sim_median_end` | png | replay sim median end (from the file name) |
| `docs/visual/figures/replay/replay_sumo_t45` | png | replay sumo t45 (from the file name) |
| `docs/visual/figures/replay/replay_viewer_t15` | png | replay viewer t15 (from the file name) |
| `docs/visual/figures/sim_50v_20s_seed1/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sim_50v_20s_seed1/F5_cold_warm_hist` | png | Cold vs warm |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t000` | png, svg | The road at t = 0 s |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t010` | png, svg | F1 road frame t010 (from the file name) |
| `docs/visual/figures/sim_50v_20s_seed6/F1_road_frame_t015` | png, svg | The road at t = 15 s |
| `docs/visual/figures/sim_50v_20s_seed6/F2_contact_matrix_veh_045` | png, svg | Verify once, check every message |
| `docs/visual/figures/sim_50v_20s_seed6/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sim_50v_20s_seed6/F4_attack_board` | png, svg | Attack board |
| `docs/visual/figures/sim_50v_20s_seed6/F5_cold_warm_hist` | png, svg | Cold vs warm |
| `docs/visual/figures/sim_50v_20s_seed6/F6_safety_events` | png, svg | Safety messages ride the verified path |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_replay/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_tamper/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F1_road_frame_t012` | png | The rogue on the road |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F2_contact_matrix_veh_035` | png | A receiver hit by the rogue |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F8_cold_stages` | png | Where cold latency goes |
| `docs/visual/figures/sim_50v_20s_seed6_rogue_uncredentialed/F9_rejections` | png | Rejected, and why |
| `docs/visual/figures/sumo_coldmap/coldmap_sumo_traci_60s` | png | Where trust is paid for |
| `docs/visual/figures/sumo_contact_sheet` | png | sumo contact sheet (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F1_road_frame_t015` | png | The road at t = 15 s |
| `docs/visual/figures/sumo_traci_60s/F1_road_frame_t045` | png | F1 road frame t045 (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F2_contact_matrix_highway_flow_trucks.0` | png | F2 contact matrix highway flow trucks.0 (from the file name) |
| `docs/visual/figures/sumo_traci_60s/F3_latency_strip` | png | Every verification against the budget |
| `docs/visual/figures/sumo_traci_60s/F4_attack_board` | png | Attack board |
| `docs/visual/figures/sumo_traci_60s/F5_cold_warm_hist` | png | Cold vs warm |
| `docs/visual/figures/sumo_traci_60s/F6_safety_events` | png | Safety messages ride the verified path |
| `docs/visual/sumo_frames/frame_00000` | png | frame 00000 (from the file name) |
| `docs/visual/sumo_frames/frame_00050` | png | frame 00050 (from the file name) |
| `docs/visual/sumo_frames/frame_00100` | png | frame 00100 (from the file name) |
| `docs/visual/sumo_frames/frame_00150` | png | frame 00150 (from the file name) |
| `docs/visual/sumo_frames/frame_00200` | png | frame 00200 (from the file name) |
| `docs/visual/sumo_frames/frame_00250` | png | frame 00250 (from the file name) |
| `docs/visual/sumo_frames/frame_00300` | png | frame 00300 (from the file name) |
| `docs/visual/sumo_frames/frame_00350` | png | frame 00350 (from the file name) |
| `docs/visual/sumo_frames/frame_00400` | png | frame 00400 (from the file name) |

## I.ILL Illustrations and poster

Generator: `docs/visual/illustrations/make_diagrams.py; docs/visual/poster/build_poster.py`. Chapter home: Ch. 4 (message path, rotation vs DID, verification paths); defence poster. Conceptual diagrams; the poster quotes register rows. One rejected title illustration is kept as a prompt file only.

Caption source: `docs/visual/illustrations/README.md`, `docs/visual/poster/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/illustrations/P1_message_path` | png, svg | hand-built SVG |
| `docs/visual/illustrations/P2_rotation_vs_did` | png, svg | hand-built SVG |
| `docs/visual/illustrations/P3_verification_paths` | png, svg | hand-built SVG; steps in the order of the verifiers in |
| `docs/visual/illustrations/P4_attack_wall` | jpg | Gamma image model, 2026-11-29 |
| `docs/visual/poster/cvin_v2v_poster_A1` | pdf | cvin v2v poster A1 (from the file name) |
| `docs/visual/poster/cvin_v2v_poster_A1_preview` | png | cvin v2v poster A1 preview (from the file name) |

## I.DECK Defence deck renders

Generator: `docs/visual/deck/build_deck.js`. Chapter home: defence (`CB-TALK-1`). Renders of slides; not cited in chapters.

Caption source: `docs/visual/deck/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/visual/deck/png/slide-01` | png | slide 01 (from the file name) |
| `docs/visual/deck/png/slide-02` | png | slide 02 (from the file name) |
| `docs/visual/deck/png/slide-03` | png | slide 03 (from the file name) |
| `docs/visual/deck/png/slide-04` | png | slide 04 (from the file name) |
| `docs/visual/deck/png/slide-05` | png | slide 05 (from the file name) |
| `docs/visual/deck/png/slide-06` | png | slide 06 (from the file name) |
| `docs/visual/deck/png/slide-07` | png | slide 07 (from the file name) |
| `docs/visual/deck/png/slide-08` | png | slide 08 (from the file name) |
| `docs/visual/deck/png/slide-09` | png | slide 09 (from the file name) |
| `docs/visual/deck/png/slide-10` | png | slide 10 (from the file name) |
| `docs/visual/deck/png/slide-11` | png | slide 11 (from the file name) |
| `docs/visual/deck/png/slide-12` | png | slide 12 (from the file name) |

## I.X X-series (exploratory, Claude-initiated)

Generator: `docs/figures/x_series/make_x_series.py`. Chapter home: none until promoted. **not citable** in a chapter until the author promotes an item into an author-directed series. Each carries a red stamp saying so.

Caption source: `docs/figures/x_series/README.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/figures/x_series/X-01_operation_gas_heatmap` | png | 01 operation gas heatmap |
| `docs/figures/x_series/X-02_fleet_amortisation` | png | 02 fleet amortisation |
| `docs/figures/x_series/X-03_rank_reversal_create_vs_lifetime` | png | 03 rank reversal |
| `docs/figures/x_series/X-04_security_cost_frontier` | png | 04 security–cost frontier |
| `docs/figures/x_series/X-05_freshness_tradeoff` | png | 05 freshness trade-off |
| `docs/figures/x_series/X-06_read_path_calls_vs_latency` | png | 06 read path |
| `docs/figures/x_series/X-07_state_vs_history` | png | 07 state vs history |

## I.TCS Implementation-side draft figures

Generator: `tools/thesis_code_side/make_decision_matrix.py`. Chapter home: Ch. 6 §6.2 (`CB-06-ALT-1`). Citable: cells read from the security matrix and register.

Caption source: `docs/thesis-code-side/content-blocks/CB-06-ALT-1-decision-matrix.md`.

| File (stem) | Formats | Title (manifest, else the SVG title, else the file name) |
|---|---|---|
| `docs/thesis-code-side/figures/decision_matrix` | svg | Which standard, when: the nine standards and the hybrid on nine criteria (Ch. 6 §6.2) |

