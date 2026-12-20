# 3-F 통합 SQLite 조회 예시 / 3-G 인계
통합 값 조회 (신규 값 생성 없음):
```sql
SELECT sid, sec, loc, col, ptr, path, field, representation,
       effective_value_json, effective_json_type, effective_condition_json,
       semantic_type, unit, unit_status, definition_path
FROM research_master_value
WHERE sid=435 AND sec='table:prior_face' AND loc='1' AND col=6 AND ptr='';
```
- PK 주소 (sid,sec,loc,col,ptr)를 보존한다. JSON은 빈 loc와 ptr 경로를 그대로 사용한다.
- original_contract_tuple은 기존 계약(배열), named_semantic_scope는 복구값 추가 조건(객체)이다. 조건이 서로 다르면 동일 모양/숫자의 값이라고 해서 자동 통합하지 않는다.
- unit_status가 legacy_not_independently_normalized라면 단위 미적용과 구분한다. normalized_no_unit_recorded는 실제 의미에 단위가 없는 경우 등을 포함하며 기존 정의를 확인한다.
- 신규 주제 후보의 기초는 source_coverage.csv 및 topic_seed_inventory.csv이다. 빈 필드는 NULL 또는 빈 원문을 나타내며 JSON pointer/계약 등 실제 주소에서 확인한다. 집계 27,246행은 기존 메타데이터 조합 수이지 의미적으로 구분된 최종 주제 수가 아니다.
- 3-G에서는 개별 연구값의 출처 및 원문/조건/표현 차이와 보류 상태를 유지하면서 주제별 묶음을 별도 구조로 만든다. 먼저 큰 분야별(1-1 바닐라 재질·텍스처, 1-2 바닐라 모델·블록 구조, 1-3 가구 모드 모델, 1-4 가구 모드 텍스처·UV, 1-5 구조 비교)로 범위 확인. 범위·조건·단위·의미가 명확하게 일치하는 경우에만 지식 연결. 동일 숫자만으로 병합 금지. 원본/정본 데이터 변경 없이 작업 사본에 적용한다.
```sql
SELECT * FROM research_master_stage_summary;
SELECT * FROM research_master_held;
SELECT * FROM research_master_citations WHERE target_sid=435;
```
검사된 조회 예시는 verification.json의 query_tests에 기록.
