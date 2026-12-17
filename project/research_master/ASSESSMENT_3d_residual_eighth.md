# 3-D residual eighth — bounded historical UV copy review

Base: Draft PR #140 at `333f1c1f323ad8acc7032db168dd2503fb584e95`. Previous reviewed 3,455,088, pending 196,686, logical relations 2,384,487.

| Stage | Newly reviewed | Pending |
|---|---:|---:|
| 1-1 | 2,628 | 41,374 |
| 1-2 | 0 | 119,646 |
| 1-3 | 0 | 25,673 |
| 1-4 | 0 | 6,198 |
| 1-5 | 0 | 1,167 |
| Total | 2,628 | 194,058 |

Cumulative address coverage 3,457,716 / 3,651,774 (94.685925%). New reductions 1,314. Logical relation count 2,383,173 is derived from the preceding count minus new reductions; not an independent global root recount. 3-D remains incomplete.

## Evidence
Both complete pinned CSVs were read from GitHub: R007 FACE_UV_WORLD_CORNERS.csv (sid 645, blob b507c53fe826ed3af00ed199be0e74fd0bb4700f) and R012 REBAKED_UV_AUDIT_186.csv (sid 683, blob b0a1925d36a0b61b0d5b1db46fc8dbdfffe9fe75). Reports at sid 646 (04c3353e610bb3144610fff8579d433f205ef85d) and 684 (64cb9c8e67ff9b18159909ab1eff49b710a76598) explicitly identify frozen historical R007 columns. Unique block/property/variant/local-face keys, model namespace, X/Y rotation, Z=0, source PNG, and static non-ingame scope agreed for 186/186 rows. Nine copied columns matched in all 1,674 pairs. Excluded 360 pairs on 40 rows because the existing contracts differ (LEDGER_PROJECTION versus VANILLA_STATIC_FACE). Retained both sides of those pairs pending. R012 corrected values are not merged with historical R007; this is not a certification of the old UV method's physical correctness. The 146 same-contract rows yielded 1,314 original historical anchors and 1,314 copy mappings. No new game execution, PNG measurement or extraction.

## Restoration and verification
The actual Seventh ZIP matched its prior SHA-256; all 18 checksums passed. Reused the prior integrated baseline plus seven increments and reconstructed Seventh byte-identically, SHA-256 fee6da83a2f020ccd08f51636a57afa82386449a1ae9b623470a572de45f42a0. Checked pending addresses and applied representatives. Independent full pinned CSV values agreed with the stored raw hashes for 2,628 new addresses. Contracts, field roles and types were checked against restored address_state. Bulk11 metadata was found but split parts 03 and 04 were not accessible; independent original extraction role/type readback from Bulk11 was NOT performed. This is a bounded source-copy decision, not a full independent semantic replay. Prior/held overlap 0; representative application 2,628/2,628; delta integrity_check, applied quick_check and foreign-key checks pass.

## Private checkpoint
- MC_3D_Residual_Eighth_Checkpoint.zip SHA-256 88fa3961e8505db27fcf602525159d79cd6377912703ae7947558755536482e9; ZIP CRC and all six internal SHA-256 checks passed.
- residual_eighth_certified.sqlite SHA-256 8639b90c4d266214b1b5bf7523c5a5a285744607b278e186170344c431cde5c4.
- Applied integrated_eighth.sqlite SHA-256 644aa4c559b74cc1ee67e0124c15a425c1a14e12b9482cf0d72cc207459808fa.
- Separate MC_3D_Integrated_Eighth.sqlite.zst SHA-256 a7e29a8f88fa9b847b1c1849187ef5a47b90343cc15196f54a3a1456cc97037b; decompressed SHA-256 matches applied DB.
- The incremental package contains review_eighth.py (optional independent pinned CSV replay), apply_verify_eighth.py, verification.json, remaining_by_source.csv, README and SHA256SUMS. DB and private checkpoint are not uploaded to GitHub.

Next: obtain missing Bulk11 parts 03 and 04 for independent raw extraction readback; reuse the full applied Eighth DB and remaining queue. Continue only the remaining 194,058 addresses. Original research, official encyclopedia and main unchanged in this review. No 3-I work or 3-E start.
