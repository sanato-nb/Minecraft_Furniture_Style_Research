# 통합 연구 DB 정리 3-0 및 3-A

10차 기준 SHA256이 일치하는 SQLite 두 사본이 필요하다. 첫 번째는 읽기 전용 비교용이고 두 번째는 추가 테이블을 저장할 작업 사본이다.

```sh
python project/research_master/organize_3a.py pass10.sqlite minecraft_research_master.sqlite organizational-output
```

스크립트는 기존 SQLite에 10차 보류 주소 스냅샷과 자료 관계 조사 구조를 추가한다. 주소 집합 양방향 대조, 분야별 수량, 기존 테이블의 모든 행 동일성, SQLite 무결성과 외래키를 검사한다. 기존 자료 및 역할을 수정하는 SQL은 사용하지 않는다.

- `org30_structured`, `org30_document_context`, `org30_prior_mismatch`에서 정형 원장, 문서 및 불일치의 10차 상태를 조회한다.
- `org3a_source_coverage`, `org3a_document_links`, `org3a_mod_releases`, `org3a_mod_subject_context`는 정리 작업의 조회용 구조다.
- `org3a_candidate_scopes`는 기록된 범위 안에서 반복된 값과 다른 값이 관찰된 후보를 보여 준다. 범위는 원래 카탈로그의 상태와 한정자를 보존한다.
- `org3a_record_repeat`의 SHA256은 같은 원본 파일과 section 안에서 직렬화된 동일 레코드를 다시 찾는 데 사용한다. 여러 원본 주소가 같은 값이나 같은 파일을 참조하더라도 출처는 각각 보존한다.
- 전체 고유 연구 지식 수는 미확정이다. 후보 검색에는 원래 버전·대상 및 측정 범위의 추가 확인이 필요하다.

`organize_3a_audit.json`은 공개 가능한 집계 감사본이다. 자료 원문과 개별 주소를 포함하는 목록 및 통합 SQLite는 비공개 백업에 있다.
