# 연구 도구 분류 / Research tools catalogue

2026-12-21 KST · 저장소 정리 작업 (R-F 준비)

## 목적

완성된 백과사전의 운영에 필요 없는 자동 연구 오케스트레이션과, 향후 가구 제작·검증·추가 연구에 수동 재사용할 수 있는 도구를 구분한다. 이 디렉터리는 분류와 원본 위치의 인덱스이며, 실행 코드의 복사본이 아니다. 기존 파일 이동/삭제, 의존성 변경, 자동화 활성화는 수행하지 않는다.

## 수동 재사용 경로

[수동 실행 및 의존성 검수 가이드](REUSE_GUIDE.md) · [462개 코드 의존성 조사](DEPENDENCY_AUDIT.csv) · [수동 실행기](manual_research.py)

## 전체 코드 분류

[전체 목록 (CSV)](TOOL_CATALOG.csv) — 원본 경로, Git blob SHA, 고정 출처 커밋, 분류, 검토 수준, 역할.

| 분류 | 고유 경로 | 코드 버전 | 백과 작업 트리 |
|---|---:|---:|---:|
| 공통 연구 엔진 (`01_common_research`) | 5 | 5 | 5 |
| 시각·실행 환경 연구 (`02_visual_runtime`) | 76 | 81 | 5 |
| 분야별 전문 연구 (`03_specialized_research`) | 316 | 317 | 152 |
| 연구 통합·백과 이관 (`04_pipeline_migration`) | 196 | 196 | 196 |
| DB·스키마 지원 (`05_database_support`) | 15 | 16 | 7 |
| 복원·검증·검색 (`06_restore_verify_query`) | 141 | 141 | 82 |
| 검증용 테스트 (`07_tests`) | 145 | 147 | 8 |
| 기존 운영 하네스·혼합 도구 (`08_legacy_harness`) | 10 | 12 | 7 |
| 합계 | 904 | 915 | 462 |

테스트, SQL 스키마, 지원 코드가 포함된 후보 목록이며 904개 모두가 독립 실행 연구 도구라는 의미가 아니다. 동일 경로의 서로 다른 blob은 별도 버전으로 기록했다. 백과 작업 트리 462개 외 442개 고유 경로 및 11개 추가 코드 버전이 확인됐다.

## 우선 보존 및 재사용

- **공통 연구 엔진**: `src/mcfr/cross_research.py` (버전·연구 비교), `research_engine.py` (결정적 분석·해시·출처 검증), `legacy_catalog.py` (기존 원장 조회), `source_jobs.py` (체크포인트·작업 재개), `visual_check.py` (픽셀 비교).
- **시각·실행 환경**: `runtime.py`, `runtime_capture.py`, 역사적 렌더링·캡처·기하 프로브. 실행 시 게임 환경·버전·의존성 점검 후 필요할 때만 사용.
- **분야별 연구**: `research/vanilla_models/`, `research/vanilla_textures/`, `research/furniture_mods/`, 역사적 `scripts/`, `tools/research/` 등의 모델·재질·UV·상태 조사 후보.
- **백과·DB**: `project/research_master/`, `project/encyclopedia/`, `scripts/migration/`, DB·스키마·원장 복원/무결성 검사·조회 도구. 기존 데이터의 정확한 복원 경로와 의존성은 보존.
- **테스트**: 기존 테스트는 수동 검증용으로 보존. CI나 연구 스케줄을 재활성화하지 않는다.

## 기존 운영 하네스 분리

`src/mcfr/foundation.py` (정책·미리보기), `ai_review.py` (승인 및 실제 AI 호출), `update_watch.py` (릴리스 감시), `workflow.py` (오케스트레이션), `extensions.py` (릴리스·시각 비교 등이 섞인 CLI). 이들은 독립 연구 엔진과 구분한다. 혼합 CLI의 재사용 가능 기능은 삭제하지 않으며, 유료 AI 호출에는 별도 승인, 네트워크/런타임 도구에는 환경 확인을 요구한다. 자동 실행은 하지 않는다.

별도 구성 파일 (코드 수에 미포함):

- `harness/mods/instructions.md`, `harness/mods/profile.json`
- `harness/shared/README.md`, `harness/shared/config.json`
- `harness/vanilla/instructions.md`, `harness/vanilla/profile.json`
- `registry/README.md`, `registry/legacy-releases.json`, `registry/upstream-targets.json`
- `requirements.txt` (의존성 정의; 보존)

하네스 프로필과 레지스트리는 연구 정책·설정이지 독립 연구 프로그램이 아니다. 실제 도구가 연결하는 설정 및 의존성을 임의로 제거하지 않는다.

## 범위 및 검증 한계

- 백과 작업 기준 커밋: `91eb3223c0f6caae359b10de28374e96087c9372`.
- 추가로 확인한 역사적 tip 9개:
  - `b64064ef80419b38633e6c085902fe85e5a51ac6`
  - `b7dffee33ffa500cf41dbdc723640e1056988115`
  - `5def7b099d12264af0adcd5cf1ff5a2694f994a5`
  - `a92d09256528a1a1ff8b8177f738a247f70cbdd5`
  - `80a91857cd2bd2447930a71e463691de7f184bcf`
  - `9bf339adb1d67f210f5759dfd95a281e717ac42a`
  - `f15e192cb5161036a071ccc0da23f5610c244964`
  - `492a146bd2b70b9e6c0c7346088570f4a0378c29`
  - `b1fdd65483eb23b2b881a800eb1466529d427c63`
- 위 10개 고정 트리의 코드·SQL 확장자 후보 조사이며, 보존한 147개 역사적 커밋의 모든 중간 버전 전수 목록은 아니다. 게임 원본 자산 트리 `1.21.11/` 제외.
- 18개 공통 패키지 파일의 소스 앞부분 및 6개 하네스 구성 문서를 열람했다. 나머지 후보는 경로/파일명으로 분류했으므로 개별 작동 검증 완료로 간주하지 않는다.
- `source_commit`은 해당 경로/blob이 존재하는 고정 커밋이다. 역사적 버전은 별도 복제하지 않고 보존된 Git 이력 참조를 사용한다.
- 비공개 통합 DB 및 최종 백과 복원 패키지(3-H, 3-I, 4-J, 5-G)의 별도 도구는 이 공개 목록의 수량에 포함하지 않으며 공개 저장소에 올리지 않는다.
- 이번 작업은 분류·인덱스 생성만 수행한다. 실행 테스트, 원본 이동/삭제, 공개 브랜치 병합, 연구 하네스 재활성화를 수행하지 않는다.
