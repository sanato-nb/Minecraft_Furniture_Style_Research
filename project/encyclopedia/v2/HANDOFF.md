# 연구 인수인계 — 현재 상태
- 브랜치 work/enc-encyclopedia-20261206, PR #140. 최신 HEAD 조회 후 HANDOFF.md 및 STATUS.json을 같은 커밋에서 읽는다.
- V2 ACTIVE. A01~A04, B01~B03 및 C01~C05 PASS. 핵심 13/29 PASS, 신규 연구 지원 0/3, 별도 VAN 생산 0/1 미승인. V1 역사 15 PASS/3 PARTIAL/150 NOT_STARTED 보존. 지식 확보율 미측정.
- 결과: results/A01/approval.json, results/A02/preservation.json, results/A03/access_dispositions.json, results/A04/van_reconciliation.json, results/B01/requirements.json, results/B02/experience_requirements.json, results/B03/judgment_requirements.json, results/C01/field_catalog_1.json, results/C02/field_catalog_2.json, results/C03/toc_links.json, results/C04/templates.json, results/C05/DESIGN_LOCK.json. A02 고정 원장 147 ref, 140 PR, 12,187 runs 유지. A03 접근/권리 처분 완료, 원본 byte 복원 미검증.
- A04 중요 업데이트: 비공개 저장소의 최신 원장 및 종료 심사에서 공식 SOURCE 41/41, 전체 공식 41/275 배치와 10,308/32,750 단위 확인. 11-C 3,600/3,600 receipt, 11-D 1,168/1,168 receipt, 11-E 15,284/15,284 후보 처리; 12,557 후보 통과, 2,721 HOLD(530 제외 포함), 6 FAIL. 11-C/D/E 공식 HOLD. 11-F 미착수. 공식 큐 MODEL-0001은 실제 후보 연구의 다음 분석 위치와 다름. 최신 실제 연구는 가구 잔여 정확성 HOLD. 원본 복원/권리/게임 정확성 새 승인 없음. H01에서 기존 원장 재사용 및 필요한 범위만 재검토; H02 별도 승인 전 실행 금지. 비공개 locator/자산 상세는 공개 저장 금지.
- D01 PASS: results/D01/inventory.json 및 checkpoint.json. 147 ref/12,187 runs 재수집 없이 W01 원장 유지. 지정 경로 53개, Actions 2실행/2job/2artifact 메타데이터 대조. 제한·보류는 결과 원장 참조. C05 baseline과 overlay 적용, 대표 초안은 비정본.
- D02 RUNNING. D02-01 9개 근거를 UTF-8+Git blob 검증 및 실제 판독. 5 CSV schema/행·키, 3 보고서, B02 파생 원장 1개. results/D02/D02-01.json 및 체크포인트 참조. 다음 D02-02: D01의 역사 근거 중 직접 필요한 보고서와 보존 자료 처분. D04에서 주장을 추출·종합.
- V2-04 해당 작업 착수 전 FINAL_AUDIT_RESPONSE.json과 CONTRACT 확인. V2-05 선택 사항.
- 목적: 좀보이드 가구 정체성을 보존하고 MC에 어울리는 Blockbench 제작 지식을 하나의 백과사전으로 통합. 기존 자료 정리는 하네스 비종속; 신규 분석 기존 하네스 우선, 실제 문제만 수정.
- 재개: HEAD → HANDOFF/STATUS → INDEX/현재 unit → CONTRACT/직접 입력. 작업 결과·진행·인계 같은 커밋. main/PR139/V1 원본 불변.
