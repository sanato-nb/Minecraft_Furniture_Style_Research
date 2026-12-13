# 기존 연구 자료 일괄 대조 1차

원본 기준은 보존 브랜치의 `6c1bafb67af2038d579595e4cb8a33c38200ecad`다. 그 커밋과 작업 브랜치의 `research/` 트리는 `8376f54580c68aefef9300209a3f144abb2a91a8`로 같았다. 원본 2,911개를 04 인벤토리의 경로·크기·Git blob과 전수 대조했다. 각종 형식의 구조 검사는 파일별 현황에 기록했다. 내용 대조율은 다른 원장 또는 정본에 실제 대조한 고유 파일만 센다.

| 지표 | T6G | T6H | 일괄 대조 후 |
| --- | ---: | ---: | ---: |
| 인벤토리 분류 | 2,911 | 2,911 | 2,911 |
| 실제 내용 대조 | 130 (4.47%) | 143 (4.91%) | 531 (18.24%) |
| 내용 또는 동일 바이트 중복 검사 | 141 (4.84%) | 154 (5.29%) | 541 (18.58%) |
| 우선 검토 재읽기 제외 | 71 | 76 | 77 |
| 제외 후 우선 큐 | 2,504 | 2,499 | 2,498 |
| 파일 전체 이관 승인·인증 | 0 | 0 | 0 |

현재 전 원본 필드 비교가 확인된 자료 167개, 일부 필드·문서 변경·DB 테이블 대조 및 비교 대상 역할만 확인한 자료 364개, 중복 해시만 비교한 자료 10개, 내용 미대조 2,380개다. 우선 큐 2,498개 중 내용 미대조는 2,099개다. 이 수치는 백과사전 이관율과 별도다.

## 직접 확인한 근거

- [T6H](../historical_projection_02A_T6H/README.md)에서 5,689행을 모델·형상 제공자·요소 번호로 연결했다. 대표 원장에 대응 열이 없는 잔여 3,000개에는 `zero_thickness` 1,224개, 실행 검증 또는 출처 표시 1,776개가 포함된다. 강한 대응 근거가 없는 열의 상태 토큰과 원문은 그대로 보존한다.
- 후속 CSV 144쌍을 실제 행으로 대조했다. 정확한 내용의 행 비교와 승인한 식별자를 사용했고, 후보 대상에 남지 않은 426,716개 셀 위치를 76개 원본에 기록했다. 이 집계는 대표 원장별 차이로, 대조할 행을 찾지 못한 경우 원본 행의 모든 셀을 포함한다. 새 연구값이나 전역 유일값으로 승격할 근거는 아직 없다. B 단계 형상 제공자 재사용과 재질 범위 v40~v42의 5개 파일에 값 또는 표현의 차이를 남겼다.
- 문서·JSON 184쌍에서 줄 변경과 JSON 위치를 비교했다. JSON 차이의 전체 종류별 수와 최대 100개 예시 경로를 남겼다. SQLite 8개를 읽기 전용으로 열고 공유 테이블이 있는 DB 사이에서 276개 테이블 항목의 스키마와 타입별 행 다중집합을 대조했다.
- 정본 06B의 56,714개 레코드와 무결성을 확인했다. 등록 출처 33개를 실제 근거 위치에 연결했다. 26개 원장의 모든 원본 필드가 해당 위치에서 확인됐고, 7개에는 4,234개 필드 위치가 정본의 직접 연결 페이로드에 없었다. 06B의 기존 타입 변환을 적용한 뒤 값이 달랐던 직접 연결 필드는 0개다. 빠진 필드는 F 스타일 6개 원장과 재질 범위 원장 1개에 있으며 기타 정본 위치에 대한 동일 의미 여부는 추가 검토 대상이다.
- 정본의 별도 `element` 레코드는 0개다. 정본 `face` 레코드의 모델·형상 제공자 경로와 SHA, 요소 번호를 대조해 T6H 원본 10개 5,689행의 시작·끝 좌표를 전부 확인했다. 회전·상속·면별 값·검증 상태는 이 좌표 판정 범위와 별개다.
- 비공개 오버레이 6개를 실제로 열고 읽기 전용 무결성을 확인했다. 기존 비공개 보고 자료 27개의 출처별 포괄 여부와 공식 정본의 매핑은 추가 검토다. 비공개 내용 및 식별자는 공개 산출물에 저장하지 않았다.

## 결과 경로

| 용도 | 파일 |
| --- | --- |
| 2,911개 파일별 현황 및 실제 미완료 경로 | [file_status.csv](file_status.csv), [unfinished.csv](unfinished.csv) |
| 검사 방법, 집계와 형식 오류 | [audit.json](audit.json), [structure.csv.gz](structure.csv.gz), [hold.csv](hold.csv) |
| 중복 제외와 대표 연결 | [reread_exclusions.csv](reread_exclusions.csv), [representative_links.csv](representative_links.csv), [T6H 분할 연결](../historical_projection_02A_T6H/manifest.csv) |
| CSV 잔여 및 독립 정보 후보 | [residual.csv.gz](residual.csv.gz), [independent_candidates.csv](independent_candidates.csv), [충돌 후보](conflicts.csv), [이력](history.csv) |
| 보고서·JSON·역사 DB 결과 | [문서 및 JSON](document_json_comparison.csv), [JSON 변경 위치](json_field_differences.csv.gz), [역사 DB](historical_sqlite_comparison.csv) |
| 정본 직접 조회 | [출처별 결과](canonical_readback.csv), [잔여 위치](canonical_residual.csv.gz), [요소 좌표 감사](element_face_audit.json), [요소 행 근거](element_face_readback.csv.gz) |
| 상태 및 재현 | [STATUS.json](../../STATUS.json), [bulk.py](bulk.py), [SHA256SUMS](SHA256SUMS) |

CSV 행 번호는 헤더 포함 논리 레코드 번호이며 원본 경로의 SHA는 [file_status.csv](file_status.csv)로 결합한다. 행을 찾지 못해 모든 열을 보존할 때 잔여 위치에는 `*`를 기록했다. T6H 분할 대표는 단일 경로 대신 T6H manifest의 P1~P3 전체 연결을 따른다. 같은 스키마나 일부 동일 행은 재읽기 제외 근거로 쓰지 않았다. 문서 비교는 줄 단위이며 서술의 정확성을 새로 판정하지 않았다. 시각 자료는 파일 헤더와 무결성 확인 범위다.

## 재현 및 재개

저장소 루트에서 Python 3.11 이상으로 다음을 실행한다. 정본 파일은 별도 경로에 복원한다. 원본 기준 커밋과 T6H 체크포인트가 Git 객체로 존재해야 한다.

```bash
xz -dc project/encyclopedia/v2/data/minecraft_encyclopedia.sqlite.xz > /tmp/mc-06b-readonly.sqlite
PYTHONDONTWRITEBYTECODE=1 python project/encyclopedia/v2/migration/triage/work_mass_20261213/bulk.py /tmp/mc-06b-readonly.sqlite
cd project/encyclopedia/v2/migration/triage/work_mass_20261213
sha256sum -c SHA256SUMS
```

다음 WORK-MASS-2는 [unfinished.csv](unfinished.csv)에서 `CONTENT_COMPARISON_NEEDED`와 `FOLLOW_UP_PARTIAL_OR_REPRESENTATIVE`를 읽는다. 우선 B 단계 요소 잔여 3,000개와 `GEOMETRY_PROVIDER_REUSE.csv`의 집계·검증 기준을 해당 회차 보고서에 연결한다. 이어 1-1 재질 원장, 1-2 C~G, 1-3 v12~v24 분할 근거, 1-4 UV·1-5 비교 DB를 차례로 본다. 원장 구조가 맞지 않는 두 CSV는 보존된 원문에서 헤더와 불규칙 레코드를 확인한 뒤 처리한다. 원본 파일·정본·main에는 변경을 가하지 않았다.
