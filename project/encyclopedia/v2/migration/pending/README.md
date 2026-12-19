# 잔여 연구 작업 안내

- [T1 유형별 분류](../triage/README.md): 우선 검토 2,575개, 참조 233개. 기존 목록 보존.
- [T2 대조 목록](../triage/T2_historical_projection_manifest.csv), [T3 대조 목록](../triage/T3_historical_projection_manifest.csv): 9개 원장 중 7개 전체 필드 투영 확인. 최신 대상 원장을 재사용하며 출처 유지. 부분 투영은 [T2 잔여 필드](../partial/T2_residual_fields.csv), [T3 잔여 필드](../partial/T3_residual_fields.csv)의 총 113행만 확인. 정본 이관 승인과 별개.
- 비교 실패 0개. 실패한 원장은 계속 검토 대상으로 둔다.
- 다음: P1 근거 원장 및 분할/통합 파일 중복 대조. 원본 삭제, 정본 변경, 비공개 자료 공개 없음.

## T4 추가
[가구 모드 분할 원장 실제 행 비교](../triage/content_dedup_02A_T4/README.md), [신규 읽기 별칭](../triage/content_dedup_02A_T4/read_aliases.csv): 9개. 기존 T1·T2·T3 목록 유지 및 함께 적용. 다음은 v12/v19/v22 분할 원장 대조. 정본 승인과 별개.

## T5A 추가
[v12 authored/v19 UV 대조](../triage/content_dedup_02A_T5A/README.md), [신규 읽기 별칭](../triage/content_dedup_02A_T5A/read_aliases.csv): 11개. 나머지 v19/v22는 후속 대조. 정본 승인 없음.

## T5B1 추가
[v19 RGBA·PNG 비교](../triage/content_dedup_02A_T5B1/README.md), [신규 읽기 별칭](../triage/content_dedup_02A_T5B1/read_aliases.csv): 5개. 비교 차이는 [비교 결과](../triage/content_dedup_02A_T5B1/comparison.csv) 참조. 다음 v22. 정본 승인 없음.

## T5B2A 추가
[v22 leaf/RGBA 비교](../triage/content_dedup_02A_T5B2A/README.md), [신규 읽기 별칭](../triage/content_dedup_02A_T5B2A/read_aliases.csv): 5개. 다음 v22 PNG. 정본 승인 없음.

## T5B2B 추가
[v22 PNG 비교](../triage/content_dedup_02A_T5B2B/README.md), [신규 읽기 별칭](../triage/content_dedup_02A_T5B2B/read_aliases.csv): 5개. 다음 v19/v22 필드 차이 대조. 정본 승인 없음.

## T5C 추가
[v19/v22 잔여 필드 투영](../triage/content_projection_02A_T5C/README.md): 7개 원장 72행, 419개 직접 일치 필드, 388개 잔여 필드. [잔여 필드](../partial/T5C_residual_fields.csv) 우선 검토, 원장 7개 유지. 다음 역사 바닐라 원장 중복 대조. 정본 승인 없음.

## T6A 추가
[바닐라 역사 원장 투영](../triage/historical_projection_02A_T6A/README.md), [manifest](../triage/historical_projection_02A_T6A/manifest.csv): 6개 원장, 6개 재읽기 제외. [잔여 필드](../partial/T6A_residual_fields.csv) 0개 보존. T1~T6A 함께 적용. 다음 나머지 P1 원장. 정본 승인 없음.

## T6B 추가
[바닐라 역사 원장 투영](../triage/historical_projection_02A_T6B/README.md), [manifest](../triage/historical_projection_02A_T6B/manifest.csv): 8개 원장, 8개 재읽기 제외. [잔여 필드](../partial/T6B_residual_fields.csv) 0개 보존. T1~T6B 함께 적용. 다음 v62~v68 P1 원장. 정본 승인 없음.

## T6C 추가
[바닐라 역사 원장 투영](../triage/historical_projection_02A_T6C/README.md), [manifest](../triage/historical_projection_02A_T6C/manifest.csv): 7개 원장, 7개 재읽기 제외. [잔여 필드](../partial/T6C_residual_fields.csv) 0개 보존. T1~T6C 함께 적용. 다음 남은 출처 검토 원장. 정본 승인 없음.

## T6D 추가
[바닐라 역사 원장 투영](../triage/historical_projection_02A_T6D/README.md), [manifest](../triage/historical_projection_02A_T6D/manifest.csv): 3개 대조(신규 2개, T2 재검증 1개), 신규 재읽기 제외 2개. v64~v68 출처 검토는 T3 완료. 누적 제외 68개, 남은 2507개. 전체 2911개 중 내용 대조 94개(3.23%), 동일 해시 검사 포함 105개(3.61%). [잔여 필드](../partial/T6D_residual_fields.csv) 0개 보존. T1~T6D 함께 적용. 정본 승인 없음.

## T6E 추가
[예외 원장 비교](../triage/historical_projection_02A_T6E/README.md) · [manifest](../triage/historical_projection_02A_T6E/manifest.csv) · [잔여 필드](../partial/T6E_residual_fields.csv). 신규 제외 2개, 누적 70개. 내용 대조 110/2911. 다음 B 범위 상태 원장. 정본 승인 없음.

## T6F 추가
[상태 원장 비교](../triage/historical_projection_02A_T6F/README.md) · [잔여 행 인덱스](../partial/T6F_residual_row_index.csv). 101968 필드 보존, 신규 제외 0개. 내용 검사 119/2911. 다음 B 모델 기하 원장. 정본 승인 없음.

## T6G 추가
[모델 형상 원장 비교](../triage/historical_projection_02A_T6G/README.md) · [잔여 필드 인덱스](../partial/T6G_residual_field_index.csv). 12563 필드 보존, 신규 제외 1개. 내용 검사 130/2911. 다음 B 요소 원장. 정본 승인 없음.

## T6H 추가
[요소 원장 대조](../triage/historical_projection_02A_T6H/README.md). 내용 검사 143/2911, 신규 제외 5개. 다음은 02A-WORK-MASS 일괄 대조.


## WORK-MASS-1 추가
[전체 검사 현황과 재개 지점](../triage/work_mass_20261213/README.md). 내용 대조 531/2911개, 우선 재읽기 제외 77개. 다음 WORK-MASS-2는 B 요소·제공자 잔여와 1-1 재질 원장부터 재개.

## WORK-MASS-2 추가

[검사 결과](../triage/work_mass_2_20261213/README.md) · [우선 미대조 목록](../triage/work_mass_2_20261213/remaining_priority.csv) · [전체 미완료 목록](../triage/work_mass_2_20261213/unfinished.csv).

재개 순서는 1-1 원장부터 시작한다. 동일 원본을 식별할 근거가 부족한 원장의 대응을 확인한 뒤 1-2 C~G, 1-3 분할 원장, 1-4/1-5 및 역사 자료의 비교를 이어 간다. 실제 의미 판정과 백과사전 이관 여부는 각 근거 위치와 연결해 기록한다.

## WORK-MASS-3 추가

[공개 대량 비교 결과](../triage/work_mass_3_20261214/README.md) · [우선 미대조 목록](../triage/work_mass_3_20261214/remaining_priority.csv) · [의미 판정 목록](../triage/work_mass_3_20261214/semantic_followup.csv).

우선 큐의 1-1 재질·텍스처 원장부터 재개한다. 내용 대조와 직접 검토는 해당 회차 파일 현황의 별도 필드를 유지한다. 이전 회차의 잔여 근거를 이용해 최신 대표 원장·정본을 검증한다.

## WORK-MASS-4 추가

[연구값 통합 검사와 재현 절차](../triage/work_mass_4_20261214/README.md) · [우선 미대조 1,233파일](../triage/work_mass_4_20261214/remaining_priority.csv) · [06B 이관 미확인 8,312값](../triage/work_mass_4_20261214/unconfirmed_migration_value_ids.csv.gz).

값 색인으로 이미 확인한 출처 80,577위치의 반복 검토를 줄였다. 기존 원본이나 정본을 변경한 작업은 없다. 다음 파일 검토는 `research/vanilla_textures/audits/2026-11-14_v42_scope_verification/SUMMARY.json`에서 이어 간다.

## WORK-MASS-5 추가

[대상·연구값 통합과 재현](../triage/work_mass_5_20261214/README.md) · [우선 미대조 1,227파일](../triage/work_mass_5_20261214/remaining_priority.csv) · [검색한 06B 정본에서 대상 경로를 확인하지 못한 172값](../triage/work_mass_5_20261214/migration_review_candidates.csv.gz).

다음 파일 대조는 `research/vanilla_textures/by_stage/1-1-01/TEX01-R001/D1_COMPARISONS.csv`에서 이어 간다. 필드 의미와 조사 범위는 [파일별 보류](../triage/work_mass_5_20261214/file_hold.csv.gz)를 참조한다.

## WORK-MASS-6 전수 대조

[전수 판정과 재현 방법](../triage/work_mass_6_full_comparison/README.md) · [고정 2,911개 파일 상태](../triage/work_mass_6_full_comparison/file_status.csv) · [실제 후속 대조](../triage/work_mass_6_full_comparison/unfinished.csv).

후속 작업은 이 목록에서 원본 비교값 또는 형식별 검토가 남은 파일부터 확인한다. 위치 증거는 필드 조각과 원본 주소 스키마를 사용한다. 차이 해결과 연구값 통합은 전수 대조 이후 작업으로 남긴다.
