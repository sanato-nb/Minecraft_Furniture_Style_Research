# 02A-WORK-MASS-6-FULL-COMPARISON

기준 커밋 `d8831bf1eae4a6638accb90998dc87cc2d0fbcbb`의 연구 파일 2,911개와 MC_ENC/04 인벤토리를 대조했다. 전체 본문 읽기, 실제 내용 대조, 전체 필드 대조는 각각 집계한다. 전체 필드 적용 분모에서 이미지·문서·코드와 데이터 행이 없는 원장을 분리했다. 원본·기존 감사·정본 DB의 값 수정과 통합을 수행하지 않았다.

## 결과 사용

- [전체 파일 상태](file_status.csv), [신규 실제 대조](new_content_comparison.csv), [원본 전체 필드 대조](full_field_comparison.csv), [이전 증거 재사용과 형식별 집계](audit.json).
- [보고서에 명시한 원장 행 수 대조](report_ledger_claims.csv)는 보고서의 문장 위치와 실제 원장 행 수를 함께 보존한다. 기본 필드 위치 통계에는 중복 합산하지 않았다.
- [차이 파일 및 수량](differences.csv), [대응 없음·보류](unmatched.csv), [독립 자료 검토 범위](independent_review.csv), [행·열 대조 비적용](non_applicable.csv), [원본 읽기 오류](read_errors.csv), [실제 후속 검사 대상](unfinished.csv).
- [필드 그룹 증거](field_positions_01.csv.gz)는 파일 ID, 원본 그룹 시작 순번, 반복 횟수, 상대 위치, 각 필드의 판정 코드와 원본 자산 증거다. 다음 번호의 압축 조각까지 이어진다. [원본 주소 스키마](field_schema.csv.gz)는 열 순서, 행 수, SQLite 표·기본 키, 문서 줄 수와 이미지 범위를 지정한다.
- [접촉시트 비교](visual_tile_positions.csv)와 [TEX01-R001 두 원장 비교](TEX01_R001_fields.csv)는 별도 시각 근거와 고정 원본의 직접 대조 자료다. 접촉시트의 불투명한 첫 프레임 화소를 비교했으며 투명 화소·레이블·배경, 장면별 런타임 의미는 별도 확인 범위다. 일치하는 위치와 확인한 픽셀 수를 원본 경로에 연결했다.
- SQLite 8개는 읽기 전용으로 열어 전체 표·행·열·정의·기본 키·외래 키를 확인했다. 기본 키를 우선 사용했고, 키가 없는 표는 동일 행을 중복 횟수까지 대조했다. 압축 JSONL은 비공란 물리 줄 번호를 루트 키로 유지한다. CSV는 원본 헤더 순서의 레코드이며, 따옴표 안에서 줄바꿈이 있으면 논리 레코드 번호를 쓴다. 이전 회차의 보정 근거가 있는 두 CSV는 해당 물리 위치와 보정 여부를 남겼다.

### 판정 코드와 위치

E 직접 일치 · V 문서화된 변환 일치 · D 값 불일치 · F 대응 필드 없음 · R 대응 행 없음 · N 비교 대상 없음 · U 연구 대상 또는 조건 불확실 · X 형식·읽기 실패.

필드 번호는 원본 그룹 안에서 왼쪽부터 읽는다. JSON 그룹은 객체 키의 삽입 순서를 유지하는 전위 탐색 순번이며 컨테이너 자체를 포함한다. 빈 JSON 경로는 루트다. 빈 상대 위치에는 각 행의 원본 자산 근거가 있을 수 있다. `=`는 같은 원본 위치를 상대 파일에서 조회한다. 연속 그룹의 판정·상대 주소·자산 근거가 같으면 함께 기록한다. 첫 열의 파일 ID로 전체 상태표와 연결한다.

서로 다른 원장 간 원본값은 그대로 보존했다. 원본 및 상대 위치는 아래 조회 코드로 재구성할 수 있다. 연구값 중복 제거, 의미 통합 및 정본 이관 승인에는 이 상태표를 사용하지 않는다.

## 재현

저장소 루트에서 Python과 Pillow를 준비하고 아래 명령을 실행한다. 소스 코드는 실행하지 않고 일부 형식에서만 전체 구문을 읽었다. 기존 208개 전체 필드 근거를 재사용하며 신규 필드 위치 파일에 복제하지 않는다.

```sh
d=project/encyclopedia/v2/migration/triage/work_mass_6_full_comparison
PYTHONDONTWRITEBYTECODE=1 python "$d/reproduce.py"
(cd "$d" && sha256sum -c SHA256SUMS)
PYTHONDONTWRITEBYTECODE=1 python "$d/lookup.py" research/vanilla_textures/by_stage/1-1-01/TEX01-R001/D1_COMPARISONS.csv 1
```
