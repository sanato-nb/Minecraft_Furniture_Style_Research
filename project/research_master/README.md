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
