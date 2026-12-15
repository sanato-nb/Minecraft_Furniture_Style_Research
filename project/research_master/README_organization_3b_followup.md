# 3-B identity follow-up

Use the SQLite restored from the vanilla checkpoint and a separate byte-for-byte copy. The input directory holds the checkpoint exports `vanilla_assets_pending.csv`, `vanilla_subjects_catalog_only.csv`, and `vanilla_selected_rows_unmatched.csv`. Set the Git checkout to a repository that contains commit `fed325720b8bc57bb34a7e6a864d87afe33b4f4a` so recorded vanilla source blobs are available.

```sh
python project/research_master/organize_3b_followup.py /tmp/check/minecraft_research_master.sqlite . /tmp/check/checkpoint_lists /tmp/check/reports
python project/research_master/verify_3b_followup.py /tmp/check /tmp/check/reports
```

The second command expects the unchanged input at `/tmp/check/baseline.sqlite`. Receipts resume only when both file fingerprints and the baseline schema count agree.

- `org3bf_releases` separates pinned source, runtime and vanilla tree scopes. `org3bf_assets` and `org3bf_subjects` keep catalog namespaces in their keys.
- `org3bf_catalog` inventories each verified or cleanup value once. A mod asset link is asset-level. A historical key refers to an exact typed key in a named source table and retains that table's scope. The original metric and unit remain available.
- `org3bf_provisional` indexes the existing C/K/R/V addresses. Its status distinguishes projected mod cells, historical named metrics, row context, competing contexts and addresses without a contract. Exact addresses do not establish semantic equivalence of values.
- `org3bf_row_review` retains the original selected-row decisions, including missing mod geometry keys. The correction of omitted multipart `when` uses the pinned JSON and the original catalog's explicit default convention. A G ledger's raw apply option must agree with the tracked source.
- `org3b_shared_mod_bytes_members` is the unchanged source for shared-byte path investigation. No asset paths are aliased or merged.

The role and deferred tables remain the same. Addresses without a field-specific identity contract can be examined using the per-source coverage export and the original position view, including JSON pointers. 3-C can start by filtering fully scoped catalog records and projected mod cells. Asset and row contexts remain separately marked.
