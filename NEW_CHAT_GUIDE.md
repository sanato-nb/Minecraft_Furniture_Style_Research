# 마크 · 좀보이드 백과사전 활용 · 신규 연구 · 새 채팅 인수인계 가이드

이 문서의 상세 절차는 마크 백과 및 공통 GitHub 작업을 기준으로 한다. 좀보이드 백과를 사용하거나 신규 연구를 시작하려면 [좀보이드 전용 새 채팅 가이드](zomboid_encyclopedia/NEW_CHAT_GUIDE.md)를 먼저 읽고 이 문서의 공통 GitHub 원칙을 함께 적용한다.

| 작업 대상 | 안내 및 최신 현황 |
|---|---|
| 마크 | [안내](minecraft_encyclopedia/README.md) · [현황](minecraft_encyclopedia/status.json) |
| 좀보이드 | [안내](zomboid_encyclopedia/README.md) · [현황](zomboid_encyclopedia/status.json) |

좀보이드 V3.1 + UX5는 최신 비공개 통합 패키지를 첨부하고, 동봉된 로컬 서버 실행 및 설치 안내에 따라 사용한다. 기존 정상 설치와 assets 폴더를 보존하고 아틀라스 406개를 검증 복사한다. 시각 연구 이미지 1,174개는 최신판에 포함된다. 기존판 Windows 19/19 및 개선판 두 백과 Windows Chrome 통합 시험 22/22 통과를 구분한다. [UX5 최종 검수 결과](archive/UX5_WINDOWS_FINAL_PASS_20261226.json). [원본 연구 저장소](https://github.com/sanato-nb/PZ_Tile_Analysis)와 [최종 검수 보고서](https://github.com/sanato-nb/PZ_Tile_Analysis/blob/47179c18aebb01a157ff4e00e221ce37a9da54e8/scripts/STEP_3_6_WINDOWS_FINAL_PASS_20261226.json)를 확인한다. Windows 19/19, 제작·이관·검수 계획 21/21 완료이며 모든 미확정 연구가 해결된 것은 아니다. 두 백과를 비교할 때 각 최신 ZIP을 별도로 첨부한다.

**좀보이드 작업용 시작 메시지**

```text
좀보이드 백과 V3.1을 이용해 연구를 이어갈 거야.
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
최신 main의 README.md, AGENTS.md, NEW_CHAT_GUIDE.md와
zomboid_encyclopedia/README.md 및 status.json을 실제 확인해 줘.
첨부한 V3.1 + UX5 패키지와 기존 PZ_Tile_Analysis 연구를 확인하고,
기존 연구 활용을 우선하며 미확정 자료는 별도로 유지해 줘.
```

이 문서는 새로운 채팅에서도 프로젝트의 목적, 현재 자료, GitHub 사용 방법, 백과 활용 및 신규 연구 작업 방식을 이해하고 이어가기 위한 실행 안내입니다. 이전 채팅 기억이나 특정 도구 세션에 의존하지 않습니다.

## 게임별 연구 자료 및 도구

| 게임 | 자료 | 도구 |
|---|---|---|
| 마크 | [마크 연구](research/minecraft/) | [마크 도구](research_tools/minecraft/) |
| 좀보이드 | [좀보이드 연구](research/project_zomboid/) | [좀보이드 도구](research_tools/project_zomboid/) |

좀보이드 공개 도구는 원본 고정 커밋과 입력 자료를 사용해야 하며, 비공개 V3.1 설치 도구는 동봉 안내를 따른다.

## 1. 가장 먼저 할 일

저장소: [sanato-nb/Minecraft_Furniture_Style_Research](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research)

새 채팅에서 이 저장소와 이 문서의 링크를 주고, 사용할 최신 비공개 마크 백과 통합 ZIP을 보관함에서 첨부하세요. GitHub는 공개 연구 안내·연구 자료·도구·이력을 관리합니다. 비공개 백과 DB/ZIP과 개인 보관 위치는 공개 저장소에서 제공하지 않습니다.

| 필요한 작업 | 먼저 열 자료 |
|---|---|
| 프로젝트 목표·작업 규칙 | [README.md](README.md), [AGENTS.md](AGENTS.md) |
| 현재 백과의 정확한 최신 상태 | [백과 안내](minecraft_encyclopedia/README.md), [현황 JSON](minecraft_encyclopedia/status.json) |
| 연구 결과와 근거 | [마크 연구 색인](research/minecraft/README.md), [보존 자료 색인](archive/PATHS.md) |
| 기존 도구 사용 | [마크 연구 도구](research_tools/minecraft/README.md), [수동 실행 가이드](research_tools/minecraft/REUSE_GUIDE.md), [도구 카탈로그](research_tools/minecraft/TOOL_CATALOG.csv) |
| 기존 업로드 버전 자료 | [1.21.11](1.21.11/) |
| 원본 복원·검수 기록 | [보존 안내](archive/README.md), [종합 복원 검수](archive/legacy/project/cleanup/R-H_FINAL_REVIEW_20261222.md) |

### 접근 확인

1. GitHub에서 현재 `main`의 커밋 SHA를 직접 읽고 기록한다. 과거 채팅의 SHA를 최신이라고 가정하지 않는다.
2. 위 안내 문서와 최신 `minecraft_encyclopedia/status.json`을 원격에서 읽는다. 사용자가 첨부한 ZIP의 버전과 비교한다.
3. ZIP을 사용할 경우 전체 압축 해제, ZIP 무결성 및 내부 SHA-256 목록 검증을 우선한다. 필요한 SQLite는 읽기 전용으로 조회한다.
4. GitHub·ZIP·실행 환경 중 접근 불가 항목을 분명히 구분한다. 확인 못 한 데이터를 읽었거나 연구한 것처럼 보고하지 않는다.

## 2. 새 채팅에서 GitHub 연결 및 활용

### 방법 A — GitHub 연결 도구 사용 (권장)

- 새 채팅에서 GitHub 연결을 사용할 수 있으면 저장소 `sanato-nb/Minecraft_Furniture_Style_Research`를 명시하여 읽기 도구로 main, 파일, 디렉터리, 커밋, PR을 조회한다.
- 사용 가능한 도구가 GitHub 연결만 지원하더라도 원격 파일 조회와 변경은 해당 연결의 권한·기능에 맞춰 수행한다. 코드 실행 및 로컬 Git checkout은 별도로 가능한 환경인지 확인한다.
- 사용자의 계정에 대한 GitHub 쓰기 권한이 있더라도 명시적으로 요청한 범위에서만 변경한다. PR을 만들 때 별도 브랜치를 사용하고 실제 검수 전에 main을 수정하지 않는다.
- 연결이 없다면 ChatGPT 설정/앱에서 GitHub를 연결하라고 안내하거나 아래 공개 읽기 방법을 사용한다. 토큰, 비밀번호, 2단계 인증 코드를 채팅이나 공개 파일에 기록하지 않도록 한다.
- 공개 저장소 읽기와 사용자 계정 권한이 필요한 쓰기는 별개다. 브랜치 생성/PR/병합 권한이 없으면 가능한 읽기·로컬 산출까지 진행하고 제한을 알려준다.

### 방법 B — Git CLI를 사용할 수 있는 작업 환경

공개 저장소에서 읽기 가능한 경우에만, 네트워크와 디스크 공간을 확인하고 다음 명령을 사용한다. 역사와 버전 원본이 크므로 텍스트 안내만 필요하면 GitHub 파일 읽기를 우선한다.

```sh
git clone --filter=blob:none --no-checkout https://github.com/sanato-nb/Minecraft_Furniture_Style_Research.git mcfr
cd mcfr
git fetch origin main
git rev-parse origin/main
git show origin/main:README.md
git show origin/main:AGENTS.md
git show origin/main:NEW_CHAT_GUIDE.md
git show origin/main:minecraft_encyclopedia/status.json
```

`--filter=blob:none`은 서버·환경 지원 여부에 따라 동작하지 않을 수 있으며 필요한 파일은 실제 읽을 때 내려받게 된다. 작업 범위가 정해진 뒤 필요한 경로만 체크아웃한다. 로컬 Git이 전혀 없으면 저장소 웹페이지의 파일 읽기나 GitHub 연결을 사용한다. 네트워크·권한이 없으면 사용자에게 해당 자료를 첨부해 달라고 요청한다.

새 연구에서 코드 변경이 필요할 경우에만, 검증한 최신 main을 기준으로 새 브랜치 또는 별도 작업 트리를 만든다. 원본 자동화 실행이나 저장소 전체 게임 자료 신규 재수집은 기본값이 아니다.

### GitHub와 백과의 역할 구분

- GitHub: 공개 문서, 연구 근거, 원본 경로 참조, 수동 연구 코드, 복원·검수 문서 및 진행 현황.
- 비공개 최신 백과: 실제 열람 ZIP, SQLite, 연구 원시값, 제작 지식, 근거·원본 모듈.
- 새 채팅은 이전 채팅의 첨부파일이나 로컬 경로를 항상 읽을 수 있는 것이 아니다. 보관함 검색으로 사용자 권한이 확인되면 최신 파일을 실제 읽고, 찾지 못하면 첨부를 요청한다.
- 공개 GitHub에 비공개 파일, 저장 위치, 접근 키·토큰, 권리 없는 새 게임 에셋을 게시하지 않는다. 개인용 산출물은 승인된 비공개 보관 위치에 유지한다.

## 3. 기준본 및 현재 범위

2026-12-26 기준 열람본은 **R10 · 4-J · 5-G + UX5**다. 최신 진행 수치는 항상 [status.json](minecraft_encyclopedia/status.json)을 우선한다.

- 확정 연구 주소 2,366,870곳 중 2,220,289곳 이관: 93.81%. 확정 미이관 146,581곳.
- 12개 대분류, 95개 하위 분류, 기존 도감 6,626항목, 기존 연구 기록 39,413건.
- 제작 지식 9유형, 22방법, 45규칙, 474연결.
- 3-I 별도 검토 원장 163,773곳 및 3-0 미추출·미분류 148,183건은 다른 집계 기준이다. 확정 이관율에 합산하지 않는다.
- 3-H 통합 DB 종합 검수 완료. 3-I 및 3-0 별도 보존. 4-J/5-G 통합 열람본 구성 완료.
- 실제 게임 검수 154개 미실행, UX5 실제 Windows 브라우저 통합 검수 완료. 실제 가구 제작 및 PZ 맵 적용은 후속 작업이다.

## UX5 검색과 Blockbench 제작 준비

- Codex의 실제 Minecraft F2 촬영 연동은 [인게임 촬영 및 검수 인수인계](research_tools/minecraft/ingame_capture/README.md)를 사용한다. 기존 촬영 코드 및 공통 수집기와 신규 수동 Actions 연동 계획을 구분한다.

- 마크: `index.html`에서 전체 도감 검색, 여러 단어를 함께 검색하거나 정확한 리소스 ID 검색; 상세 내부 목차와 제작 참고 탐색을 사용한다. 9개 유형·22개 방법·45개 규칙과 대표 표본 연결을 확인한다.
- 좀보이드: 타일셋 목차·가구 검색으로 대상 원본 ID, 이미지, 구성 관계, 연구 근거를 확인하고 상세 화면의 제작 참고 요약을 복사한다. 마크 제작 유형은 직접 선택하며 게임 간 대응을 자동 확정하지 않는다.
- 제작할 때 두 최신 비공개 ZIP과 원본 ID, 독자 모델 명세를 활용해 Blockbench MCP로 제작한다. 실제 게임 내 검수는 별도 수행한다.
- UX5 구현·데이터 보존·자동 검수 완료, 실제 Windows Chrome 통합 시험 22/22 통과. 정상 설치된 환경은 재검수할 필요가 없다. 기존판 검수와 UX5 결과는 별도 기록이다.

## 4. 작업 유형별 시작 방법

### A. 백과사전만 검색·활용

1. 최신 ZIP을 전체 압축 해제한다.
2. `index.html`로 도감, 통합 연구 근거, 전체 분류 색인, 제작 지식 메뉴를 열람한다.
3. 아이템명, 모델 ID, 부품·재질·UV·상태 등 단어 중심으로 검색한다. 한국어와 영어 ID를 함께 시도한다.
4. 기존 도감과 제작 지식의 근거를 확인한다. 원시 주소별 전체 검색은 4-C~4-I의 모듈 ZIP을 별도 해제한 뒤 해당 SQLite/원장으로 한다. 단일 HTML 전체 검색으로 오인하지 않는다.
5. 답변에서 연구 대상/버전, 근거 경로 또는 레코드 ID, 적용 가능한 지식, 한계와 검증 상태를 명시한다. 부족한 자료는 부족하다고 보고하며 새 연구를 임의로 시작하지 않는다.

### B. 신규 연구

1. 사용자가 정한 연구 대상 및 목적, 대상 게임/모드 버전, 필요한 결과를 확인한다.
2. 백과와 GitHub 기존 근거를 먼저 조회한다. 중복·미이관·보류·실측 필요를 구분한다.
3. 신규 연구 범위와 결과 산출물, 검증 기준, 예상 의존성·제약을 계획으로 제시한다. 사용자가 시작을 승인하기 전에는 실제 신규 연구나 정본 변경을 진행하지 않는다.
4. 기존 도구를 우선 재사용한다. 필요한 경우 파생 코드/분석 결과만 별도의 새 연구 회차에 기록한다. 원본 자료는 승인 없이 덮어쓰거나 폐기하지 않는다.
5. 작업 유형은 NEW(신규 대상), INCREMENTAL(증분 보강), REVALIDATE(기존 판정 재검증), FRESH(독립 재실행)으로 구분한다. 실제 관찰, 정적 계산, 추론, 게임에서의 실측 검증을 각각 구별한다.
6. 입력 자료와 고정 커밋·경로·파일 해시, 도구 버전, 실행 조건, 연구값·단위·정의·대조 결과를 기록한다. 오류·미확정·예외는 별도 원장으로 남긴다.
7. 연구값의 정체, 중복, 출처 연결, 수량 및 무결성을 검사한다. SQLite는 integrity_check/foreign_key_check, 관련 ZIP은 CRC/SHA-256, 새 검색 화면은 가능한 경우 실제 브라우저에서 검수한다. 환경이 없으면 해당 항목을 미검증으로 표기한다.
8. 확인된 신규 자료만 후보 이관본에 반영한다. 기존 정본과 논리적으로 비교해 의도하지 않은 데이터 변경·누락이 없는지 확인한 뒤 새 버전/패키지/인수인계 안내를 생성한다. 전체/확정/이관/미이관/보류의 분모를 따로 유지한다.
9. 사용자 요청에 따라 공개 GitHub의 안내·검증 코드·상태를 최신화하고, 비공개 백과 패키지는 비공개 보관 위치에 저장한다. 기존 정본은 복원 가능성이 확인될 때까지 보존한다.

### C. 실제 가구 제작 및 좀보이드 연결

- 마크 백과는 제작 참고 지식, 좀보이드 백과는 대응 대상 자료로 구분한다.
- 목표 가구의 기능·비율·부품·재질을 정의한 뒤 기존 제작 지식을 참고해 독자적인 모델을 설계한다.
- Blockbench 작업은 필요한 제작 명세(치수, 부품, UV, 재질, 상태, 충돌·상호작용 검수)를 먼저 작성한다. 기존 게임의 고유 에셋을 그대로 복제하지 않는다.
- 실제 게임 배치·렌더링·상호작용을 시험한 경우에만 통과로 기록한다. 연구 지식의 확보와 실제 맵 제작 완료를 혼동하지 않는다.

## 5. 연구 도구 이용

[수동 도구 안내](research_tools/minecraft/REUSE_GUIDE.md) 참조. 로컬 체크아웃 및 해당 Python 환경이 실제 준비되었을 때:

```sh
python -m pip install -r research_tools/minecraft/requirements.txt
python research_tools/minecraft/manual_research.py --help
python research_tools/minecraft/test_manual_research.py
```

- 현재 기본 소스 루트는 `archive/legacy/`. 실행기는 7개 공통 모듈의 Git blob 해시를 검증한다.
- 명령은 로컬 PNG 비교, 기존 MCFR 운영 DB 요약, 연구 계획/실행 조회, 실행 비교, 작업 체크포인트 조회, 로컬 원본 검증을 지원한다.
- 공식 백과 DB와 3-H 통합 DB는 MCFR 운영 DB와 별개 스키마다. 해당 비공개 패키지의 복원·조회 도구를 사용한다.
- 과거 코드의 경로와 입력은 도구 카탈로그에서 고정 커밋 및 blob을 확인한다. Git 루트를 탐지하는 도구는 당시 커밋의 별도 worktree에서 실행한다.
- 자동 스케줄, 게임 실행, 유료 AI 호출, 외부 자산 신규 획득은 수동 도구의 기본 작업이 아니다. 필요한 경우 별도 범위·권한·환경 확인 후 진행한다.

## 6. GitHub 변경·백과 최신화 체크리스트

- [ ] 사용자 요청 범위와 최신 main SHA 확인.
- [ ] 연구 기준/자료/해시와 필요 도구 확인.
- [ ] 별도 작업 브랜치에서 변경.
- [ ] 신규 자료만 실제 반영, 기존 값·원본·보류 자료 유지.
- [ ] 검증 실행 및 결과/미실행 항목 기록.
- [ ] 한국어 커밋 제목으로 변경 내용 구분.
- [ ] PR에서 변경 파일과 근거·한계·복원 필요 자료 검토.
- [ ] 권한 및 사용자가 승인한 범위에서만 main 병합. 기존 브랜치나 원본 삭제/이력 재작성 금지.
- [ ] main 원격 파일 및 최신 커밋 재확인. 새 비공개 패키지 저장 및 무결성 검증.
- [ ] README 또는 [status.json](minecraft_encyclopedia/status.json)에 실제 변경된 기준·현황을 갱신하고 다음 채팅이 시작할 문서를 안내.

## 7. 새 채팅에 복사할 시작 메시지

### 짧은 공통 시작 메시지

```text
마인크래프트 가구 연구 프로젝트를 이어갈 거야.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
가이드: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/NEW_CHAT_GUIDE.md

GitHub를 실제 조회해 main의 최신 README.md, AGENTS.md, NEW_CHAT_GUIDE.md,
minecraft_encyclopedia/status.json을 읽어 줘. 현재 커밋과 자료 접근 여부를 확인하고,
내가 첨부한 최신 비공개 마크 백과사전을 기준으로 준비해 줘.
아직 신규 연구나 GitHub 변경을 시작하지 말고 무엇을 할 수 있는지 알려 줘.
```

### 백과사전 활용용

```text
최신 마크 백과사전을 기준으로 기존 지식을 검색하고 활용해 줘.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
main의 NEW_CHAT_GUIDE.md와 AGENTS.md를 먼저 읽어 줘.
첨부한 백과 ZIP의 최신 상태를 검증하고 기존 연구 근거를 우선 활용해 줘.
검색 대상: [아이템명 / 모델 ID / 가구 유형 / 제작 질문]
신규 연구는 시작하지 말고, 자료와 근거가 부족하면 알려 줘.
```

### 신규 연구용

```text
마인크래프트 가구 연구 프로젝트의 후속 연구를 진행하려고 해.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
main의 README.md, AGENTS.md, NEW_CHAT_GUIDE.md 및 현재 status.json을 읽고 최신
커밋을 확인해 줘. 첨부한 최신 백과와 GitHub의 기존 연구 자료, 수동 연구 도구를 사용해 줘.

연구 대상: [대상/질문/버전]
연구 목적: [필요한 값 또는 결과물]
제약: [필요 시 기재]

기존 백과와 원본 근거를 먼저 검색하고, 부족한 부분만 별도 연구 회차로 진행해 줘.
중복·출처·검증 여부를 구별하고 보류는 임의 확정하지 마.
먼저 계획과 검수 기준을 알려 주고, 내가 다음 작업 시작을 승인하면 실제 연구를 수행해 줘.
검증 결과를 보고하고 승인된 범위만 백과·GitHub에 반영해 줘.
```

### 백과/GitHub 관리용

```text
기존 검증된 신규 연구 결과를 백과 최신판에 이관하고 GitHub 현황을 갱신해 줘.
기준 저장소: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
main의 NEW_CHAT_GUIDE.md, AGENTS.md, status.json과 첨부한 최신 백과·신규 결과물을 실제 확인해 줘.
원본과 확정·미이관·보류 자료를 보존하고 이관 수량을 실제 검사해 줘.
별도 작업 브랜치 및 PR, 검수 후 승인 범위에서 병합하고 최종 결과를 원격 확인해 줘.
```

## 8. 작업 종료 보고 형식

- GitHub 기준 커밋 및 변경 후 커밋/PR, 현재 병합 여부.
- 자료 접근·검증 범위, 백과 기준 버전 및 새 버전.
- 신규/검증/이관 수량 및 분모, 미이관·보류 자료 수량과 원인.
- 무결성·논리 대조·실제 화면/게임 테스트 결과(미실행 표시).
- 생성·보존 파일, 사용 방법, 후속 작업, 다음 채팅에 필요한 자료.

이 문서는 프로젝트 작업의 시작점이며 백과 자체는 아니다. 새 채팅은 접근 가능한 최신 자료를 실제 확인하고, 연결·네트워크·권한이 없는 부분을 명확히 알려야 한다.
