# 마크 · 좀보이드 가구 연구 백과사전

Minecraft Furniture Style Research

Project Zomboid 가구·시설물에 대응하는 **독자적인 Minecraft 스타일 가구 제작**을 위한 연구 및 백과사전 프로젝트입니다. 마크 백과는 Minecraft Java 1.21.11의 모델·재질·텍스처·UV·제작 지식을, 좀보이드 백과는 B42 타일·가구 연구 자료를 정리합니다.

| 백과사전 | 최신 상태 |
|---|---|
| [마크 백과사전](minecraft_encyclopedia/) | R10 · 4-J · 5-G + UX5 · 통합 열람판 |
| [좀보이드 백과사전](zomboid_encyclopedia/) | V3.1 + UX5 · Windows UX5 통합 검수 22/22 통과 |

## 최신 사용성 개선판 (UX5)

- 마크: 전체 도감·다중 단어·정확 ID 검색, 상세 내부 목차, 유형별 제작 지식·부품·재질·형상·UV·상태 규칙 및 대표 표본 탐색.
- 좀보이드: 타일셋 목차 515개, 상세 정보 목차, 다중 단어·정확 ID 검색, Blockbench 제작 참고 요약 복사.
- 두 백과의 연구 데이터 및 기존 판정은 변경하지 않았다. 마크 확정 주소 이관율은 93.81%로 유지된다.
- 기존 좀보이드 V3.1 Windows 19/19와 별도로, UX5 두 백과 Windows Chrome 통합 시험 22/22 및 좀보이드 이미지 1,580개 검증을 완료했다. [UX5 최종 검수 결과](archive/UX5_WINDOWS_FINAL_PASS_20261226.json).
- 최신 비공개 통합판은 별도 패치 없이 사용한다. 마크는 `index.html`, 좀보이드는 원본 아틀라스 406개를 검증 설치한 후 `start.bat` 또는 `시작.bat`을 실행한다. 최신판에는 시각 연구 이미지 1,174개가 포함된다. 기존 설치와 assets 폴더는 보존한다.
- 최종 통합본의 Windows 검수는 완료했다. 정상 설치된 환경은 재설치할 필요가 없다. 실제 가구 제작은 Blockbench MCP를 이용한 후속 작업이다.

## 새로운 채팅에서 시작하기

작업 대상별 가이드를 먼저 읽으세요.

| 작업 대상 | 새 채팅 활용·신규 연구 안내 |
|---|---|
| 마크 백과 | [마크 및 공통 GitHub 인수인계 가이드](NEW_CHAT_GUIDE.md) |
| 좀보이드 백과 | [좀보이드 전용 활용·신규 연구 가이드](zomboid_encyclopedia/NEW_CHAT_GUIDE.md) |

각 가이드는 기존 백과 검색, 신규 연구, GitHub 연결·검증 및 복사용 시작 메시지를 제공합니다.

### 마크 백과 · 공통 시작 메시지

작업 대상의 최신 비공개 백과사전 ZIP(두 백과를 비교할 때는 둘 다)을 새로운 채팅에 첨부한 뒤, 아래 메시지를 복사해 보내면 됩니다.

```text
좀보이드 → 마크 가구 연구 프로젝트를 이어서 진행할 거야.
작업 대상: 첨부한 백과사전(마크 또는 좀보이드).

GitHub:
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research

작업 가이드:
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/NEW_CHAT_GUIDE.md

GitHub의 최신 main 브랜치와 작업 가이드, README.md, AGENTS.md를 실제 확인해 줘.
작업 대상의 백과 폴더와 status.json, 첨부한 최신 백과사전도 실제 확인하고 기존 연구를 활용할 수 있도록 준비해 줘.
```

### 좀보이드 백과 전용 시작 메시지

최신 비공개 좀보이드 백과사전 V3.1 + UX5 ZIP을 첨부하고 아래 메시지를 복사하세요. 기존 타일·가구 백과 검색과 새로운 연구 모두에 사용할 수 있습니다.

```text
좀보이드 백과사전 V3.1을 활용하여 기존 연구를 검색하거나 새로운 연구를 진행하고 싶어.

GitHub 통합 관리 저장소:
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research

좀보이드 백과 전용 인수인계 가이드:
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/zomboid_encyclopedia/NEW_CHAT_GUIDE.md

기존 좀보이드 연구 원본:
https://github.com/sanato-nb/PZ_Tile_Analysis

GitHub의 최신 main 브랜치와 README.md, AGENTS.md, 작업 가이드, 좀보이드 백과 폴더의 status.json을 실제 확인해 줘.

첨부한 최신 비공개 좀보이드 백과사전과 기존 연구 자료 및 연구 도구를 확인하고, 기존 연구 검색과 신규 연구를 수행할 수 있도록 준비해 줘.

타일백과와 가구백과의 기존 연구 정보 및 미확정 자료를 보존하고, 마크 백과의 자료와 혼합하지 마.

새로운 연구는 기존 자료를 먼저 확인하고 연구 범위와 검수 기준을 제시한 뒤, 내가 작업 시작을 승인하면 진행해 줘.

우선 인수인계를 완료하고 현재 활용할 수 있는 자료와 연구 범위를 알려 줘.
```

GitHub 연결이나 읽기 도구를 사용할 수 있는 환경에서는 원격 저장소를 실제 확인할 수 있습니다. 비공개 백과사전은 공개 GitHub에 게시하지 않으므로 접근 가능한 최신 ZIP을 첨부해야 합니다.

## 현재 결과 (2026-12-26 KST)

### 마크 백과 — R10 · 4-J · 5-G + UX5

| 항목 | 현황 |
|---|---:|
| 확정 연구 주소 이관 | 2,220,289 / 2,366,870 (93.81%) |
| 확정 연구 주소 미이관 | 146,581 |
| 백과 분류 | 12개 대분류 · 95개 하위 분류 |
| 아이템·블록·모델 도감 | 6,626개 항목 |
| 기존 연구 기록 | 39,413건 |
| 대표 표본 / 이미지 출처 | 62개 / 64개 |
| 제작 지식 | 9개 유형 · 22개 방법 · 45개 규칙 · 474개 연결 |

보류 자료는 위 확정 이관율에 합산하지 않습니다. 전체 자료가 100% 이관된 것은 아닙니다. 3-H 통합 DB 복원 검수 완료, 4-J/5-G 통합 열람본 구성 완료, 실제 게임 시험 및 좀보이드 대응 모델 제작·맵 적용은 후속 작업입니다.

### 좀보이드 백과 — V3.1 + UX5

| 항목 | 현황 |
|---|---:|
| 제작·이관·검수 계획 | 21/21 (100%) |
| 타일백과 | 61,418개 |
| 가구백과 | 2,231개 |
| 전체 SQLite 레코드 | 2,798,325건 |
| 기존 V3.1 Windows 브라우저 시험 | 19/19 통과 |
| UX5 두 백과 Windows 브라우저 통합 시험 | 22/22 통과 |

100%는 복구된 V3.1 제작·이관·기능 검수 범위 기준이며 모든 미확정 연구 해결률은 아닙니다. [최종 검수 보고서](https://github.com/sanato-nb/PZ_Tile_Analysis/blob/47179c18aebb01a157ff4e00e221ce37a9da54e8/scripts/STEP_3_6_WINDOWS_FINAL_PASS_20261226.json) · [기존 좀보이드 연구 저장소](https://github.com/sanato-nb/PZ_Tile_Analysis).

## 폴더 구조

```text
Minecraft_Furniture_Style_Research/
├── 1.21.11/            기존 업로드 버전 원본 (동일 Git tree)
├── minecraft_encyclopedia/  마크 백과·제작 지식 안내
├── zomboid_encyclopedia/    좀보이드 타일·가구 백과 안내
├── research/           게임별 연구 자료
│   ├── minecraft/      마크 연구
│   └── project_zomboid/ 좀보이드 연구
├── research_tools/     게임별 연구·검증 도구
│   ├── minecraft/      마크 수동 도구
│   └── project_zomboid/ 좀보이드 이관·검수 도구
└── archive/            정리 전 원본 구조, 검수·복원·하네스 보존
    └── legacy/         2026-12-22 main 전체 Git 트리 (원본 구조 그대로)
```

| 목적 | 바로가기 |
|---|---|
| 새 채팅 시작 · GitHub 활용 | [새 채팅 가이드](NEW_CHAT_GUIDE.md) |
| 기존 마인크래프트 1.21.11 자료 | [버전 원본](1.21.11/) |
| 마크 백과 최신 정보 · 열람 방법 | [마크 백과](minecraft_encyclopedia/) |
| 좀보이드 백과 최신 정보 · 열람 방법 | [좀보이드 백과](zomboid_encyclopedia/) |
| 마크 연구 · 근거 | [마크 연구](research/minecraft/) |
| 좀보이드 연구 · 근거 | [좀보이드 연구](research/project_zomboid/) |
| 마크 수동 도구 | [마크 도구](research_tools/minecraft/) |
| 좀보이드 이관·검수 도구 | [좀보이드 도구](research_tools/project_zomboid/) |
| 복원 자료 · 이전 경로 · 역사적 기록 | [보존 자료](archive/) · [과거 PR·브랜치 색인](archive/REPOSITORY_INDEX.md) |

### 1.21.11 하위 폴더

| 경로 | 용도 |
|---|---|
| `assets/minecraft/textures/` | 텍스처 자료 |
| `assets/minecraft/models/` | 블록·아이템 모델 |
| `assets/minecraft/blockstates/` | 블록 상태 정의 |
| `assets/minecraft/items/` | 아이템 모델 연결 |
| `assets/minecraft/` | 기타 리소스 설정 |
| `data/minecraft/` | 레시피·태그·구조물 등 게임 데이터 |
| `META-INF/`, `com/`, `net/` 및 class 파일 | 기존 업로드 메타데이터 및 코드 |

버전 원본은 정리 전부터 저장소에 있던 동일 Git tree를 재배치한 것이다. 역사적 원본은 `archive/legacy/1.21.11/`에 그대로 유지하며 새로운 게임 자산을 수집·추가하지 않는다.

## 가구 제작 및 인게임 촬영

- [Codex · Blockbench · 실제 인게임 F2 촬영 가이드](research_tools/minecraft/ingame_capture/README.md) — 기존 촬영 방식과 신규 촬영 도구, 수동 Actions 연동 계획. 기존 자동 연구 워크플로는 비활성 상태로 유지한다.

## 연구 도구 실행

```sh
python -m pip install -r research_tools/minecraft/requirements.txt
python research_tools/minecraft/manual_research.py --help
```

기본 도구는 로컬 PNG 비교, 기존 MCFR 운영 DB 조회, 기존 연구 실행/체크포인트 조회, 로컬 원본 검증을 읽기 전용으로 수행합니다. 활성 자동 연구 워크플로는 없습니다. 원본 DB·공식 백과는 각자의 별도 스키마와 복원·조회 도구를 사용합니다.

## 열람본과 공개 범위

마크 백과는 승인된 비공개 최신 통합 패키지를 압축 해제하고 `index.html`을 열면 아이템 도감, 연구 근거, 분류 색인, 제작 지식을 탐색할 수 있습니다. 세부 원시 주소 값은 동봉된 연구 모듈 SQLite 등을 별도로 조회합니다. 공개 GitHub에는 비공개 DB·ZIP 및 접근 위치를 게시하지 않습니다.

마크 기존 열람본 332개를 전수 대조했고, UX5 통합판의 ZIP 및 내부 SHA-256, 기존 내장 데이터 일치, 6개 SQLite 무결성, 검색·상세·제작 탐색 로직을 검증했습니다. UX5 실제 Windows Chrome 브라우저 통합 검수도 통과했습니다. 제작 지식의 실제 게임 시험 154항목도 미실행입니다.

좀보이드 백과는 최신 V3.1 + UX5 패키지의 로컬 서버 실행 안내를 따릅니다. 기존 정상 설치를 보존하고 아틀라스를 복사합니다. 실제 Windows 검수 현황은 [좀보이드 백과 폴더](zomboid_encyclopedia/)를 참조하세요. 두 백과의 비공개 데이터는 별도로 관리합니다.

추가 연구는 필요한 경우에만 수동으로 진행하고, [작업 지침](AGENTS.md)을 따릅니다.
