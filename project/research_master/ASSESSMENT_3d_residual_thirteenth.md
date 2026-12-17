# 3-D residual thirteenth — v22 exact combined/shard measurement copies

Base: Draft PR #140 at `5ae0a370f2159c3eabcc310775e8da0148251d91`. Previous reviewed 3,491,668; pending 160,106; logical relations 2,383,173.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 0 | 32,924 |
| 1-2 | 0 | 94,144 |
| 1-3 | 6,420 | 19,253 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 6,420 | 153,686 |

Cumulative 3,498,088 / 3,651,774 (95.791470%). New logical reductions 3,424. Logical relations 2,379,749 derived from previous count minus reductions; not an independent global root recount. 3-D remains incomplete.

## Evidence

Six complete pinned v22 CSVs, historical report and audit directly read. Combined sid 363 (cea13d691d2c9ba9fbb71190a3f7669c2b0d0173) and five split face measurement ledgers 371–375 (e11cf38efecca91d70ac6465db8d734dbf96fcd1, af19bc6a645217eb9c3c34a90fd2ea377628e2a2, 3c885dbc4423cb0740af88e6ae0113cb8893ea43, 8d2878c3b01a49e6f2b0a4965025d65bd1a2e11e, 718e8d6ee700cca4c35811fa3e77aea8ab74a61f) agree by exact header and full-row concatenation: 52+44+56+44+18=214 rows, 29 fields per row. Unique leaf/parent SHA, element/face, PNG SHA and original UV identity retained. Historical report 361 (ea1334197b74e8eb626907ce6fdf57c64694e584) and audit 381 (e9cb3bb96c900aed27def16b308c6a886734eecf) define v22 measurement scope. No merge across distinct faces just because raw values match.

| Rule | New decisions | Logical reductions |
|---|---:|---:|
| Combined ledger representative | 2,996 | 0 |
| Split ledger copy to new representative | 2,996 | 2,996 |
| Split ledger UV flags to existing representative | 428 | 428 |
| Total | 6,420 | 3,424 |

All records belong to stage 1-3. Existing 428 confirmed representative UV reversal/zero-area addresses were reused, not counted again. Actual PNG measurements and runtime scope are historical only: no fresh image measurement or game execution.

## Verification and artifacts

Twelfth SQLite directly reused, SHA-256 953c9a2cd76618c441eec1b52ca9c1179da3f7b5e41cc0cab954a6f133d31138; Twelfth delta SHA-256 c9b6c2f079b0ff1a775cc2b3e4b1771285b5b99710363048e4fe472e257eb4b0 matched. New raw hash readback 6,420/6,420, contract, role/type, pending membership, prior/held overlap zero, representative application and root resolution passed. Exact queue partition, delta integrity_check, applied quick_check and FK checks passed. Two initial apply attempts timed out before commit; the output remained byte-identical to Twelfth. Switched to batched per-source indexed reads and successfully committed. No prior semantic review rerun. Bulk11 split parts 03/04 remain unavailable; independent extraction role/type readback not performed.

- MC_3D_Residual_Thirteenth_Checkpoint.zip SHA-256 626fe48673c8cbf210e41e4900d706cb6cd0e1e253f46e26e85ad20c3ebcab26; CRC and seven internal checksums pass.
- residual_thirteenth.sqlite SHA-256 cf080a4b96a91cca382d0cd76a60354e8e303402f1c87ab06d0144534cfcb88d.
- integrated_thirteenth.sqlite SHA-256 be40ee0630cca5977af98992061e2ef7cac42db91a77d1ff1c99e6ff6f2cd130.
- MC_3D_Integrated_Thirteenth.sqlite.zst SHA-256 70ab6b5234b2986d660713dd922e791aee7904e4404fd9a236b0b964a789fba1; decompressed hash matches applied DB.
- Both private artifacts stored in personal Library: full libfile_a7b920dcdb548191b456a8e521d03fec; delta libfile_e70c6cebac0c8191bbe8be12e66c9f15.
- ZIP contains review_thirteenth.py, apply_verify_thirteenth.py, receipt.py, verification.json, remaining_by_source.csv, README and checksums. Optional --sources independently replays byte-pinned CSV comparison; not executed against a separate checkout. Private DB not uploaded to GitHub.

Next: reuse Thirteenth applied DB, only 153,686 unresolved addresses. Original research, official encyclopedia and main untouched; no 3-E or 3-I start.
