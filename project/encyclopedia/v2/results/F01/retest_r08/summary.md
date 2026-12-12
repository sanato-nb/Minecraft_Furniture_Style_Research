# F01 — R08 정본 활용 재시험

**PARTIAL (공식 F01 유지). 고정 질문 답변 내용 10/10, 실제 SQLite 열람 성공.** 기존 5/10 → 10/10은 동일 작성자의 답변 내용 충족도이며 독립 감사/제작 성공이 아니다.

- 정본 F01-R08-DERIVED-01-1, SHA-256 13afdf184d019706046321b645e68ada579ab3c6470582369fd10da09a80d97b; 24페이지, integrity ok, FK 0, 읽기 전후 불변 true.
- [답변 선고정](answer_lock.json) 70691a2022f40b0132ee828b3d7de5f1b2c90993; 고정 C05 질문과 기준 불변. Actions [47785417062](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47785417062) 실제 기존 Reader 실행. 34개 기준별 필드 참조 확인, 사용 주장 24개, 누락 없음.

| 기준 | 이전 답변 | 이번 답변 | 역추적 |
|---|---|---|---|
| Q1-1 | PARTIAL | PASS | PASS_MAPPED_WITH_SPOT_CHECK_LIMIT |
| Q1-2 | PASS | PASS | PASS_MAPPED_WITH_SPOT_CHECK_LIMIT |
| Q1-3 | PARTIAL | PASS | PARTIAL_LOCATOR |
| Q1-4 | PARTIAL | PASS | PARTIAL_LOCATOR |
| Q1-5 | PASS | PASS | PARTIAL_LOCATOR |
| Q2-1 | PARTIAL | PASS | PARTIAL_LOCATOR |
| Q2-2 | PASS | PASS | PASS_MAPPED_WITH_SPOT_CHECK_LIMIT |
| Q2-3 | PASS | PASS | PASS_MAPPED_WITH_SPOT_CHECK_LIMIT |
| Q2-4 | PARTIAL | PASS | PARTIAL_LOCATOR |
| Q2-5 | PASS | PASS | PARTIAL_LOCATOR |

## 실제 검색

| 검색어 | 페이지 수 | 직접 메타데이터 적중 |
|---|---:|---:|
| 의자 | 16 | 3 |
| offset | 17 | 1 |
| 목재 | 2 | 0 |
| wood grain | 1 | 0 |
| texel density | 1 | 0 |
| 거친 판재 | 0 | 0 |
| 무광 도장 외장 | 0 | 0 |
| 녹색 방석 | 0 | 0 |
| UV | 20 | 2 |
| 피벗 | 10 | 0 |
| 세탁기 | 1 | 0 |
| collision | 11 | 0 |
| UNKNOWN | 24 | 0 |
| zxq_nonexistent_furniture_827 | 0 | 0 |

R07 별칭은 파생 색인으로만 존재. 실제 reader에서 세 제작 표현은 0건; 관련 정보를 직접 페이지에서 읽을 수 있으므로 지식 없음과 구분. broad hit 및 UNKNOWN 문자열 검색 한계 유지.

## 출처 추적 및 오류

24개 사용 주장 → 81개 근거 연결 → 46개 앵커 메타데이터 모두 해석됨. 주요 8개 기존 보고/원장을 실제 다시 읽고 동일 blob 확인, 3개 후보 JSON의 정확한 핀과 해당 레코드 판독. 나머지 고정 참조의 이번 회차 전체 내용 재열람 미완료(광범위 호출 한도); 과거 R08 49핀 검사와 구분. 새 원본 자산 검사 없음.

| 후보 주장 | 실제 저장 locator | 정확한 locator | 판정 |
|---|---|---|---|
| claim-r05-g01-guidance | records[id=R05-G01] | records[id=R05-G01] | EXACT |
| claim-r04-m01-guidance | records[id=R04-M01] | records[id=R04-M01] | EXACT |
| claim-r05-g09-guidance | records[id=R05-G01] | records[id=R05-G09] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r04-m02-guidance | records[id=R04-M01] | records[id=R04-M02] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r04-m07-guidance | records[id=R04-M01] | records[id=R04-M07] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r04-m10-guidance | records[id=R04-M01] | records[id=R04-M10] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r04-m11-guidance | records[id=R04-M01] | records[id=R04-M11] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r06-d12-guidance | records[id=R06-D01] | records[id=R06-D12] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r05-g05-guidance | records[id=R05-G01] | records[id=R05-G05] | WRONG_ROW_LOCATOR_SAME_FILE |
| claim-r06-d10-guidance | records[id=R06-D01] | records[id=R06-D10] | WRONG_ROW_LOCATOR_SAME_FILE |

**8/10 안내 주장에서 같은 올바른 파일 내 첫 레코드의 locator 재사용 오류.** 후보 ID로 실제 내용을 찾을 수 있지만 정본의 정확한 역추적 불충분. 대상별 UNKNOWN 유지, 내용을 임의 확정하지 않음. 상세 [execution.json](execution.json). 기존 E05 및 R08 SQLite, reader, STATUS 및 main 불변. 일회성 읽기 workflow 삭제. 다음 F02 영향 범위에서 locator 오류 및 기존 이관 경로 최소 보완, 별칭은 기존 R07 활용 가능 경로 검토; 영향받은 F01만 재확인. F03 신규 제작 시험은 이번 범위 밖.
