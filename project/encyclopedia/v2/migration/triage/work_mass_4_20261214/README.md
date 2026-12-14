# 02A-WORK-MASS-4 공개 연구값 검사

기준 커밋 dd624025803298c2b6e8cbeae8444d37577dd8bd의 연구 경로 2,911개를 사용한다. 첫 체크포인트는 MASS-3 반복값 후보 전체와 검증된 정적 연구값의 통합 색인이다.

- 같은 자산 경로와 Git blob을 고정하고, PNG 전면 화소·모델 선언·상속·요소·면·블록상태 선언에 명시적으로 대응하는 필드만 통합했다. 개별 요소와 면은 각각 제공자 SHA·요소 번호·면 방향을 보존한다. 서로 다른 조사 회차의 판정 상태는 정적 값과 분리한다.
- 기존 공개 원본에 있는 값을 다시 확인했다. 대표값 등재는 백과사전 이관 승인과 별개다.
- catalog_receipt.json에 10,440그룹과 73,895개 입력 위치의 판정이 있다. repeated_group_verdicts와 repeated_group_holds에서 입력 영수증·행 및 보류 사유를 확인할 수 있다.
- value_catalog_*의 id를 value_sources_*와 연결한다. source_registry.csv.gz는 원래 경로, Git blob, 연구 분야와 기존 정본 상태를 제공한다. 원본 텍스트와 행은 해당 경로에 보존한다.

저장소 루트에서 Python과 Pillow가 설치된 상태로 재현한다.

```sh
PYTHONDONTWRITEBYTECODE=1 python project/encyclopedia/v2/migration/triage/work_mass_4_20261214/reproduce.py
(cd project/encyclopedia/v2/migration/triage/work_mass_4_20261214 && sha256sum -c SHA256SUMS)
```
