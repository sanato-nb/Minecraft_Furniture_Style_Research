# 3-D residual twenty-third — 1-1 vanilla texture exclusive full-scope review
Base PR #140 HEAD b114457cd8748d87fb5677bcb2185761b438d60c. Verified 22nd integrated SQLite and delta SHA, reused without reconstruction. Scope is exactly 7,110 prior pending addresses in stage 1-1. No other stage changed.

## Results
Full address-level review inventory: 7,110 (vanilla_scope_review.csv).
- 2,276 newly confirmed as independent historical scopes; zero new merges.
- 4,584 evidence-matched but already-protected literal dependency; kept pending.
- 250 further literal dependencies lacking a field-specific evidence match in this round; kept pending.
- 4,834 remaining 1-1. All 4,834 already exist in literal; 1,508 are literal representative targets, 3,326 are non-self representative aliases. These categories partition the 4,834 here. No prior literal/representative changes. Next step requires separate relationship-preserving reconciliation, not merely rerunning this harness.
- Cumulative 3,628,932 / 3,651,774 (99.37449579300362%); total pending 22,842. 1-2 13,934, 1-3 2,834, 1-4 776, 1-5 464 remain unchanged. Logical relationship count 2,366,881 prior derived count, not global recount.

## Evidence (72 exact historical Git blobs)
- R007 historical mathematical projection (1,040) and R012 archived R007 projections (360), match exact R013 choice / R012 archived source rectangle and texture. These are original mathematical hypotheses, not corrected engine rotations; R011 corrected direction (60) separately cross-checked against R012 and exact archived source rotation matrix. R017 parent chain (168), exact R007 leaf and path SHA and R017 reverse order. R015 collapsed structural odds (49) exact group/selected model/transform/variant. R007 state base uvlock (32) exact prior state selection.
- PNG container (155), dimensions (56), R005 prior container/no-new-pixels (32), R002 archived binary mask count (112), full-face alpha (44); source path, Git SHA, historic SHA256 crosswalk, or exact C catalog. No new image extraction or decoding.
- R008 door world direction (112), R009 patch dimensions (40), R011 same PNG SHA/rectangle mean visible RGB (16), archived static only.
- Matched protected dependencies: R011 seam pattern (3,168), wool R001/R003 full row copy (1,344), R007 patch scope (72); no forced change. Remaining protected without matching rule 742 cube source fields 180 and 1202 shelf patch fields 70.
- Prior membership/representative overlap checks apply to all new decisions. Other stages unchanged. No original research, official encyclopedia, main, 3-I or new research value extraction.

## Replay
Fetch exact blobs from base revision listed in delta source_used to evidence23/<sid>. Files verified against source registry Git blob SHA. Reuse 22nd applied DB and checkpoint delta. Output paths must not exist.
```
python review_twentythird.py integrated_twentysecond.sqlite residual_twentysecond.sqlite evidence23 residual_twentythird_replayed.sqlite
python apply_verify_twentythird.py integrated_twentysecond.sqlite residual_twentythird.sqlite integrated_twentythird.sqlite
```
Base DB SHA256 9a478fb97b9d065a56fb76be53d237cf91ec1c7fcf7d4658a5fcf4ee23b06f46
Base delta SHA256 dda8ce6c8e88bae94d80dda57a13e47cd0692706a52d91e0b0fc400546a6f356
Delta SHA256 cba7b472520ae1e032a2010784485a6d5d118ff27deb39da580c5a736f3199d9
Applied SHA256 3af9debf34ccb3d0a0f979b674a4b9a885e6577af66033b99706ee073528b42e

Verification pass: SQLite delta integrity, applied quick_check, FK, exact prior queue partition, stage confinement, 2,276 raw hashes/types/roles, representative preservation, zero prior/held overlap. Full DB local, incremental package only saved.

## Verification record
```json
{
  "base_revision": "b114457cd8748d87fb5677bcb2185761b438d60c",
  "base_confirmed": 3626656,
  "new_confirmed": 2276,
  "cumulative": 3628932,
  "population": 3651774,
  "remaining": 22842,
  "coverage": 99.37449579300362,
  "new_reduction": 0,
  "logical_relationships": 2366881,
  "stage_new": {
    "1-1": 2276
  },
  "stage_remaining": {
    "1-1": 4834,
    "1-2": 13934,
    "1-3": 2834,
    "1-4": 776,
    "1-5": 464
  },
  "rules": {
    "R002_full_face_alpha_retained": 44,
    "R002_mask_metrics_retained": 112,
    "R003_png_container_retained": 155,
    "R005_no_new_pixels_retained": 16,
    "R005_png_archive_retained": 16,
    "R007_base_uvlock_retained": 32,
    "R007_historical_math_retained": 1040,
    "R008_world_face_retained": 112,
    "R009_patch_size_retained": 40,
    "R011_corrected_world_direction_retained": 60,
    "R011_same_rect_mean_retained": 16,
    "R012_R007_historical_projection_retained": 360,
    "R015_structural_odds_retained": 49,
    "R017_parent_chain_retained": 168,
    "png_dimensions_retained": 56
  },
  "comparisons": {
    "confirmed": 2276,
    "conflicting_source_snapshots": 0,
    "evidence_matched_but_prior_dependency": 4584,
    "pinned_source_documents": 0,
    "prior_dependency": 250
  },
  "skips": {
    "nonindependent": 4584
  },
  "delta_integrity": "ok",
  "applied_quick_check": "ok",
  "foreign_key_violations": 0,
  "prior_or_held_overlap": 0,
  "raw_hash_readback": 2276,
  "applied_representatives_verified": 2276,
  "previous_representatives_preserved": true,
  "base_sha256": "9a478fb97b9d065a56fb76be53d237cf91ec1c7fcf7d4658a5fcf4ee23b06f46",
  "delta_sha256": "cba7b472520ae1e032a2010784485a6d5d118ff27deb39da580c5a736f3199d9",
  "applied_db_sha256": "3af9debf34ccb3d0a0f979b674a4b9a885e6577af66033b99706ee073528b42e",
  "global_root_recount": false,
  "bulk11_available": false
}
```

## Checkpoint
Library: libfile_c10906c8e4408191a228c54fb0826998; ZIP SHA256 3f7fe9968430fc7107d4f48c7b680e9bed0f219cdc8895fbc0cc94f6d0d07a06; 526312 bytes; ZIP CRC passed.
