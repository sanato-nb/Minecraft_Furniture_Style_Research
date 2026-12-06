# 연구 인수인계 — 현재 상태
- 브랜치 work/enc-encyclopedia-20261206, PR #140. 최신 HEAD 조회 후 HANDOFF.md 및 STATUS.json을 같은 커밋에서 읽는다.
- V2 ACTIVE. A01~A04 및 B01~B02 PASS. 핵심 6/29 PASS, 신규 연구 지원 0/3, 별도 VAN 생산 0/1 미승인. V1 역사 15 PASS/3 PARTIAL/150 NOT_STARTED 보존. 지식 확보율 미측정.
- 결과: results/A01/approval.json, results/A02/preservation.json, results/A03/access_dispositions.json, results/A04/van_reconciliation.json, results/B01/requirements.json, results/B02/experience_requirements.json. A02 고정 원장 147 ref, 140 PR, 12,187 runs 유지. A03 접근/권리 처분 완료, 원본 byte 복원 미검증.
- A04 중요 업데이트: 비공개 저장소의 최신 원장 및 종료 심사에서 공식 SOURCE 41/41, 전체 공식 41/275 배치와 10,308/32,750 단위 확인. 11-C 3,600/3,600 receipt, 11-D 1,168/1,168 receipt, 11-E 15,284/15,284 후보 처리; 12,557 후보 통과, 2,721 HOLD(530 제외 포함), 6 FAIL. 11-C/D/E 공식 HOLD. 11-F 미착수. 공식 큐 MODEL-0001은 실제 후보 연구의 다음 분석 위치와 다름. 최신 실제 연구는 가구 잔여 정확성 HOLD. 원본 복원/권리/게임 정확성 새 승인 없음. H01에서 기존 원장 재사용 및 필요한 범위만 재검토; H02 별도 승인 전 실행 금지. 비공개 locator/자산 상세는 공개 저장 금지.
- 다음 B03: units/B03.json. B01 4개 제작 목표 및 B02 12개 지식 요구사항·실패 사례·우선순위를 읽고 제작 판단 ID→필수/조건부 입력→품질·검증 기준을 매핑한다. B02 원문 945줄/39,872 bytes SHA256 고정 및 판독 완료; 원본 자산은 독립 검증하지 않음. 실제 제작 버전·기법·수치 임의 확정 금지. PZ ref 최초 열람 후 재조회 404, 원본 사용 시 재확인.
- V2-02/03/04 해당 작업 착수 전 FINAL_AUDIT_RESPONSE.json과 CONTRACT 확인. V2-05 선택 사항.
- 목적: 좀보이드 가구 정체성을 보존하고 MC에 어울리는 Blockbench 제작 지식을 하나의 백과사전으로 통합. 기존 자료 정리는 하네스 비종속; 신규 분석 기존 하네스 우선, 실제 문제만 수정.
- 재개: HEAD → HANDOFF/STATUS → INDEX/현재 unit → CONTRACT/직접 입력. 작업 결과·진행·인계 같은 커밋. main/PR139/V1 원본 불변.
