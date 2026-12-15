# 3-B bulk6: vanilla potted applications and door projections

Baseline commit 1c530fd230302721ae57683028456568e66ac50c; SQLite ffd03b4aa82f293802cff6c6e98bdb2198fbd57dce3529c5a96249564ac4668b. Output 3a9fb27d0f1171d8bf35688e346829128458f522c6ba197c708e84f132f4002c. Restore the bulk5 DB as baseline.sqlite in a new working root; run `python organize_3b_bulk6.py root` then `python verify_3b_bulk6.py root`.

- 32,699 new distinct pending addresses: 9,963 potted face bindings, 9,856 R008 door edge pixel UV bindings, 8,736 R011 state-face projections, 4,144 R011 model-face records. All selected pending addresses linked. 15 source blobs rehashed, nine contracts. Source JSON and previous pinned ledger facts cross-checked; no fresh PNG sampling or renderer readback.
- 8,007 values, 19,372 relations, 5,320 recorded instances. 2,941,861/3,815,547 cumulative; 873,686 pending. All 111 prior tables and schema preserved; 113 tables FK checked, integrity ok. Five private backup parts verified, exact reconstructed stream decompressed and hashed. Backup: https://drive.google.com/drive/folders/1pZUuWGV-mvKnWnj24PQnC4UbykbS7jux.
- 3-B remains partial. Next: F_SOURCE_B_C_E_JOIN_150.json (8,658), STATE_WORLD_FACE_PROJECTION.csv (8,530), G_ENTRY2_RECHECK_PART_02.json (8,429), G_ENTRY1_FACE_PNG_CROSS_LINKS.csv (8,379). No new extraction, semantic merge, or encyclopedia updates.
