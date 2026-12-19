# 3-F 4차 — 복구값 조건·단위 정규화 1차
기준 3-F 3차 MC_3F_Third_Checkpoint.zip (libfile_f8036947b74c81918c884306db225242), ZIP SHA256 9757b1369b609deae7d8a6d5f971e917fb97c590573c51acb1bf4bb86d385b9a, DB SHA256 6109ba0396aaef2956417830d61f655fee7a4cb0d6652c9d58e2ffb71300f99d. 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4.
- 기존 3-F 2~3차 원문 복구값 849,971개 중 654,423개(76.993568%)에 근거별 이름 있는 조건/자료형/단위 또는 범주 추가. 대상 16개 원장; 기존 명세/연구 코드/텍스처 요약 포함 총 25개 고정 원본 해시 검증. 220,002행의 named scope, 654,423개의 semantic_value, normalized_research_value 뷰를 실제 SQLite에 추가. 단위 비적용 범주/참조는 null로 보존.
- 1-3 D 원장: 1,158 상태, 78,456 규칙/선택 키, 규칙별 선택 개수 일치. 원본 규칙 조건 JSON, 명시 기본값 여부, 모델 원본 경로·SHA 연결. 로컬 모델 78,420건 C와 일치; VANILLA_JAR 32건, UNRESOLVED_MODEL_REF 4건은 원래 선언/상태만 유지 (실제 모델 원본 해결로 주장하지 않음).
- 1-3 C 원장: 모델 키 16,572개 및 부모 체인 16,572개 일치; C_DATA와 분석 코드의 AABB 순서, 좌표, 부모 순서, count/flag 정의 반영.
- 1-4 UV: 2,171개 텍스처 요약 키, 29,117개 고유 texture_id/uv/frame 키. 원본 resource_id/sha/frame 크기 연결, pixel_box 범위 및 알파 분포 합계 검증. UV는 정확한 분수 문자열, 좌표는 정확한 십진 문자열, pixel_box 정수 벡터; PNG 재분석 없음.
- 이전 root/payload/selected/citation 모두 유지, 전체 선택 2,366,870개 JSON·등록 출처 유효성 검증. 기존 3-D 보류 11개, 3-I 분모 외 보류 163,773개 유지. 원문 복구율과 추가 정규화율은 별도 분모. 3-F 1차의 1,516,899개 기존 scope/value 표현도 보존하지만 이번 정규화 대상/완료 수에는 포함하지 않음. 원문 복구값 195,548개는 추가 명세 대조 대기.
- 독립 재대조 654,423개 정상, 무결성 ok, FK 0. 이전의 출처 수준 인용 2,282행 그대로; 문서 인용이 직접 값 근거인 것처럼 확대하지 않음.
- 재현: python normalize.py THIRD.sqlite OLD_EVIDENCE_DIR evidence FOURTH.sqlite (OLD_EVIDENCE_DIR은 3-F 2차 체크포인트 evidence 디렉터리). python verify.py FOURTH.sqlite THIRD.sqlite; python audit.py FOURTH.sqlite. 새 9개 원본 파일 evidence/ 포함. DB zstd -d로 해제. 3-F 2차 ZIP libfile_d085e8b9a808819182fcf01c3f21cdf3. 원본 DB SHA256 및 모든 적용 원본 해시는 semantic_receipts.json/SHA256SUMS.txt 기록.
- 다음: remaining_semantic_by_source.csv 195,548개에 대한 1-1/1-2 원장 및 잔여 1-3/1-4 기존 정의 대조. 근거 부족 보류, 신규 연구/게임 에셋 추출/재분석/main 변경 금지.
