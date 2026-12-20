# 3-F 종료 — 연구값·조건·예외·출처 구조화 (3-G 착수 준비)
기준 7차 ZIP libfile_e88ac978ffe08191ae22ad82c1cd9fb9, ZIP SHA256 c7f89fc0cdf85225c92e94464cb6e47edd707b0b95adee74ef537a4d63616c6f. 기준 DB SHA256 09803299db597a47c5f8b6d0d3bad0f550a05435ff6c9f6f1302cb49189b3184. 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4. 시작 HEAD 8b5e091f780204eda4c0be7c14e1aaafe08b2de2.
## 종료 판정
- 대표 관계 2,366,881개 = 기존 3-C/3-D 선택값 1,516,899 + 3-F 복구 정규화값 849,971 + 3-D 근거 부족 보류 11. 조회 가능 2,366,870/2,366,881 (99.999535%), 복구값 정규화 849,971/849,971(100%). 전체 3,651,774 주소는 상위 3-D 원장 분모이며 이 DB는 대표 관계 기준. 3-I 163,773건은 분모 외 별도 보류(선행 인수인계의 수량, 이번 DB에 포함/재처리하지 않음).
- 기존 12개 물리 테이블 전체 스키마, 모든 기존 행·열 및 기존 뷰 동일, 새 연구값 0. 신규 읽기 전용 뷰 6개 추가. 모든 선택값의 원문 JSON 자료형·조건형 검사 정상, 통합 뷰 2,366,870개 1:1 연결 및 복구값의 의미 조건·정의 출처 연결 일치. SQLite integrity ok, FK 0.
- 기존 1차 1,516,899개는 기존 계약 배열/자료형/값 그대로 연결. 이름 있는 조건·단위·범주까지 3-F 4~7차와 동일하게 추가 정규화했다고 주장하지 않는다. 별도 evidence_json이 null인 750,768개는 원래 3C group/3D component 구조를 유지; null 자체를 출처 미확인으로 단정하지 않는다. 기존 원본 경로·blob 및 증거/계약을 보존. 3-E 인용 2,282행은 출처 수준 링크만 유지하고 개별 값 증거로 승격하지 않는다.
- 출처 2,911개, 생성된 source_coverage.csv 전체 2,911행, stage_coverage.csv 6개 분류행(1-1~1-5 및 other). 보류 11개의 기존 주소, 원본, 필드, 사유를 held_representative_addresses.csv에 기록. 3-G 후보용 topic_seed_inventory.csv 27,246개 기존 (stage, contract, field) 조합 집계. 이는 신규 주제/지식 확정 수가 아니다.
## 통합 조회 계약
- research_master_value: 원본 value_json, condition_json, evidence_json, value_type, condition_type 및 기존 주소 보존. representation으로 두 값 집합 구분; effective_value_json / effective_condition_json은 정규화값이 있는 경우 의미값/명명 조건, 아니면 원본 그대로. semantic_type, unit, definition_sid/path/blob/sha256, scope_evidence 별도 열. 원래 값과 추가 표현을 절대 혼동하지 않는다.
- research_master_address_status: 모든 대표 관계의 조회/보류 상태. research_master_held: 11건 보류 목록. research_master_source_summary, research_master_stage_summary: 대표 관계·복구/기존/보류 수의 집계.
- research_master_citations: 문서/대상 원본 경로·blob 및 source-level 인용 범위. 값별 직접 근거로 join하지 않는다.
- 다음 단계: **3-G 주제별 연구 지식 통합**. 기존 원장 조건·단위·범위·증거를 기준으로 분류하고 이질적 정의/미검증 자료를 강제로 병합하지 않는다. 3-H 정리 결과 종합 검수, 3-I 보류 자료 추가 연구 및 재통합은 현재 보류. 새 연구값/원본 에셋 추출, 이미지 생성, 공식 백과 및 main 변경 금지.
## 복원/재현
zstd -d MC_3F_Completed.sqlite.zst
python build.py SEVENTH.sqlite MC_3F_Completed.sqlite
python verify.py MC_3F_Completed.sqlite SEVENTH.sqlite
python topic_seed.py MC_3F_Completed.sqlite
SHA256SUMS.txt 참고. build.py는 7차 DB를 복제하여 조회 뷰만 생성하며 출력이 존재하면 중단한다.
