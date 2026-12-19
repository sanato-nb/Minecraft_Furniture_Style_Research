# 3-D residual fifteenth — TEX03 retained UV face and static projection scopes

Base: Draft PR #140 at `131b961abd07f7ae3a626547a728267629d87bf7`. Previous reviewed 3,504,797; pending 146,977; logical relations 2,378,557.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 5,460 | 27,464 |
| 1-2 | 0 | 94,144 |
| 1-3 | 0 | 12,544 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 5,460 | 141,517 |

Cumulative 3,510,257 / 3,651,774 (96.124705%). All 5,460 new decisions retain distinct logical scopes; new logical reductions 0. Inherited logical relation count 2,378,557, not an independent global root recount. 3-D remains incomplete.

## Evidence

Six complete pinned CSVs and two reports directly read: TEX03-R002 UV_ALPHA_FACE_CENSUS (742, a6de0e1c135ffe4347937d02102100bf39ec77a2, 145 rows); R004 STATE_FACE_RESOLUTION (751, 1466a2b2449b987f077baac7d21e0804e3f325dd, 406 rows), STATE_VARIANT_SUMMARY (752, aa542c8477f87e14ce8aa7d513e6ae16d16aa3ae, 63 rows); R005 STATE_WORLD_FACE_PROJECTION (757, ffdba6790215ecc2b1d22e4303ebf2e6bf3b96a0, 406 rows), SOURCE_ALPHA0_COORDS (755, 4537e9005c5aa4489e41907ecca7796d4659f1fa, 321 rows), PNG_ALPHA_MASK_SUMMARY (753, 786266d6472387e433bbc24b33f483f0b1cb2ff9, 6 rows). R004 and R005 reports pinned at 749 ab778117eb2262f2918cdcdc16fac05e2e862086 and 754 9474c62724eeb3c90ea562cb9e27eb50d24f8e6a.

Unique state/face and template/texture keys checked; all 406 R004 rows match corresponding R002 UV and alpha measurements and R005 projection identity. Variant model/rotation/uvlock and state-level face, alpha0 texel and total texel counts matched. Original bounds match R002; all 406 rotated x/z bounds and direction projections match the stored cardinal Y-rotation convention. All 272 R005 UV mask rechecks matched existing alpha0 coordinate ledgers and R004 values. The historical report establishes 346 explicit UV and 60 inferred full-cube scopes. No fresh PNG measurements or game execution; source geometry and static projection not upgraded to runtime evidence. Historical R004 measurements and R005 retained/recheck/projection records remain separate contracts; no merge merely because literal values agree.

| Rule | Newly retained scopes |
|---|---:|
| R004 historical UV face | 2,842 |
| R005 retained static projection | 2,618 |
| Total | 5,460 |

## Verification and artifacts

Fourteenth applied SQLite directly reused, SHA-256 ddd85694f89011cdb8b3d06d49549697367165c50205a8e9c23eba7686e5d1ce; Fourteenth delta SHA-256 02fac5fabba345ad656e1037e0ec72734534cda93ea86e8a4d5777c92932d9c5 matched. All 5,460 raw value hashes, contracts, role/type, exact pending membership, self representative and prior/held overlap checks passed. Exact queue partition and applied representative mapping passed. Delta integrity_check, applied quick_check and FK checks passed. Apply committed successfully without retry, then separate read-only final verification passed. Bulk11 split parts 03/04 still unavailable; independent extraction role/type readback not performed.

- MC_3D_Residual_Fifteenth_Checkpoint.zip SHA-256 c37402f6ef6b70af62d1b64b2d1ecd2c62ed946e972c1849cc38c27e68ad233d; CRC and eight checksums passed.
- residual_fifteenth.sqlite SHA-256 c71cd39183539df82cd42107cd5d4f351ecbb23c3c7c484877efcf18a708a866.
- integrated_fifteenth.sqlite SHA-256 56e69513eb7d9d8cd4d05861789a6f0adaca8668ce500861179acd24e6c97ced.
- MC_3D_Integrated_Fifteenth.sqlite.zst SHA-256 d948ad326543d5461f4bc03c076bb07388a03c5a2d42a1a9d7397dc4516d98a1; decompressed hash matches.
- Both private artifacts saved to personal Library: full libfile_310d5b5d05d48191bdcea969f9402533; delta libfile_fe127e7607d081919cda37ea2f13ef01.
- ZIP contains review_fifteenth.py, receipt.py, apply_verify_fifteenth.py, finalize_fifteenth.py, verification.json, remaining_by_source.csv, README and checksums. Optional local byte-pinned source checkout replay provided but not executed in this session; compact receipt reproduced against actual pinned DBs. Private SQLite not uploaded to GitHub.

Next: reuse Fifteenth applied DB; continue only remaining 141,517 addresses. Original research, official encyclopedia and main untouched; no 3-E or 3-I start.
