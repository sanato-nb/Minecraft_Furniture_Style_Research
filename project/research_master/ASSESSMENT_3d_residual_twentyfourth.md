# 3-D residual twenty-fourth — 1-1 literal relationship-preserving reconciliation
Base PR #140 HEAD 674c22bb23c76627d4dacfba9bc203f82063e8ff. 23rd applied DB and delta SHA256 verified, re-used. Exclusive 1-1 scope.
 
## Results
All 4,834 pending addresses independently matched archived evidence. The prior 4,584 blocked matches (3,168 door seam, 1,344 wool exact copy, 72 trapdoor face/UV) were rechecked. Additional 250: 180 cube template face/from/to (R002 manifest, R003 user/mirror cube exact SHA, R001/R003 wool geometry matching same cube source template), 70 shelf face/UV (R010 previous R007 covered exact SHA/PNG/element/face/UV/rotation and R004 original template validation). 12 source blobs pinned by Git blob SHA and included as replay inputs. All members and roots matched field/contract/role/type/raw hash and semantic context. R007 face/UV source declarations depend on template geometry, not individual material PNG; evidence for each source row still requires exact PNG SHA. All 1,508 self roots and 3,326 aliases preserved verbatim. No new equivalence merges.
 
Applied only outcomes in address_state: existing self root verified_single_logical_scope, existing alias equivalent_proved. Dedicated literal_3d_review audit table, not inserted into residual_3d_decision (which would override existing representative mapping). No literal modification. Exact queue partition and representative readback PASS. Delta integrity_check, applied quick_check, FK PASS. New confirmed 4,834; cumulative 3,633,766 / 3,651,774 (99.5068698117682%); remaining 18,008. 1-1 0; 1-2 13,934; 1-3 2,834; 1-4 776; 1-5 464. Logical relationships 2,366,881 carried forward, not globally recounted. No new extraction, runtime confirmation, official encyclopedia or original research changes. 3-I untouched.
 
## Replay
Requires exact 23rd integrated DB and 23rd residual delta (from previous checkpoint). Source rows bundled under evidence23/ and evidence22/; prior inventory bundled as prior_vanilla_scope_review.csv. Output paths must not exist.
```
python review_twentyfourth.py integrated_twentythird.sqlite residual_twentythird.sqlite prior_vanilla_scope_review.csv evidence23 evidence22 residual_twentyfourth_replayed.sqlite
python apply_verify_twentyfourth.py integrated_twentythird.sqlite residual_twentyfourth.sqlite integrated_twentyfourth.sqlite
```
Base DB SHA256 3af9debf34ccb3d0a0f979b674a4b9a885e6577af66033b99706ee073528b42e
Base delta SHA256 cba7b472520ae1e032a2010784485a6d5d118ff27deb39da580c5a736f3199d9
Delta SHA256 d2ded7d2e5aaa967cb79c4a83e90385d7708863c97ee6868560107cee6fe0b6d
Applied DB SHA256 ca53a939b1b3edd59a4b2722b2c482189836c26fb64afc52bc0740f637a29dcf
Full applied DB retained in workspace; saved checkpoint is incremental, not a standalone full DB. Retain preceding checkpoint chain.

## Checkpoint receipt
MC_3D_Residual_Twentyfourth_Checkpoint.zip — SHA256 `775b121b62814f7f8544f18fb1bf432fe48f920c98329abd833306c7b353970e`; archive test PASS; saved to user Library. Replay inputs and audit CSV/SQLite included.
