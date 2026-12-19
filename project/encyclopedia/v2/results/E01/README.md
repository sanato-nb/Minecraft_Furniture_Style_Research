# E01 SQLite 물리 설계

정본은 승인된 `project/encyclopedia/v2/data/encyclopedia.sqlite` 하나, 파생 Markdown/JSON은 `data/views/`. 기존 역사 DB는 수정·복제하지 않는다. 고정 C05 및 D05 승인 세트로부터 342 필드, 36 기록 양식, 23 페이지 종류, 25 연결 규칙을 전수 대응했다.

## 저장 원칙
- 고정 양식 필드 사전 + 타입 검사 JSON 슬롯. SQLite 정규화 관계로 개정·대상·권리·근거·연결을 관리한다. 숫자·불리언·배열·null 상태를 구별한다. 원본 정보와 해석을 섞지 않는다.
- `record`/ `field_slot` → `field_claim`/ `claim_detail` → 근거 위치. `target`은 실제 레코드 또는 고정 출처/판단 참조. `typed_link` 역방향은 뷰로 계산. `case_context`와 `case_asset`로 버전/적용 연결을 유지한다.
- 승인 행 원장을 전체 보존하고 pilot 미이관을 별도 처분. 개정은 DRAFT→검사→SEALED→publication 순서. 현재 페이지는 공개 승인된 sealed revision에서 읽고, 이전 개정은 변경하지 않는다.
- 지식 페이지는 기록·제작 설명을 직접 참조하고 MD/JSON은 파생 산출. 단순 링크 목록으로 도감을 완료하지 않는다. 신규 분류와 기법은 버전된 필드/관계 카탈로그로 확장.

## 파일
- schema.sql: SQLite DDL, 제약·트리거·뷰.
- field_mapping.json: 342/342 필드 사전 및 대응, 고정 양식/연결/페이지/분모 seed.
- schema_contract.json: 조건부 검사, 명령/fixture, 조회 계약 및 기존 DB 보존. 실행 파일 경로는 제안이며 실제 구현·검증은 E02.

## 검증 경계
E01은 설계 작업. DDL 구문/SQLite 작동, 복합 필드 검증기, 재실행·롤백·복원은 E02 실제 실행 후 판정. E03에서만 실제 승인된 대표 데이터를 정본으로 이관한다. 전체 커버리지 및 Blockbench/게임 검증은 미수행.
