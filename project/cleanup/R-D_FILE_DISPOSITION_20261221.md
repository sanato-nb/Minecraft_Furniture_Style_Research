# R-D Repository file disposition audit (2026-12-21 KST)

## Scope and method
Enumerated Git trees recursively with subtrees fetched separately where large, including all children of the 1.21.11 historical source tree. All successfully enumerated tree responses were untruncated. Compared content identity via Git blob SHA, not names. Counted file paths and logical uncompressed blob bytes, not repository pack/storage bytes.

| Input snapshot | Files | Logical bytes | Same-blob groups | Extra paths | Extra logical bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cleanup proposal 56fa2075d027bfe3044ccc61507bf8cecdc4e6d1 | 31,333 | 277,161,116 | 477 | 742 | 1,771,084 |
| Encyclopedia work 91eb3223c0f6caae359b10de28374e96087c9372 | 32,765 | 382,613,870 | 488 | 758 | 2,303,384 |

The historical source tree 1.21.11 is shared exactly: 28,163 file paths and 55,681,747 bytes. Keep original asset paths and content; identical bytes across asset names are not equivalent provenance. Both branches also preserve the same 2,911-file research tree (215,972,241 logical bytes).

Excluding the 1.21.11 source tree, the cleanup snapshot has 7 duplicate groups, 7 extra paths and 1,577,254 extra logical bytes; the encyclopedia work snapshot has 18 groups, 23 extra paths and 2,109,554 extra logical bytes. Git object identity does not imply source-role or path equivalence, and Git already represents identical content with the same blob object. Deleting a duplicate path is not equivalent to releasing its full logical bytes from Git storage.

## Non-source-tree exact duplicate groups (encyclopedia work snapshot)
| Group | Blob SHA | Paths | Bytes each | Retention reason | Exact paths |
| --- | --- | ---: | ---: | --- | --- |
| 1 | `79395712dae3ffee5e1ac668f7d1e583358f8578` | 2 | 413696 | historical source path / role | `data/MC_Furniture_Style_Stage1_Research_v8.sqlite` ; `research/vanilla_models/v8/MC_Furniture_Style_Stage1_Research_v8.sqlite` |
| 2 | `b8547af2a74816962c59ce7b8d797e442bba0253` | 4 | 129 | scope-specific residual ledger | `project/encyclopedia/v2/migration/partial/T6A_residual_fields.csv` ; `project/encyclopedia/v2/migration/partial/T6B_residual_fields.csv` ; `project/encyclopedia/v2/migration/partial/T6C_residual_fields.csv` ; `project/encyclopedia/v2/migration/partial/T6D_residual_fields.csv` |
| 3 | `f66b843b4f04851d764d473cca4a961fc27a071a` | 3 | 18435 | historical run / stage evidence | `project/encyclopedia/v2/migration/triage/work_mass_20261213/reread_exclusions.csv` ; `project/encyclopedia/v2/migration/triage/work_mass_2_20261213/reread_exclusions.csv` ; `project/encyclopedia/v2/migration/triage/work_mass_3_20261214/reread_exclusions.csv` |
| 4 | `1664ae6a85788fe4c775983e27b365ad927bd5e6` | 2 | 30 | historical run / stage evidence | `project/encyclopedia/v2/migration/triage/work_mass_3_20261214/exact_decompressed_aliases.csv` ; `project/encyclopedia/v2/migration/triage/work_mass_3_20261214/projection_alias_candidates.csv` |
| 5 | `5421f40815fdbe6fe5bf6356121f306e617d8037` | 2 | 9809 | historical run / stage evidence | `project/encyclopedia/v2/migration/triage/work_mass_4_20261214/completed_cleanup.csv` ; `project/encyclopedia/v2/migration/triage/work_mass_5_20261214/completed_cleanup.csv` |
| 6 | `04ab2c7672876eb3b78927814e3837bb65e1610b` | 2 | 24055 | historical run / stage evidence | `project/encyclopedia/v2/migration/triage/work_mass_4_20261214/research_value_queue.csv.gz` ; `project/encyclopedia/v2/migration/triage/work_mass_5_20261214/research_value_queue.csv.gz` |
| 7 | `82c915547c455f45aeaf59e264f48bf4ca2ab893` | 2 | 8564 | scope-specific residual ledger | `project/encyclopedia/v2/migration/triage/work_mass_4_20261214/residual_04.csv.gz` ; `project/encyclopedia/v2/migration/triage/work_mass_4_20261214/residual_05.csv.gz` |
| 8 | `5857d9b3c589630ecbcec8549d5b7cdbeb50a4af` | 2 | 438227 | historical run / stage evidence | `project/encyclopedia/v2/migration/triage/work_mass_4_20261214/unfinished.csv` ; `project/encyclopedia/v2/migration/triage/work_mass_5_20261214/unfinished.csv` |
| 9 | `fb5ed49fab597dde97f45b47c676121c621b19f2` | 2 | 6407 | historical run / stage evidence | `project/research_master/3e_twentysecond/3F_resume_citation_delta.csv` ; `project/research_master/3f_second/3F_resume_citation_delta.csv` |
| 10 | `b5c1b2758c37c3194ac7b86c722aface76a093ad` | 4 | 916 | historical reproduction entrypoint | `project/research_master/restore_3b_bulk11.py` ; `project/research_master/restore_3b_bulk7.py` ; `project/research_master/restore_3b_bulk8.py` ; `project/research_master/restore_3b_bulk9.py` |
| 11 | `76f97f02031e45507723a675a34593a2b48f8f2a` | 2 | 2922 | historical reproduction entrypoint | `project/research_master/verify_preservation_pages_3b_bulk11.py` ; `project/research_master/verify_preservation_pages_3b_bulk9.py` |
| 12 | `492e55f20ecb07e3100d6f88b37fee3c28253f65` | 2 | 2281 | historical reproduction entrypoint | `project/research_master/verify_preservation_pages_3b_bulk7.py` ; `project/research_master/verify_preservation_pages_3b_bulk8.py` |
| 13 | `2d76e2cd26a091b5493fef79481f1fde9ae8432f` | 2 | 1977 | historical source path / role | `research/furniture_mods/phase_1-3/D/D_EXCEPTIONS.csv` ; `research/furniture_mods/phase_1-3/followup/D_EXCEPTION_RECHECK.csv` |
| 14 | `19f83d22d3815459f45af54e52fa346ffe867ac3` | 2 | 21604 | historical source path / role | `research/vanilla_models/phase_1-2-A_completion/round2/A_CHECKPOINT_26_EVIDENCE_CROSSWALK.csv` ; `research/vanilla_models/phase_1-2-A_completion/round2/A_CHECKPOINT_26_EVIDENCE_INDEX.csv` |
| 15 | `fac87365995fec27225b85e753a036319d1860cb` | 2 | 1048650 | historical source path / role | `research/vanilla_models/phase_1-2-A_completion/round2/A_TO_BCDEFG_HANDOFF_QUEUE.csv` ; `research/vanilla_models/phase_1-2-A_completion/round2/A_TO_BCDEFG_HANDOFF_QUEUE_2390.csv` |
| 16 | `a4a38532310867d08cb36a2a123f9ddbde07e129` | 2 | 78675 | historical source path / role | `research/vanilla_models/v5/05_v4계승_150종_픽셀측정.csv` ; `research/vanilla_textures/v4_150/01_누적150종_픽셀측정.csv` |
| 17 | `98a81f208ff57818f42d5119a8e96ea8de86c2f8` | 2 | 1597 | historical source path / role | `research/vanilla_textures/by_stage/1-1-05/TEX05-R002/EDGE_RGBA_AUDIT.csv` ; `research/vanilla_textures/by_stage/1-1-05/TEX05-R002/SOURCE_LEDGER.csv` |
| 18 | `325c4e92f933beb89c54feb5f166d80c5861e8fa` | 2 | 11055 | historical source path / role | `research/vanilla_textures/v3_100/analyze_vanilla_100.py` ; `research/vanilla_textures/v4_150/analyze_vanilla_100.py` |

## Disposition
- Preserve the 7 groups already on the cleanup base: existing historical names have distinct evidence or input roles. Checked references in ten historical entrypoint/manifest files; four groups have observed filename/path references. Repository code search was rate limited on seven of twelve queries; five returned no matches (not proof of no reference).
- Preserve the additional groups on the encyclopedia work branch: the same bytes may belong to distinct migration stages, residual scopes, or reproducibility entrypoints. The work branch is not the cleanup branch and is not modified.
- Encyclopedia work project directory: migration 574 files (64,168,868 bytes), data 23 (19,518,464), v2 results 229 (12,481,679); these are not automatically duplicate by filename. Residuals and audit proofs may be independent.
- Final private 4-J and 5-G release packages are not imported into this public repository. R-B demonstrated the recovery sets separately.
- No source payload/path deletions are approved by the exact-blob test alone. No direct main change, no source or evidence removed. R-F may propose a smaller active index with historic pinned paths accessible via preserved refs; R-G must verify recovery before any cleanup is finalized. R-H is the separate Library cleanup where historical checkpoint copies can free actual saved-file space.

## Next gate
R-E: check every historical source ref against durable retained ancestry; preserve exact commit reachability and verify before removing obsolete branch names. Do not rewrite history.
