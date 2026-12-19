# A03 — 보존 출처 접근·권리 처분
판정 PASS: 출처별 상태와 재개 조건 기록 완료. 실제 자료 복원·사용 권리 승인 판정이 아니다.

- 사용자 제공 비공개 보존 저장소의 현재 접근 가능 확인. Release 18개, 파일 33개, 총 587,077,020 bytes, SHA256 메타데이터 33/33. 기존 R2 파일 크기 및 기록된 digest 일치, 이전 oracle 메타데이터 digest 일치. 실제 bytes 재해시 및 전체 ACL 검증 미수행.
- 이전 W01에서 확인한 Drive 9개, Actions 21개 + 추가 1개 메타데이터 근거 및 TV001 원본 목록 부재 2건을 그대로 재사용. 새 근거 없는 동일 조회를 반복하지 않았다.
- 후속 VAN checkpoint 후보 11개를 메타데이터에서 확인. 가장 뒤의 순번 후보 41은 실제 완료 수 또는 복원 성공이 아니다. A04에서 실제 근거와 진행 범위를 대조한다.

## 출처별 사용 상태
- **A03-PINNED-REPORTS — 기존 공개 연구 문서·원장**: USE_REPORTS_WITH_HISTORICAL_LIMITS. Read actual pinned report when extracting claims; source assets separately verify.
- **A03-PUBLIC-TRANSPORT — 기존 Actions 전송 아티팩트**: HOLD_PAYLOAD_USE_PENDING_ITEM_CHECK. Only when needed, confirm still accessible, permitted type and destination, download via authorized route and compare bytes before restore; prior earliest observed expiry 2026-12-29T02:17:57Z, not current recheck.
- **A03-DRIVE — 기존 승인된 비공개 Drive 보존 폴더**: HOLD_PAYLOAD_USE_PENDING_ITEM_CHECK. Reuse W01 metadata; if needed, use authorized private source access, item-specific rights and exact hash/restore check. No repeated listing without new need.
- **A03-PRIVATE-RELEASE — 사용자가 제공한 비공개 보존 Release 저장소**: METADATA_ONLY; HOLD_PAYLOAD_USE_PENDING_ITEM_CHECK. A04 may reconcile metadata candidates and existing execution records; actual checkpoint contents, rights, hash and restore required before claiming latest verified recovery or production. Private locator not published.
- **A03-TV-ORIGINAL — TV001 역사 원본 아카이브 2건**: HOLD_ORIGINALS; KEEP_EXISTING_REPORTS. Use prior report within its scope; only if essential seek authorized backup or narrowly reproduce the missing evidence. Do not assume expired/deleted.
- **A03-RIGHTS — VAN 원본·파생 자산 보존/사용 권리 및 협업 권한**: HOLD_UNCONFIRMED_USE_OR_TRANSFER. Verify source/license/asset class, exact allowed operation and destination, owner approval if needed, and relevant collaborator roster; no rights changes or raw public copies.
- **A03-MIXED-DB — 전체 혼합 생산 DB/체크포인트**: HOLD_FULL_RESTORE_AND_PRODUCTION. Reconcile latest actual checkpoint in A04; actual scope-specific rights, approved destination, exact bytes/hash, integrity and restore test; separate user production approval.
- **A03-CODEX-EXPERIENCE — 기존 Codex 제작 경험 보고서 (독립 감사 보고서와 별개)**: DEFER_TO_B02; NOT_GLOBAL_BLOCK. Locate actual report and record exact source/hash and allowed read scope in B02, no automatic original asset upload.

기존 문서의 확인된 역사 범위는 유지하며, 실제 자산 이용·권리·복원 검증은 소비하는 작업의 국소 관문에서 처리한다. 공개 저장소에 비공개 locator와 세부 자산 식별정보를 기록하지 않았다. H02 별도 승인 없음. 다음 A04.
