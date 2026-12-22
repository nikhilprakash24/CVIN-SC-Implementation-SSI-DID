# Stills from the interaction lab

Taken by `node docs/visual/lab/shots.js`. E1 to E13 are a browser re-implementation, not results of record.
Layout and outcomes repeat with the seed. Timings on a still are from the machine that took it.

## E1 First contact

*What does it cost to trust a stranger, and what after?*

| Still | Tour step | What it shows |
|---|---|---|
| `e1_1_first_contacts.png` | 1 of 3 | Vehicles start as strangers. Each thick line is a first contact: credential, status and signature are all checked. |
| `e1_2_cached.png` | 2 of 3 | Seconds later most lines are thin. The receiver kept the sender's key and now checks one signature. |
| `bench/e1_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 4.00 ms then 1.80 ms · SSI verify time in this browser: first contact, then cached. Thesis values are in the record table.

Checks: pass first contacts and cached checks both happen; pass record table complete; pass no page errors.

## E2 Attack bench

*What happens to a forged, changed, replayed or relayed message?*

| Still | Tour step | What it shows |
|---|---|---|
| `e2_2_no_credential.png` | 2 of 5 | An outsider with a self-made credential. Refused: the issuer is not trusted. |
| `e2_3_tamper.png` | 3 of 5 | A real message with the speed changed. Refused: the signature no longer matches. |
| `e2_4_replay.png` | 4 of 5 | The same real message again. Refused: each receiver remembers it. |
| `e2_5_relay_finding.png` | 5 of 5 | A fresh real message carried to vehicles out of range. Accepted. The message is genuine and in time, so nothing here can refuse it. |
| `bench/e2_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 5 of 9 refused, 4 relayed accepted · attack messages in this run

Checks: pass three attacks refused; pass relay accepted and shown; pass record table complete; pass no page errors.

## E3 Revocation clock

*How long does a revoked vehicle stay trusted?*

| Still | Tour step | What it shows |
|---|---|---|
| `e3_2_still_trusted.png` | 2 of 4 | V01 is revoked. It turns orange. Receivers that cached it keep accepting. |
| `e3_3_refused.png` | 3 of 4 | Each receiver reaches its tenth message, re-checks, and refuses. No receiver accepted ten. |
| `e3_4_sweep.png` | 4 of 4 | The same run for every interval. The bar never reaches the orange bound, and "never" keeps rising. |
| `bench/e3_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 9 accepted after revoke · messages from V01 accepted by the worst receiver. Bound: fewer than k = 10

Checks: pass some receiver kept trusting, but fewer than k times; pass sweep below bound for every k; pass never re-checking accepts more than any interval; pass record table complete; pass no page errors.

## E4 Two signatures

*What does carrying both identities cost?*

| Still | Tour step | What it shows |
|---|---|---|
| `e4_1_dual_traffic.png` | 1 of 2 | Every message carries two signatures. Each receiver checks both. |
| `e4_2_disagreement.png` | 2 of 2 | One signature is good and the other is broken. A single-stack receiver would accept. This one flags the disagreement. |
| `bench/e4_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 1.05 × · dual verify cost against its SSI side alone, cached, this browser. Of record: 1.65 to 1.68, bound 2

Checks: pass disagreement flagged; pass every dual message with one bad signature refused; pass record table complete; pass no page errors.

## E5 Who is following me

*What can a roadside listener link across time?*

| Still | Tour step | What it shows |
|---|---|---|
| `e5_2_linkability.png` | 2 of 2 | Ochre rows change shade: a new certificate, a new identifier. Blue rows keep one shade, so every pass links to the last. |
| `bench/e5_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: PKI 3.5 · SSI 1.0 · identifiers heard per vehicle by the listener so far

Checks: pass SSI vehicles show one identifier; pass some PKI vehicle shows several; pass record table complete; pass no page errors.

## E6 Platoon join

*Can a truck join a platoon, and can an outsider?*

| Still | Tour step | What it shows |
|---|---|---|
| `e6_1_asking.png` | 1 of 4 | Six trucks exchange control messages. T7 pulls alongside and asks the leader to join. |
| `e6_2_joined.png` | 2 of 4 | The leader verified the request and the platoon role in the credential. A gap opens and T7 moves in. |
| `e6_3_ghost_refused.png` | 3 of 4 | A ghost truck claims the platoon role with a credential it issued itself. Refused. No gap opens. |
| `e6_4_revoked_member.png` | 4 of 4 | T5 is revoked. Members refuse it at their next re-check and it drops out. |
| `bench/e6_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 1.70 ms · cached check of one control message in this browser, against a 10 ms budget. Thesis share of that budget is in the record table.

Checks: pass T7 joined; pass ghost refused; pass revoked member dropped; pass exposure below k; pass record table complete; pass no page errors.

## E7 Hard brake

*Does every follower get the warning, and only the real one?*

| Still | Tour step | What it shows |
|---|---|---|
| `e7_2_forged_warning.png` | 2 of 4 | An outsider broadcasts a brake warning. Refused by all six. Nobody brakes. |
| `e7_3_warned.png` | 3 of 4 | The lead brakes hard and warns. Each follower verifies the warning and brakes before it can see the problem. |
| `e7_4_stopped.png` | 4 of 4 | Everyone stops with space left. |
| `bench/e7_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 6 of 6 warned, all within 0.1 s · followers that verified the real warning. False stops on a forged warning: 0. Contacts: 0

Checks: pass six followers warned; pass no contact; pass no false stop; pass forged warning refused; pass record table complete; pass no page errors.

## E8 Signal you can trust

*Is the traffic light's message really from the light?*

| Still | Tour step | What it shows |
|---|---|---|
| `e8_1_chain.png` | 1 of 4 | The controller signs the phase. The roadside unit wraps it in its own signed message. Vehicles check both before they move. |
| `e8_2_fake_rsu.png` | 2 of 4 | An outsider says everything is green. Refused: nobody trusted issued its credential. Waiting vehicles stay put. |
| `e8_3_wrong_role.png` | 3 of 4 | A real vehicle tries the same. Its credential is valid but carries no roadside role. Refused. |
| `bench/e8_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 0 of 20 obeyed · false signal messages that a vehicle acted on

Checks: pass no false signal obeyed; pass false signals were sent and refused; pass record table complete; pass no page errors.

## E9 Green wave

*Does only a real ambulance get priority?*

| Still | Tour step | What it shows |
|---|---|---|
| `e9_1_request_granted.png` | 1 of 5 | Two identical roads. On top, the ambulance asks each signal for green and the signal verifies the emergency role. |
| `e9_2_car_refused.png` | 2 of 5 | The car behind asks too. Its credential is valid but has no emergency role. Refused. |
| `e9_4_top_through.png` | 4 of 5 | The top ambulance is through while the bottom one still waits at red lights. |
| `e9_5_both_done.png` | 5 of 5 | Both are through. The clock shows what verified priority saved on this corridor. |
| `bench/e9_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 44.1 s with · 61.9 s without · ambulance crossing time on this short corridor, verified priority against none. Priority given to anyone else: 0

Checks: pass both ambulances finished; pass priority is faster; pass no grant to anyone else; pass other requests refused; pass record table complete; pass no page errors.

## E10 Ramp merge

*Does a vehicle merge only on an answer it can trust?*

| Still | Tour step | What it shows |
|---|---|---|
| `e10_2_forged_answer.png` | 2 of 5 | An outsider tells R the gap is granted. Refused: R will not rely on it. |
| `e10_3_yielding.png` | 3 of 5 | R asks. The mainline vehicle verifies the request, slows, and answers. R verifies the answer. |
| `e10_5_merged.png` | 5 of 5 | The gap is there when R arrives. It merges without stopping. |
| `bench/e10_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: merged on a verified answer · false answers believed: 0 · the ramp vehicle

Checks: pass merged on a verified answer; pass never waited; pass no false answer believed; pass record table complete; pass no page errors.

## E11 Rush hour

*Does it hold on a grid under a replay flood?*

| Still | Tour step | What it shows |
|---|---|---|
| `e11_1_grid.png` | 1 of 3 | Vehicles meet at every corner, so first contacts keep coming. |
| `e11_2_flood.png` | 2 of 3 | The attacker replays a whole round of traffic three times. Every copy is refused, and each refusal still costs a check. |
| `bench/e11_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 258 of 258 refused · replayed messages in this run

Checks: pass flood sent; pass flood fully refused; pass record table complete; pass no page errors.

## E12 A vehicle's life

*Who may write what about a vehicle?*

| Still | Tour step | What it shows |
|---|---|---|
| `e12_3_role_refused.png` | 3 of 5 | The owner tries to issue a recall. Refused: only the manufacturer may. |
| `e12_5_life.png` | 5 of 5 | The real police report the theft and later the recovery. The manufacturer issues a recall. The authority decommissions the vehicle. |
| `bench/e12_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 7 written · 2 refused · lifecycle events submitted to the registry

Checks: pass seven writes; pass two refusals; pass record table complete; pass no page errors.

## E13 Toll lane

*What changes at a toll gantry when a vehicle carries a credential?*

| Still | Tour step | What it shows |
|---|---|---|
| `e13_1_admitting.png` | 1 of 3 | Each vehicle on the top lane presents a credential. The gantry verifies it and checks its status. |
| `e13_2_denied.png` | 2 of 3 | The fifth is suspended and the sixth is revoked. Both are valid signatures from a real issuer, and both are turned away on status. |
| `bench/e13_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 4 of 6 admitted · 2 denied · credential lane. Legacy lane plates read: 2. Of record: 4 of 6 admitted, denied suspended-5, revoked-6

Checks: pass four admitted; pass two denied; pass two plates read; pass record table complete; pass no page errors.

## E14 Play the record

*What did the real harness actually do?*

| Still | Tour step | What it shows |
|---|---|---|
| `e14_1_opening.png` | 1 of 4 | Real harness output. Fifty vehicles meet for the first time in the opening instants. |
| `e14_3_attacker.png` | 3 of 4 | The attacker joins at ten seconds and replays. Orange links are rejected deliveries. |
| `e14_4_totals.png` | 4 of 4 | The trace ends. The counters equal the totals in the file. |
| `bench/e14_bench.png` | end of tour | Whole page at bench depth: every view and the record table |

End of tour: 500 rejected (500 replay) · RESULT OF RECORD. docs/visual/traces/sim_50v_20s_seed6_rogue_replay.jsonl.gz, seed 6, commit 3dddf6c, t = 20.0 s

Checks: pass sent equals trace; pass deliveries equal trace; pass first, cached, rejected equal trace; pass record table complete; pass no page errors.
