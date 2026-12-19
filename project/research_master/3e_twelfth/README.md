# 3-E twelfth — F Entry6 existing document/ledger evidence crosswalk (2026-12-19 KST)

Parent: d07f418b7ee870a4685b95f351ea471dba9b067a. Pinned research: 176f7f34de2336eb7984c4734e97b6eb156c19f4. PR #140, work/enc-encyclopedia-20261206. Input is the actual 11th cumulative linked SQLite, SHA256 a459292a85c4a64c9241e961301f5a54387491c3a64d367e944332875db295a7. The 11th ZIP internal manifest matched.

## Scope and result
- 14 pinned existing evidence files, 3,525 new scoped crosswalk records, 25,333 field/aggregate comparison occurrences (not unique research values). 3,439 agree in tested fields; 86 agree with existing explicit scope holds. No mismatches within tested fields.
- F Entry6: 378 each for model geometry, style geometry, queue identity, style source, model texture set, style texture set and model/style projections; 474 specific model-to-PNG first-frame references; 332 PNG audit row projections; 38 unbound model hold projections; 30 summary-to-ledger aggregate recounts and five report-to-ledger aggregate recounts. Row locators are 1-based data-record ordinals, not physical CSV lines; reports use physical lines.
- 340 models linked to historical first-frame records, 38 unbound; the same 7 E exception models remain renderer-unverified (5 with PNG references, 2 without). No semantic identity certification, real game renderer, official JAR, image regeneration, new pixel check or asset extraction.
- Alpha grouping is strictly the recorded coverage metric (<1 versus =1: 132/200). Ten PNGs with coverage=1 also have nonzero partly-transparent pixels; "no blank region" does not mean every pixel is fully opaque. This distinction is not an asset remeasurement. D original rule choices (678) are summed from STYLE_OBSERVATIONS_F3_ACCEPTED_378; the distinct queue citation-crosswalk count (348) is not treated as original rule choices.
- Existing 3-E direct-doc metrics remain as previously recorded: 347/419, 1,869 doc-dataset pairs, 1,459 targets, 2,958,062 navigable addresses, 533 unresolved references, 39 isolated docs. These were not independently recomputed and the new crosswalk records do not change their denominators. No overall progress extrapolation.
- The full 3-D base is absent; no claim of application to 3,651,774 addresses. 3-I not accessed.

## Reproduce
```
python link_twelfth.py MC_3E_Linked_Cumulative_Eleventh.sqlite evidence_cache NEW_OUTPUT_DIR
python apply_twelfth.py MC_3E_Linked_Cumulative_Eleventh.sqlite NEW_OUTPUT_DIR/linked_3e_twelfth.sqlite NEW_OUTPUT_DIR/MC_3E_Linked_Cumulative_Twelfth.sqlite
```
The checkpoint contains both the new delta and the actual cumulative linked SQLite, the 14 evidence inputs identified by source SID, CSVs, scripts, manifest and receipts. Two new tables were applied; existing 101 schema objects and all 81 table contents were checked and preserved; the 11 closure holds remain. No new direct link claims or canonical modifications. Next: examine still-unreviewed F other entries or G exact report/ledger comparisons, retaining scope and exceptions.
