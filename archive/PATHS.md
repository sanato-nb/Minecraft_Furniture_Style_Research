# 기존 루트 경로 대응표

모든 기존 루트 항목은 `archive/legacy/` 아래에 원본 경로·바이트 그대로 존재한다. 최신 진입점은 별도이다.

| 이전 main 경로 | 원본 보존 경로 |
|---|---|
| `.gitignore` | `archive/legacy/.gitignore` |
| `1.21.11/` | `archive/legacy/1.21.11/` |
| `AGENTS.md` | `archive/legacy/AGENTS.md` |
| `FILE_MANIFEST_SHA256.csv` | `archive/legacy/FILE_MANIFEST_SHA256.csv` |
| `HANDOFF.md` | `archive/legacy/HANDOFF.md` |
| `PROGRESS.md` | `archive/legacy/PROGRESS.md` |
| `README.md` | `archive/legacy/README.md` |
| `README_2026-11-19.md` | `archive/legacy/README_2026-11-19.md` |
| `SOURCES_AND_LIMITS.md` | `archive/legacy/SOURCES_AND_LIMITS.md` |
| `UPLOAD_GUIDE.md` | `archive/legacy/UPLOAD_GUIDE.md` |
| `data/` | `archive/legacy/data/` |
| `docs/` | `archive/legacy/docs/` |
| `encyclopedia/` | `archive/legacy/encyclopedia/` |
| `handoff/` | `archive/legacy/handoff/` |
| `harness/` | `archive/legacy/harness/` |
| `inbox/` | `archive/legacy/inbox/` |
| `project/` | `archive/legacy/project/` |
| `registry/` | `archive/legacy/registry/` |
| `requirements.txt` | `archive/legacy/requirements.txt` |
| `research/` | `archive/legacy/research/` |
| `research_tools/` | `archive/legacy/research_tools/` |
| `scripts/` | `archive/legacy/scripts/` |
| `src/` | `archive/legacy/src/` |
| `tests/` | `archive/legacy/tests/` |

`README.md`, `AGENTS.md`, `.gitignore`, `minecraft_encyclopedia/`, `zomboid_encyclopedia/`, `research/`, `research_tools/`의 새 루트 진입점은 최신 운영용이다. 원래 경로와 내용이 필요한 경우 반드시 legacy 경로를 이용한다.

## 하위 폴더 용도

| 폴더 | 한국어 안내 |
|---|---|
| [1.21.11/](legacy/1.21.11/) | 마인크래프트 1.21.11 기존 업로드 원본 |
| [data/](legacy/data/) | 과거 연구 DB 관련 데이터 |
| [docs/](legacy/docs/) | 연구 문서 및 설명서 |
| [encyclopedia/](legacy/encyclopedia/) | 이전 백과 안내 |
| [handoff/](legacy/handoff/) | 작업 인수인계 |
| [harness/](legacy/harness/) | 기존 연구 하네스 |
| [inbox/](legacy/inbox/) | 과거 자료 접수 정책 |
| [project/](legacy/project/) | 프로젝트·검수·복원 이력 |
| [registry/](legacy/registry/) | 연구 출처 및 버전 등록부 |
| [research/](legacy/research/) | 분야별 연구 원장 |
| [research_tools/](legacy/research_tools/) | 과거 연구 도구 목록 |
| [scripts/](legacy/scripts/) | 연구·복원 스크립트 |
| [src/](legacy/src/) | 공통 연구 엔진 소스 |
| [tests/](legacy/tests/) | 과거 검증 및 테스트 |

`1.21.11/`은 최상위에도 원본과 동일한 Git tree로 복원했다. [현재 최상위 경로](../1.21.11/)를 사용해도 된다. `legacy/`는 원본 검증용 고정 스냅샷이므로 내부 커밋 이력 및 기존 파일은 변경하지 않는다.

기존 최신 운영용 `encyclopedia/` 폴더는 `minecraft_encyclopedia/`로 이름을 바꾸었다. 과거 원본 경로 `archive/legacy/encyclopedia/`는 변경하지 않는다. 좀보이드 안내는 별도 `zomboid_encyclopedia/`에 둔다.

최신 연구 진입점은 `research/minecraft/`, `research/project_zomboid/`, 수동 도구는 `research_tools/minecraft/`, `research_tools/project_zomboid/`로 분리한다. 보존 원본 경로는 변경하지 않는다.
