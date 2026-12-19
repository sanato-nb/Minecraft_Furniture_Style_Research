# 3-E thirteenth — F/G existing ledger crosswalk (2026-12-19 KST)

Parent: 63973251a8b27e00da9d6b25e0baccf5885d150d. Pinned research: 176f7f34de2336eb7984c4734e97b6eb156c19f4. PR #140, work/enc-encyclopedia-20261206. Restored the actual twelfth cumulative linked SQLite (SHA256 8adcf71f2f972be9ba0c8d1fc1da56b8c61b2523ade25ea3277c8ec9e7a5f314); prior ZIP SHA256 cc59886bdd6e2813c36444544c12a02ddd82483b6a3c83a8912be6841065faf9 and internal manifest matched.

## Actual results
- 35 pinned existing evidence files; 18,079 new crosswalk records (17,142 scoped agreements, 937 scope-hold agreements, 0 mismatches), 147,322 compared field/aggregate occurrences, not unique research values or newly extracted assets.
- A/G: the entire 4,669-path recorded asset universe matched on typed path and recorded Git SHA (2,390 models, 1,168 blockstates, 1,111 PNG); no independent asset byte read or original JAR authentication in this pass.
- F: all 2,012 Entry1–5 model rows each compared against geometry, source and texture ledger (6,036); all 2,390 final integration model rows compared to entry style rows, historical scope projection, and A identity/priority (7,170). The prior 378 Entry6 model rows are included only in new global projections, not repeating twelfth local relations. Historical visual/status transitions excluded from stable projection; explicit source/renderer/texture holds retained. Geometry N/A for E remains N/A in local ledger; global totals use its recorded zero-count convention rather than claiming geometry was measured.
- C/G: 137 sidecar crosswalks, representing 93 distinct paths of 99 G sidecars. G claims 97 C-linked sidecars, but the three C source ledgers used here cover 93 distinct paths. Remaining six G sidecars not independently linked here; no claim that four missing C-linked paths lack evidence everywhere. No animation timing authentication.
- Four G provenance gap crosswalks for two F models: retained prior empty parent/provider SHA and linked the recorded G SHA separately (no retroactive F certification). 58 ledger-summary/aggregate and five report-to-ledger comparisons. G per-entry recorded counts do not create new evidence of original measurements.
- 11 existing closure holds preserved. No official JAR, runtime renderer, animation playback, new images, new extraction, PZ identity or migration. Existing direct doc metrics 347/419, 1,869 pairs, 1,459 targets, 2,958,062 addresses, 533 unresolved references, 39 isolated docs were not recomputed; no new direct document link claim. Full 3-D base absent; 3-I untouched.
- Applied two new tables to cumulative linked SQLite; 103 prior schema objects and 83 prior table contents verified unchanged in both directions; integrity OK, FK violations zero.

## Reproduce
```
python link_thirteenth.py MC_3E_Linked_Cumulative_Twelfth.sqlite evidence_cache NEW_OUTPUT_DIR
python apply_thirteenth.py MC_3E_Linked_Cumulative_Twelfth.sqlite NEW_OUTPUT_DIR/linked_3e_thirteenth.sqlite NEW_OUTPUT_DIR/MC_3E_Linked_Cumulative_Thirteenth.sqlite
```
All input evidence blobs are checked against the pinned research registry. CSV locators are data record ordinals, report locators physical lines, JSON locators pointers. The checkpoint includes delta, actual cumulative SQLite, evidence, scripts and receipts. D original choices aggregation uses all six entry styles, not the prior global ENTRY1 placeholder. Next: G remaining per-entry/provenance and scope links and other unreviewed 1-3–1-5 ledgers; preserve all existing holds.
