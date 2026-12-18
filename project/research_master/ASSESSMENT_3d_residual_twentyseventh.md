# 3-D residual twenty-seventh — vanilla model/block structure

Base PR #140 HEAD 5b86ed9a6fc9d2a474854fcf8c8afa50ad621d44. Verified exact 26th integrated DB and delta SHA. Exclusive 1-2 scope.
3,689 pending addresses reviewed; 2,279 confirmed (193 existing literal rows, 2,086 independent self scopes), 1,410 held. Of confirmed locations, 2,181 existing self roots and 98 aliases. Zero new merges; representative keys preserved.

Reused 578 previously cached Git blob-pinned archive inputs. Each loaded file's bytes checked against source_registry Git SHA. Recovered complete original-model archive contexts, exact original faces, parent chains and texture-slot chains, D rule option counts and E exception scope. E missing geometry is retained as a scope limitation, not zero geometry. No runtime claims or new source extraction. 78 addresses held for incomplete/different literal scope; 1,332 for no specific proof.

Result: 3,646,290 / 3,651,774 (99.849826413%); remaining 5,484. Stage remaining: 1-1 0; 1-2 1,410; 1-3 2,834; 1-4 776; 1-5 464. Logical relationships 2,366,881 carried (no new merge, no full root recount).
Delta integrity_check, applied quick_check, foreign keys, exact queue partition and raw hash/representative readback PASS. Main, official encyclopedia, original research and other stages unchanged. Full integrated DB saved locally, not duplicated in ZIP. Incremental checkpoint requires predecessor.

## Replay
Use exact 26th DB and delta, and included pinned archives. Output names must not exist.

    python review_twentyseventh.py integrated_twentysixth.sqlite residual_twentysixth.sqlite evidence27 residual_twentyseventh_replayed.sqlite
    python apply_verify_twentyseventh.py integrated_twentysixth.sqlite residual_twentyseventh.sqlite integrated_twentyseventh.sqlite

Base integrated SHA256 ebdb5f3ab490fc0a05921dc13442c166a30a8a54f1e83e84fda16ad75c04ed7f
Previous delta SHA256 3d1c94da342d7150ddfcdb8f91325ef6c9ce87844a5836db8f33199c28450c85
Delta SHA256 b928e50658435de2063f0ca3a79e56feeacaf4e407f5962ebd6c3b8976929a86
Applied DB SHA256 e92ae99be74f331984c9db7c24ea7948dcbd30cb405ed9807051ffe7bc9cc20d

All rule counts, held status and source-specific residuals are recorded in verification.json and CSVs.

## Checkpoint receipt
Library checkpoint: MC_3D_Residual_Twentyseventh_Checkpoint.zip (12,495,213 bytes), SHA256 `90ff55e8a33d39436853c3857471c901c8a3a6288a78152eb48236433a17d716`; ZIP member verification PASS. Private Library artifact; full SQLite retained in local workspace.

## Actual verification record
```json
{
  "base_revision": "5b86ed9a6fc9d2a474854fcf8c8afa50ad621d44",
  "base_confirmed": 3644011,
  "new_confirmed": 2279,
  "cumulative": 3646290,
  "population": 3651774,
  "remaining": 5484,
  "coverage": 99.84982641313509,
  "new_reduction": 0,
  "logical_relationships": 2366881,
  "stage_new": {
    "1-2": 2279
  },
  "stage_remaining": {
    "1-2": 1410,
    "1-3": 2834,
    "1-4": 776,
    "1-5": 464,
    "1-1": 0
  },
  "rules": {
    "D_prior_C_exact_model_scope": 51,
    "E_fixed_scope_exact_pinned_projection": 14,
    "archived_C_bound_PNG_unique_count": 87,
    "archived_D_rule_option_exact_count": 192,
    "archived_E_D_rule_option_exact_count": 86,
    "archived_E_exception_absent_geometry_not_zero": 143,
    "archived_E_exception_scope": 24,
    "archived_F6_D_raw_rule_choice_exact_count": 140,
    "archived_exact_original_face": 805,
    "archived_original_face_binding_exact_crosswalk": 164,
    "exact_original_model_chain": 45,
    "exact_original_own_elements": 39,
    "exact_original_provider_face_count": 48,
    "original_model_parent_chain_exact": 143,
    "original_provider_element_geometry": 128,
    "original_texture_slot_chain": 94,
    "piston_original_template_face": 60,
    "same_pinned_PNG_raster": 16
  },
  "reviewed": 3689,
  "skips": {
    "incomplete_or_different_literal_scope": 78,
    "no_specific_proof": 1332
  },
  "literal_count": 193,
  "independent_count": 2086,
  "existing_self_roots": 2181,
  "existing_aliases": 98,
  "state_only": false,
  "delta_integrity": "ok",
  "applied_quick_check": "ok",
  "foreign_key_violations": 0,
  "raw_hash_readback": 2279,
  "applied_representatives_verified": 2279,
  "previous_representatives_preserved": true,
  "literal_rows_unchanged": true,
  "other_stages_unchanged": true,
  "base_sha256": "ebdb5f3ab490fc0a05921dc13442c166a30a8a54f1e83e84fda16ad75c04ed7f",
  "delta_sha256": "b928e50658435de2063f0ca3a79e56feeacaf4e407f5962ebd6c3b8976929a86",
  "applied_db_sha256": "e92ae99be74f331984c9db7c24ea7948dcbd30cb405ed9807051ffe7bc9cc20d",
  "global_root_recount": false,
  "bulk11_available": false
}
```
