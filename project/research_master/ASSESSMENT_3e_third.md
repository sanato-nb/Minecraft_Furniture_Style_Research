# 3-E third — scoped references and exact verified row-group navigation
Date 2026-12-18. PR #140 prior HEAD e47158d70a1d311336a66fa6941aac37fb4e153d. Pinned research archive 176f7f34de2336eb7984c4734e97b6eb156c19f4. 3-D closure, first and second 3-E deltas unchanged.

## Actual result
- 576 deferred occurrences reviewed; 35 resolved by explicit named phase/version/run scope, including full v44–v69 SUMMARY range (26 pinned files, not merely endpoint); 60 citation occurrences, 56 newly distinct document–dataset pairs, cumulative 1,857. 541 remain: 441 unregistered JSON or asset refs, 79 state/version metadata refs outside research ledger, 11 registered names lacking unique scope, 10 other refs not in pinned structured registry. These are deferred, not forced or extracted.
- 345/419 (82.3389%) directly structured-linked documents; 196 have indexed addresses. 1,458 distinct structured targets; existing indexed navigable address scope 2,956,708 (unchanged; newly referenced sources did not add indexed addresses). 187 distinct doc-to-doc pairs.
- 72 previously no outbound direct/document links reviewed: 3 direct structured now, 28 have inbound document references only, 41 retain no exact link. Inbound links do not imply the source document's claims are linked.
- All 77 previously uncached TABLE sources in second-round indexed target scope fetched from frozen archive and Git blob SHA checked. 334 pinned cache files now available (including JSON/SQLite); 220 eligible cited CSV/TSV tables with recognized key fields reviewed.
- Exact document token + directly cited dataset + identical key field value: 483 new row anchors/groups (347 repeated-key groups, 136 new unique-row occurrences). Repeated-key groups preserve ALL exact matching rows in the key scope, not a unique-row claim. Where different key fields yield different row sets, defer; 9 such occurrences. 19,987 group-to-verified-row navigations, 8,485 unique indexed source rows, 54,213 distinct cell proofs, 54,204 not covered by second-round row anchor cells, 120,394 group-to-cell navigations; across 40 documents. With second round, 54,686 distinct indexed cells verified for row navigation. Original raw hash, field, role/outcome eligibility and canonical representative checked, no new research measurement. Navigation links do not assert all row cells support the sentence; semantic claim equivalence remains unasserted.
- Reconstructed 32nd base + 3-E first + second + third once in /tmp because previous temporary DB did not persist across environment restart. All prior/additive delta tables equal, 54,213 exact address/representative readbacks, group cardinality, 120,394 navigation readback, full SQLite integrity and FK check passed. Original rows unchanged. 11 prior 3-D holds and 163,773 3-I held preserved. Official encyclopedia, original research, main and 3-0/3-I untouched.

## Reproduction
Durable delta checkpoint, not standalone full DB. Required pinned 32nd base and first/second 3-E delta files. Source files only needed to regenerate third delta; source_cache_manifest.csv contains their archive paths, Git blob and SHA256. All document bytes in first checkpoint. For regeneration reconstruct cache paths as needed (source_cache.json) with exact original bytes.
    python link_third.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite stage3e_second/linked_3e_second.sqlite stage3e_first/documents source_cache.json linked_3e_third.sqlite
    python apply_third.py integrated_thirtysecond.sqlite stage3e_first/linked_3e.sqlite stage3e_second/linked_3e_second.sqlite linked_3e_third.sqlite MC_3E_Integrated_Third.sqlite
Stored delta application does not need raw source cache. Applied full DB is temporary; preserve all checkpoint dependencies. Byte hash can vary by SQLite version; logical row equality is the criterion.
Next: prioritize remaining 11 scope-ambiguous registered references and 10 other unresolved refs; avoid repeated review of 520 non-ledger/unregistered refs without new evidence. Review 41 still isolated documents and precise claim/value/condition-to-field correspondence using existing evidence only.

## Verification receipts
```json
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "first_delta_sha256": "3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8",
  "second_delta_sha256": "2107673286cb662d2730ffcdef2e9f2221f7469fdaf0148d7c3cf6daba9bc7e8",
  "reviewed_refs": 576,
  "resolved_refs": 35,
  "remaining_refs": 541,
  "new_citation_occurrences": 60,
  "cumulative_pairs": 1857,
  "cumulative_linked_documents": 345,
  "cumulative_indexed_linked_documents": 196,
  "cumulative_target_datasets": 1458,
  "cumulative_navigable_addresses": 2956708,
  "doc_doc_pairs": 187,
  "prior_unlinked_reviewed": 72,
  "table_sources_reviewed": 220,
  "new_row_groups": 483,
  "new_repeated_groups": 347,
  "new_unique_row_occurrences": 136,
  "row_group_members": 19987,
  "unique_rows": 8485,
  "unique_cells": 54213,
  "new_cells_not_in_second": 54204,
  "group_cell_navigation_pairs": 120394,
  "linked_row_documents": 40,
  "ambiguous_key_groups": 9,
  "semantic_claim_equivalence_asserted": 0,
  "original_research_updates": 0,
  "deferred_types": {
    "not_in_pinned_structured_registry": 10,
    "registered_name_without_unique_explicit_scope": 11,
    "state_or_version_metadata_not_research_ledger": 79,
    "unregistered_json_or_asset_reference": 441
  },
  "previous_unlinked_outcomes": {
    "direct_structured": 3,
    "inbound_doc_only": 28,
    "no_exact_reference": 41
  },
  "examples": [
    [
      1592,
      18,
      "chiseled_bookshelf",
      1598,
      "block",
      1792,
      1792,
      "exact_repeated_key_group"
    ],
    [
      1592,
      25,
      "chiseled_bookshelf",
      1598,
      "block",
      1792,
      1792,
      "exact_repeated_key_group"
    ],
    [
      844,
      40,
      "green_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      27,
      "blue_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      16,
      "glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      24,
      "glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      31,
      "glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      28,
      "green_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      26,
      "black_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      25,
      "red_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      837,
      29,
      "white_stained_glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ],
    [
      829,
      58,
      "glass",
      830,
      "texture_id",
      256,
      256,
      "exact_repeated_key_group"
    ]
  ]
}
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "first_delta_sha256": "3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8",
  "second_delta_sha256": "2107673286cb662d2730ffcdef2e9f2221f7469fdaf0148d7c3cf6daba9bc7e8",
  "third_delta_sha256": "69e2585783d25b6e04b5069f68ea6aa56b8535bfcdf479f542604a573034a7de",
  "applied_sha256": "88d5e2c416985a745b4e4a8e3906efdef17685a8f7a3254362d8ce0f1514632a",
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "delta_tables_exact": true,
  "prior_tables_preserved": true,
  "original_rows_modified": 0,
  "cell_proofs_verified": 54213,
  "group_navigation_pairs": 120394,
  "closure_holds_preserved": 11,
  "held_3i_preserved": 163773
}

```
Checkpoint SHA256 1cecec081969711d499a89fc61f3fcd576309ef8be87f005aab44fec9332c3a9.
