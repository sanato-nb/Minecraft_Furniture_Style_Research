# E02 database implementation (candidate)
Run python -m unittest discover -s project/encyclopedia/v2/db -p 'test_*.py' -v. Initialize a **new empty** database with init_db.py --db PATH. writer.write_scratch is restricted to scratch storage; E03 will implement the dependency-closed canonical migration. No original assets are read. Existing legacy database is not attached. The writer validates the exact approval member set, records all unknown/conditional obligations, and does not confer actual verification PASS. Generic structured subtypes and future conditional predicates need further scoped tests; incomplete implementation must not be promoted to E02 PASS. SQL and Python execution evidence determines status.

## 백과사전 열람

다음 명령은 저장소 루트에서 실행한다. 현재 발행본이 기본이며 출력은 표준 출력으로 전달된다.

```sh
python project/encyclopedia/v2/db/read_encyclopedia.py index
python project/encyclopedia/v2/db/read_encyclopedia.py index --chapter 04
python project/encyclopedia/v2/db/read_encyclopedia.py search "쿠션" --chapter 04
python project/encyclopedia/v2/db/read_encyclopedia.py --format md page pilot:mod:af-chair > af-chair.md
python project/encyclopedia/v2/db/read_encyclopedia.py --revision E04-FURNITURE-01-CATALOG-1 page catalog:mod:hc-chair
```

JSON이 기본 출력이다. 검색은 페이지 메타데이터와 확인된 필드의 문자열을 대소문자 구분 없이 비교한다. 결과의 페이지 ID를 열면 일치 필드와 출처를 확인할 수 있다. 공개 페이지가 없는 부도 목차에 표시한다. 분모 162는 첫 승인 범위의 이관 레코드 수다. 해당 범위의 미확인 필드는 이유와 함께 표시한다.
