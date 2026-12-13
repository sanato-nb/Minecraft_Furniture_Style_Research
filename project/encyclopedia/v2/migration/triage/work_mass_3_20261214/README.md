# 02A-WORK-MASS-3 공개 연구 자료 중복 정리

기준 커밋은 8f5fafec58482edbeb57753044bd03489fbc78a2다. 판정 분모는 보존된 research 트리의 2,911개 경로다. 앞 단계 완료 내역과 정본 이관 판정은 그대로 이어받았다.

고정 Git 원본에 대해 캡처된 JSON 본문, 모델 선언 및 상속, 블록상태 참조, PNG 치수·화소를 대조했다. 원장끼리는 동일 연구 회차 또는 경로·SHA, 모델·텍스처·상태 식별자로 후보를 좁힌 후 실제 행과 필드값을 비교했다. 대조한 모델 선언은 정적 자료와 관련된다. 보고서의 동일 기술 문장과 수치·대상·범위가 동시에 대응하는 주장도 부분 비교로 보존했다. 파일 구조와 해시만 확인한 경로는 내용 대조에서 제외했다. 결과 집계는 [감사 JSON](audit.json)과 [파일 현황](file_status.csv)에 있다.

| 용도 | 결과 |
| --- | --- |
| 최신·신규·재개 | [file_status.csv](file_status.csv), [new_inspections.csv](new_inspections.csv), [remaining_priority.csv](remaining_priority.csv), [unfinished.csv](unfinished.csv) |
| 대표와 제외 | [representative_links.csv.gz](representative_links.csv.gz), [new_comparison_links.csv.gz](new_comparison_links.csv.gz), [reread_exclusions.csv](reread_exclusions.csv) |
| 원장과 잔여 | [new_ledger_links.csv](new_ledger_links.csv), ledger_residual_*.csv.gz, [semantic_followup.csv](semantic_followup.csv), [hold.csv](hold.csv) |
| 원본 결과 | [source_comparison_summary.csv](source_comparison_summary.csv), [typed_asset_summary.csv](typed_asset_summary.csv), [material_scope_summary.csv](material_scope_summary.csv) |
| 직접 검토 | [direct_review.csv.gz](direct_review.csv.gz), [independent_research.csv.gz](independent_research.csv.gz) |

CSV 원장 행 번호는 헤더를 포함한 논리 레코드 번호다. JSON과 JSONL은 0부터 시작하는 배열 경로를 사용한다. 비교에 사용하지 않은 열·본문은 원본 경로와 고정 blob에서 해석할 수 있다. 검증되지 않은 동일 컬럼명이나 값 차이는 충돌 또는 삭제 근거로 사용하지 않는다. MASS-1과 MASS-2 잔여 위치는 원래 파일에 보존했다. 각 비교쌍의 잔여 위치는 지식의 개수나 이관 누락 건수로 합산하지 않는다.

저장소 루트에서 Python 3.11 이상과 Pillow로 재현한다.

```sh
PYTHONDONTWRITEBYTECODE=1 python project/encyclopedia/v2/migration/triage/work_mass_3_20261214/reproduce.py
(cd project/encyclopedia/v2/migration/triage/work_mass_3_20261214 && sha256sum -c SHA256SUMS)
```
