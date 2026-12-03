# DBD-001 승인 계약 개정 v1.1 — 설계·운영·연구 분리

## 개정 결정과 적용 범위
직전 제안인 'DB 설계 승인과 실제 운영 승인 기준을 분리하도록 계약을 개정하고 7단계 최종 종료 심사'에 이어 사용자가 '다음 작업 계속해줘'라고 요청했다. 이 문서는 그 범위의 진행 승인으로 해석하여 작성한다. 새로운 운영 도입·main 병합·본 연구 실행 승인은 아니다. 기준 심사 head 463c8f71855b453f12d6b55de9346f7e6088aa44. 원래 scope_lock.json (882b65e0704679a1d84f7287df8af1a77093679c) 및 EXECUTION_PLAN.md (bff73d23764fa34c73d7fff1d74b8e9d8762a3c1)는 변경하지 않는다. 이 개정은 DBD-001의 후속 진행 관문에만 적용한다. 과거 16/16 PASS 기준은 미충족이며 기존 CLOSED_PARTIAL 및 7 PASS/9 PARTIAL 이력과 의미를 그대로 보존한다. 전체 연구 계약 v0.6 F의 PASS 정의도 변경하지 않는다.

## 세 가지 승인
| 승인 | 필수 조건 | 허용 범위 |
|---|---|---|
| DESIGN | 고정 14영역·19입력·16시험 설계 근거, 회귀 및 보존 심사 통과, 미검증 의무 명시 | 설계 후보 확정, 8단계 원본 사전 조사만 |
| OPERATION | 승인된 별도 계획에서 실제 writer/이관/권한/보존·복구 확인 | 검증한 운영 기능에 한해서 적용 승인 |
| RESEARCH | 실제 대상 원본·분모·계획·독립 검증 전부 충족 | 해당 연구 회차의 검증된 지식 재사용 승인 |

## 설계 승인 체크리스트
- G01: 19 pinned inputs and 14 mapped data areas; fixed 16 ids preserved
- G02: all 16 bounded fixture bodies executed, original test status PASS or PARTIAL only; each PARTIAL has explicit limit, design evidence, and mapped future gate(s); no FAIL/HOLD
- G03: H-B01/02, bounded H-B03 and D-R01~03 positive/negative regression evidence; actual logs match permanent records
- G04: actual independent H audit, legacy DDL/catalog/rollback/source preservation, baseline historical tree unchanged; current executable blobs match tested commit
- G05: all nine future gate groups retain NOT_VERIFIED with acceptance and blocking condition, no operational approval or research approval inferred

고정 범위 내 알려진 필수 설계 결함이나 근거 불일치가 남으면 승인 금지. 16개 설계 근거 항목의 인정은 새 시험 16 PASS라는 의미가 아니다. 기존 PARTIAL의 검증된 부분만 설계 관문에 사용하고 나머지는 반드시 다음 승인 관문으로 연결한다.

| 고정 시험 | 설계 근거 인정 조건 | 이후 검증 ID |
|---|---|---|
| T01 | 기존 8개 테이블·DDL·등록 기능과 기존 행 보존 | - |
| T02 | 고정 25,387 카탈로그 임시 재현 및 중복 등록 0 | - |
| T03 | 버전/원본 식별과 해시 충돌·교차 경로 차단 | - |
| T04 | 범위 잠금·실행 입력·체크포인트 순서·불변·동일 트랜잭션의 커밋/롤백/재열기 | O01 |
| T05 | 합성 원본 SHA·상속·요소·면·좌표 원본/계산 분리 | - |
| T06 | 합성 PNG 프레임 해시·순서 있는 UV·반전·미해결 기록 | R01 |
| T07 | 제한 상태 조건·옵션·참조 누락/순환·적용 행 | R02 |
| T08 | 계획과 출력 결합·PNG 디코딩/크기·입력 신원·생성/정확성 별도 판정 | R03 |
| T09 | UNKNOWN과 객관 구조 독립 및 잘못된 확정 차단 | - |
| T10 | 합성 원본 기반 치수·비율·단위 및 잘못된 수치 차단 | R04 |
| T11 | 합성 사례 2개·승인 manifest·조건·반례·변경 방지 및 공개 근거 연결 | O02, R05 |
| T12 | 4상태·분모·최신 실행 선택·교차 task/오래된 PASS 차단 | - |
| T13 | 검색 근거 필터·후보 구분·내부 조회/공개 메타데이터 분리·권리와 자유문 차단 | O02 |
| T14 | 합성 CSV 결함 격리·원본/파생/승인 연결 및 중복 경로 보존 | O03 |
| T15 | 임시 복제 DDL 적용·재적용 거절·실패 원자 롤백 | - |
| T16 | 로컬 복원 논리 행 해시·FK·실물 해시·누락/변조/만료 검출 | O04 |

## 미검증 의무 (별도 범위·계획 및 승인 필요)
| ID | 관문 | 조건 | 차단 시점 |
|---|---|---|---|
| O01 | OPERATION | 두 별도 Job에서 고정 입력·코드·설정·결과 체크포인트 복원, 중복 0 및 중단/롤백 검증 | 실행 재개 기능 운영 승인 전 |
| O02 | OPERATION | 실제 호출자/역할별 허용·거절, 권리 실물 및 승인 이력, 민감정보 검사와 유효한 재사용 검색 | 운영 검색/외부 공개/기법 확정 전 |
| O03 | OPERATION | 두 결함 원본 불변·파생 SHA·변환 및 승인 추적, 대상 전수 행 검수, 복제 이관·rollback | 역사 자료 운영 이관 전 |
| O04 | OPERATION | 적법한 보존 위치 실제 복구, 만료/누락 처리, manifest와 원본·코드·설정 및 전체 DB 무결성 검증 | 운영 저장소 승인 전 |
| R01 | RESEARCH | 잠긴 원본의 모든 필수 UV 변환을 독립 기준과 대조, 미지원 명시 | 해당 연구의 UV 승인 전 |
| R02 | RESEARCH | 대상 버전의 잠긴 상태 분모 및 기대값 독립 비교 | 해당 연구의 상태 승인 전 |
| R03 | RESEARCH | 생성 수와 독립 정확성 통과 수 분리, 고정 이미지/면 기준 비교 | 해당 렌더 결과 승인 전 |
| R04 | RESEARCH | 고정 측정 방법/단위·대상·원본과 독립 기준 비교, 추론 구분 | 해당 스타일 지식 승인 전 |
| R05 | RESEARCH | 복수 독립 원본과 적용 조건·반례·신뢰도·검수 근거, 단일 사례 일반화 금지 | 해당 기법 재사용 승인 전 |

모든 의무는 NOT_VERIFIED로 시작한다. 전수 검증 전에는 관련 데이터/운영 기능을 확정 승인하지 않는다. TV-001 PARTIAL 및 RQ001 품질 FAIL 이력, 역사 데이터와 권리 제한도 유지한다. 게임 실행·유료 API·원본 재배포 금지 유지.

## 다음 단계
DESIGN_APPROVED_BOUNDED일 때만 8단계 바닐라 원본 사전 조사(읽기 전용 목록·출처·버전 후보·지원/미지원 및 실제 분모 조사)를 진행할 수 있다. 이 문서가 사전 조사 결과, 구체 버전 선정, 범위/계획 잠금, 본 연구 실행 또는 운영 배포를 승인하지 않는다. 사용자 요청과 별도의 연구 관문을 따른다. 본 개정 계약의 실제 심사 결과는 별도 파일로 기록한다.

[기계 판독 승인 기준](APPROVAL_GATE_V1_1.json).
