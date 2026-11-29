# DBD-001 7단계 최종 승인 심사 v1.1

승인 계약 고정 commit e196e155b3a3eeecb2f96cda2df615ef5af1f387, JSON blob ae1ffee3c1f5442789712c5d25ceb1c55e0c8f83. 실제 시험 코드 commit 7b9ecdd08622dfec21d28c932c07857322ab7223, [Actions #46209735212](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46209735212). 기존 계약 v1.0과 전체 시험 판정은 변경하지 않는다.

## 판정
| 관문 | 결과 |
|---|---|
| 기존 v1.0 전체 품질 | PARTIAL / CLOSED_PARTIAL, PASS 7·PARTIAL 9·HOLD 0·FAIL 0, 승인 미충족 |
| v1.1 제한된 DB 설계 | DESIGN_APPROVED_BOUNDED |
| 운영 구현 | NOT_APPROVED |
| 연구 결과 | NOT_APPROVED |
| 8단계 | VANILLA_SOURCE_PRESURVEY_ONLY (착수 가능, 실제 수행 없음) |

- G01 MET: 19/19 pinned Git blobs, 14/14 area map, 16 fixed IDs
- G02 MET: 16/16 bounded design evidence rows accepted; original 7 PASS/9 PARTIAL unchanged; no FAIL/HOLD
- G03 MET: four prior run logs match permanent evidence; H-B01/02 bounded H-B03 and D-R01~03 regression, 10/10 probes
- G04 MET: historical baseline compare only 45 added paths, 8/8 executable/area/workflow blobs equal tested commit; independent audit and compatibility confirmed
- G05 MET: 9/9 future gate groups retained NOT_VERIFIED; no operational or research approval

## 고정 시험별 근거 심사 (원 판정 불변)
| 시험 | 실제 시험 판정 | 설계 근거 | 후속 관문 |
|---|---|---|---|
| T01 | PASS | 기존 8개 테이블·DDL·등록 기능과 기존 행 보존 — 인정(제한) | - |
| T02 | PASS | 고정 25,387 카탈로그 임시 재현 및 중복 등록 0 — 인정(제한) | - |
| T03 | PASS | 버전/원본 식별과 해시 충돌·교차 경로 차단 — 인정(제한) | - |
| T04 | PARTIAL | 범위 잠금·실행 입력·체크포인트 순서·불변·동일 트랜잭션의 커밋/롤백/재열기 — 인정(제한) | O01 |
| T05 | PASS | 합성 원본 SHA·상속·요소·면·좌표 원본/계산 분리 — 인정(제한) | - |
| T06 | PARTIAL | 합성 PNG 프레임 해시·순서 있는 UV·반전·미해결 기록 — 인정(제한) | R01 |
| T07 | PARTIAL | 제한 상태 조건·옵션·참조 누락/순환·적용 행 — 인정(제한) | R02 |
| T08 | PARTIAL | 계획과 출력 결합·PNG 디코딩/크기·입력 신원·생성/정확성 별도 판정 — 인정(제한) | R03 |
| T09 | PASS | UNKNOWN과 객관 구조 독립 및 잘못된 확정 차단 — 인정(제한) | - |
| T10 | PARTIAL | 합성 원본 기반 치수·비율·단위 및 잘못된 수치 차단 — 인정(제한) | R04 |
| T11 | PARTIAL | 합성 사례 2개·승인 manifest·조건·반례·변경 방지 및 공개 근거 연결 — 인정(제한) | O02, R05 |
| T12 | PASS | 4상태·분모·최신 실행 선택·교차 task/오래된 PASS 차단 — 인정(제한) | - |
| T13 | PARTIAL | 검색 근거 필터·후보 구분·내부 조회/공개 메타데이터 분리·권리와 자유문 차단 — 인정(제한) | O02 |
| T14 | PARTIAL | 합성 CSV 결함 격리·원본/파생/승인 연결 및 중복 경로 보존 — 인정(제한) | O03 |
| T15 | PASS | 임시 복제 DDL 적용·재적용 거절·실패 원자 롤백 — 인정(제한) | - |
| T16 | PARTIAL | 로컬 복원 논리 행 해시·FK·실물 해시·누락/변조/만료 검출 — 인정(제한) | O04 |

설계 근거 16/16 인정은 새 시험 PASS 16개가 아니라 이미 실제 실행한 제한 fixture와 그 한계를 검토한 결과다. 실제 미검증 항목 9그룹(O01~04, R01~05)은 그대로 NOT_VERIFIED이며 각각 별도 승인 및 범위/계획이 필요하다. TV-001 PARTIAL 및 RQ001 FAIL 유지. 기존 연구 자료와 권리 제한 유지.

## 확인 범위와 한계
- 19개 원본 pin을 실제 GitHub 파일 blob으로 확인. 기준 22e0033..부터 승인 계약까지 GitHub compare 결과 신규 45개 경로, 기존 변경/삭제 0개. 전체 recursive tree 신규 열거는 하지 않았다.
- 4개 실제 실행의 64개 시험 기록·G/H summary·교정 probe를 GitHub job 로그와 영구 기록에 직접 대조했다. 최신 검증 code/DDL/lock/area/workflow 8개 Git blob 일치. 신규 CI 실행 없음; ZIP 내부 직접 검사 없음.
- 독립 H 감사: 14영역, 기존 8테이블, 신규 43테이블/11인덱스/2뷰/39트리거, 역사 SQLite 9경로(8 고유), 134테이블/366,868행(경로 기준), 25,387 카탈로그 재등록 0. 실제 의미 검증·운영 이관 아님.
- 설계 승인 범위는 임시 DB·합성 원본·제한 PNG 및 공개 메타데이터 fixture. 실제 모든 보안·권리·시각 정확성을 보장하지 않는다. 알려진 필수 설계 경계의 회귀가 확인되었으며 잠재 결함의 완전 부재를 주장하지 않는다.

## 인계
다음은 8단계 바닐라 원본 사전 조사만. 버전 후보/원본 출처/해시/실제 목록/지원 여부를 조사한 다음 별도 상세 범위 및 실행계획을 고정한다. 운영 이관, 본 연구, 가구 제작, PZ 변환, main 병합은 승인하지 않는다. 사용자 후속 요청 전 실제 8단계 수행 없음.

[기계 판독 심사 결과](H_APPROVAL_REVIEW_V1_1.json).
