---
id: CB-APP-C-gas-tables
kind: appendix
extends: App. A
sources: [4_comparison-framework/results/gas_comparison.csv, 1_blockchain-identity/results/metrics/latest/{crud,lifecycle,meta}.json, cv2x-testbed/results/pki_vs_erc1056.md, register #22 #25 #30 #34 #35 #50 #54]
status: drafted
opened_by: sessions/2026-12-11_blissful-maxwell_thesis-code-side.md
author_slots: 0
generated_by: tools/thesis_code_side/make_gas_appendix.py (do not edit; run the script)
---

# Appendix C — Gas tables, all three fixtures

Three fixtures, three tables, never mixed: the point benchmark prices one identical operation set on fixed inputs; the harness uses fresh accounts and the seeded 1,100-VIN dataset and widens the set; the testbed measures its own vehicle-profile registry through the Python provider. The same name ("create", "ERC-1056") therefore carries a different figure in each, and Chapter 3 §3.11 says why. Gas is in gas units, never currency.

## C.1 Point benchmark (M1, N = 30, σ = 0)

Source: `4_comparison-framework/results/gas_comparison.csv` (solc 0.8.24 (optimizer on, 200 runs, viaIR); OpenZeppelin 5.0.2; network hardhat-local; measured 2026-10-31T03:26:55.992Z). Register #25. Each cell is exact `receipt.gasUsed`, byte-identical across 30 fresh-network runs. Relative cost is against the cheapest standard for that operation. † ERC-1056 and CVIN-Combined identities exist without a transaction; the create cell is the first key publication.

| Standard | Deploy (rel.) | Create identity (rel.) | Update attribute (rel.) | Update via EntryPoint (rel.) | Add delegate / claim (rel.) | Revoke (rel.) | Transfer (rel.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ERC-1056† | 958,726 (2.10×) | 52,594 (1.01×) | 35,494 (1.01×) | — | 54,831 (1.15×) | 35,046 (1.38×) | 51,754 (1.82×) |
| ERC-721 | 2,787,288 (6.11×) | 545,101 (10.44×) | 119,737 (3.41×) | — | 48,302 (1.02×) | 27,677 (1.09×) | 174,670 (6.15×) |
| ERC-725 | — | 519,384 (9.95×) | 137,096 (3.90×) | — | 119,996 (2.52×) | 43,388 (1.71×) | 28,390 (1.00×) |
| ERC-725xy | — | 1,680,816 (32.19×) | 49,937 (1.42×) | — | — | — | 28,834 (1.02×) |
| ERC-735 | — | 1,757,893 (33.67×) | 83,341 (2.37×) | — | 298,358 (6.27×) | 72,195 (2.84×) | 28,812 (1.01×) |
| ERC-1155 | 2,871,435 (6.29×) | 107,729 (2.06×) | 51,199 (1.46×) | — | 80,131 (1.68×) | 33,049 (1.30×) | 86,298 (3.04×) |
| ERC-4337 | 456,294 (1.00×) | 759,088 (14.54×) | 49,343 (1.41×) | 96,173 (1.00×) | 47,557 (1.00×) | 25,429 (1.00×) | 28,539 (1.01×) |
| LSP8 | 1,670,271 (3.66×) | 152,644 (2.92×) | 55,133 (1.57×) | — | — | 42,116 (1.66×) | 80,568 (2.84×) |
| MOBI-VID-V2 | 4,370,866 (9.58×) | 299,165 (5.73×) | 307,254 (8.75×) | — | 57,667 (1.21×) | 75,404 (2.97×) | 200,155 (7.05×) |
| CVIN-Combined† | 1,531,487 (3.36×) | 52,216 (1.00×) | 35,116 (1.00×) | — | 291,977 (6.14×) | 73,248 (2.88×) | 51,747 (1.82×) |

## C.2 Metrics harness L1 (M1-H): per-operation gas, mode and range

Source: `1_blockchain-identity/results/metrics/latest/crud.json`, run `2026-10-31T03-29-43Z_291a801`, Hardhat 2.28.6, Node v22.22.0, measured-code hashes benchmarks `d91134e`, contracts `ca0c8cc`. Register #34, #50, #54. A cell is the mode of `receipt.gasUsed` over 1 + 5 + 30 iterations; a cell marked ‡ varied between iterations and its range follows in brackets (cause per cell: `docs/testing/GAS_CHARTER.md`, almost always calldata zero bytes, 12 gas per byte). n/a: the standard has no such operation.

| Operation | ERC-1056 | ERC-1056 (wrapper) | ERC-721 | ERC-725 | ERC-735 | ERC-1155 | ERC-725xy | LSP8 | ERC-4337 | CVIN-Combined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C1_create_identity | 76,830 | 145,684 | 402,567‡ [399,767–402,567] | 656,480‡ [656,468–656,480] | 1,757,893 | 107,729 | 1,730,753 | 135,544‡ [135,544–152,644] | 808,431 | 271,402‡ [271,352–271,402] |
| C2_create_with_attributes | 367,000 | 234,631 | 570,797 | 1,496,440‡ [1,496,404–1,496,452] | 2,558,496‡ [2,558,472–2,558,521] | 107,729 | 1,963,543 | 373,187‡ [373,103–373,187] | 1,153,124 | 1,015,730‡ [1,015,666–1,015,730] |
| U1_rotate_controller | 51,754 | 57,188 | 179,470‡ [176,670–179,470] | 28,390 | 28,812 | 89,805 | 28,834 | 83,380‡ [80,580–83,380] | 28,539 | 68,847 |
| U2_add_delegate | 55,143 | 64,742 | 48,314 | 119,852 | n/a | n/a | n/a | n/a | 47,569 | 72,308 |
| U3_set_attribute | 35,024 | 44,677 | 120,061 | 119,996 | 318,054‡ [318,005–318,054] | 80,131 | 95,334 | 100,574‡ [100,550–100,574] | 94,651 | 51,742 |
| U4_transfer_vehicle | 51,754 | 57,188 | 182,374 | 28,390 | 28,812 | 89,805 | 28,834 | 83,380‡ [83,368–83,380] | 28,539 | 68,847 |
| U5_meta_tx | 62,646‡ [62,634–62,646] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 141,767‡ [141,731–141,767] | n/a |
| D1_revoke_delegate | 32,868 | 41,888 | 26,174 | 57,200 | n/a | n/a | n/a | n/a | 25,429 | 37,742 |
| D2_revoke_attribute | 34,576 | n/a | n/a | 57,316 | 96,611‡ [96,601–96,611] | 33,049 | 33,880 | 37,807‡ [37,788–37,807] | 33,469 | 34,198 |
| D3_deactivate_identity | 34,230 | 43,809 | 27,689‡ [27,677–27,689] | 23,091 | 28,596 | 39,565 | 23,182 | 43,044‡ [43,032–43,044] | 28,323 | 51,016 |
| V1_issuer_key_anchor | 55,143 | 55,143 | 422,713 | 119,852 | n/a | 51,281 | 49,745‡ [49,721–49,745] | n/a | 49,151‡ [49,139–49,151] | 55,208 |
| V3_anchor_status | 33,918 | 33,918 | 142,909 | 119,996 | 345,920‡ [345,908–345,945] | 80,131 | 49,805 | 54,893‡ [54,881–54,893] | 49,211 | 294,195‡ [294,145–294,195] |
| V5_revoke_credential | 33,470 | 33,470 | 125,821 | 43,388 | 92,273‡ [92,264–92,273] | 33,049 | 27,322 | 32,231‡ [32,219–32,231] | 26,809 | 93,498‡ [93,488–93,498] |
| P1_create_presentation | 34,206‡ [34,194–34,206] | 45,257‡ [45,245–45,257] | n/a | 119,996 | 294,868‡ [294,844–294,893] | n/a | 72,369‡ [72,357–72,369] | n/a | 71,764‡ [71,752–71,764] | 50,992‡ [50,980–50,992] |
| X1_execute_call | n/a | n/a | n/a | n/a | n/a | n/a | 39,328 | n/a | 39,242 | n/a |

33 cells vary between iterations; every other cell is identical across all 36.

### C.2.1 Deployments measured by the harness

| Contract | Adapter | gasUsed |
|---|---|---:|
| CVINCombinedIdentity | CVIN-Combined | 1,531,487 |
| EthereumDIDRegistry | ERC-1056 | 958,726 |
| CVINVehicleDIDRegistry | ERC-1056 | 1,753,537 |
| EthereumDIDRegistry | ERC-1056 (wrapper) | 958,726 |
| CVINVehicleDIDRegistry | ERC-1056 (wrapper) | 1,753,537 |
| CVINVehicleCredential1155 | ERC-1155 | 2,871,435 |
| CVINMinimalEntryPoint | ERC-4337 | 456,294 |
| CVINVehicleAccount (issuer account) | ERC-4337 | 759,088 |
| CVINVehicleNFT | ERC-721 | 2,787,288 |
| CVIN_DID_ERC725 (issuer identity) | ERC-725 | 519,384 |
| CVINVehicleERC725XY (issuer account) | ERC-725xy | 1,680,816 |
| CVINVehicleLSP8 | LSP8 | 1,670,271 |

## C.3 Metrics harness L2: the 17-event MOBI VID lifecycle

Source: `1_blockchain-identity/results/metrics/latest/lifecycle.json`, same run. Register #30, #35. Total is Σ gasUsed over supported events; zero→non-zero SSTOREs count writes, not net state.

| Standard | Lifetime gas (17 events) | Events skipped (n/a) | Transactions | Zero→non-zero SSTOREs | Log bytes |
|---|---:|---:|---:|---:|---:|
| ERC-1056 | 1,050,809 | 0 | 26 | 8 | 6,464 |
| ERC-1056 (wrapper) | 1,025,469 | 0 | 20 | 9 | 6,592 |
| ERC-721 | 2,706,685 | 0 | 17 | 92 | 4,288 |
| ERC-725 | 3,155,103 | 0 | 26 | 83 | 3,072 |
| ERC-735 | 5,797,561 | 3 | 19 | 149 | 12,960 |
| ERC-1155 | 1,261,575 | 2 | 18 | 21 | 6,944 |
| ERC-725xy | 2,956,507 | 2 | 16 | 38 | 3,744 |
| LSP8 | 1,508,413 | 3 | 15 | 42 | 8,288 |
| ERC-4337 | 2,221,290 | 0 | 25 | 37 | 3,968 |
| CVIN-Combined | 2,559,537 | 0 | 19 | 81 | 7,648 |

### C.3.1 Per-event gas

| # | Event | ERC-1056 | ERC-1056 (wrapper) | ERC-721 | ERC-725 | ERC-735 | ERC-1155 | ERC-725xy | LSP8 | ERC-4337 | CVIN-Combined |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | VID-I birth certificate | 366,892 | 234,595 | 567,985 | 1,496,416 | 2,558,521 | 107,717 | 1,963,531 | 390,275 | 1,153,112 | 1,015,668 |
| 2 | Issuer key anchor | 72,243 | 72,243 | 422,713 | 136,952 | n/a | 51,281 | 49,745 | n/a | 49,151 | 72,308 |
| 3 | Registration credential anchored | 33,918 | 33,918 | 142,897 | 119,996 | 345,945 | 80,119 | 49,805 | 54,893 | 49,211 | 294,157 |
| 4 | Insurance credential anchored | 33,918 | 33,918 | 125,797 | 119,996 | 345,920 | 63,019 | 49,805 | 54,893 | 49,211 | 294,157 |
| 5 | Service endpoint published | 35,012 | 44,665 | 102,961 | 119,996 | 318,017 | 63,019 | 95,334 | 100,574 | 94,651 | 51,730 |
| 6 | Service record 1 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 7 | Service record 2 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 8 | Service record 3 | 35,542 | 45,269 | 125,677 | 119,996 | 340,934 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 9 | Service record 4 | 35,542 | 45,269 | 125,677 | 119,996 | 340,934 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 10 | Service record 5 | 35,542 | 45,269 | 125,677 | 119,996 | 340,959 | 42,804 | 118,062 | 123,478 | 117,299 | 35,092 |
| 11 | Delegate key added (k1) | 55,131 | 64,730 | 48,314 | 119,852 | n/a | n/a | n/a | n/a | 47,569 | 55,196 |
| 12 | Key rotation (k1 to k2) | 87,987 | 106,606 | 31,214 | 192,830 | n/a | n/a | n/a | n/a | 30,469 | 92,926 |
| 13 | Ownership transfer (resale) | 51,742 | 57,176 | 177,562 | 28,390 | 28,812 | 215,455 | 28,834 | 80,568 | 28,539 | 51,735 |
| 14 | Re-registration credential | 33,918 | 33,918 | 125,797 | 119,996 | 345,920 | 63,031 | 49,805 | 54,893 | 49,211 | 294,161 |
| 15 | Credential revocation (old insurance) | 33,470 | 33,470 | 125,809 | 49,218 | 92,273 | 36,511 | 27,322 | 32,231 | 26,809 | 93,492 |
| 16 | Second ownership transfer | 34,646 | 40,084 | 179,574 | 28,390 | 28,812 | 221,767 | 28,834 | 80,580 | 28,539 | 34,639 |
| 17 | End-of-life deactivation | 34,222 | 43,801 | 27,677 | 23,091 | 28,596 | 145,636 | 23,182 | 42,116 | 28,323 | 33,908 |

## C.4 Testbed registry (`cv2x-testbed/contracts/ERC1056Registry.sol`), receipt gas

Source: `cv2x-testbed/results/pki_vs_erc1056.md` (commit `0b39570`, dirty False, solc 0.8.20). Register #22. This is the vehicle-profile registry, not `EthereumDIDRegistry`; its figures are not interchangeable with C.1 or C.2. The range is calldata zero bytes of random keys over n = 50.

| Operation | gas (receipt) | range |
|---|---:|---|
| deploy | 944,729 | — |
| register_identity | 54,868 | 54,844–54,868 |
| issue_credential | 37,807 | 37,783–37,807 |
| revoke_credential | 75,609 | 75,597–75,609 |
