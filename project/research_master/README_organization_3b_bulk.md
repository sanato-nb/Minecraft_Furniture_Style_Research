# 3-B bulk position identity pass 1

Apply the increment to a copy of the 3-B follow-up database with SHA256 `a0e537eb1422b5ef7a270355cdca7f07c81f4e5d6232bc90490d555184edcf43`. Keep the restored baseline separately as `baseline.sqlite`.

```sh
python project/research_master/organize_3b_bulk.py /tmp/check/minecraft_research_master.sqlite . /tmp/check/reports
python project/research_master/verify_3b_bulk.py /tmp/check /tmp/check/reports
python project/research_master/verify_3b_bulk_catalog.py /tmp/check/minecraft_research_master.sqlite /tmp/check/reports
```

The repository argument supplies the pinned vanilla source Git objects. The database supplies the original research ledgers and all prior identity evidence. File identifications and paths are pinned to this exact baseline.

- `org3bg_provisional` returns one row per original C/K/R/V address, with old and new status. `org3bg_tabular` stores column indices grouped by scope and `org3bg_json` stores exact pointers. Existing roles and values stay in their original tables.
- `NEW_EXACT_VALUE` is a field with a specific subject. `NEW_EXACT_RELATION` is one position scoped to an explicit relation or applied instance, with its operands recorded. `CONDITIONAL_TEXTURE_REF` keeps the reference and face scope where an exact PNG mapping was not resolved. `HISTORICAL_METRIC_ONLY` is local to its existing historical table and keyed row.
- `org3bg_cleanup_address_evidence` points to the corresponding cleanup representative without creating or merging research facts. It retains the original conditions, metric, unit and origin.
- Covered families include 1-3-C source geometry and its ordered parent chain, 1-3-D rule/option declarations, 1-3-F typed replay, 1-4 PNG and frame/region measurements, vanilla face/element and static projection ledgers, and source-backed JSON and JSONL. Applied geometry keys include leaf and actual provider. A blockstate application records the state, rule and option independently of the model selected.
- The accumulated completion rate counts old projected cells and exact new value or relation addresses. Conditional texture references, row-level context, local historical metric scopes, and unconfirmed subjects are reported separately. Source reuse remains version scoped. This process reuses existing research evidence and reads tracked JSON as provenance; it does not run the Minecraft engine or reauthenticate a JAR.

Private CSVs show original ledger paths, section-level coverage, remaining addresses by ledger, and contract counts. The Git audit contains aggregate counts and the preservation receipt.
