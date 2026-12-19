# 3-E eleventh — existing claim/ledger evidence crosswalk (2026-12-19 KST)

Parent: 91fb2b81ced435456e27185c30ddf2b2f219e0df. Pinned research: 176f7f34de2336eb7984c4734e97b6eb156c19f4. PR #140, work/enc-encyclopedia-20261206. Derived from the actual cumulative tenth linked SQLite, SHA256 9f4bf8798aecd0cdc965cb2ebfdf7337d36069dcc3b718c824465348f8b38f00. The tenth ZIP matched its recorded SHA and internal manifest.

## Results
- 9,323 new comparison records, including 11 stage metadata-only records (missing STATE bodies). 9,312 other records agree **only within their tested field scope**. 101,470 compared field/aggregate occurrences, not unique research values. 86 pinned evidence files. No new asset measurement or source extraction.
- D: 1,156 blockstate summary rows against prior verified original rule evidence, syntactic-state rows and model links; fixed D scope 1,168 paths, remaining 12 not covered by these particular new summary rows. Added explicit scoped report/JSON aggregation. No re-evaluation of prior D original rule or D texture evidence.
- A: 4,832 local face and static model-selection projections; 596 local face/UV/PNG identity projections; 160 shelf assemblies; 288 static endpoint geometry/selection projections; 528 static transition projections; 909 historical measurement/metadata/source crosswalks; 150 integration ledger scope rows; 197 path/SHA or PNG metadata projections; 11 stage metadata records; 496 total A/D aggregate and report comparisons. See rollup for statuses. Aggregates of recorded flags do not independently certify those flags.
- The stage STATE SHA is preserved as metadata and its body is unavailable. No independent world-normal/cullface, z-rotation, runtime, animation timing, pixel, PNG CRC, or frame-key claim. No E exception promoted. No previous representative relationships changed; existing 11 closure holds preserved.
- Previous 3-E metrics remain recorded at 347/419 direct docs, 1,869 doc-dataset pairs, 1,459 targets, 2,958,062 navigable addresses, 533 unresolved references, 39 isolated docs. This pass records evidence crosswalks, not new direct document links, and does not reevaluate those counts or infer a global completion percentage.
- Full 3-D base absent. Existing 3-D/3-I reported figures not independently recalculated. No claim of applying to 3,651,774-address base. 3-I not accessed.
- Applied 12 new tables (11 comparison tables plus source manifest); 89 existing schema objects preserved. New tables match delta both ways; integrity OK; FK violations zero; source manifest matches original registry. The actually applied cumulative linked SQLite is included in private checkpoint, not in GitHub.

## Reproduce
The checkpoint contains the delta SQLite, cumulative linked SQLite, CSVs, focused evidence inputs named by SID, hashes, and validation records. To reproduce without reconstructing rounds 1–10, obtain the exact tenth SQLite separately.
```
python link_eleventh.py MC_3E_Linked_Cumulative_Tenth.sqlite evidence_cache NEW_OUTPUT_DIR
python apply_eleventh.py MC_3E_Linked_Cumulative_Tenth.sqlite NEW_OUTPUT_DIR/linked_3e_eleventh.sqlite NEW_OUTPUT_DIR/MC_3E_Linked_Cumulative_Eleventh.sqlite
```
Both scripts reject existing output DB files. All new evidence files are checked against pinned Git blob SHA; source_eleventh.csv records SHA256 and original Git paths. The checkpoint records source SID/row ordinals or JSON-pointer/report line for each comparison, together with prior evidence links as applicable.

Next: select still-unreviewed exact report field/claim comparisons from remaining A and other non-D ledgers, preserving previous holds and excluding prior reviewed cases. No new extraction, main merge, official encyclopedia migration, or 3-I work.
