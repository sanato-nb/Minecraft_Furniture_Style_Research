# 3-B bulk8 — historical element and recorded style identities

Baseline: `eb728619d790d0e6638dead5caa8bcbdb4e6fde6`; SQLite SHA256 `ff06210d11a5bf1d026a777f4d05fcca32ecb748a225f628be35c5a300e66dce`. Result SHA256 `47c8804346c806d46dbefc06d5fd1cf53a4841646a13398984b177ecf03dd976`.

- 14 ledgers, 52,290 pending addresses reviewed; 49,953 newly identified, 2,337 unresolved. Global 3,085,488/3,815,547 (80.87%), 730,059 remaining. All new addresses stage 1-2. 30 source bodies rehashed.
- B historical elements matched to full pinned B element census; F context queue/C/E rows and parent bytes checked; F style fields linked to matching recorded source/geometry/observation ledgers, not new visual verification. v50 face fields checked against B and prior C bindings. Missing D-choice context and unmatched style/texture fields remain pending.
- Independent address audit passed, zero overlap. Old 116 tables and indexes preserved by exact comparison of 744,506 pages; 213 schema entries unchanged. Three added tables passed table-specific integrity and FK checks. Whole-DB integrity and full logical row comparison not run; global verification remains PARTIAL. No additional research extraction or semantic merge.
- Private Drive: https://drive.google.com/drive/folders/1rgixfQPr30417K2IvKwJf1z8pvg2t3uI . Five ZIP parts, remote SHA256 and size match; non-shared. Split restore verified against result DB SHA256. No DB bytes published on GitHub.
- Reproduce: restore bulk7 as `baseline.sqlite` in new root; run `python organize_3b_bulk8.py root`, `python verify_3b_bulk8.py root addresses`, `python verify_preservation_pages.py root`. Restore bulk8 via `python restore.py folder` with zstd.
- Remaining inventory derived from verified prior counts minus new checked addresses. Continue existing 3-B identification; preserve original research, official encyclopedia and main.
