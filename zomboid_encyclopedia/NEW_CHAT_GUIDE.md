# 좀보이드 백과사전 활용 · 신규 연구 · 새 채팅 인수인계 가이드

이 문서는 Project Zomboid B42의 타일·가구 백과를 **새로운 채팅에서 검색하고 활용하거나 신규 연구를 시작하기 위한 전용 실행 안내**다. 마크 백과의 모델·UV·제작 지식과 별개의 정본을 사용한다. 이전 채팅의 기억이나 실행 환경에 의존하지 않는다.

## 1. 새 채팅에서 가장 먼저 할 일

| 목적 | 확인 자료 |
|---|---|
| 통합 관리 기준 | [최상위 README](../README.md) · [AGENTS](../AGENTS.md) · [공통 GitHub 가이드](../NEW_CHAT_GUIDE.md) |
| 좀보이드 백과 최신 상태 | [백과 안내](README.md) · [status.json](status.json) |
| 기존 연구 원장과 근거 | [좀보이드 연구](../research/project_zomboid/) · [원본 파일 매핑](../research/project_zomboid/SOURCE_MANIFEST.csv) |
| 연구·검수 도구 | [좀보이드 전용 도구](../research_tools/project_zomboid/) |
| 고정 원본 | [PZ_Tile_Analysis](https://github.com/sanato-nb/PZ_Tile_Analysis) |
| 실제 Windows 최종 검수 | [통합 저장소 감사 기록](../research/project_zomboid/audits/STEP_3_6_WINDOWS_FINAL_PASS_20261226.json) |

1. GitHub 연결을 사용하여 통합 저장소 최신 main 커밋 SHA를 직접 확인하고 위 문서와 현황 JSON을 읽는다. 과거 SHA를 현재 최신이라고 간주하지 않는다.
2. 사용자가 제공한 최신 **비공개 좀보이드 백과 ZIP**을 확보한다. 보관함에서 접근 가능한 최신 버전을 실제 확인하거나 첨부를 요청한다. 마크 백과와의 비교가 필요하면 해당 백과 ZIP도 별도로 확보한다.
3. ZIP의 CRC, 내부 매니페스트의 SHA-256, SQLite 무결성·외래키·버전과 레코드 수를 실제 검사한다. 읽기 전용 복제본을 사용한다. 비공개 이미지 설치 자료는 시각 확인이 필요한 경우에만 별도로 확보한다.
4. 접근 가능·검증 완료·미확보 자료를 구분하여 준비 결과를 보고한다. GitHub의 공개 안내만 읽은 상태를 전체 백과 DB를 확보한 상태로 오인하지 않는다. 신규 연구는 사용자 시작 승인 전에 실행하지 않는다.

## 2. 현재 기준 (2026-12-26)

정확한 최신 상태는 [status.json](status.json)을 우선한다. V3.1의 기준 연구 자료는 타일 v259, 가구 v39이며 v258 보조 기록은 정본 판정을 대체하지 않는다.

| 항목 | 완료 상태 |
|---|---:|
| 제작·이관·기능 검수 계획 | 21/21 (100%) |
| 타일 / 가구 | 61,418 / 2,231개 |
| SQLite 레코드 | 2,798,325건 |
| 이미지 참조 | 89,005건 |
| 원본 아틀라스 / 시각 연구 이미지 | 406 / 1,174개 |
| 기존 V3.1 Windows 직접 브라우저 시험 | 19/19 통과 |
| 개선판 UX5 두 백과 통합 브라우저 시험 | 22/22 통과 |

100%는 복구된 V3.1 제작·이관·기능 검수 범위의 완료율이다. 모든 타일·가구의 정체·작동을 게임에서 확인한 것이 아니다. 복구 이전 최종 SQLite 원본은 회수하지 못하여 전체 행의 직접 대조는 불가능했다. 기존 보류, 미연결, 충돌 및 미확정 값은 원장으로 보존한다. 현황 수치를 새 연구 성과로 다시 계산하지 않는다.

## 3. 백과사전 활용: 검색만 하는 경우

- 최신 V3.1 + UX5 설치형 백과는 로컬 서버 방식이다. 기존 정상 설치 폴더를 보존하고 최신 통합 ZIP은 새 폴더에 해제한다. 기존 아틀라스 406개를 동봉 복사 도구로 검증 복사한다. 시각 연구 이미지 1,174개는 최신 ZIP에 포함된다. `verify_install.py`에서 전체 설치를 확인한다. 별도 UX 패치는 적용하지 않는다. 동봉 안내에 따라 `start.bat` 또는 `시작.bat`으로 실행하고 보통 `http://127.0.0.1:8765`에서 열람한다. 마크 백과의 HTML 직접 열기 방식과 다르다.
- 타일 ID(타일셋/Local ID), 가구 원본 ID, 가구명, 분류, 연구 상태, 관련 타일을 단어 중심으로 검색한다. 검색 결과를 정체 인증으로 해석하지 않는다.
- 실제 비공개 패키지의 `data/encyclopedia.sqlite`와 동봉된 `ai_query.py`를 읽기 전용으로 사용한다. 예시(해당 버전의 도움말을 먼저 확인):

```sh
python ai_query.py --help
python ai_query.py lookup --kind furniture "Painting"
python ai_query.py entry --kind furniture WIKI:PZW-0471
python ai_query.py entry --kind tile camping_02/73 --section identity
```

- 답변에는 대상과 버전, 원본 키, 수집값 및 상태, 근거 ID·출처·리비전, 관련 타일/가구의 연결 등급과 관찰 한계를 포함한다. 직접 참조와 간접 그룹 후보를 구별한다. 기록 없음·미확인·보류·충돌·제외를 임의로 동일시하지 않는다.
- 이미지 좌표·투명 셀·시각 자료는 기존 근거를 우선 활용한다. 실제 파일 없이는 이미지 표시나 정체 확인을 주장하지 않는다. 같은 명칭의 별개 후보를 임의 병합하지 않는다.
- 검색 결과가 부족하다면 부족한 자료와 추가 연구가 필요한 이유를 보고하고 멈춘다. 사용자 승인 없이 신규 연구나 정본 변경을 시작하지 않는다.

## UX5 제작 참고 활용

- 타일셋 목차 515개, 상세 내부 목차, 정확한 원본 ID 및 다중 단어 검색을 이용한다.
- 상세 화면의 제작 참고 요약 복사로 실제 대상 ID, 이미지 참조 수, 관련 관계, 근거와 사용자가 선택한 마크 제작 유형을 전달한다. 추정 대응을 확정하지 않는다.
- 마크 백과의 제작 지식에서 유형·부품·재질·형상·UV·상태 및 표본을 확인한 후 Blockbench MCP로 독자 모델을 설계한다.
- 기존판 Windows 19/19와 최신 UX5 두 백과 Windows Chrome 통합 시험 22/22 통과를 구분한다. [UX5 검수 결과](../archive/UX5_WINDOWS_FINAL_PASS_20261226.json). 정상 설치된 환경은 재검수할 필요가 없다.

## 4. 신규 연구를 시작하는 경우

### 범위 선택

| 분야 | 검토할 대상 |
|---|---|
| 타일 연구 | 원본 키, 타일셋, 속성, 분류·정체, 기존 시각 근거, 맵 사용 기록 |
| 가구 연구 | 후보 ID, 정체·분류, 방향·부품·상대 좌표, 조립·회전, 기능·수납, 타일 및 맵 연결 |
| 검증·개선 | 누락·중복·미연결·충돌, 기존 근거 재검증, 읽기 전용 조회·열람 기능 개선 |

1. 대상 게임/빌드, 연구 질문, 대상 ID, 필요한 출력, 입력 자료와 검증 기준을 정한다. 기존 타일·가구 연구를 검색해 이미 해결된 질문과 미확정·미이관·신규 필요 여부를 구분한다.
2. NEW(신규 대상), INCREMENTAL(증분 보강), REVALIDATE(기존 판정 재검증), FRESH(독립 재실행) 중 종류를 명시한다. 예상 결과·제약·검증 방법을 제시하고 사용자 시작 승인을 받는다.
3. 공개 연구 자료와 승인된 비공개 백과·원본 자료를 사용한다. 기존 시각 자료를 우선 활용하고 사용자 요청 범위를 벗어난 전수 재분석 또는 전체 원본 재수집은 하지 않는다.
4. [원본 매핑](../research/project_zomboid/SOURCE_MANIFEST.csv)에서 당시 고정 커밋·원래 경로·Git blob을 확인한다. 공개 복사 도구는 원본 구조 의존성이 있으므로 필요한 경우 원본 커밋의 별도 체크아웃과 승인된 입력을 준비한다. 모든 스크립트를 일괄 실행하지 않는다.
5. 연구값마다 대상 키, 자료 버전, 원본 경로·SHA-256 또는 Git blob·커밋, 관찰/계산/추론/실제 게임 시험 유형, 판정, 상태 및 이유를 기록한다. 방향·구성·관계의 직접/간접 근거를 구분하고 미확정은 별도 원장에 남긴다.
6. 검증된 신규 결과만 별도 후보 이관본에 반영한다. 기존 항목·사실·근거·출처·관계·이미지 참조의 행 단위 대조, 중복·충돌·외래키·무결성·해시 검사 및 관련 실제 화면 시험을 수행한다. 미실행 검사는 명시한다. 실제 기능·수납·게임 오브젝트 인증은 게임 내 시험이 있을 때만 그 근거로 기록한다.
7. 사용자 승인 범위에 따라 정본을 최신화한다. 이전 검수 기록, 원본과 보류 원장을 그대로 보존하며 신규 연구의 분모를 따로 기록한다. 최신 비공개 ZIP은 승인된 비공개 보관 위치에 저장한다.

## 5. GitHub 작업 방식

- 통합 관리 저장소: [Minecraft_Furniture_Style_Research](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research). 공개 안내와 현황은 `zomboid_encyclopedia/`, 공개 연구 근거는 `research/project_zomboid/`, 공개 도구는 `research_tools/project_zomboid/`에 분리한다.
- 기존 [PZ_Tile_Analysis](https://github.com/sanato-nb/PZ_Tile_Analysis)는 원본·이전 연구·별도 프로젝트 참조에 사용한다. 승인 없이 변경·이동·삭제하지 않는다.
- 별도 브랜치와 PR을 사용하고 실제 검수 후 사용자의 승인 범위에서 main을 병합한다. 한국어 커밋 메시지를 사용한다. 전체 이력 재작성, 자동 연구 워크플로의 무단 활성화, 비공개 DB/ZIP·접근 위치·권리 없는 이미지 신규 공개를 금지한다.
- 마크 연구 자료와 좀보이드 자료의 정본, DB 스키마, 검수 지표를 합치지 않는다. 양쪽을 함께 참고한 연구 결과는 출처 게임을 명시한다.
- 종료 시 기준/변경 커밋, 연구 범위와 종류, 실제 작업·검수 수량 및 분모, 신규/보류/미이관, 무결성·대조·미실행 검사, 결과 파일과 최신 상태를 보고한다. [공통 GitHub 가이드](../NEW_CHAT_GUIDE.md)의 연결·권한·검수 원칙도 적용한다.

## 6. 새 채팅에 복사할 시작 메시지

### A. 백과사전 활용 준비(공통 시작)

```text
좀보이드 백과사전 V3.1을 새 채팅에서 사용하고 싶어.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
좀보이드 전용 가이드:
https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/zomboid_encyclopedia/NEW_CHAT_GUIDE.md

최신 main의 README.md, AGENTS.md, 공통 NEW_CHAT_GUIDE.md와
좀보이드 전용 가이드, zomboid_encyclopedia/README.md 및 status.json을 실제 읽어 줘.
첨부하거나 접근 가능한 최신 비공개 좀보이드 백과 ZIP을 실제 확인해 줘.
research/project_zomboid/와 research_tools/project_zomboid/ 및
기존 원본 PZ_Tile_Analysis의 고정 연구 근거를 필요에 따라 확인해 줘.

기존 백과 검색·활용을 할 수 있는 상태인지 보고해 줘.
아직 신규 연구나 GitHub 변경을 시작하지 마.
```

### B. 기존 백과 지식 검색

```text
좀보이드 백과에서 기존 연구를 검색해 줘.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
전용 가이드: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/zomboid_encyclopedia/NEW_CHAT_GUIDE.md

최신 main, 작업 지침, status.json 및 첨부한 좀보이드 백과를 실제 확인해 줘.
검색 대상: [타일 ID / 가구명 / 가구 ID / 연구 질문]
기존 타일·가구 정보를 근거와 함께 알려 줘.
기존 자료가 부족하면 알려 주고, 새로운 연구는 아직 시작하지 마.
```

### C. 신규 연구 시작 준비

```text
좀보이드 백과의 후속 연구를 시작하고 싶어.
GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
전용 가이드: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/zomboid_encyclopedia/NEW_CHAT_GUIDE.md
원본 연구: https://github.com/sanato-nb/PZ_Tile_Analysis

최신 main, README.md, AGENTS.md, 전용 가이드와 좀보이드 status.json,
첨부한 최신 백과, 기존 연구 자료와 도구를 실제 확인해 줘.
연구 대상: [타일 / 가구 / 기능 / 맵 근거 / 검증 등]
연구 목적: [확보할 결과]
대상 게임·빌드: [기준 버전]
제약: [필요 시 작성]

기존 연구를 먼저 검색하고 중복·미확정·신규 연구 필요 여부를 구분해 줘.
연구 범위와 방법 및 검수 기준을 제시하고, 내가 다음 작업 시작을 승인하면 실제 진행해 줘.
정본과 원본은 보존하며 마크 자료와 혼합하지 마. 승인 범위의 결과만 별도 브랜치와 PR에 반영해 줘.
```

### D. 후속 연구 이관·백과 관리

```text
검증된 좀보이드 신규 연구 또는 열람기 개선 결과를 최신 백과에 반영하고 싶어.
통합 GitHub: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
전용 가이드: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/main/zomboid_encyclopedia/NEW_CHAT_GUIDE.md

최신 main과 좀보이드 status.json, 작업 지침, 첨부한 백과 및 신규 결과물을 확인해 줘.
기존 V3.1 완료 상태와 원본·보류·미연결 자료를 보존하고, 변경 전후 데이터 대조와 필요한 검수를 수행해 줘.
비공개 ZIP은 보관함 등 승인된 비공개 위치에 저장하고, 공개 GitHub에는 승인된 안내·검수 기록만 별도 PR로 반영해 줘.
```
