# 연구 통합 DB — 1차 적재기

공식 백과사전과 독립된 단일 SQLite. 원본 2,911파일 인벤토리를 고정한다. 모드 우선 적재, 원본 바이트·행·조건 보존, 실패 위치 별도 기록. 정형 자료의 실제 값은 source_record에서 조회하고 source_body에서 원본 바이트를 복원한다. 이미지 원본은 경로/해시 참조만 유지한다. 문서는 본문 보존과 지식 추출을 구분한다. 기존 검증 산출물은 prior_evidence로 별도 보존하며 의미 통합·정본 조회/이관은 하지 않는다.

저장소 루트에서 Python 3.12:

```sh
python project/research_master/build.py --out /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_audit.json
```

SQLite integrity 및 외래키 검사와 실제 파일별 적재 결과를 보고한다. 원본값 전수 재대조 및 의미 검증은 후속 단계. 공개 저장소에는 데이터베이스 원본 재배포 대신 적재 코드와 감사 결과만 게시한다. 기존 DB를 덮어쓰지 않는다.

## 원본 대조 및 기존 보류 근거

`python project/research_master/verify.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_readback.json`으로 원본 바이트, 실제 레코드 및 스키마를 전수 재조회한다. 기존 MASS-6 파일별 판정은 `prior_review`와 `prior_open_review`에서 조회하며, 기존 압축 위치 원장과 스키마를 `prior_evidence`에 보존한다. 이 판정은 기존 비교의 상대 위치이며 새 고유 연구 지식 또는 새 충돌 확정으로 계산하지 않는다. 원본 이미지 70개는 참조만, 두 보정 원장은 보정 투영 대조와 원래 바이트 보존을 별도로 기록한다.

## 기존 검증값과 대조 위치의 조회 색인

원본 적재와 원본값 검증 후 `python project/research_master/index_existing.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_index.json`을 실행한다. 기존 MASS-4/5 대표값 및 출처를 `verified_modeling_values`, `verified_value_origins`로 연결하고 MASS-6 압축 대조 위치는 `comparison_open_groups`로 조회한다. 원본 레코드를 수정하지 않는다. 실제 기존 검증값·출처 수와 파일별 판정 수량을 대조한다. 아직 해결하지 않은 차이는 기존 판정이며, 신규 고유 연구값이나 실제 충돌 확정 수로 계산하지 않는다. 공식 백과사전은 조회/수정하지 않는다.

## 가구 모드 검증값 연결 및 원본 중복 파일

`python project/research_master/index_mods.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_mods.json`으로 기존 MASS-4/5 모드 투영의 6개 원장, 원본 행 및 필드, 릴리스별 연구 대상 연결을 통합한다. `mod_verified_values`는 원본 레코드의 실제 값과 출처를 조회하며, 대상 미확인값은 `mod_unqualified_values`에 남긴다. `exact_original_file_duplicates`는 원본 바이트가 일치한 파일의 별칭만 표시한다. 원본 자료 및 연구값은 삭제하지 않는다. 기존 정적 대표값과 모드 투영 수량은 겹칠 수 있으므로 합산하지 않는다.

## 동일 연구 조건의 정확 일치 및 복수값 후보 분류

`python project/research_master/review_scopes.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_scopes.json`으로 기존 정적 대표값의 유형·자산·원본 해시·조건·항목·단위가 완전히 동일한 경우만 묶는다. 모드 투영은 기존 릴리스가 고정된 subject ID 및 투영 종류·필드가 동일한 경우만 묶는다. 저장값까지 일치하면 조회용 대표값만 선택하고 모든 출처를 유지한다. 복수값 및 대상 불명은 `static_scope_held`, `mod_scope_held`에서 확인한다. `static_scope_clear`, `mod_scope_clear_with_origin`은 해당 정확 일치 기준에서 미해결 복수값이 없는 조회 결과이며 전체 의미 검증 완료를 뜻하지 않는다. 두 색인 간 및 버전 간 통합, 새로운 원본값의 의미 판정, 백과사전 이관은 수행하지 않는다. 각 입력 모집단을 조회 가능·보류·동일값 중복으로 분할하여 수량을 검사한다.

## 문서 원문 및 전체 원본 필드 조회

`python project/research_master/index_documents.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_documents.json`은 모든 보존 문서를 원문 행으로 색인하고 MD/TXT의 연구 주제 후보를 `document_knowledge_candidates`로 노출한다. 후보는 검증된 지식이 아니다. 원문이 명시적으로 인용한 원장의 행 수를 `document_ledger_claims`에 비교 기록한다. `raw_table_fields`, `raw_json_nodes`는 원본 정형값을 즉시 조회하는 뷰이며 별도 수백만 행을 복제하지 않는다. `research_source_coverage`는 파일별 기존 값 출처·문서 후보·원본 수량을 구분한다. 값 출처 수는 중복 가능하며, 원본만 조회 가능한 상태도 지식 추출 완료로 취급하지 않는다.

모드 원본값 조회는 투영 원장 → 해당 행 → 원본 행 기본키 → 필드 순서로 고정하여 불필요한 전체 조인을 막는다. 실패한 실행에서도 생성된 감사 결과를 보존한다.

## 통합 연구값 정리 1차

위 단계로 구축한 `minecraft_research_master.sqlite`의 작업 사본에 적용한다. 기존 원본 적재 테이블 및 승인된 검증값을 유지한다.

```sh
python project/research_master/cleanup.py --db /tmp/minecraft_research_master.sqlite --reports /tmp/research_cleanup_01
python project/research_master/verify.py --db /tmp/minecraft_research_master.sqlite --audit /tmp/research_cleanup_01/final_readback.json
```

`cleanup_research_values`에서 기존 정적 대표값 재사용, 고정 자산의 직접 재조회, 역사 DB의 정적 원장 기록과 런타임 관찰 기록을 상태별로 조회한다. `cleanup_origin`은 출처의 원본 파일, 행 또는 JSON 경로, 필드와 대응 근거를 보존한다. 동일 대상·원본·조건·측정 항목·단위·타입값 안에서만 대표를 공유한다. 명시적으로 일치하는 원본 가져오기 영수증과 값이 있는 CSV는 대응하는 SQLite 출처에 연결한다. `cleanup_uncertain`에 고정 자산과의 불일치 및 같은 조건의 복수값 후보를 기록한다.

`cleanup_document_review`에서 실제 문장과 인용 근거를 보며 관찰·결론·지침·예외·검토 대기를 구분한다. 문서 분류와 과거 DB 기록 추출의 수량은 독립적으로 검증된 지식 수와 별도로 집계한다. `cleanup_file_status`는 2,911개 파일별 이번 처리 위치와 다음 작업량을 보여 준다. 이번 범위의 집계와 DB 배포 체크섬은 `cleanup_01_audit.json`에 있고, 원문과 원값이 들어 있는 SQLite 및 상세 파일별 산출물은 비공개로 제공한다.

## 통합 연구 지식 대량 추출 2차

1차 DB를 확인한 뒤 작업 사본에서 기존 연구 원장의 값을 추출한다. 공개 집계는 `extract_02_audit.json`에 있다.

```sh
sha256sum /tmp/minecraft_research_master.sqlite
python project/research_master/extract.py --db /tmp/minecraft_research_master.sqlite --output /tmp/research_extract_02
```

1차 배포 SHA256은 `285418e2cc527f16f6b2c4c312ef920684b34cec4d234bb76fd6a09e82abaeff`이다. 재구축한 경우에는 1차의 동일 논리 모집단과 원본 주소 보존 검사를 적용한다. 새 테이블은 단일 트랜잭션으로 추가한다.

같은 단계·열 구조·원장 범위를 공유하는 자료에 동일한 규칙을 적용한다. 원본 표는 열 번호와 역할 문자열로 연결하며, 기존 셀을 복제 없이 조회한다. JSON은 원본 레코드의 RFC 6901 포인터 및 SQLite JSON 경로를 보존한다. 각 표 행의 원래 순서는 `source_record`의 원본 식별자로 되짚을 수 있다. 기존 출처 및 보류 주소에 우선권을 주며 행과 필드를 합치거나 의미상 중복을 정리하지 않는다.

`extraction_research_values`는 추출된 값, 역사 계산 기록, 런타임 관찰 기록 및 비교 기록을 원본 주소와 함께 보여 준다. 역할은 열과 원장 구조에서 추정한 추출 분류이며 값의 독립 검증 등급을 올리지 않는다. JSON 스칼라 열은 JSON 리터럴을 보존하고 표의 역사 SQLite 값은 원래 SQLite 타입과 직렬화된 값을 제공한다. `extraction_document_knowledge`는 원문 줄과 1차 문서 판정, 직접 원장 참조 수를 제공한다. `extraction_open_positions`는 기존 보류, 새 해석 보류, 미분류 주소용 조회 뷰다. 집계 시 해석 보류 및 미분류는 신규 분류 완료에서 제외한다. 관찰 개수, 원본 위치, 고유 연구 지식은 각각 별개의 단위다.

## 통합 연구 지식 대량 추출 3차

2차 배포 DB의 검증된 작업 사본에만 적용한다. 대상 SHA256은
`de9fe71d2bfd161e893eb766d2ca30a4f462b0a85ac799d65b612d0dcc1975d4`이다.

```sh
python project/research_master/extract_pass3.py --db /tmp/minecraft_research_master.sqlite --output /tmp/research_extract_03
```

기존 미분류 및 해석 보류 주소에만 원장별 규칙을 적용한다. 역사 SQLite의 스키마, 가구 모드 C 단계 원장, 바닐라 모델의 버전별 근거표와 블록상태 선택 기록을 구분한다. 빈 셀과 명시적 null은 구조 역할로 기록하며, 신규 연구값 수에서 제외한다. 동일한 의미를 입증하지 못한 값은 원래 보류 상태로 유지한다. 표와 JSON의 이전 분류는 `phase3_tabular_delta`, `phase3_json_delta`에서 확인할 수 있다. 원본 주소와 값은 기존 조회 뷰를 그대로 사용한다.

`phase3_new_document_knowledge`는 원문 및 분류에 사용한 제목 또는 표 머리글을 연결한다. `phase3_image_document`, `phase3_image_record`, `phase3_image_tile`은 명시적으로 인용된 문서와 원장, 기존 타일 대조를 구분한다. 이미지 원본 바이트와 별도 시각 연구는 추가하지 않는다. 잔여 주소와 보류 이유는 `phase3_open_positions`에서 조회한다. 집계는 `extract_03_audit.json`에 공개한다. 1차 보류 291곳을 포함한 기존 방식의 누계와 해당 보류를 제외한 역할 분류 수를 함께 기록한다.

## 모델링 연구값 대량 추출 4차

3차 비공개 SQLite 사본을 검증한 뒤, 원장 스키마와 실제 연구 목적이 함께 확인된 미분류 및 해석 보류 주소를 갱신한다.

```sh
python project/research_master/extract_pass4.py --db /tmp/minecraft_research_master.sqlite --output /tmp/research_extract_04
```

입력 DB SHA256은 `e129495e7952b3117cfb01152a863b3aabdc2e4f32b6b240d6ddaa7e2e9f5d78`이다. 모드 모델·UV·런타임 비교 원장과 바닐라 블록상태, 기하, 텍스처 기록을 각각의 스키마에 따라 해석한다. 기존 등급은 유지한다. 명시적 런타임 판독, 배포 파일의 출처 검증, 모델링 비교 기록은 서로 다른 역할로 기록한다.

`phase4_face_correspondence`는 C 면 CSV와 역사 SQLite에서 대상 키 및 9개 원본 필드가 실제 일치한 두 주소를 제공한다. 이 연결은 새 연구값 수와 별도로 집계한다. `phase4_new_document_knowledge`는 원문과 제목 또는 표 머리글을 이어 주며, 명시된 비교 항목 번호는 `phase4_claim_evidence`에서 기록 원장에 연결한다. `phase4_image_observation`는 새로 분류된 문서의 기존 이미지 참조를 재사용하는 조회용 뷰다. 새로운 시각 판정은 수행하지 않는다.

집계는 `extract_04_audit.json`에서 확인한다. 잔여 주소는 `phase3_open_positions`의 기존 조회 규칙을 사용한다. 역할 분류율과 연구값 추출량, 원장 간 정확 대응 수는 각각 다른 척도다.

## 5차 일반 채팅 누적 추출

4차 비공개 DB의 SHA256을 확인한 작업 사본에서 `python project/research_master/extract_pass5_chat.py --db /tmp/minecraft_research_master.sqlite --out /tmp/research_extract_05_chat`을 실행한다. 지정한 기존 원장과 필드만 재분류하며 `phase5_chat_tabular_delta`에서 이전 역할과 신규 역할을 대조할 수 있다. 이번 실제 처리량 282,340곳, 신규 잠정 연구값 70,489곳, 누적 15,503,952곳. 전체 SQLite 무결성 및 외래키 검사를 통과했다. 문서 및 JSON 역할은 변경하지 않았다. DB 자체 및 상세 결과는 비공개 백업으로 관리하며 집계와 재현 코드만 공개한다. 기존 검증 수준을 승격하지 않으며 의미적 중복 정리는 후속 단계다.

## 6차 일반 채팅 누적 추출

5차 비공개 DB SHA256을 확인한 작업 사본에서 `python project/research_master/extract_pass6_chat.py --db /tmp/minecraft_research_master.sqlite --out /tmp/research_extract_06_chat --contracts project/research_master/role_contracts.json`을 실행한다. 실제 원장별 열 및 JSON 위치에서 조사한 계약만 적용하고, 기존 역할 `?`와 `U`만 갱신한다. 변경 이력은 `phase6_chat_tabular_delta`, `phase6_chat_json_delta`에 보존한다. 신규 분류 491,240곳(표 453,928, JSON 37,312), 잠정 연구값 151,393곳, 누적 15,995,192곳. 무결성과 전체 외래키 검사를 통과했다. 문서 역할은 변경하지 않았다. 기존 검증 수준과 원본을 보존하며 새 의미 검증 또는 의미 중복 제거로 간주하지 않는다. DB와 상세 기록은 비공개 백업으로 보존한다.

## 7차 일반 채팅 누적 추출

6차 비공개 DB의 SHA256을 확인한 작업 사본에서 `python project/research_master/extract_pass7_chat.py --db /tmp/minecraft_research_master.sqlite --out /tmp/research_extract_07_chat --contracts project/research_master/role_contracts_pass7.json`을 실행한다. 원장별 열 및 JSON 경로 계약으로 기존 미분류·해석 보류만 변경하고, 직접 읽은 59개 문서 행의 기존 주장·측정·조건을 원문 해시와 함께 분류한다. `phase7_chat_tabular_delta`, `phase7_chat_json_delta`, `phase7_chat_document_delta`에 변경 이력을 보존한다. 정형 신규 분류 172,277곳(표 145,498, JSON 26,779), 잠정 연구값 72,346곳, 누적 16,167,469곳(98.24%). 기존 1차 불일치 291곳은 별도 유지한다. 전체 무결성 및 외래키 검사 통과. 연구 의미의 독립 검증이나 중복 제거는 하지 않았다. DB와 상세 기록은 비공개 백업으로 보존한다.

## 8차 일반 채팅 누적 추출

7차 비공개 DB의 SHA256을 확인한 작업 사본에서 `python project/research_master/extract_pass8_chat.py --db /tmp/minecraft_research_master.sqlite --out /tmp/research_extract_08_chat --contracts project/research_master/role_contracts_pass8.json`을 실행한다. 실제 잔여 필드와 표본값을 조사해 지정한 원장/JSON 경로 계약으로 기존 미분류 및 해석 보류를 변경하고, 직접 읽은 보고서 33줄을 원문 해시와 함께 분류한다. `phase8_chat_tabular_delta`, `phase8_chat_json_delta`, `phase8_chat_document_delta`에 변경 이력을 보존한다. 정형 신규 분류 143,781곳, 잠정 연구값 39,823곳, 누적 16,311,250곳(99.11%), 잔여 146,242곳. 숫자 측정값으로 해석되지 않는 상태 표시를 측정값으로 승격하지 않는다. 전체 무결성 및 외래키 검사 통과. 의미적 독립 검증이나 중복 제거는 하지 않았다. DB와 상세 기록은 비공개 백업으로 보존한다.

## 9차 문서 중심 추출 및 종료 심사

검증한 8차 작업 사본에서 실행한다.

```sh
python project/research_master/extract_pass9.py --db /tmp/minecraft_research_master.sqlite --output /tmp/research_extract_09
```

기준 SHA256은 `ce80c438424220a148974053266ec866fe2c856e6edc24a7f340836d4c947fe9`이다. 문단과 표 머리글, 원문의 관찰·비교·조건을 묶고 기존 원장 인용을 `phase9_knowledge_ledger`로 연결한다. 문서의 기존 주장과 가설은 독립 검증 결과로 승격하지 않는다. 새 역할과 기존 분류는 `phase9_document_delta`에 있고, 원문과 문맥 위치는 `phase9_knowledge_sources`에서 조회할 수 있다.

정형 자료는 명시적으로 조사한 원장·필드 계약이나 정확히 빈 값을 대상으로 하며 기존 미분류와 해석 보류만 변경한다. `phase9_tabular_delta`와 `phase9_json_delta`가 이전 역할 및 원본 주소를 보존한다. 새 분류, 잠정 연구값, 원문 행, 문맥 묶음과 고유 연구 지식은 별도의 집계 단위다. 종료 심사와 수량은 `extract_09_audit.json`을 참조한다. 상세 근거와 DB는 소유자 비공개 백업으로 관리한다.

### 10차 문서 집중 의미 분석

`extract_pass10.py`는 9차 SHA256과 일치하는 SQLite 작업 사본에 수동 검토 결정 파일을 적용한다. 결정 파일과 실제 DB는 비공개 백업에 있다.

```sh
python project/research_master/extract_pass10.py minecraft_research_master.sqlite decisions.json reports
```

`phase10_report`는 전체 문맥을 읽은 보고서와 일부를 읽은 파일을 구분한다. `phase10_knowledge`는 새로 구성한 지식 묶음과 기존 연구의 맥락 보강을 기록한다. `phase10_evidence`, `phase10_ledger`, `phase10_prior`에서 원문 줄, 정형 근거와 9차 지식 묶음을 조회할 수 있다. `phase10_document_delta`와 `phase10_tabular_delta`는 분류 변경 전후의 상태를 보존한다. 연구 기록의 검증 수준은 원래 근거를 따른다.

집계는 `extract_10_audit.json`에 있다. 종료 심사 결과는 A이며 미검토 보고서와 미분류 위치는 후속 추출 범위에 포함된다.
