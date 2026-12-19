# 3-E fourteenth — remaining G and mod 1-3/1-4/1-5 crosswalk (2026-12-19 KST)

Parent: a145fc0e965920ffa9e7ed0b454ae2d6441314fa. Pinned research: 176f7f34de2336eb7984c4734e97b6eb156c19f4. PR #140, work/enc-encyclopedia-20261206. Input is the actual thirteenth SQLite (SHA256 cc4f488ff4412ac19a2f75f678996969746f9d1360d29b4677c3eb79a849481c). Previous ZIP SHA256 4c6bf842a7f5a2002419c80be7f8449f971b9c5befb83bf669c80b6968ce7ea3 and its internal manifest verified.

## Results and scope
- 56 pinned evidence files; 17,810 new scoped records; 121,095 field occurrences. 17,597 scoped agreements, 213 explicit-hold agreements, zero mismatches. These are not distinct assets or new measurements.
- 16,572 C catalog ↔ F model source identity crosswalks (AF 1,629; HC 12,394; Macaw 2,549). Path, model key, resource ID, source hash, mod, Minecraft version, entry and recorded geometry grade match within compared fields; 112 non-LOCAL/non-VANILLA geometry grades remain limited. 121 Handcrafted authored source ↔ parent join rows; 444 earlier B state inventory ↔ D state rows (AF/HC only, not claiming Macaw inventory overlap).
- 47 fixed sample cases and 52 option records linked across 1-3, 1-4, 1-5. 22 vanilla control options and 65 control source path/hash projections (not engine verification). Source references to 52 model and 51 local provider catalog rows. 21 findings and 21 review conditions retain scope limits; no new runtime evidence.
- 66 exact G individual entry recount ↔ final per-entry summary fields. These are prior records, not direct asset measurements. 48 other ledger aggregates. 35 report metric comparisons for four previously directly-unlinked documents: A_A02_REPORT, A_A04_REPORT, B_HC_AUTHORED_REPORT and G_GLOBAL_GATE_REPORT. These are separately labeled report-to-audit claims, not original explicit filename citations. Historical A4/B scope qualifications preserved.
- Progress recomputed from actual cumulative DB: original direct citations still 347/419 documents (82.8162%), 1,869 unique doc/target pairs. A separate union of direct citation docs and verified report claim docs increases from 347 to 351/419 (83.7709%); 68 lack these links. A document counts if at least one link/claim is verified; not whole-document certification or full 3-E completion. See progress_fourteenth.json for stage breakdown and 48,737 crosswalk records from rounds 11–14.
- 105 prior schema objects and 85 prior tables verified unchanged. All 11 closure holds preserved. No new source extraction, new image analysis, official JAR or runtime certification, canonical migration or 3-I work. Full 3-D base absent. Earlier navigable-address count, unresolved refs and isolated doc counts not recomputed.

## Reproduce
```
python link_fourteenth.py MC_3E_Linked_Cumulative_Thirteenth.sqlite evidence_cache NEW_OUTPUT_DIR
python apply_fourteenth.py MC_3E_Linked_Cumulative_Thirteenth.sqlite NEW_OUTPUT_DIR/linked_3e_fourteenth.sqlite NEW_OUTPUT_DIR/MC_3E_Linked_Cumulative_Fourteenth.sqlite
```
The checkpoint contains actual new cumulative SQLite, delta, sourced CSV/JSON and gz inputs, scripts, reports and hashes. Next: prioritize remaining 68 documents without direct or claim coverage, together with exact unresolved references; do not grant completion to limitations-only documents or guess ambiguous sources.
