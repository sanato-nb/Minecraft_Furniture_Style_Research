# 3-D residual thirtieth — furniture mod model structure
Base PR #140 HEAD 55e908ce18b02c81151259c873908dd67e236d8b. Exact 29th integrated database and delta SHA checked.
All 2,834 remaining 1-3 locations reviewed; 2,827 confirmed and 7 held. 378 existing literal addresses reconciled (174 existing literal self roots, 204 aliases); 2,449 independent self scopes. Zero new merges and all representative keys preserved.

## Evidence
103 Git blob SHA-pinned existing research inputs (69 newly retrieved archive files, remainder reused). 
- 872 inherited texture-slot and face-UV fields: exact leaf and template identity, original slot map, C geometry provider, v20 face data; intermediate drawer inheritance verified separately.
- 584 archived blockstate model options: exact D blockstate SHA and selector/condition/index plus matching model, x, y, uvlock and weight where supplied.
- 682 versioned geometry fields: exact v11/v15/v20 and C model/element/face identity, original bounds, face/element counters.
- 549 E assembly/element fields: exact E to C/D ledger joins; C rotated element bounds transformed according to original 90-degree option, all 47 case contexts checked.
- 68 HC authored parent fields: separately archived original parent/body SHA and path.
- 42 HC source face fields and 30 pixel rectangle fields: provider, leaf SHA, slot, UV, archived v17 PNG SHA/region and exact integral UV-to-pixel calculation. No new research extracted; no runtime claims.
All scopes refer to existing static research values.

## Held
Seven fields in 150, row 1, source_key V1211-5, element 0: face_count, nonvanilla_1_21_1_angle, outside_raw, outside_rotated, outside_vanilla_1_21_1_coord_limit, raw_bbox, raw_size. Specific independent pinned source identity insufficient for confirmation. Four 1-2 prior holds remain unchanged. No forced confirmation.

## Results
3,650,523 / 3,651,774 (99.965742677%); remaining 1,251. Stage remaining: 1-1 0; 1-2 4; 1-3 7; 1-4 776; 1-5 464.
Logical relationships 2,366,881 carried, no global recount. Full integrity_check on delta and applied DB, FK, exact queue, raw hash and representative verification PASS. No change to original research, official encyclopedia, main, 3-I or other stages.
Full integrated DB locally saved; incremental checkpoint requires 29th full database and delta.

## Replay
    python review_thirtieth.py integrated_twentyninth.sqlite residual_twentyninth.sqlite evidence30 residual_thirtieth_replayed.sqlite
    python apply_verify_thirtieth.py integrated_twentyninth.sqlite residual_thirtieth.sqlite integrated_thirtieth.sqlite

Base integrated SHA256 cd161b7041cbb2ad7119399319bc5ce716b5048ca6f895514d9e6d3187b8af6a
Previous delta SHA256 a245f623d87a62acde11ea504b22c758f34902e40195a152506b28f14d9bde2d
Delta SHA256 bec27b72fa313c1e13459f8addc7379bb213cb0b0d8f9dccf352819b64486f06
Applied DB SHA256 3f575424212d23591d371a98a74ee9ca598a3835433944bbeb7c2237aee5d84b

## Verification JSON
```json
{
  "base_revision": "55e908ce18b02c81151259c873908dd67e236d8b",
  "base_confirmed": 3647696,
  "new_confirmed": 2827,
  "cumulative": 3650523,
  "population": 3651774,
  "remaining": 1251,
  "coverage": 99.9657426773946,
  "new_reduction": 0,
  "logical_relationships": 2366881,
  "stage_new": {
    "1-3": 2827
  },
  "stage_remaining": {
    "1-2": 4,
    "1-3": 7,
    "1-4": 776,
    "1-5": 464,
    "1-1": 0
  },
  "rules": {
    "D_exact_SHA_blockstate_rule_option": 584,
    "E_C_D_exact_case_assembly": 281,
    "E_C_D_exact_rotated_element_scope": 268,
    "HC_exact_archived_face_pixel_rectangle": 30,
    "HC_exact_archived_provider_face": 42,
    "HC_independent_parent_and_source_body": 68,
    "exact_leaf_template_slot_chain_UV": 872,
    "v11_v20_C_exact_model_geometry": 290,
    "v15_v11_v20_C_exact_model_geometry": 144,
    "v20_C_exact_model_geometry": 248
  },
  "reviewed": 2834,
  "skips": {
    "no_specific_proof": 7
  },
  "literal_count": 378,
  "independent_count": 2449,
  "existing_self_roots": 2623,
  "existing_aliases": 204,
  "state_only": false,
  "delta_integrity": "ok",
  "applied_integrity_check": "ok",
  "foreign_key_violations": 0,
  "raw_hash_readback": 2827,
  "applied_representatives_verified": 2827,
  "previous_representatives_preserved": true,
  "literal_rows_unchanged": true,
  "other_stages_unchanged": true,
  "base_sha256": "cd161b7041cbb2ad7119399319bc5ce716b5048ca6f895514d9e6d3187b8af6a",
  "delta_sha256": "bec27b72fa313c1e13459f8addc7379bb213cb0b0d8f9dccf352819b64486f06",
  "applied_db_sha256": "3f575424212d23591d371a98a74ee9ca598a3835433944bbeb7c2237aee5d84b",
  "global_root_recount": false,
  "bulk11_available": false,
  "pinned_archive_inputs": 103,
  "newly_fetched_archived_inputs": 69,
  "existing_case_context_verified": 47,
  "existing_case_context_population": 47,
  "raw_new_research_values": 0,
  "archive_verification_ref": "176f7f34de2336eb7984c4734e97b6eb156c19f4"
}
```

Checkpoint ZIP SHA256 2369eea2e792dbee95c012cbee53228d773f4900e6f7d137ce8c312c5e394fd1 (4,238,651 bytes); private Library saved.
