# C04 — 백과사전 고정 양식 및 상태·분모 정의
판정 PASS (후보 설계). C05 실제 페이지/질의 검증 전 lock 없음.

## 산출
- 23개 페이지 종류, 11개 양식 계열, 공통 양식 1개. 24그룹/342개 필드 → 36개 논리 레코드 양식에 1회씩 배치. 실제 DB 테이블 수 아님.
- 개별 도감 자체 설명, 부품별 실제 값, 기법의 적용 위치 및 참조, 조건·반례·검증 및 권리/미확인 상태. 공통 제작 기법은 독립 정본. 색인은 파생.
- 25개 교차 링크 대상 종류 명시; 범위/개정/권리 및 역조회 규칙.

## 상태 구분
- UNKNOWN is not N/A: unknown applicability remains an explicit unresolved obligation. Value status NOT_APPLICABLE requires established non-applicability and evidence/reason; do not set value to 0.
- NOT_RESEARCHED is no attempted research, UNKNOWN is an unknown value even after research, HOLD is blocked review/execution with reason/resume, FAIL is actual criterion failure. Preserve all independent dimensions.
- Known zero, false, empty observed set, and omitted declaration are distinct from unknown. Null + reason for unknown. Do not fabricate unknown required keys; a missing required record prevents its own promotion.
- Rights for action/destination/asset must be ALLOWED before using/transferring the relevant payload; metadata read and historical report claim differ from asset permission. Unknown/denied scope stays held. Public index and excerpts must respect rights.
- Validation PASS needs actual scoped proof, actor, version, criterion, input/config, output/result and evidence. For execution-dependent tests require actual execution_ref and executed=true. Documentary review PASS only proves stated documentary scope. Historical test records preserve original actor/status; no claim of new execution.
- Generation status never sets accuracy/style/game/user status. User acceptance requires explicit event for exact revision/axis/part; no response ≠ approval. No axis inherits PASS from another.
- Generalization and method REVIEWED require actual supported scope, conditions and counterexamples or documented absence of counterexample evidence. Single case stays bounded. New category optional.
- Validation N/A requires actual applicability rationale. PARTIAL records completed and outstanding criteria. HOLD records blocked dependency, reason, affected scope, actor/date, resume. FAIL requires observed nonconformance. NOT_STARTED/RUNNING cannot be silently terminal.
- Validation field enum in C02 did not list RUNNING; retain C02 field as terminal/test snapshot plus NOT_STARTED. RUNNING applies to execution orchestration and interim checkpoint; map to unfinished status explicitly, no semantic enum silently changed.

## 분모
| 구분 | 분자 | 분모 |
|---|---|---|
| CORE | core PASS | 29 fixed core units |
| SOURCE | processed with required content read and evidence disposition | all scope occurrences including unprocessed/HOLD/quarantine |
| FIELD | applicable KNOWN value with sufficient reviewed evidence and allowed use | applicable required obligations + applicability UNDETERMINED required candidates |
| VALIDATION | actual PASS under fixed criteria | all required test cases including not run/HOLD/FAIL/PARTIAL and unresolved applicability |
| MIGRATION | successfully migrated and verified | approved migration set including failures/quarantine/hold/unattempted |
| KNOWLEDGE | actually written, evidence-linked, scope-reviewed and usable | locked requested page/topic/judgment IDs |
Each denominator manifest has ID/revision/input pins, scope inclusion and exclusion with reason, unit IDs, disjoint current dispositions and actor/date. numerator <= denominator. 0/0 => N/A (no eligible scope), never 100%. Scope changes create new revision and comparison, preserve old history. Report all unresolved buckets. For actual evidence coverage unknown applicable obligations remain missing; no single global knowledge % before scope lock.

## 검사와 다음 단계
342/342 필드 소유/양식 대조, 23/23 페이지, 25/25 링크 대상 타입. 가상 값 상태 6개 및 분모 1개 실제 in-memory 검사. 이들은 DB나 실물 시험이 아니다. C05에서 실제 허용 표본 및 2~3개 제작 질문으로 후보 검증 후 기준본 hash 기록. 다음 C05. D단계 Work 제안은 유지하고 아직 실행하지 않는다.
