# Independent 3-B bulk identity checkpoint (chat)

The DB parent is **bulk2** fe2bf63b3c85e3039f9fbd0b8d68afc8021833b2, not the concurrently published checkpoint a62fb89a28b5b4c125defa8cdb238631451d8e66. Baseline SQLite 8aa18190930e75112a8489b39e57856d6b7e02c37cd22f23bcf42c1cca3ef91b. Output 25d91090bd542418538de3e419fd9dd439e0e2efab247867ce62a0222a507141. This directory intentionally leaves the existing bulk3 scripts and receipts intact. Do NOT add the 86,584 positions of the other checkpoint to these totals. Compare address sets and identity contracts before choosing or consolidating checkpoints. No unified bulk3 DB is claimed.

Run `python organize_3b_bulk3.py baseline.sqlite result` and `python verify_3b_bulk3.py .` with the separate baseline and result. Receipt reuse requires exact input and output hashes.

- 147,516 new distinct provisional addresses: 42,612 v19 applied face/raster relations (includes split-ledger replicas), 104,904 P1 recorded revision/metric study instances. 32 source ledgers. No overlap with exact bulk2 addresses. Candidate cumulative 2,837,445/3,815,547 (74.36535%), 978,102 remaining.
- 804 distinct v19 sample keys; 10,082 distinct P1 study keys. P1 links preserve the recorded study revision, metric, pinned model and literal; they do not certify current model properties or engine behavior.
- v69 priority ledger 8,765/10,795 new. Non-numeric placeholders and unavailable origin field remain pending. No new JSON scope or cleanup representative promotion.
- All 103 previous table rows and definitions preserved, 105 tables FK checked, integrity ok, deferred addresses preserved by prior-row comparison, compressed backup restored and five private Drive parts verified.
- No new extraction, semantic deduplication, renderer/JAR readback, encyclopedia integration, or prior checkpoint overwrite. Reconcile the two checkpoints before treating either as a unified next baseline. Independent checkpoint's next largest remaining ledger: v17 handcrafted_16_leaf_face_rects_786.csv (14,134).
