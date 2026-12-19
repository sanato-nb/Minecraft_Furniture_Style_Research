# Organization 3-B bulk identity pass 2

Use the restored pass 1 SQLite and a separate copy. Reproduce from the repository root with the protected baseline Git revision available locally.

```sh
python project/research_master/verify_3b_bulk2.py /tmp/pass1.sqlite /tmp/review --baseline
cp /tmp/pass1.sqlite /tmp/minecraft_research_master.sqlite
python project/research_master/organize_3b_bulk2.py /tmp/minecraft_research_master.sqlite . /tmp/review
python project/research_master/verify_3b_bulk2.py /tmp/minecraft_research_master.sqlite /tmp/review
```

The baseline receipt hashes every ordered, typed row in all 98 existing tables. The output receipt can resume only for the same baseline and result SHA256. It checks original SQL definitions, all old row fingerprints, integrity, and individual foreign keys.

- `org3bh_provisional` extends the prior view while keeping the old identity status. Address granularity stays at source, section, record locator and column or JSON pointer.
- `BULK2_VALUE`, `BULK2_RELATION`, and `BULK2_INSTANCE` identify a single subject, explicit relationship, and declared or study application instance respectively. Existing and new exact positions are mutually exclusive.
- `org3bh_reviewed_source` and `org3bh_pending` distinguish out-of-scope sources from reviewed sections with unsupported positions. `org3bh_contract` documents basis by family. No role or old identity is updated.
- The historical F face contract independently compares the six properties after checking the provider, element index and face direction. Stored numeric declaration flags and rotations are checked as integers. Unmatched properties stay pending and NULL remains distinct from empty text.
- Comparison cases retain the A/B/E case IDs, cohort versions, source pins, and applied state/model/provider. Static measurements and planned runtime checks keep distinct conditions. Raster keys preserve the pinned PNG, UV, pixel box, and applicable frame.
- These links describe the provenance and scope of already recorded values. They do not certify engine behavior or merge semantically similar information.
