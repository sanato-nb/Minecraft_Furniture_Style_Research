# 3-D residual twenty-fifth — vanilla model and block structure
Base PR #140 HEAD 07d983a68448c0d4546352255071fd8d79002ff5. Exact 24th integrated DB and residual delta reused (both SHA256 checked).
Exclusive 1-2 queue 13,934 addresses inventoried; 5,477 confirmed (4,295 existing literal dependency state reconciliations; 1,182 independent self scopes). Existing literal roots and aliases unchanged. Zero new merges. Remaining 1-2 8,457: 6,049 without specific proof, 1,825 unavailable source snapshots, 367 incomplete/different literal group scope, 216 unsupported JSONL addresses. Inventory includes all addresses; unavailable/unsupported cases are not evidence-confirmed.
 
## Evidence
120 pinned archived blobs available and validated against source registry SHA; source_used lists precise paths and Git blob SHA. Rules: C fixed-scope exact model path+SHA counts 2,411; F archived exact scope parent chain 934; D original archived rule index/alternative and apply 512; F same summary exact model identity 474; F first raster frame copy same PNG SHA 396; C PNG SHA+RGBA width/height 360; original JSON geometry recount 160; F3 archived geometry same provider 144; potted original texture declaration 49; PNG raster area 37. Historical records only; no claim of newly verified rendering or new extraction. Existing literals confirmed only when every pending member has evidence, exact type/role/contract/hash and identical semantic scope key to root. Independent rows retain self roots.
 
## Result
3,639,243 / 3,651,774 (99.65685171097664%); pending 12,531. 1-1 0; 1-2 8,457; 1-3 2,834; 1-4 776; 1-5 464. Logical relationships unchanged 2,366,881 (prior derived, not globally recounted). Delta integrity_check, applied quick_check, FK check, exact queue partition, raw hash and representative readback passed. Main, original archives, encyclopedia, 3-I unchanged. Full applied DB retained locally; this is incremental checkpoint, not standalone full DB.

## Replay
Use exact 24th applied DB and residual delta, and bundled evidence25 files (all loaded inputs). Output names must not exist.
```
python review_twentyfifth.py integrated_twentyfourth.sqlite residual_twentyfourth.sqlite evidence25 residual_twentyfifth_replayed.sqlite
python apply_verify_twentyfifth.py integrated_twentyfourth.sqlite residual_twentyfifth.sqlite integrated_twentyfifth.sqlite
```
Base SHA256 ca53a939b1b3edd59a4b2722b2c482189836c26fb64afc52bc0740f637a29dcf
Previous delta SHA256 d2ded7d2e5aaa967cb79c4a83e90385d7708863c97ee6868560107cee6fe0b6d
Delta SHA256 c5f52c3fff78c76d1ee603d83865f79180cf14de15c2c573dd39b048596e5f7a
Applied DB SHA256 aa09d4aecdb4033e3af0f9074f45743af06a99e6c55817b367cf9c9a2826c6f7

Checkpoint archive SHA256 `3f1655a25863ff9d46d5cb584630e4860d995954abdfab083c2e0325d093655e`; Library save and archive test passed.
