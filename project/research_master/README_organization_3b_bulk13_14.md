# 3-B Bulk13 복구 체크포인트 및 Bulk14

기준은 PR #140의 Bulk12 커밋 `e123aadd7c5c54c884e2608de68f6f187e628dd8`이다. 실제 Bulk12 DB 3,182,411,776바이트를 확보해 SHA-256 `eff754904abfb20265991153005935ba11cc0afff759ba639dfcf4cfb9901ae4`를 확인했다.

Bulk13 후보 ZIP은 현재 작업에 전달되지 않았다. 후보 감사에서 지정한 8개 원장을 기준 DB에서 다시 대조했고, 감사에 열거된 36개 원장의 저장 Git blob도 다시 해시했다. Bulk13 복구 체크포인트는 이 재검증으로 확인한 21,087개 주소를 포함한다. 복구 수량은 원래 후보 21,445개보다 358곳 적으며, 두 주소 집합의 일치 여부는 원본 ZIP을 받아야 확인할 수 있다. 8개 원장의 나머지 2,097곳은 Bulk14에서도 보류했다.

Bulk14는 기준 원장의 모델·공급자·요소·면, 블록상태와 대안, UV의 기존 투영, 연속 체크포인트의 SQLite 기본 키, 저장된 엔진 캡처와 결과 행을 대조했다. 모든 신규 관계는 원본 값을 보존하는 추가 관계다. 연구 원본 및 공식 백과사전은 이 단계의 변경 대상에서 제외했다.

## 증분 복원

Python 3.11 이상과 JSON/dbstat를 지원하는 SQLite **3.55.0**을 사용한다. 각 비공개 ZIP을 풀고 내부 `SHA256SUMS.txt`의 파일 해시를 확인한다. 증분에는 데이터베이스 SHA-256, 대상 주소, 기존 연구값, 이전 상태, 식별 키·근거, 결과 DB SHA-256이 들어 있다.

```sh
(cd Bulk13 && sha256sum -c SHA256SUMS.txt)
python Bulk13/code/apply_3b_increment.py apply /private/bulk12.sqlite Bulk13 /private/bulk13.sqlite
python Bulk13/code/apply_3b_increment.py verify /private/bulk12.sqlite Bulk13 /private/bulk13.sqlite

(cd Bulk14 && sha256sum -c SHA256SUMS.txt)
python Bulk14/code/apply_3b_increment.py apply /private/bulk13.sqlite Bulk14 /private/bulk14.sqlite
python Bulk14/code/apply_3b_increment.py verify /private/bulk13.sqlite Bulk14 /private/bulk14.sqlite
```

Bulk12가 없으면 보존한 Bulk10 ZIP에서 복원하고, Bulk11은 SQLite 3.46.1, Bulk12는 SQLite 3.55.0으로 각 기존 재현 코드를 실행한다. 복구 과정에서 데이터베이스의 SHA-256이 매니페스트와 일치해야 다음 증분을 적용할 수 있다.

후보 생성 코드는 기존 연구 증거를 읽어 작업 SQLite의 `pending` 테이블과 대조한다. `catalog_3b_bulk13_14.py`로 검증된 Bulk12에서 후보 검토용 테이블을 만든 뒤 `prepare_3b_bulk14.py`를 실행한다. 비공개 ZIP의 증분을 직접 적용하는 위 명령은 후보 재생성 없이 동일 결과를 복원한다.
