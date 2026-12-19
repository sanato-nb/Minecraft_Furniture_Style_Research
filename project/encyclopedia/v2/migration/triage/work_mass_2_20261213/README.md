# 02A-WORK-MASS-2 공개 검사 체크포인트

기준 HEAD는 `767070376a9f3ccf294da354e272798c990445c7`, 보존된 연구 트리는 `8376f54580c68aefef9300209a3f144abb2a91a8`이다. 원본 2,911개, MASS-1 결과, 06B를 동일 스냅샷 기준으로 사용했다.

- T6H 잔여 3,000개 전체. 좌표에서 복원 가능한 불리언 1,224개, 회차별 검증 상태 1,426개, 출처·증거 문맥 350개를 구분했다.
- B 형상 제공자 원장 8개 976행의 선언과 적용 범위를 재계산했다. Entry5와 Entry6은 모델 240개씩의 서로 겹치지 않는 표본이며, 제공자 경로·SHA 61개를 공유한다. 재질 v40~v42의 150개 텍스처 정체는 일치하고, 석재 고정 리비전 갱신과 목재 완료 집계 정정에 따라 기록이 달라진다.
- 정본 직접 연결에서 빠진 4,234개를 다시 판정했다. 다른 텍스처 레코드에서 경로 150개를 확인했다. 스타일 후보·가설 내용 2,540개는 확인한 범위에서 미존재, 검증 등급과 출처 연결 1,544개는 별도 누락이다. 가구 전이 가설의 존재를 기록하며 가설의 타당성을 인증하는 범위는 포함하지 않는다.
- 신규 내용 대조 262개를 반영해 누적 793/2,911개(27.24%)다. 원본 전체 필드 대조 195개, 일부 대조 또는 대표로 사용 598개다. 직접 검토 44개는 독립 연구 자료 41개와 안내문 3개를 포함한다.
- CSV 오류 두 파일은 중복·빈 헤더 없이 인용되지 않은 쉼표로 열 수가 증가했다. 원본 그대로 두고 15개 전체 데이터 행 중 4개를 보수해 읽기 사본에 기록했다.
- MASS-1의 잔여 426,716개는 비교쌍 상대 위치로 분류했다. 동일 원본 식별자·필드·값이 반복된 후보 28,586그룹에는 57,934개 위치가 들어 있다. 반복 문자열은 별도 의미 판정이 필요하다.

| 결과 | 파일 |
| --- | --- |
| 누적 검사·잔여 목록 | [file_status.csv](file_status.csv), [new_inspections.csv](new_inspections.csv), [unfinished.csv](unfinished.csv), [audit.json](audit.json) |
| 대표 및 중복 제외 | [representative_links.csv](representative_links.csv), [snapshot_representative_links.csv.gz](snapshot_representative_links.csv.gz), [reread_exclusions.csv](reread_exclusions.csv) |
| 잔여 및 의미 검토 | [t6h_fields.csv.gz](t6h_fields.csv.gz), [mass1_residual_classification.csv.gz](mass1_residual_classification.csv.gz), [residual_repeated_literals.csv.gz](residual_repeated_literals.csv.gz), [independent_candidates.csv](independent_candidates.csv), [independent_direct_reviews.csv](independent_direct_reviews.csv) |
| 역사와 충돌 | [t6h_history_provenance.csv](t6h_history_provenance.csv), [history_provenance_candidates.csv.gz](history_provenance_candidates.csv.gz), [conflicts.csv](conflicts.csv), [hold.csv](hold.csv) |
| CSV 복원 | [csv_structure.csv](csv_structure.csv), [R004 읽기 사본](TEX05-R004_SOURCE_LEDGER.csv), [R007 읽기 사본](TEX05-R007_BLOCK_VS_TERRAIN_SHADER.csv) |
| 정본 확인 | [canonical_residual_summary.csv](canonical_residual_summary.csv), [canonical_residual_verdicts.csv.gz](canonical_residual_verdicts.csv.gz), [snapshot_canonical_readback.csv.gz](snapshot_canonical_readback.csv.gz) |
| 기존 연구 DB와 추가 근거 | [1-4/1-5 SQLite](historical_sqlite_readback.csv), [1-4 영면적 UV](historical_zero_uv_readback.csv), [1-3 SQLite](mod_sqlite_readback.csv), [재질 측정](material_measurement_readback.csv), [별도 연구 근거](independent_confirmed.csv) |
| 우선 미대조 | [remaining_priority.csv](remaining_priority.csv) |
| 비공개 검증 범위 | [private_scope.md](private_scope.md) |

CSV 번호는 원본 헤더를 포함한 논리 레코드 번호다. 오류 분석의 위치는 물리 행 번호다. G/D/F 스냅샷 비교는 같은 소스 경로와 Git blob 또는 정본의 실제 모델 선언·블록상태 참조를 사용했다. 교차 원장 비교는 식별자와 함께 값이 맞는 비식별 필드까지 확인했다. 파일 단위 이관 인증은 0개다.

1-3 공개 SQLite의 9개 원장을 비교해 지정한 필드가 186,451행에서 일치했고, v13~v23의 이전 PNG 175개는 경로가 연결된 텍스처 ID와 원본 SHA를 확인했다. 1-4/1-5 공개 SQLite의 7,393행에서 지정한 필드가 일치했다. 이 중 6개 원장은 일부 필드만 비교했다. 1-4 자료의 176개 영면적 UV는 빈 이전 SHA가 SQLite의 NULL로 표현됐고 별도의 후속 근거에서 선 172개와 점 4개를 확인했다. 재질 원장 7개는 고정 PNG SHA 기준 측정값 211개가 일치했다. v7 모델 적용·요소 146행과 문 상하 정적 기하 112쌍을 확인했다. 바닐라 정적 면 70행에서는 최종 텍스처 및 직접 슬롯 또는 상속 슬롯 경로를 확인했다.

재개 시 우선 큐의 1-1부터 이어 간다. 고정 SHA 키가 없는 원장은 연구 회차별 원본 식별자와 보고서의 실제 범위를 먼저 연결한다. 확인된 원장 비교 이후에는 잔여 426,716개 중 값·대상 의미 보류와 직접 이관 연결을 우선한다. 우선 큐에는 1,846개가 내용 미대조로 남아 있다.

저장소 루트에서 Python 3.11 이상으로 재현한다. 비공개 산출물은 공개 재현 과정에 입력하지 않는다.

```sh
xz -dc project/encyclopedia/v2/data/minecraft_encyclopedia.sqlite.xz > /tmp/mc-06b-workmass2.sqlite
PYTHONDONTWRITEBYTECODE=1 python project/encyclopedia/v2/migration/triage/work_mass_2_20261213/reproduce.py /tmp/mc-06b-workmass2.sqlite
(cd project/encyclopedia/v2/migration/triage/work_mass_2_20261213 && sha256sum -c SHA256SUMS)
```
