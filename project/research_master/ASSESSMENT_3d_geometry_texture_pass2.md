# 3-D pass 2 — source-local geometry and texture declarations

## Scope and decision

Partial reversible semantic assertion map. Original Bulk11 extraction, 3-C map, deferred database and 3-D pass1 DB hashes rechecked; pass1 integrity and FK checks passed. Exact Bulk19 restoration and master integration still open (SQLite 3.46.1 vs original 3.55.0). The 163,773 deferred addresses remain excluded.

Reviewed 211,382 additional historical tabular addresses from five contracts using 41 explicit field-level crosswalks and 13 predicates. All addresses were checked against their archived original fields and the pinned parsed 2,360-model source cache (source_id 1397, Git blob 7f09180a7035866b526722e04552c4e33c93dd1f). 210,490 matched; 892 dimensions were excluded. Cumulative distinct reviewed addresses across passes 1–2: 249,096 (6.82% of active addresses, not a global semantic completion percentage).

Source-local scope requires exact game version, leaf model path/blob, effective geometry provider path/blob, element and optional face, and predicate. Coordinate values compared exactly in decimal representation; no tolerance-based merging. Texture references independently resolved via leaf-most definitions on the pinned parent chain, including ordered alias hops. No claim about texture image-byte or pixel equality. Rotation objects were reviewed but no rotation-object groups accepted; rotation presence is a separate predicate. Distinct world, transformed, runtime and cross-version facts remain separate. Two intermediate iterations misinterpreted the texture key's alias encoding; corrected before the final full scan. Only the final result is accepted.

## Results

| Predicate | Additional redundant assertions |
|---|---:|
| Element from | 21,705 |
| Element to | 21,705 |
| Resolved texture reference | 11,647 |
| Face count | 10,672 |
| Face set | 10,346 |
| Pre-rotation dimensions | 10,074 |
| Rotation present | 5,689 |
| Cullface count | 5,689 |
| Outside 0–16 | 4,958 |
| Ordered texture slot chain | 3,243 |
| Zero-thickness axes | 1,965 |
| Zero thickness | 1,153 |
| Total | 108,846 |

61,684 groups, 170,530 original anchors and distinct 3-C representatives. Requires multiple logical representatives and distinct contract, field or ledger; complete inclusion of any 3-C literal group. 58,361 of the additional redundant assertions are within V_ELEMENT across field/ledger representations, 35,595 B_ELEMENT_PROJECTION/V_ELEMENT, 11,647 G_FACE_DECLARATION/V_FACE_TEXTURE, 3,243 G_C_FACE_TEXTURE/V_FACE_TEXTURE. All original observations and evidence retained. 37,244 single logical scopes and 692 same-field/ledger scopes remain separate.

All 58,058 selected texture-related addresses matched. 892 excluded dimensions were audited separately: 876 numerically close but not exact (absolute per-axis difference below 0.00001, diagnostic label only); 16 signed/other measurement conventions require review. None merged, and no tolerance-based normalization or source error conclusion inferred.

Map integrity ok, foreign-key violations zero, prior pass reviewed-address and representative overlap zero, held overlap zero, no original addresses deleted. 3-D cumulative logical reduction 123,470; 3-C plus 3-D total 178,094; resulting logical assertion count 3,473,680. This is a sidecar count, not a rewritten master DB. No complete independent replay, original asset-byte rehash or rendering verification claimed. Seven distinct contracts have partial field coverage across passes 1–2; remaining contracts and predicates not globally audited.

## Private checkpoint

MC_3D_Geometry_Texture_Pass2.zip (43,971,345 bytes), SHA-256 a814d8c9ef99c7fceb1c2e3eeb70d7737137ce51f78a2cad1f445d561bb93a5c. ZIP integrity and member checksums verified. Includes 3d_geometry_texture.sqlite (858,255,360 bytes, SHA-256 db43ef0ad38e6bec7475b26ecd8016216d90ae106e1e67a4001e751c9e4cc008), final reproduction code, dimension exclusion audit/CSV, README, run log and checksums. Preserve all prior private checkpoints and original restoration chain. No private research data published here.

Next: broaden field-level semantic crosswalks to UV and model-level geometry, then blockstate and mod-specific contracts where scope can be directly corroborated. Original research, official encyclopedia and main unchanged; 3-E and later not started.
