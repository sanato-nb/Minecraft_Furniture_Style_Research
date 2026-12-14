# 02A-WORK-MASS-5

MASS-4 기준 커밋 `e2cd94fade3493ff6e302ec6b63d60aca25a0bbc`의 잔여 및 이관 상태에서 시작한다. 원본 자산·연구 자료·과거 판정을 원래 경로에서 참조한다.

## 결과 읽는 방법

- [감사 집계](audit.json), [전체 파일 상태](file_status.csv), [신규 내용 대조](new_content_comparison.csv), [정리 완료](completed_cleanup.csv), [미완료](unfinished.csv), [우선 미대조](remaining_priority.csv), [파일별 의미·대상·범위 보류](file_hold.csv.gz).
- [대상 색인 첫 조각](subject_index_01.csv.gz)은 종류·원본 경로·blob·조건을 갖는다. 모델·요소·면의 제공자 경로와 blob은 별도 열에 있다. 블록상태 조건, 규칙 번호, 대안 번호를 보존하고, 합성 상태 적용은 상태 ID와 관측 속성을 추가로 보존한다. 적용에서 소스 선언을 확인한 값은 선언 식별자로 연결한다. 모드 원본 증가는 이전 독립 감사에서 공개적으로 확인한 경로와 핀에 근거한다.
- [잔여 변화 매니페스트](residual_delta_manifest.csv)는 MASS-4의 각 압축 원장과 대응한다. 대조를 시도한 원래 코드는 A·S·N이다. 각 변화 행의 새 코드 문자열은 그 기존 코드 위치들의 원래 순서와 같다. 필드→값 위치는 원래 전체 필드 목록의 0부터 시작하는 순번이며 값 번호는 [값 델타](value_index_delta_01.csv.gz) 또는 [MASS-4 값 참조](prior_value_ids.csv.gz)와 연결한다. 변화 행이 없는 곳은 MASS-4 판정을 유지한다. 같은 원본 주소가 MAIN/LOCAL이나 여러 비교에서 나타날 수 있다.
- D는 MASS-4 값에 정확히 연결, V는 도입한 값 색인에 정확히 연결, X는 확인한 정적 원본과 기록한 값의 차이다. X는 측정·조사 범위 검토를 거쳐야 하는 불일치 후보다. A는 원본 대상 미확인, S는 필드 의미 확인 필요, N은 범위 재검토다. A→S 이동은 대상 확인이며 값 해결 건수에서 제외한다. 역사·출처·시각·런타임 값은 해당 원장과 MASS-4의 역사·출처 기록에서 조사 조건을 보존한다.
- [추가 출처](value_sources_delta_01.csv.gz), [단일 출처 신규 값](new_independent_values.csv.gz), [경로 등록부](source_paths.csv.gz), [불일치 후보](conflicts.csv.gz). 중복 출처 계산은 원본 경로·행·필드의 고유 위치를 사용한다. 개별 런타임 평가는 실행하지 않았으며 기존 보고서의 결과와 정적 원본을 섞어 병합하지 않았다.
- [모드 대상 매니페스트](mod_subject_manifest.csv)는 MASS-4의 785,443개 검증된 값 쌍에서 원래 행으로 연결한다. 조건을 갖춘 모드 대상과 가상 값 주소를 기존 원장에서 읽는다. 이 투영은 정적 고유값이나 06B 이관으로 더하지 않는다.
- [정본 양성 델타 첫 조각](canonical_positive_delta_01.csv.gz), [이관 미확인](unconfirmed_migration_values.csv.gz), [검색한 정본에서 자산 경로를 찾지 못한 우선 후보](migration_review_candidates.csv.gz). `4:`는 MASS-4 원래 값 번호, `5:`는 이 회차의 값 번호다. 후보는 이번 정본 투영의 검색 범위에 한한다. 기존 [4,234 판정](../work_mass_4_20261214/prior_migration_queue.csv.gz)과 [복원](../work_mass_4_20261214/reconstruction.csv), [역사·출처 보존](../work_mass_4_20261214/historical_source_records.csv.gz)은 이어서 참조한다.

## 재현

저장소 루트에서 Python과 Pillow를 준비한 후 실행한다. 정본을 풀어 임시 파일에서 읽기 전용으로 조회하고 복원 SHA256을 검사한다. 이미 검증된 정본 SQLite를 재사용하려면 `--canonical /path/to/readonly-06B.sqlite`를 사용한다. 인벤토리·결과 합계·잔여 순서를 확인하고 압축 산출물의 체크섬을 고정한다.

```sh
d=project/encyclopedia/v2/migration/triage/work_mass_5_20261214
PYTHONDONTWRITEBYTECODE=1 python "$d/reproduce.py"
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 이번 회차 결과와 재개

기존 잔여 검토 1,290,961곳 중 330,906곳을 원본 값에 연결했다. 기존 대상 불확실 926,864곳 중 811,719곳은 대상을 확인했고, 남은 A·S·N은 각각 115,145·762,649·82,261곳이다. 별도 LOCAL은 41,485곳 전부 후속 검토가 필요하다. 추가 값 150,218개와 추가 중복 출처 213,777곳을 확인했다. 실제 내용 대조는 1,432 / 2,911 파일이며 정리 완료 85파일은 이전 집계를 유지한다.

우선 파일 큐는 `research/vanilla_textures/by_stage/1-1-01/TEX01-R001/D1_COMPARISONS.csv`에서 이어 간다. v42 요약은 [원본 트리 집계 대조](inventory_readback.csv)로 범위를 명시했다. 확인한 정본과 연결하지 못한 값은 112,550개이며, 이번 검색 범위에서 대상 경로 자체가 확인되지 않은 172개를 별도 우선 후보로 둔다.
