# Minecraft Furniture Style Research

Project Zomboid 가구·시설물에 대응하는 **독자적인 Minecraft 스타일 가구 제작 지식**을 정리하는 연구 프로젝트입니다. 바닐라와 가구 모드의 모델 구조·재질·텍스처·UV·블록 상태에 관한 기존 연구를 통합한 백과사전과 실제 제작 지침이 중심입니다.

## 먼저 확인할 곳

| 목적 | 진입점 |
|---|---|
| 공식 백과사전 및 제작 지식 현황 | [encyclopedia/](encyclopedia/README.md) |
| 재사용 가능한 연구 도구 | [research_tools/](research_tools/README.md) |
| 수동 연구·검증 | [실행 가이드](research_tools/REUSE_GUIDE.md) |
| 보류 자료·복원·보존 정책 | [최종 정리 및 복원 검수](project/cleanup/R-H_FINAL_REVIEW_20261222.md) |
| 과거 연구 이력과 근거 | [기존 연구 색인](project/HISTORY.md) |
| 기존 하네스의 보존·수동 복원 | [하네스 안내](harness/README.md) |

최종 백과사전 및 통합 SQLite, 제작 지침과 그 복원 입력은 **별도 접근 통제된 보관 위치**에서 관리합니다. 이 공개 GitHub 저장소에는 최종 비공개 데이터나 비공개 저장 위치를 게시하지 않습니다. 연구 원장과 기존 검증 코드는 증거 및 복원 목적으로 유지합니다.

## 현재 상태

- 통합 연구 DB 3-H 종합 검수 완료. 3-I 및 3-0의 보류 자료는 별도 보존하고 독립 복원 검증까지 완료.
- 공식 백과사전 4-J 및 가구 제작 지식 5-G 정규 작업 결과 확보. 모든 보류 항목의 백과 이관 완료를 의미하지는 않음.
- 가구 모델의 실제 제작·맵 변환은 후속 작업.
- 자동 연구 하네스는 업무의 기본 진입점에서 제외하며, 기존 워크플로 9개는 정리 PR에서 보존용 위치로 옮겼음. 이 변경은 PR이 승인·병합되기 전까지 기본 브랜치에 적용되지 않음.

## 수동 연구 도구

```sh
python research_tools/manual_research.py --help
```

로컬 PNG 비교, 기존 MCFR 운영 DB 조회, 연구 계획·결과 및 체크포인트 조회, 원본 검증에 사용합니다. 공식 백과 DB와 통합 DB는 각각 별도 스키마이므로 해당 복원·조회 도구를 사용합니다. 자동 업데이트 확인, AI 호출, 연구 스케줄 실행은 기본 경로에 포함하지 않습니다.

## 새 작업을 이어갈 때

1. [AGENTS.md](AGENTS.md), [백과사전 안내](encyclopedia/README.md), [도구 가이드](research_tools/REUSE_GUIDE.md)를 먼저 읽습니다.
2. 기존 제작 지식 및 근거로 해결 가능한지 검토하고, 별도 신규 연구는 필요한 경우에만 시작합니다.
3. 기존 보류 항목은 증거 없이 확정하지 않습니다. 실제 관측과 계산·추론을 구분합니다.
4. 원본 자료나 비공개 데이터, 권리 없는 게임 자산을 공개 저장소에 새로 올리지 않습니다. 변경은 작업 브랜치와 PR로 검토합니다.

## 보존 경로

- `src/mcfr/`, `scripts/`, `tests/harness/`: 실제 연구·검증 코드 및 과거 운영 모듈.
- `harness/`, `registry/`, `requirements.txt`: 기존 복원과 수동 실행에 필요한 정책·설정·의존성. 원본 경로 유지.
- `research/`, `docs/`, `data/`, `handoff/`, 기존 `1.21.11/`: 역사적 연구 증거 및 경로 참조.
- `project/cleanup/retired_workflows/`: 자동 실행을 위한 활성 경로가 아닌 기존 워크플로 보존본.

기존 하네스 중심 README의 원문과 이전 연구 경로는 [정리 전 고정 커밋](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/tree/176f7f34de2336eb7984c4734e97b6eb156c19f4) 및 [원래 README](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/176f7f34de2336eb7984c4734e97b6eb156c19f4/README.md)에서 확인할 수 있습니다. 역사적 잠금 커밋은 [보존 브랜치](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/tree/archive/research-source-pins-20261221)의 조상으로 보존하며, 백과 연구 이력은 [기존 작업 커밋](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/tree/91eb3223c0f6caae359b10de28374e96087c9372)을 참조합니다.
