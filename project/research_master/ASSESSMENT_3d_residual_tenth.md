# 3-D residual tenth — D/C texture reuse scopes

Base: Draft PR #140 at `54307f544ba3180aea797622897e5503765f0353`. Previous reviewed 3,466,166; pending 185,608; logical relations 2,383,173.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 0 | 32,924 |
| 1-2 | 8,112 | 111,534 |
| 1-3 | 0 | 25,673 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 8,112 | 177,496 |

Cumulative 3,474,278 / 3,651,774 (95.139458%). All new decisions retain distinct row-level scopes; new logical reductions 0. Inherited relations 2,383,173, no independent global root recount. 3-D remains incomplete.

## Source evidence

Six complete D TEXTURE_C_LINKS CSVs were read from pinned GitHub and joined to five complete C TEXTURE_BINDINGS.csv files (8,843 rows). All 8,112 D rows uniquely match within each D ledger by model path, model Git SHA, slot, C binding source blob, resolved texture and binding status. Entry1 and Entry3 first 48 additionally match raw slot value, slot chain and defining model source. All D new RGBA fields are literal text 0. Six entry reports plus final closure explicitly say C measurements were reused, no new D PNG RGBA. Four retained generation scripts (Entry3 remaining, Entry4, Entry5, Entry6) explicitly assign D_new_PNG_RGBA_decoded: 0.

| D ledger sid | Git blob | New reviewed |
|---|---|---:|
| 1604 | 991f491be2c1e4f74280e8e5c2de233d8c2bed40 | 138 |
| 1675 | 893002c871415d9cbba9ce3b83a625636c62faf4 | 313 |
| 1659 | fcf3c6778ac6b49cd2f19c67b09450fcba5dcf00 | 1,630 |
| 1708 | 51a29e1b34f4083fffeac7549e84094099970c73 | 1,821 |
| 1739 | 208b87fad7ffcff0e3c7e598a5e5a16ac1958127 | 2,023 |
| 1770 | ae9c349de2c6789929c90ee69e7f05d9d6b45031 | 2,187 |

C source pins: 1522 ec6a9afed39ea66850d2df75c0251cba263cd2ac; 1534 e4a57b01cb2e5a2323f468312ac260c2deea22de; 1547 aa3081e18f36a4ae60c4bd2d1a7f9b30ab601bc2; 1560 6fcad329fb3452dad4317491bcbe1cd7f44a1ff2; 1583 75b35e021958cbbcd212bfa0516d7b1ff1de9ace. Distinct D entries/model slots retained: do not conflate zero NEW D decoding with zero original PNG pixels, or merge merely on identical zero. No new original PNG measurement, game execution, model extraction, or official encyclopedia edit.

## Verification and artifacts

Reused existing Ninth DB directly; SHA-256 8b04633d937c4390d91f6c693a334f88c9b0bda808ce04b1815d97a0eef2e816 matched. No reconstruction or prior review rerun. All 8,112 pending addresses matched stored value hashes, contracts, role/type, roots; previous/held overlap 0, applied representatives 8,112/8,112, exact remaining queue partition checked. Delta integrity_check, applied quick_check and foreign-key checks pass. Bulk11 parts 03/04 remain unavailable; separate extraction role/type readback not performed.

- MC_3D_Residual_Tenth_Checkpoint.zip SHA-256 6996f96b2650b8bbc6580a2ea3dcdc4546c24a0529706b85650d7209dab57c1a; CRC and six checksums pass.
- residual_tenth.sqlite SHA-256 60f98b2a58dccc628210865ea4c8612ea830d1f3a44d2c38cae5183f81458745.
- integrated_tenth.sqlite SHA-256 31ac58743ebf420cbf843cad5b7080fc3a886a47b7f2e2c96aa949c5d8d3699b.
- MC_3D_Integrated_Tenth.sqlite.zst SHA-256 0a546dc48a58d21fc2964111d9c88c020975d8ac41866845a3e625df3e0c5b05; decompression hash matches applied DB.
- Both private packages stored in personal Library (full libfile_4c3c369019c081919944c79c746b5b3e; delta libfile_830cacf5bec081919bf28d0e548d05ed). ZIP contains review_tenth.py, apply_verify_tenth.py, verification.json, remaining_by_source.csv, README, checksums. Optional --sources performs independent byte-pinned source replay; default uses compact receipt of actual complete source comparisons. No private DB uploaded to GitHub.

Next: reuse Tenth applied DB and review only 177,496 unresolved addresses. Original research, official encyclopedia, main untouched; no 3-E or 3-I start.
