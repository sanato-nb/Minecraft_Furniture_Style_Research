# 3-E sixth — source summary/ledger reconciliation and P1 historical ledger preservation
Date 2026-12-19 KST. PR #140 initial HEAD 44424e969b143826f8ee711e1b575fa99caaab28; protected pinned research base 176f7f34de2336eb7984c4734e97b6eb156c19f4.

- 367 verified explicit JSON aggregate-to-ledger comparisons: 308 across B entries 2–10, 59 P1 historical ledger dimension/preservation claims. These are source-only existing research claims, not newly extracted values. 24 document anchors; 81 distinct source files used in accepted evidence.
- 16 consecutive P1 ledger transitions v53–v69: 544 unique source paths per transition, 8,704 row-transition comparisons, 2,426,240 prior cell comparisons by exact source_path and column name. All unchanged. Repeated historical cells are counted once per transition, NOT distinct new research values. Raw row/projected row SHA256 proofs and changed-field lists in p1_version_row_sixth.csv and SQLite delta; compact transition table in GitHub.
- 108 missing local original research archive files fetched at pinned commit and checked against Git blob identity (102 summaries, 6 B tables). Only evidence actually used is counted in source_sixth.csv. Unmapped summary fields and unselected files remain unassessed, not accepted. No change to direct document/dataset citation scope (347/419 docs, 1,869 pairs, 1,459 targets; previous 2,958,062 navigable positions), no new source address. Prior 533 deferred references, 39 isolated docs, 11 ordinary 3-D holds, 163,773 3-I holds preserved.
- Applied additive delta to byte-verified fifth integrated DB; exact delta row equality, pinned registry/summary citation checks, P1 raw hash correspondence, integrity_check OK, foreign key violations 0. Original rows modified 0; main, official encyclopedia, original research, new extraction, 3-I untouched.

## Reproduction
This is a delta checkpoint rather than standalone full DB. Reuse the stored fifth integrated DB or reconstruct it using the prior checkpoint sequence. Extract under stage3e_sixth.
    python stage3e_sixth/apply_sixth.py integrated_3e_fifth.sqlite stage3e_sixth/linked_3e_sixth.sqlite integrated_3e_sixth.sqlite
To regenerate proof rows, keep prior checkpoint directories and pinned evidence cache as documented in fifth checkpoint; fetch any absent source in source_sixth.csv from pinned commit using the exact path and blob SHA. Move existing sixth delta aside, run:
    python stage3e_sixth/link_sixth.py
Next: use remaining pinned JSON summaries to map exact report statements, compare source-review ledgers and non-P1 texture/model subsets by explicit fields. Do not force unsupported claims.
