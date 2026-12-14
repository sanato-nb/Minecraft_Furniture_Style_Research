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

## 두 번째 체크포인트

| 항목 | 결과 |
| --- | ---: |
| 실제 내용 대조 | 1,426 / 2,911 (48.99%, 신규 35파일) |
| 내용 대조 또는 직접 검토 | 2,906 / 2,911 (99.83%) |
| 자료 정리 완료 | 85파일 (기존 재읽기 제외 79, 원래 데이터가 없는 원장 5, 전체 연구값을 연결한 원장 1) |
| 우선 미대조 | 1,238파일 (빈 원장 제외 후 1,233) |
| 통합 색인 연구값과 출처 | 연구값 49,471, 출처 위치 130,048 |
| 반복 확인을 줄인 추가 출처 | 80,577위치 |
| 이전 모드 CSV·SQLite 대조에서 이어받은 값 연결 | 785,443쌍 |
| 공식 06B의 대응 위치를 확인한 연구값 | 41,159 |
| 공식 06B 이관 여부 미확인 | 8,312 |

49,471개는 검증한 정적 범위의 값 식별자다. 이 중 36,111개는 확인된 출처 하나를, 13,360개는 두 개 이상을 갖는다. 기존 모드 값 쌍은 별도 투영이며 이 수치와 합산하지 않는다. 빈 원장의 문서·근거 판정은 연구값 내용 대조 집계에 포함하지 않았다.

- [전체 파일 현황](file_status.csv), [신규 비교](new_content_comparison.csv), [정리 완료](completed_cleanup.csv), [빈 원장](empty_ledger_verdicts.csv), [우선 미대조](remaining_priority.csv), [전체 미완료](unfinished.csv), [연구값 후속 큐](research_value_queue.csv.gz).
- [값 색인 첫 조각](value_catalog_01.csv.gz), [출처 연결 첫 조각](value_sources_01.csv.gz), [모드 가상 식별자·값 투영](mod_projection_manifest.csv), [반복 그룹 판정](repeated_group_verdicts.csv.gz). 값 식별자로 출처를 조인하고 출처 등록부에서 경로와 blob을 가져온다.
- [잔여 판정 감사](residual_audit.json), [MASS별 원본 매니페스트](residual_manifest.csv), [파일별 합계](residual_file_summary.csv), [보류](hold.csv), [충돌 후보](conflict_candidates.csv.gz). MASS-1~3의 상대 위치 1,890,582개와 MASS-3 LOCAL 별도 위치 53,658개를 처리했다. 앞의 1,890,582개 중 44,573개는 위 80,577개에 포함된다. 대상 대응·의미 보류 및 범위 재검토는 1,290,961위치이며 LOCAL은 별도로 41,485위치다. 재질 원장의 불일치 후보는 측정 조건 확인 전까지 충돌 확정에서 제외했다.
- [정본 06B 양성 연결 첫 조각](canonical_positive_links_01.csv.gz), [이관 미확인 값](unconfirmed_migration_value_ids.csv.gz), [기존 4,234개 이관 판정](prior_migration_queue.csv.gz), [복원 가능한 값](reconstruction.csv), [역사 기록 및 출처](historical_source_records.csv.gz), [상세 감사](audit.json). 양성 연결은 기존 정본 위치에 대한 읽기 전용 확인이다.

잔여 출력의 각 행은 기존 영수증 파일의 순번과 필드 순서로 원본을 참조한다. 별표는 원본 CSV 헤더 또는 정렬한 비어 있지 않은 JSON 연구 필드로 펼친다. 판정 코드 정의는 `residual_audit.json`에 있다. 연구 원문은 원래 경로에서 조회한다.

다음 우선 시작점은 `research/vanilla_textures/audits/2026-11-14_v42_scope_verification/SUMMARY.json`이다. 1-1 정적 재질과 회차·범위가 달라지는 판정을 구분해 대조한다. 정본 확인은 이관 미확인 값 8,312개의 원본 위치에서 이어 간다.
