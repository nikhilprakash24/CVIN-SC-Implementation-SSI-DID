# Consortium Network — Pre-registration (skeleton, NOT locked)

**Author:** Nikhil Prakash (MASc, UBC ECE). **Opened:** 2026-12-22 (stage S0). **State:** a skeleton. No threshold
below is fixed, and no run of record exists. It is locked at the start of stage S9 by a dated commit, before any run
of record; from then on it is never edited, only amended (guide rule 1.2.7).
**Plan:** `docs/PLAN_CONSORTIUM_CHAIN.md` §10 (experiments CN-1 to CN-10).

## 1. What was seen before this is locked (disclosure, kept current until the lock)

| When | What ran | What was seen |
|---|---|---|
| 2026-12-12 | the wiring trial of the plan's §5, in a scratch directory | `changeOwner` used 68,854 gas; a receipt arrived about 4.1 to 4.2 s after sending under the client library's default polling |
| 2026-12-12 | two trial nodes, one validator each, Prague and Osaka at genesis | both produced blocks |
| 2026-12-22 | the S1 test suite (`6_consortium-network/tests`), twice | it asserts behaviour and records no number. One validator stopped: blocks continued. Two stopped: no block in the 30 s window. In the first run a validator held 3 of its 5 peers for a time after the transaction tests; the cause was not looked for |

## 2. Design (to fix at lock)

Validator counts, block periods, runs per arm, seeds, hosts, the statistic and its interval, exclusions.

## 3. Hypotheses and thresholds (to fix at lock)

CN-1 to CN-10 as drafted in the plan's §10. Each gets a threshold, a verdict rule and a kill criterion here.

## 4. Amendments

None.
