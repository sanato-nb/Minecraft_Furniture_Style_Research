# 연구 인수인계 — 현재 상태
- 브랜치 work/enc-encyclopedia-20261206, PR #140. 실제 최신 HEAD 조회 후 HANDOFF.md 및 STATUS.json을 같은 커밋에서 읽는다.
- V2 ACTIVE. A01 PASS (실행 승인: results/A01/approval.json), A02 PASS (보존 원장 재사용: results/A02/preservation.json).
- 핵심 2/29 PASS, 신규 연구 지원 0/3, 별도 VAN 생산 0/1 미승인. V1 역사 15 PASS/3 PARTIAL/150 NOT_STARTED 보존. 백과사전 지식 확보율 미측정.
- A02 고정 원장 147 ref, 140 PR, 12,187 run, 16 shard SHA, 역사 단계 15개·계약 11개·기술 한계 7개 확인. main/PR139 현재 기준 유지. 신규 census 금지. 기존 W01 원장과 해당 source pin 재사용, 원본 근거는 실제 지식 추출 시 검토. A02는 지식 확정·권리 승인·원본 복원 아님.
- 다음 A03: units/A03.json 및 기존 V1 resume_manifest.json, V2 SCOPE.md에 기록한 접근 후보를 읽고 출처별 메타데이터 접근/실제 바이트/권리/복원 상태를 분리. 비공개 locator는 승인된 채팅 또는 비공개 원장 참조, 공개 저장 금지. 반복 조회는 새로운 근거가 있는 경우만. A04에서 VAN 실제 중단점 확인; 0/275 역사값을 현재로 사용 금지.
- 남은 감사 V2-02/03/04는 해당 착수 전 FINAL_AUDIT_RESPONSE.json과 CONTRACT 확인. V2-05 선택 사항.
- 목표: 기존 자료를 읽고 추출·비교·종합해 백과사전 지식으로 통합. 기존 자료 정리는 하네스 비종속, 신규 분석에는 기존 하네스 우선 및 실제 결함만 수정.
- 재개: HEAD → HANDOFF/STATUS → INDEX/현재 unit → CONTRACT/직접 입력. 작업 결과·진행·인계 같은 커밋. main/PR139/V1 원본 불변.
