# 3-D pass 1 — verified local face direction equivalence

## Scope and decision
User requested the next organization work after 3-C. Rechecked the exact Bulk11 original extraction SHA-256, deferred database and full 3-C literal map SHA-256. The literal map retains 27,688 groups / 82,312 original addresses / 54,624 redundant relations, and passed integrity and FK checks again. Exact Bulk19 master binary restoration/integration remains open (SQLite 3.46.1 vs required 3.55.0). This is a partial, reversible semantic sidecar, not an integrated master or full 3-D completion.

The 150 existing identification contracts are inventoried; only three contracts and their explicit source-local face direction fields are processed in this pass. The original 2,360-model source JSON cache (source_id 1397, Git blob 7f09180a7035866b526722e04552c4e33c93dd1f) is used to validate leaf and provider path/blob, parent chain, element index, declared face and original archived value. This is verification against preserved parsed source JSON, not fresh original asset-byte hashing or rendering. No world/projected directions, cross-version data, UV or other predicates are merged.

## Results
| Contract | Reviewed | Verified |
|---|---:|---:|
| V_FACE | 23,090 | 23,090 |
| G_FACE_DECLARATION | 14,586 | 14,586 |
| INDEX_SOURCE_FACE | 38 | 38 |
| Total | 37,714 | 37,714 |

- 14,586 G_FACE_DECLARATION/V_FACE groups; 38 INDEX_SOURCE_FACE/V_FACE groups.
- 14,624 semantic groups; 29,248 raw addresses and 29,248 distinct 3-C representatives; 14,624 additional logically redundant assertions.
- 8,466 scopes with no cross-contract counterpart remain separate.
- Same version, pinned leaf and effective geometry provider, original element and local direction required. At least two contracts per group; complete inclusion of any 3-C literal group required. Original values, observations and evidence retained. No original addresses removed; held overlap, representative membership errors, FK violations zero; integrity ok.
- Logical assertion count after 3-C: 3,597,150; after this additional sidecar: 3,582,526. This does not mean independent observations were discarded or the master DB was modified.
- No global 3-D progress percentage claimed: remaining predicates/contracts and cross-contract equivalence are not audited. No full independent replay performed.

## Private checkpoint
MC_3D_Face_Direction_Pass1.zip (7,397,725 bytes), SHA-256 0b51745ac8ca15e8b2c8ce64d346b80c46de020907987485a39a10fa701799a4. ZIP integrity and internal checksums verified. Contains 3d_face_direction.sqlite (91,824,128 bytes; SHA-256 6332f413a7e602dd6c708eebed77c2df16c4dd698e204f9c07484ece72207b21), reproduction script, audit and README. Preserve all prior private checkpoints and backup chain. No private data published.

Next: expand reviewed field-level crosswalks for element geometry, texture declarations and other contracts with directly corroborated scope. Do not infer equivalence by matching values alone. Original research, official encyclopedia and main unchanged. 3-E and later not started.
