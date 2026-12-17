# 3-D 잔여 의미 판정 6차

입력은 Draft PR #140의 `9575d24af9f6e15aadb568cd7ce0d88a47bdd2bc`에서 확인한 5차 적용 SQLite다. 기존 5차 적용본을 사용할 수 있다. 입력 파일 SHA-256은 `checkpoint_manifest.json`에 있다.

## 증분 검증 및 적용

```sh
python verify_batch.py integrated_fifth.sqlite residual_sixth.sqlite --destination integrated_sixth.sqlite
```

통합 DB의 복사본에 증분을 적용하고 각 신규 주소의 원본값 해시 및 대표 주소를 검증한다. 증분은 `new_review`, `merge_proof`, `queue`, `attempts`, `scheduled`, `remaining`을 포함한다. `queue`와 `remaining`은 단계·원장 번호·연구 계약·필드·증거 형식과 주소를 포함한다. `merge_proof`는 이번에 추가로 통합한 주소의 대표 및 인용 근거다.

## 대기열 재현 및 재개

Python 3.11 이상과 NumPy, Pillow가 필요하다. `source_pins.json`에 기록된 Git 원장은 SHA를 확인해 이름이 원장 번호인 파일로 캐시한다. 5차 배포본에 들어 있는 기존 판정 모듈과 기존 공개 통계·PNG 측정 모듈도 이 ZIP에 포함했다. GitHub에 올린 신규 코드만 별도로 사용할 경우 ZIP의 모듈을 같은 디렉터리에 둔다.

```sh
mkdir -p source_blobs assets
python fetch_sources.py integrated_fifth.sqlite source_blobs assets --pins source_pins.json
python fetch_assets.py integrated_fifth.sqlite source_blobs assets
python cache_mod_assets.py . source_blobs assets
python review_batch.py integrated_fifth.sqlite replay.sqlite source_blobs assets
```

`checkpoint_manifest.json`은 기존 연구에 사용한 공식 Java 클라이언트와 모드 아카이브의 URL 및 SHA 핀을 기록한다. 공식 클라이언트는 `assets`의 상위 폴더에, 모드 아카이브는 `cache_mod_assets.py`의 첫 번째 인자 경로에 둔다. 코드에서 원장 파일, 개별 자산 및 클라이언트 해시를 재확인한다. ZIP은 원본 게임·모드 자산을 담지 않는다.

동일한 출력 SQLite를 지정하면 완료한 배치를 재사용한다. 추가로 확보한 근거가 있으면 새 `--retry-tag`를 지정해 아직 후보가 없는 주소를 검토한다. 확인된 주소에서 기존 리터럴 연결을 따라 인용 주소를 재검토하고, 추가 후보가 없을 때 정리한다. `remaining_by_source.csv`는 원장·계약·필드·미확정 사유별 수량을 제공한다. `audit.json`에서 합계와 실제 규칙별 판정 건수를 확인할 수 있다.
