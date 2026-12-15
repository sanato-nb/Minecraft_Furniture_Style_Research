# Organization 3-B — verified mod-identity checkpoint

Baseline: 8224da5ea46743f9468857a048bc4f1e379a7715, SQLite SHA256 bb1e36bb5c69043bf781e68aab6d13a5553773baee6277b490e208acfde7dbc4.

Run `python organize_3b_mod.py baseline.sqlite result` followed by `python verify_3b.py .` in a directory containing baseline.sqlite, result/minecraft_research_master.sqlite and result/audit.json. Verification uses read-only connections and saves per-table receipts; resume with the same command. The checked output SHA256 is a99197ac17d6445b5ee82465c5458ff7614fe8b52c185599151865a1bdae5a65.

- 17,623 exact recorded asset path/hash links; 186,205 matched subjects; 186,313 projection rows (108 without a subject); 785,443 field positions, of which 476,898 overlap provisional extraction addresses.
- Four source release scopes and three recorded Fabric runtime contexts are kept distinct. No new JAR readback; no semantic merge or aliases inferred from matching bytes.
- Existing 78 tables compared row-for-row; all 82 tables passed foreign key checks; integrity check ok. Previous role classifications and deferred extraction remain unchanged.
- Private backup verified via five ZIP parts and reconstructed SQLite SHA256. Audit contains aggregate results only.

3-B remains partial: vanilla and historical catalog normalization, cross-catalog identity, and same-blob path candidate review remain open. Do not treat address overlap as confirmed semantic duplicates.
