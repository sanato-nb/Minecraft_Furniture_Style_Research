# 3-E second — scoped explicit references and exact row/cell navigation
2026-12-18. PR #140, prior HEAD 89c874601fd5afc2040d99aa14b642c6965484e3. Archive ref 176f7f34de2336eb7984c4734e97b6eb156c19f4. Reused all 419 pinned document bytes from first checkpoint and prior 3-D/3-E SQLite, no new research extraction.

## Results
- 653 previous unresolved source-reference occurrences reviewed; 77 resolved (61 unique exact ancestor paths, 11 explicit same-stage TEX run refs, 5 complete explicit file ranges), 576 deferred. 98 new citation occurrences, 93 newly distinct document-dataset pairs, cumulative 1,801.
- 342/419 documents have direct structured citations (previous 331); 192 have existing indexed addresses in the cited datasets. 1,456 distinct target files, 2,956,708 existing navigable addresses excluding pending 3-D. Prior 3-I holds not included.
- 181 distinct document-to-document reference pairs (192 occurrences), separate from structured citation. Of the 88 previously unlinked documents, 11 now have structured citations, 5 have exact document-only links, 72 still have neither. Not counted as fully semantically joined.
- Exact hash/identifier sweep directly against address index: 31 exact raw hits, 5 ambiguous candidate groups, no unique literal-only anchors. No forced match.
- Existing archived source cache: 257 of 347 indexed targets available and Git-blob checked; 155 eligible CSV/TSV files with recognized key fields actually inspected. For directly cited files, explicit document tokens matched exact keys in unique physical rows: 135 document-line-to-row occurrences, 104 unique source rows, 23 documents. 590 document-to-cell navigation pairs, 482 distinct indexed cells. Each cell's exact canonical string hash, indexed field, outcome and representative was rechecked. 123 repeated-key candidate occurrences deferred. Range endpoints are exact mentions only, not expansion to every row.
- Row links are scoped navigation, not assertion that all cell values substantiate document sentences; claim/value equivalence is not asserted. Existing values, prior statuses, main branch, official encyclopedia, source research, 3-0 and 3-I unchanged. 11 3-D closure holds remain.
- Full actual DB application, prior delta table equality, new delta table equality, all 590 cell proofs, SQLite integrity and FK check passed. Prior 1st temporary full DB was not persisted across environment restart; rebuilt from pinned base + 1st delta once, added 2nd delta, checked combined DB once. The 1.6GB full copy is temporary; checkpoint is durable incremental, not standalone.

## Replay
Required: original 32nd integrated DB, first checkpoint (including linked_3e.sqlite and documents), pinned archived table blobs (source_cache.json gives original workspace locations; row_source_second.csv provides archived path, Git blob and SHA256; obtain exact same bytes if cache missing).
    python link_second.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite stage3e_first/documents linked_3e_second.sqlite
    python row_anchor.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite linked_3e_second.sqlite stage3e_first/documents source_cache.json
    python apply_second.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite linked_3e_second.sqlite MC_3E_Integrated_Second.sqlite
Stored delta can be applied without original raw source cache; cache only needed for rebuilding the delta. Source cache paths in manifest are relative to original workspace. Applied hash may differ across SQLite versions; table equality is the logical criterion.
Next: evidence-backed contextual resolution of remaining 576 refs and 72 unlinked docs; expand archived table source coverage and precise claim/field joins where explicit proof permits; do not force links or add new research values.

## Verification receipts
```json
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "first_delta_sha256": "3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8",
  "unresolved_reviewed": 653,
  "resolved_occurrences": 77,
  "deferred_occurrences": 576,
  "new_citations": 98,
  "new_document_dataset_pairs": 93,
  "cumulative_document_dataset_pairs": 1801,
  "cumulative_linked_documents": 342,
  "cumulative_indexed_linked_documents": 192,
  "cumulative_target_datasets": 1456,
  "cumulative_navigable_addresses": 2956708,
  "doc_doc_pairs": 181,
  "doc_doc_occurrences": 192,
  "previous_unlinked_documents_reviewed": 88,
  "previous_unlinked_now_structured": 11,
  "previous_unlinked_now_doc_reference_only": 5,
  "direct_unique_literal_anchors": 0,
  "anchor_documents": 0,
  "anchor_distinct_addresses": 0,
  "ambiguous_anchor_candidates": 5,
  "original_research_updates": 0,
  "semantic_claim_equivalences": 0,
  "resolution_methods": {
    "explicit_complete_file_range": 5,
    "explicit_same_stage_run_reference": 11,
    "unique_exact_ancestor_path": 61
  },
  "anchor_methods": {},
  "sample_anchors": []
}
{
  "archive_table_sources_reviewed": 155,
  "row_anchor_occurrences": 135,
  "row_documents": 23,
  "unique_dataset_rows": 104,
  "verified_row_cell_navigation_pairs": 590,
  "unique_indexed_cells": 482,
  "deferred_repeated_keys": 123,
  "claim_equivalences_asserted": 0,
  "examples": [
    [
      473,
      9,
      "S01",
      468,
      "1",
      "case",
      8
    ],
    [
      473,
      9,
      "S09",
      468,
      "9",
      "case",
      8
    ],
    [
      473,
      10,
      "S10",
      468,
      "10",
      "case",
      8
    ],
    [
      473,
      10,
      "S13",
      468,
      "13",
      "case",
      8
    ],
    [
      473,
      11,
      "S14",
      468,
      "14",
      "case",
      8
    ],
    [
      473,
      11,
      "S19",
      468,
      "19",
      "case",
      8
    ],
    [
      473,
      12,
      "S20",
      468,
      "20",
      "case",
      8
    ],
    [
      473,
      12,
      "S25",
      468,
      "25",
      "case",
      8
    ],
    [
      473,
      13,
      "S26",
      468,
      "26",
      "case",
      8
    ],
    [
      473,
      13,
      "S29",
      468,
      "29",
      "case",
      8
    ],
    [
      473,
      14,
      "S30",
      468,
      "30",
      "case",
      8
    ],
    [
      473,
      14,
      "S36",
      468,
      "36",
      "case",
      8
    ],
    [
      473,
      15,
      "S37",
      468,
      "37",
      "case",
      8
    ],
    [
      473,
      15,
      "S38",
      468,
      "38",
      "case",
      8
    ],
    [
      473,
      16,
      "S39",
      468,
      "39",
      "case",
      8
    ]
  ]
}
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "first_delta_sha256": "3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8",
  "second_delta_sha256": "2107673286cb662d2730ffcdef2e9f2221f7469fdaf0148d7c3cf6daba9bc7e8",
  "applied_sha256": "aa9646cdb22a2f8df19ece887818b3e9ed3a6d792426dfc5d83c39ef550938b9",
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "delta_tables_exact": true,
  "original_rows_modified": 0,
  "prior_tables_preserved": true,
  "row_cell_proofs_verified": 590,
  "closure_holds_preserved": 11,
  "held_3i_preserved": 163773
}

```
Checkpoint SHA256 37821f3a358c39dcb0462b699f74e8a36bce8036123fe55fa26a90c967c5e1b4.
