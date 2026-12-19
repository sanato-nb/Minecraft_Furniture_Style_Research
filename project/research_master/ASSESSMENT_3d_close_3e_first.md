# 3-D close (ordinary queue) / 3-E first — explicit documentary source linkage
Date 2026-12-18. PR #140 prior HEAD 0b9f90d369dda338b55d6136edd8957e4833de65. Original archive ref 176f7f34de2336eb7984c4734e97b6eb156c19f4.

## 3-D closure
Global direct representative recount across all 3,651,774 indexed addresses: 2,366,881 distinct terminal representatives, equal to carried figure; zero missing roots, non-idempotent roots, 3-I overlap. 3,651,763 / 3,651,774 ordinary queue assessed (99.999698777%); 11 previous insufficient-evidence entries retained unchanged and copied into closure_hold (1-2:4, 1-3:7). 163,773 separate 3-I holds preserved. Older non-equivalence / evidence-limited outcome labels remain unchanged; this recount validates structural closure only, not independent semantic proof for every unrelated pair. No new merges or extraction.

## 3-E first actual pass
All 419 Markdown/text research documents in pinned source_registry retrieved (63 verified cached, 356 retrieved from archived revision), Git blob SHA checked. Remaining 132 TEXT-format program/code/other files were not treated as research prose. Exact explicit Markdown links, inline source file tokens, relative paths and same-directory literal filenames resolved against pinned registry; no global basename search/fuzzy/semantic equivalence. Reproduction-code references and document text distinguished. Links are documentary citations/mentions, not claims that every referenced value supports every sentence. Negative, exception, historical, plan and reproducibility contexts remain in original exact line.
- 1,930 citation occurrences / 1,708 distinct document–dataset pairs / 331 linked documents / 1,421 referenced structured source files.
- 336 referenced sources have existing indexed addresses, 185 documents link to such sources. 2,932,425 distinct indexed address locations in referenced source files, including 10 3-D holds; 2,932,415 navigable locations excluding them. 5,863,636 document–address navigation pairs (not new values or equivalences). 129,879 3-I held locations in referenced datasets excluded from navigation.
- 88 documents no exact structured source citation; 653 unresolved reference occurrences retained for subsequent review. 1,085 referenced files have no indexed addresses in the current DB, retained as catalog citations only, not extant DB rows. No extra extraction to fill missing rows. Claim-level mapping remains open.
- Delta stores pinned source identity, document digest, citation line/token, exact excerpt, target scope, unresolved references and closure holds. Actual copy of integrated DB applied; original base tables left untouched, linked_document_address view reads existing canonical address and representative plus original outcome. Exact delta table comparison, cross-stage navigation samples, full SQLite integrity and FK pass.
- No change to original research, main, official encyclopedia, 3-I or 3-0.

## Replay
Checkpoint contains all 419 pinned document bytes addressed by source_registry sid, the delta SQLite, CSV evidence and scripts. Base 32nd full integrated DB required. On a filesystem with adequate free space:
    python audit_3d.py integrated_thirtysecond.sqlite root_audit.json
    python link_documents.py integrated_thirtysecond.sqlite documents linked_3e_replayed.sqlite
    python apply_stage3e.py integrated_thirtysecond.sqlite linked_3e.sqlite MC_3E_Integrated_First.sqlite
The stored delta was actually applied to the full DB (SHA256 in applied_verification.json), not merely planned. Full applied copy exists in temporary workspace /tmp due to insufficient persistent disk for a second 1.6 GB copy. Durable checkpoint is incremental; preserve 32nd base and prior checkpoints for replay. A replayed SQLite may have a different byte hash due to SQLite version/page allocation; table equality is the logical criterion.

Next: resolve 653 explicit unmatched occurrences only with pinned evidence, review 88 no-link docs/132 non-prose sources where relevant, connect individual documented assertions to verified row/field/version/context keys; no forced links.

## Verification receipts
```json
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "population": 3651774,
  "carried_logical_relationships": 2366881,
  "distinct_direct_representatives": 2366881,
  "missing_representative_addresses": 0,
  "nonself_representative_addresses": 0,
  "nonself_representative_affected_addresses": 0,
  "self_mapped_addresses": 2366881,
  "held_3i": 163773,
  "held_3i_overlap": 0,
  "pending_3d": 11,
  "outcome_counts": {
    "F_completion_copy_context_not_verified": 2214,
    "archived_value_differs_from_source": 892,
    "context_not_verified": 505,
    "counterpart_not_verified": 633,
    "derived_value_mismatch": 1234,
    "domain_definition_unverified": 11,
    "equivalent_proved": 159389,
    "explicit_uv_not_declared": 168,
    "incomplete_literal_group": 573,
    "merged": 697847,
    "no_exact_retained_crop_counterpart": 4698,
    "no_explicit_geometry_provider": 872,
    "no_pinned_state_snapshot": 5174,
    "prior_or_unidentified_counterpart": 5127,
    "single_logical_scope": 249412,
    "texture_population_not_verified": 8,
    "verified": 1247661,
    "verified_distinct_declaration": 173263,
    "verified_distinct_derived": 309418,
    "verified_existing_literal_scope": 24802,
    "verified_single_logical_scope": 767873
  },
  "nonself_examples": [],
  "terminal_root_count": 2366881,
  "direct_count_delta_from_carried": 0
}
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "document_total": 419,
  "document_verified": 419,
  "citation_occurrences": 1930,
  "document_dataset_pairs": 1708,
  "linked_documents": 331,
  "target_datasets": 1421,
  "target_datasets_with_indexed_addresses": 336,
  "documents_linked_to_indexed_addresses": 185,
  "indexed_addresses_in_unique_targets": 2932425,
  "pending_3d_in_targets": 10,
  "held_3i_in_targets_excluded": 129879,
  "document_address_navigation_pairs": 5863636,
  "documents_without_exact_structured_citation": 88,
  "unresolved_reference_occurrences": 653,
  "closure_holds": 11,
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "claim_level_equivalence_asserted": 0,
  "raw_new_research_values": 0,
  "by_stage": [
    {
      "stage": "1-1",
      "documents": 158,
      "linked": 125,
      "links": 490
    },
    {
      "stage": "1-2",
      "documents": 198,
      "linked": 151,
      "links": 925
    },
    {
      "stage": "1-3",
      "documents": 46,
      "linked": 40,
      "links": 207
    },
    {
      "stage": "1-4",
      "documents": 7,
      "linked": 7,
      "links": 46
    },
    {
      "stage": "1-5",
      "documents": 7,
      "linked": 7,
      "links": 39
    },
    {
      "stage": "other",
      "documents": 3,
      "linked": 1,
      "links": 1
    }
  ],
  "method_counts": {
    "inline_code": 1267,
    "markdown_link": 571,
    "relative_path": 1,
    "same_directory_explicit_filename": 91
  },
  "context_counts": {
    "document_text": 1926,
    "reproduction_code": 4
  },
  "sample_links": [
    {
      "doc": "research/furniture_mods/phase_1-3/A/A_LATEST_MAIN_STATUS_20261118.md",
      "dataset": "research/furniture_mods/phase_1-3/A/A_LATEST_MAIN_REAUDIT_20261118.json",
      "line": 20,
      "ref": "A_LATEST_MAIN_REAUDIT_20261118.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/A/A_LATEST_MAIN_STATUS_20261118.md",
      "dataset": "research/furniture_mods/phase_1-3/A/A_LATEST_MAIN_SOURCE_REHASH_20261118.csv",
      "line": 20,
      "ref": "A_LATEST_MAIN_SOURCE_REHASH_20261118.csv"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/A/A_LATEST_MAIN_STATUS_20261118.md",
      "dataset": "research/furniture_mods/phase_1-3/F/F_INDEPENDENT_AUDIT.json",
      "line": 36,
      "ref": "../F/F_INDEPENDENT_AUDIT.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/B/source_verification/B_SOURCE_EXIT_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/B/source_verification/B_FIXED_THREE_SOURCE_SCOPE.csv",
      "line": 19,
      "ref": "B_FIXED_THREE_SOURCE_SCOPE.csv"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/B/source_verification/B_SOURCE_EXIT_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/B/source_verification/B_INDEPENDENT_SOURCE_RECOUNT.json",
      "line": 19,
      "ref": "B_INDEPENDENT_SOURCE_RECOUNT.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/B/source_verification/B_SOURCE_EXIT_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/B/source_verification/B_MACAW_ENTRY_QUEUE.csv",
      "line": 19,
      "ref": "B_MACAW_ENTRY_QUEUE.csv"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/B/source_verification/B_SOURCE_EXIT_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/B/source_verification/B_SOURCE_BODY_AUDIT.json",
      "line": 19,
      "ref": "B_SOURCE_BODY_AUDIT.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/C/C_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/C/C_INDEPENDENT_AUDIT.json",
      "line": 35,
      "ref": "C_INDEPENDENT_AUDIT.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/C/C_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/C/C_AUDIT.json",
      "line": 38,
      "ref": "C_AUDIT.json"
    },
    {
      "doc": "research/furniture_mods/phase_1-3/C/C_REPORT.md",
      "dataset": "research/furniture_mods/phase_1-3/C/C_GEOMETRY_REUSE.csv",
      "line": 38,
      "ref": "C_GEOMETRY_REUSE.csv"
    }
  ]
}
{
  "base_sha256": "1100db94420065da257023a94802a97edcd742d5743e2a5f7b70172ca1a39e05",
  "delta_sha256": "3d9868cc25e8bb681cd555d96508347165c124fcb434b7488cd8e2197270b6d8",
  "applied_sha256": "8c8bb5f5b8dc1f5be6c0bd79a041eaa9da4660c7d9360e8bbe3d617960afc2d8",
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "delta_tables_exact": true,
  "base_rows_updated_or_deleted": 0,
  "closure_holds_unchanged": 11,
  "linked_view_readback": "ok"
}

```
Checkpoint ZIP SHA256 e6a6d76769ee925e20ca8336ac40d239a102851038ea58127423b4a5121f5620.
