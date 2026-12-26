# 연구 도구 수동 사용 및 의존성 검수 (R-F)

2026-12-26 경로 갱신 · 이전 R-F 검증 2026-12-22 KST · 백과사전 작업 기준 `91eb3223c0f6caae359b10de28374e96087c9372`

## 재사용 진입점

`manual_research.py`는 원본 보존 트리의 필요한 공통 모듈을 직접 호출하는 읽기 전용 수동 실행기다. 자동 연구 실행, 업데이트 감시, AI 요청, 게임 실행 및 DB 변경 기능은 포함하지 않는다. 실행 경로에 있는 공통 Python 파일 7개의 Git blob SHA를 대조한 뒤 실행한다.

| 명령 | 역할 | 입력 |
|---|---|---|
| visual | 로컬 PNG 픽셀 비교(RGBA 포함) | 두 PNG |
| db-summary | MCFR 운영 DB 요약 | 기존 DB |
| plan | 기존 연구 실행 계획 조회 | 기존 DB 및 run ID |
| execution-show | 연구 실행 결과 조회 | 기존 DB 및 run ID |
| compare | 검증된 서로 다른 연구 대상 비교 | 기존 DB 및 두 실행 ID |
| scan-status | 체크포인트 진행 상태 조회 | 기존 DB 및 job ID |
| source-verify | 지정한 로컬 원본 파일/ZIP/JAR 검증 | 기존 DB, run ID, 원본 |

명령 예시 (경로와 ID는 실제 보유한 것으로 바꾼다):

```sh
python research_tools/minecraft/manual_research.py --help
python research_tools/minecraft/manual_research.py visual REFERENCE.png CANDIDATE.png
python research_tools/minecraft/manual_research.py db-summary --db MCFR.sqlite
python research_tools/minecraft/manual_research.py source-verify --db MCFR.sqlite RUN_ID --source SOURCE.jar
```

기본 소스 루트는 `archive/legacy/`이다. 다른 로컬 체크아웃의 공통 코드 사용 시 전역 옵션 `--source-root PATH`를 명령 앞에 지정한다. 필요 환경: Python 3.11 이상(검증: 3.12.16), PNG 비교 시 Pillow(검증: 13.0.0). 이 DB 명령은 `MCFR` application ID인 기존 운영 SQLite에만 해당한다. 공식 백과·통합 DB는 별도 스키마이므로 동일한 명령으로 조회한다고 가정하지 않는다. 수동 실행기는 샌드박스가 아니며 출처가 확인된 로컬 코드/입력에 사용한다.

## 의존성 보존 원칙

- `research_db.py` → `foundation.py`의 MODES 상수.
- `research_engine.py` → `research_db.py`.
- `cross_research.py` → `research_engine.py`.
- `source_jobs.py` → `research_db.py`, `research_engine.py`.
- `visual_check.py` → Pillow.
- 기존 DB 초기화/업그레이드에는 원본 SQL 스키마 4개가 필요하다. 새 진입점은 초기화/업그레이드를 하지 않는다.
- `runtime.py` → `foundation.preview_runtime`, `runtime_capture.py` 및 기존 게임 실행 환경·프로필. 필요 시 원래 경로에서 실행하며 여기서 독립 작동을 보장하지 않는다.
- `legacy_catalog.py` 및 `research_engine.verify_legacy`는 원장·레지스트리/기존 재현 코드와 연결된다. 무조건 삭제하면 안 된다.
- `extensions.py`, `workflow.py`, `update_watch.py`, `ai_review.py` 자동 운영 경로는 수동 실행기에서 호출하지 않는다. 기존 소스는 그대로 보존한다.

## 전수 정적 조사

[DEPENDENCY_AUDIT.csv](DEPENDENCY_AUDIT.csv) — 백과 작업 트리의 기존 코드·SQL 462개 행(이전 카탈로그와 동일 범위).

| 항목 | 수량 |
|---|---:|
| 코드·SQL 및 기타 언어 파일 | 462 |
| 원격 blob 내용 해시 일치 | 462 |
| Python 문법(AST) 검사 통과 | 434 / 434 |
| 기타 언어(SQL 15, Java 3, shell 2, JS 8) | 28 |
| 하네스·레지스트리 경로 문자열이 발견된 파일 | 7 |
| subprocess/runpy 등 실행 관련 호출 지표 발견 | 56 |
| 네트워크 관련 호출 이름 지표 발견 | 11 |
| Python __main__ 진입점 표기 | 225 |

Python 외 28개는 경로 문자열 조사만 수행했다. 로컬 import 후보, 상대 import, 외부 라이브러리 후보, 직접 경로 및 호출 지표를 기록했다. 지표는 AST/정규식 기반으로 별칭, 동적 호출, 간접 의존성 및 런타임 데이터 요구를 전부 탐지하지 못한다. 따라서 자동 삭제 근거로 사용하지 않는다. 외부 import 후보에는 Pillow, NumPy, Blender bpy, pandas, scipy 및 원래 경로에서 재확인이 필요한 2개 모듈 이름이 있다.

7개 직접 경로 참조는 core 4개(extensions/foundation/legacy_catalog/research_engine), 검사 코드 2개, 기존 테스트 1개에서 발견되었다. 직접 문자열이 없더라도 간접 의존성은 보존한다.

백과 기준 전체 코드 트리가 로컬에 있을 때 재현:

```sh
python research_tools/minecraft/dependency_audit.py PATH_TO_SOURCE_TREE dependency_audit_rebuilt.csv --catalog research_tools/minecraft/TOOL_CATALOG.csv
```

이 스크립트는 카탈로그의 `encyclopedia_work_tree` 행만 선택하고 각 원본 blob SHA를 확인한다. 역사적 9개 tip의 추가 코드 버전은 이 단계에서 상세 의존성 검수하지 않았다.

## 격리 검증

- 기존 research_engine 테스트 4개 + 기존 research_db 테스트 3개: 7/7 통과.
- 새 실행기 7개 명령: 인공 JSON/PNG/SQLite fixture로 7/7 통과.
- 보호 조건 4/4: DB 바이트 불변, 없는 DB 생성 거부, 공통 코드 hash 변조 거부, 하네스/레지스트리/AI 모듈 없는 격리 폴더에서 작동.
- 로컬 검증 환경의 7개 Python 파일 및 4개 스키마만 사용하여 새 실행기 검증. 실제 운영 DB, 실제 게임 실행, 외부 AI 호출, 네트워크 검사, 과거 원장 전체 재현은 하지 않았다.

```sh
python research_tools/minecraft/test_manual_research.py
```

## 현재 구조

기존 파일은 `archive/legacy/` 전체 Git 트리로 원본 그대로 보존한다. 2026-12-26 게임별 경로 분리 후 원격 원본 Python 7개 및 SQL 4개 blob 해시를 확인했고 수동 도구 통합 테스트 11/11을 재통과했다. Git 루트에 의존하는 과거 환경은 고정 커밋의 별도 worktree를 사용한다. 자동 운영 경로는 활성화하지 않는다.
