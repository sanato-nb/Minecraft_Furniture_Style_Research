# 연구 인수인계 — 현재 상태
- 브랜치 work/enc-encyclopedia-20261206, PR #140. 최신 HEAD 조회 후 HANDOFF.md 및 STATUS.json을 같은 커밋에서 읽는다.
- V2 ACTIVE. A01~A04, B01~B03 및 C01~C03 PASS. 핵심 10/29 PASS, 신규 연구 지원 0/3, 별도 VAN 생산 0/1 미승인. V1 역사 15 PASS/3 PARTIAL/150 NOT_STARTED 보존. 지식 확보율 미측정.
- 결과: results/A01/approval.json, results/A02/preservation.json, results/A03/access_dispositions.json, results/A04/van_reconciliation.json, results/B01/requirements.json, results/B02/experience_requirements.json, results/B03/judgment_requirements.json, results/C01/field_catalog_1.json, results/C02/field_catalog_2.json, results/C03/toc_links.json. A02 고정 원장 147 ref, 140 PR, 12,187 runs 유지. A03 접근/권리 처분 완료, 원본 byte 복원 미검증.
- A04 중요 업데이트: 비공개 저장소의 최신 원장 및 종료 심사에서 공식 SOURCE 41/41, 전체 공식 41/275 배치와 10,308/32,750 단위 확인. 11-C 3,600/3,600 receipt, 11-D 1,168/1,168 receipt, 11-E 15,284/15,284 후보 처리; 12,557 후보 통과, 2,721 HOLD(530 제외 포함), 6 FAIL. 11-C/D/E 공식 HOLD. 11-F 미착수. 공식 큐 MODEL-0001은 실제 후보 연구의 다음 분석 위치와 다름. 최신 실제 연구는 가구 잔여 정확성 HOLD. 원본 복원/권리/게임 정확성 새 승인 없음. H01에서 기존 원장 재사용 및 필요한 범위만 재검토; H02 별도 승인 전 실행 금지. 비공개 locator/자산 상세는 공개 저장 금지.
- 다음 C04: units/C04.json, C01/field_catalog_1.json, C02/field_catalog_2.json, C03/toc_links.json. C03 12부 유지, 23개 페이지 종류·342개 필드 정본 경로·25개 관계 및 12개 검색 차원 논리 설계 완료. C04 공통/도감/유형/부품/재질/기법/스타일/실패/품질 양식과 전체 필드 대응, 상태·분모·권리·판정자·링크 대상 조건 명문화. C05 실제 대표 페이지 및 질의 전 설계 lock 금지. D단계 Work 활용은 제안 단계로 실행 환경이나 승인 변경 없음. Work로 이전 시 동일 원장·권리·범위·체크포인트 계약 적용.
- V2-02/03/04 해당 작업 착수 전 FINAL_AUDIT_RESPONSE.json과 CONTRACT 확인. V2-05 선택 사항.
- 목적: 좀보이드 가구 정체성을 보존하고 MC에 어울리는 Blockbench 제작 지식을 하나의 백과사전으로 통합. 기존 자료 정리는 하네스 비종속; 신규 분석 기존 하네스 우선, 실제 문제만 수정.
- 재개: HEAD → HANDOFF/STATUS → INDEX/현재 unit → CONTRACT/직접 입력. 작업 결과·진행·인계 같은 커밋. main/PR139/V1 원본 불변.
