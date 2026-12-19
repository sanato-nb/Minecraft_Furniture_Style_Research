# 3-D residual twelfth — B/C/G retained geometry and scope review

Base: Draft PR #140 at `dbb3ef4ff19089c6ab41e63f14366ca5f423b0ab`. Previous reviewed 3,484,819; pending 166,955; logical relations 2,383,173.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 0 | 32,924 |
| 1-2 | 6,849 | 94,144 |
| 1-3 | 0 | 25,673 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 6,849 | 160,106 |

Cumulative 3,491,668 / 3,651,774 (95.615665%). All new decisions retain distinct row-specific scopes. New logical reductions 0; inherited relations 2,383,173, no independent global root recount. 3-D remains incomplete.

## Evidence

21 complete pinned CSVs, five reports and one JSON audit read. C model source ledgers 1543, 1556, 1579 (732 rows each) matched the six G model ledgers 2087, 2126, 2219, 2233, 2246, 2258 by unique leaf path/SHA, provider path/SHA, and applied face count: 2,196/2,196 matches against 2,390 G keys. G Entry2 recount 2126 and crosswalk 2136 matched 494 models and four face shards 2138–2141: 7,131 unique faces, 6,884 bound and 247 unbound. Some face rows for 169 models have blank provider SHA (3,641 rows); leave all 676 related pending G2 count addresses unresolved. The separate C model-level comparison uses the pinned G model recount with nonblank provider identity for the compared models; it is not a claim that all G2 face evidence is complete. G2 report 2133 read. G Entry1 face relink 2070 has 1,373 unique faces and all NO flags for new_G_PNG_pixels_viewed, matching historical face-link status and existing independent audit 2082. Report 2081 explicitly records later separate PNG binary verification; do not override historical flags or deny later verification. Five C face ledger identities referenced by G1 are registry-checked, not separately read in this round.

B Entry4–6 element ledgers 1432,1449,1463 (493,550,552 rows), model ledgers 1435,1452,1466 and reports 1425,1441,1456 compared. All 1,595 elements match leaf/provider path/SHA, inheritance flags match provider-versus-leaf identity, and runtime flags are false. Static source scopes only; no new extraction, game execution or visual observations.

| Rule | Newly retained scopes |
|---|---:|
| B inheritance | 1,043 |
| B runtime limit | 1,045 |
| C face count | 2,196 |
| G Entry1 historical face relink | 1,373 |
| G Entry2 face counts | 1,192 |

## Verification and artifacts

Eleventh applied SQLite directly reused, SHA-256 dd159dcd10a2679ca1e570ce864c370f1ced3bc8c644f2a848214f68371d61da matched; Eleventh delta SHA-256 f5e9bec563d6d176e4de205f923d30ea674c3fcd2663602dbab72cf0cf1f0af1 matched. New raw hash readback 6,849/6,849, contract, role/type, exact pending membership, root eligibility and representative application checked. Prior and held overlap zero. Exact remaining partition, delta integrity_check, applied quick_check and FK checks pass. Initial apply timed out and SQLite rolled back; verified rolled-back copy byte-identical to Eleventh, then indexed address-level retry committed and passed. No previous research review rerun. Bulk11 split parts 03/04 remain unavailable; independent extraction role/type readback not performed.

- MC_3D_Residual_Twelfth_Checkpoint.zip SHA-256 fac5109cd798c1a1eedf45ceb5b9b83ae5577ed94b9ca2c0fcca5d143cd9cb9a; CRC and seven internal checksums pass.
- residual_twelfth.sqlite SHA-256 c9b6c2f079b0ff1a775cc2b3e4b1771285b5b99710363048e4fe472e257eb4b0.
- integrated_twelfth.sqlite SHA-256 953c9a2cd76618c441eec1b52ca9c1179da3f7b5e41cc0cab954a6f133d31138.
- MC_3D_Integrated_Twelfth.sqlite.zst SHA-256 1f962f4b4b169b7845561363746fed5568fd352cc229494e9078a60bc5ff88df; decompressed SHA-256 matches applied DB.
- Both private artifacts stored in personal Library: full libfile_ffff179687c081918405be04221d8860; delta libfile_d67b29232214819194ae4e411dfd0d50.
- ZIP contains review_twelfth.py, apply_verify_twelfth.py, receipt.py, verification.json, remaining_by_source.csv, README and checksums. Optional --sources independently replays byte-pinned CSV checks; default uses compact actual source comparison receipt. Full optional local checkout replay was not executed in this session. Private DB not uploaded to GitHub.

Next: reuse Twelfth applied DB and review only 160,106 unresolved addresses. Original research, official encyclopedia and main untouched; no 3-E or 3-I start.
