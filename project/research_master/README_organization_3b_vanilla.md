# Organization 3-B — vanilla identity checkpoint

Baseline commit: 40507933691dc0a7214c9a46079b708311b22397. Baseline SQLite SHA256: a99197ac17d6445b5ee82465c5458ff7614fe8b52c185599151865a1bdae5a65. Output SQLite SHA256: 11640d87e58fdcdc847c8e1a358a71a3ece4502f7faa010a7851e6bd390cdab4.

Apply `python organize_3b_vanilla.py baseline.sqlite result`, then `python verify_3b_vanilla.py .`. Keep a separate baseline file and a new output directory. The verification script checks all old table rows, schema and foreign keys and saves resumable receipts. Integrity check and backup restoration were separately verified.

- 4,669 fixed registry path/hash pairs agree with the recorded final readback ledger. 39 additional catalog-only assets are retained, not independently authenticated.
- 199,689 verified values and 236,346 vanilla cleanup values retain original identifiers and qualifiers, linked to 42,426 subjects. The 198,374 existing explicit verified-to-cleanup links match the original identity, metric, unit and value.
- 36,414 subjects have matching selected ledger rows; 6,012 remain catalog-qualifier-only. 29 selected ledgers, 57,918 matched rows, 56 unmatched, 376,191 provisional field positions in matched rows. Subject association does not establish metric or fact equivalence.
- 1,026 mod shared-byte groups retain distinct asset paths; no aliases inferred or merged. Remaining historical catalog and provisional identity coverage is open. Deferred extraction is untouched.
- Existing 82 tables row-for-row equal; 89 tables FK checked with zero errors; integrity ok. Five private backup parts and restored DB hashes match.

3-B is partial, not complete. No fresh engine or official JAR readback and no semantic deduplication.
