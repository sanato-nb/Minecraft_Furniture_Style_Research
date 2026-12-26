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

`README.md`, `AGENTS.md`, `.gitignore`, `encyclopedia/`, `research/`, `research_tools/`의 새 루트 진입점은 최신 운영용이다. 원래 경로와 내용이 필요한 경우 반드시 legacy 경로를 이용한다.
