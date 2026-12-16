# 3-D pass 3 — source UV declarations and model statistics

Partial reversible semantic sidecar. Bulk11 original extraction, 3-C map, deferred DB and both prior semantic maps are hash-checked. Prior semantic maps pass integrity and foreign-key checks. Original 163,773 held addresses excluded. Exact Bulk19 restoration and master integration remain pending (SQLite 3.46.1 vs original 3.55.0).

Reviewed 107,907 additional historical tabular addresses, using 74 explicit field crosswalks across nine contracts and the pinned parsed source JSON cache of 2,360 vanilla 1.21.11 models (source_id 1397, Git blob 7f09180a7035866b526722e04552c4e33c93dd1f). 106,867 verified, 1,040 excluded. Source-local leaf and geometry provider path/blob, parent chain, element and face (as applicable) and predicate retained. Pre-transform model statistics, literal UV coordinates, UV declaration presence and raw texture references are separate predicates. No inferred default UV, PNG pixel or rendered equivalence.

Initial comparison incorrectly used chain node count for parent depth. All 4,720 depth observations were independently checked against their recorded parent-path list, equal to the pinned chain, with depth equal to length minus one. Corrected scan explicitly verifies this row context and counts edges. The historical geometry convention is described in research/vanilla_models/phase_1-2-B/entry10/B_AUDIT_METHOD.md. Only final corrected results are used. Exclusions: 872 no explicit geometry provider; 168 no explicit UV declaration (archived null preserved). No forced coordinate or geometry interpretation.

| Predicate | Additional redundant assertions |
|---|---:|
| UV presence | 6006 |
| Model face count | 4913 |
| Parent chain edge count | 2360 |
| Raw bounding box maximum | 2304 |
| Raw bounding box minimum | 2304 |
| Cullface count | 2304 |
| Own element declaration count | 2120 |
| Rotated element count | 2071 |
| Zero thickness element count | 1105 |
| Face cullface | 994 |
| Inverted element count | 856 |
| Outside 0–16 element count | 856 |
| Effective element count | 669 |
| Explicit UV count | 447 |
| Implicit UV count | 447 |
| Raw texture reference | 360 |
| Raw UV | 348 |
| Total | 30464 |

27,432 groups; 57,896 original anchors and distinct 3-C representatives. 48,971 single logical scopes remain separate. Complete inclusion of literal groups required. Prior reviewed-address and representative overlap zero; held overlap zero; SQLite integrity ok; foreign-key violations zero; all original observations and addresses preserved. No destructive editing. 3-D cumulative reduction 153,934, combined 3-C/3-D reduction 208,558, resulting logical assertion count 3,443,216. Cumulative distinct reviewed addresses 357,003 (9.7762% of active addresses; not global semantic completion). No full independent replay, new asset-byte hashing, visual or rendering verification claimed.

Private checkpoint MC_3D_UV_Model_Pass3.zip (21,610,377 bytes), SHA-256 fa8fd118f1cbde1d43e175286cd1ae4c05b012cffa0901e61e707b9848e271d6. ZIP integrity and internal member checksums verified. Includes 3d_uv_model.sqlite (473,808,896 bytes, SHA-256 1268f44b8d17f2251374a1ee31982e1aeec8764a9b5ee548213ee3686fa7c412), corrected reproducible scan, audit, exclusions, README and diagnostic logs. Earlier private packages and original restoration chain are required; no private research data uploaded.

Next: blockstate predicates and mod-specific geometry and UV contracts, with explicit semantic field and context crosswalks. Existing original research, official encyclopedia and main unchanged. 3-E and later not started.
