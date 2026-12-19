# 3-D residual fourteenth — v21 AF slot bindings and v17 HC rectangle scopes

Base: Draft PR #140 at `4b8ee8c7f3226acfed2ed50035f64022d02a403d`. Previous reviewed 3,498,088; pending 153,686; logical relations 2,379,749.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 0 | 32,924 |
| 1-2 | 0 | 94,144 |
| 1-3 | 6,709 | 12,544 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 6,709 | 146,977 |

Cumulative 3,504,797 / 3,651,774 (95.975189%). New logical reductions 1,192; derived logical relations 2,378,557, not an independent global root recount. 3-D remains incomplete.

## Retained evidence

18 complete pinned CSVs, two historical reports and one original verification JSON read. AF v21 face resolution (sid 350, f580157d35aa25d008439b70c73a7b3f859cecea) compared against v20 1,362 original face declarations and 69 template geometry/defaults (321, 322), four leaf batches (339–342, 38 models), four slot batches (343–346, 97 overrides), 1,192 RGBA face rows (348) and report 336. Leaf and parent SHA, element/direction, declared UV, geometry, override and recursively resolved slot chain matched for 1,195 of 1,197 faces. Two rows 1164/1183 have unqualified block/dirt in the source default chain versus normalized minecraft:block/dirt output; conservatively left all six addresses pending. Three explicitly namespaced foreign references retained as source-only links, not PNG measurements. All 1,192 mod face chains match the corresponding v21 RGBA row and the exact existing distinct prior_group root at sid 348 col 26, with same contract, raw canonical value and scope; roots remain unchanged. No merge across different face contexts. Resolved texture and override retain separate field-specific scopes.

HC v17 rectangles (273, 8e443cdd7d850f502bd81ca6615163dfe2221d55), 784 existing pixel samples (269), v16 material groups and summaries (263,264), v13/v16 PNG metrics (249,262, 24 PNG rows), v16 original leaf verification (266) and v17 report (268) compared. All 784 mod faces match leaf/parent SHA, material slot and resolved texture, PNG SHA, dimensions and rectangle calculation. Foreign rows 779/780 excluded; 12 already reviewed dimension addresses not counted. No new source data extraction, game execution or pixel measurement.

| Rule | New decisions | Reduction |
|---|---:|---:|
| AF override | 1,195 | 0 |
| AF binding | 1,195 | 0 |
| AF slot chain copy to prior root | 1,192 | 1,192 |
| AF foreign slot chain | 3 | 0 |
| HC parent | 784 | 0 |
| HC texture reference | 784 | 0 |
| HC PNG width and height | 1,556 | 0 |
| Total | 6,709 | 1,192 |

## Verification and private artifacts

Thirteenth integrated SQLite directly reused; SHA-256 be40ee0630cca5977af98992061e2ef7cac42db91a77d1ff1c99e6ff6f2cd130 and delta cf080a4b96a91cca382d0cd76a60354e8e303402f1c87ab06d0144534cfcb88d matched. All 6,709 new raw hashes, role/type, contract, pending membership, prior/held overlap zero, root and representative application checked. Exact queue partition, delta integrity_check, applied quick_check and FK checks pass. Apply committed before final checks timed out; separate read-only finalization verified actual committed state. No reapplication. Bulk11 parts 03/04 still unavailable; independent extraction role/type replay not performed. Compact receipt reproduces decisions against pinned DBs, not a separately executed local full-source replay.

- MC_3D_Residual_Fourteenth_Checkpoint.zip SHA-256 85c0c3b41349aa509a87028269c1354c7a6b6c4406e6be4873db997655414194; CRC and 8 internal checksums pass.
- residual_fourteenth.sqlite SHA-256 02fac5fabba345ad656e1037e0ec72734534cda93ea86e8a4d5777c92932d9c5.
- integrated_fourteenth.sqlite SHA-256 ddd85694f89011cdb8b3d06d49549697367165c50205a8e9c23eba7686e5d1ce.
- MC_3D_Integrated_Fourteenth.sqlite.zst SHA-256 dc4418789f3e1bf9a246cce4be52abdf1bf5dc3c9cbffede1a0b0b9c070d89ab; decompressed hash matches.
- Both private artifacts saved in personal Library: full libfile_7904757e2e608191a03c658af9b88d0d; delta libfile_e07a4cbf270c819185ed55ee49edd59d.
- ZIP contains review_fourteenth.py, apply_verify_fourteenth.py, finalize_fourteenth.py, receipt.py, verification.json, remaining_by_source.csv, README and checksums. Private DB not uploaded to GitHub.

Next: reuse Fourteenth applied DB and only 146,977 unresolved addresses. Existing research, official encyclopedia and main untouched; no 3-E or 3-I start.
