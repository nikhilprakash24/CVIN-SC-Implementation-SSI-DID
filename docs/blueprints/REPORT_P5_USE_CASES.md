# P5 — Ten Use-Case Sequences, and What the Code Shows

**Date:** 2026-11-30 · **Sheets:** BP-305 … BP-314 (use cases 2 and 4–12), plus a correction to BP-301 (Rev D).
**Method:** each sheet was drawn from the calls that `cv2x-testbed/scripts/test_use_cases.py` makes, not from the design documents. The calls were extracted per use case and checked against `centralized_vehicle_registry.py` and the testbed VC module.

## Findings for the author

1. **The use cases run off-chain.** All twelve use `CentralizedVehicleRegistry`, an in-memory baseline, together with the testbed VC module, which wraps the canonical `2_w3c-ssi-layer` issuer, holder and verifier. None of them touches a contract. The script's own header says so: "against the centralized in-memory registry baseline". The on-chain form of the same events is `MOBIVIDRegistryV2` (BP-205), which is tested in the MOBI suite.

2. **No forged or replayed credential is submitted in any use case.** `README.md` (§Lifecycle Use Cases) and `CAPABILITIES.md` §5 say that forged and replayed credentials "are demonstrated to fail within these flows". `test_use_cases.py` contains no such step. Those negative paths are tested elsewhere: `test_vc_layer.py`, `test_review02_negative.py`, the MOBI suite and the security harness. BP-301's note repeated the claim; it is corrected in Rev D.

3. **Explicit checks per use case.** A use case "passes" whenever no exception is raised.

   | Use case | Explicit checks | What is checked |
   |---|---:|---|
   | 2, 4, 5, 7, 8, 9 | 0 | nothing beyond the registry's implicit gates |
   | 6 | 1 | the customs presentation verifies |
   | 10 | 2 | both presentations verify |
   | 11 | 3 | the presentation verifies; the registry shows the new owner; there are two transfers |
   | 12 | 2 | exactly one decommission event; the final odometer is recorded |

   The implicit gates still raise on a real error: the vehicle must exist, the issuer must be authorized, and the role must be allowed for the event type. But a wrong count, a missing event or an unchecked history read would pass in six of the ten use cases.

4. **Use case 10 does not exercise selective disclosure.** `create_presentation` is called without `disclose_claims`, so no claim subset is chosen. The line "Data credential created with selective disclosure" is printed, not tested.

5. **The centralized `transfer_ownership` takes no owner consent.** It checks only that the vehicle exists, so any caller can transfer ownership. That is the baseline's weakness, and it is the contrast the thesis draws with ERC-1056 `changeOwner` (BP-303), which requires the controlling key.

6. **Events after decommission are accepted.** Use case 12 reports this as a limitation rather than a failure.

## Suggested follow-up (not done here)

- Correct the README and CAPABILITIES wording to say where the negative paths are tested.
- Add explicit assertions to use cases 2, 4, 5, 7, 8 and 9, for example the event count and type in the history.
- Pass `disclose_claims` in use case 10, and assert that a withheld claim is absent at the verifier.
