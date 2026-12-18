# 3-E fourth — exact report-value / source-field correspondence
2026-12-18; PR #140 starting head de65b9760f51e41d65e128e93edb0e1526fcf951. Frozen source archive 176f7f34de2336eb7984c4734e97b6eb156c19f4.

- 21 priority deferred occurrences reviewed: 8 resolved, 13 still deferred (planned or generated outputs, ambiguous subset, historical unregistered DB). 533 cumulative deferred (441 unregistered JSON/assets + 79 state/version metadata + 13 priority). No additional research extraction.
- 41 isolated docs reviewed; one explicit structured repository path (1166), one explicit eight-document citation list (776); 39 remain without exact links. 13 structured citation occurrences, 12 new distinct document-dataset pairs, cumulative 1,869; 347/419 directly linked (82.8162%); 1,459 targets, 2,958,062 navigable indexed locations (up 1,354), file scope only. 8 document-document citation occurrences.
- 10 tables across 10 source documents: explicit row-key and field-label mapping, pinned report and CSV blob SHA verification; 309 report/field comparisons. 217 full indexed DB proofs (178 exact decimal, 39 report-precision rounding), 48 source matches with merged DB address but missing DB raw hash, 42 source matches without indexed address, 2 aggregate table cells deferred (no single row key). 217 distinct fully verified source cells across 7 documents. Rounding only at printed report precision, never overwrite source value. The remaining 90 source-only matches are NOT claimed as integrated raw hash proofs. Source-only can be read without creating new address/value records. No whole-document semantic certification or gameplay validation.
- Actual SQLite application on copy of frozen 32nd base + first, second, third and fourth additive deltas: exact equality of every copied delta table, 265 fourth claim address/representative readbacks; integrity_check OK; foreign_key_check zero violations. 11 closure holds, 163,773 3-I held unchanged. Original rows modified zero. Main, original research, official encyclopedia unchanged.
- Full applied database is temporary (1.6GB). Durable checkpoint contains only the additive SQLite delta, proof CSVs, exact source evidence cache for this pass, scripts, SHA manifest and applied verification. Preserve 32nd base and first–third deltas. The source bytes and report bytes are pinned; no new measurements.

## Reproduction
Extract prior packages into stage3e_first, stage3e_second, stage3e_third respectively in a common directory; extract this package into stage3e_fourth. Keep integrated_thirtysecond.sqlite in common directory. For regeneration, move existing fourth SQLite aside (script refuses overwrite):
    python stage3e_fourth/link_fourth.py
For application, no original cache needed:
    python stage3e_fourth/apply_fourth.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite stage3e_second/linked_3e_second.sqlite stage3e_third/linked_3e_third.sqlite stage3e_fourth/linked_3e_fourth.sqlite integrated_3e_fourth.sqlite
Byte hash may differ with SQLite version; exact delta table equality required.

Next: extend precise claim/field mappings beyond the 10 selected tables, including explicit count claims against source ledgers and JSON summaries only where scope, unit and definition coincide. Keep 13 ambiguous and 39 isolated cases deferred absent new evidence. 3-I and new extraction remain on hold.
