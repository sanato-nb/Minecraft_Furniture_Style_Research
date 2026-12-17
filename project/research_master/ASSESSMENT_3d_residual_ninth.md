# 3-D residual ninth — retained R012/R014 static projection

Base: Draft PR #140 at `559e426ad70c36035bb9ac9466fb15e69dd12854`. Previous reviewed 3,457,716; pending 194,058; logical relations 2,383,173.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 8,450 | 32,924 |
| 1-2 | 0 | 119,646 |
| 1-3 | 0 | 25,673 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 8,450 | 185,608 |

Cumulative 3,466,166 / 3,651,774 (94.917320%). New logical reductions 0; inherited logical relations 2,383,173 (no independent global root recount). All 8,450 newly reviewed addresses are verified single logical scopes; distinct calculation stages and contracts were not collapsed.

## Retained source evidence

Eight complete pinned CSVs were compared: R007 FACE_UV_WORLD_CORNERS (645, b507c53fe826ed3af00ed199be0e74fd0bb4700f), R011 ROTATION_GROUP_MATRICES (675, 99e73caf1f302751fa0aa8a89c7bebd7be61f7b0), R012 HOA_FACE_CORNERS (679, d1bc3ee8c4c696c00419b7fda3ccf76075911878), R012 corrections (682, 42ff02f72476443cb56c491ac8ef1f3d21727473), R012 REBAKED_UV_AUDIT (683, b0a1925d36a0b61b0d5b1db46fc8dbdfffe9fe75), R013 BLOCKSTATE_CHOICE_SLOTS (688, 18f02c6f44fd18f2a522fca81b2f73ba7409f829), R014 INX_D_VERTEX_VALUES (696, 651eb71d749054713494bfd8e7efc2d40b09d0ed), R014 R012_GEOMETRY_CONTEXT_RECHECK (698, e58e181a717f5926846655a51ee8c67c2904309e). Existing R012/R014 reports and reproduction scripts establish the scope of the retained mathematical projection. The complete keys, fixed model and rotations, local/world vertex correspondence, normalized coordinates, UV corner permutations and old/new change flags were checked: 31 variants, 186 faces, 744 corners, 40 UV changes and 32 direction changes. The 40-row correction ledger exactly matches the filtered R012 audit. No new game, class bytecode, PNG measurements or extraction. In particular, source-derived interner output is not a runtime observation.

| Rule | Verified single logical scopes |
|---|---:|
| R012 retained static face projection | 2,684 |
| R014 retained vertex context | 5,208 |
| R014 retained face context | 558 |

## Restoration and verification

Eighth artifacts were unavailable in the new execution environment. Reused retained integrated checkpoint and increments; reconstructed Seventh and Eighth bytes matched prior SHA-256 exactly. No previous semantic review rerun. Eighth SHA-256 644aa4c559b74cc1ee67e0124c15a425c1a14e12b9482cf0d72cc207459808fa. All 8,450 actual field value hashes, role/type, contract, pending state and representatives match; prior overlap 0, held overlap 0. Delta integrity_check, applied quick_check and FK checks passed; apply script reached its post-check CSV output before final hash timeout, hashes completed separately. Bulk11 split parts 03/04 remain unavailable; independent extraction role/type readback NOT performed. No claims of new runtime evidence, or full independent global audit.

## Private artifacts

- MC_3D_Residual_Ninth_Checkpoint.zip SHA-256 7f70b20654a8cb83f802a9b826c3c8aad9af7b588a433fb190b248dbd460b8f9. All seven internal checksum entries and ZIP CRC pass.
- residual_ninth.sqlite SHA-256 5f0907d43d06f12b5bab8e1c5999520d073751dae5fb6bf43619968943f5b303.
- Applied integrated_ninth.sqlite SHA-256 8b04633d937c4390d91f6c693a334f88c9b0bda808ce04b1815d97a0eef2e816.
- MC_3D_Integrated_Ninth.sqlite.zst SHA-256 1d145d4119ee235ab522754abb00b449ba31612eed3d5b82d39faec0976af77e. Decompressed SHA-256 matches applied DB.
- The ZIP contains review_ninth.py, apply_verify_ninth.py, restore_eighth.py, verification.json, remaining_by_source.csv, README, and checksums. Review code supports optional independent byte-pinned CSV replay. Both full applied DB and increment were saved to the personal file library; no private DB uploaded to GitHub.

Next: reuse Ninth applied DB, continue 185,608 unresolved locations only. Obtain missing Bulk11 split parts 03/04 for independent extraction readback when accessible. 3-D remains incomplete. No changes to research originals, official encyclopedia or main; no 3-E or 3-I start.
