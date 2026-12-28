# Minecraft Furniture Style Research — 작업 지침

- 새 채팅의 실행·인수인계 기준은 마크 및 공통 [NEW_CHAT_GUIDE.md](NEW_CHAT_GUIDE.md), 좀보이드 [전용 가이드](zomboid_encyclopedia/NEW_CHAT_GUIDE.md)이다. 먼저 현재 GitHub main과 최신 백과 상태를 직접 읽고, 연결/비공개 자료 접근 여부를 확인한다. 필요한 신규 연구는 범위·검증 기준을 제출하고 사용자의 시작 승인 후 진행한다.
- 최신 출발점: [마크 백과](minecraft_encyclopedia/README.md), [좀보이드 백과](zomboid_encyclopedia/README.md), [마크 연구](research/minecraft/), [좀보이드 연구](research/project_zomboid/), [마크 도구](research_tools/minecraft/), [좀보이드 도구](research_tools/project_zomboid/), [보존 안내](archive/README.md).
- 두 백과의 버전, DB 스키마, 검수 기준은 독립 관리한다. 좀보이드 신규 연구 원본은 기존 [PZ_Tile_Analysis](https://github.com/sanato-nb/PZ_Tile_Analysis) 저장소를 기준으로 삼고, 별도 승인 없이 원본을 이동하거나 수정하지 않는다.
- 모든 가구 신규 제작·수정은 [가구 제작 지침](research_tools/minecraft/furniture_production/PRODUCTION_GUIDE.md)을 따른다. 좀보이드 백과로 표현할 특징을 정하고, 마크 백과와 [제작 지식 캐시](research_tools/minecraft/furniture_production/knowledge_cache.json)로 구현 방식을 정한다. 대상 좀보이드 가구·타일은 묶음별로 조회한다. 원본 ID와 버전이 연결된 캐시 근거를 재사용하고, 설계에 필요한 공백이나 변경된 출처만 상세 조회한다.
- 새 유형은 기존 모델을 열기 전에 형상·부품·치수·재질·텍스처·UV 초안을 작성한다. 그다음 기존 모델과 비교해 재사용 여부를 정한다. 사용자가 높게 평가한 버전은 해당 계열의 품질 기준으로 보존한다. 기존 27종은 확인된 개선점이 있는 경우 수정 여부를 판단한다.
- 필요한 레코드에 접근할 수 없거나 해당 설계를 뒷받침할 근거가 없으면 제작을 보류하고 누락 항목을 보고한다. 기존 자료로 해결하지 못하는 신규 연구는 별도 회차로 수행한다. 가구별 제작·검수 결과와 전체 프로젝트 진행률을 구분한다.
- 근거가 확보된 설계만 Blockbench MCP로 제작한다. 제작 중 Java JSON과 PNG 참조를 확인하고, 인게임 시각 검수는 합의한 묶음에서 GitHub Actions 촬영과 Instant 검수로 실시한다. 재사용할 수 있는 새 검증 결과는 확인 범위와 근거를 붙여 제작 지식에 누적한다.
- 보류와 미이관은 확정 자료와 구별한다. 원본 관찰, 정적 계산, 실제 게임 검증, 추론을 각각 분리하고 증거 없이 확정하지 않는다.
- 수동 연구 실행기는 `research_tools/minecraft/manual_research.py`. 기본 소스 루트는 `archive/legacy/`; 다른 고정 소스 체크아웃은 `--source-root`를 명시한다. 유료 API 호출 및 자동 연구 스케줄 재활성화는 별도 승인 없이 금지.
- 기존 경로와 원본 트리는 `archive/legacy/`에서 보존된다. 역사적 도구는 해당 디렉터리를 작업 루트로 삼고, 고정 Git 커밋·blob 참조는 기존 커밋의 원래 경로로 조회한다. Git 루트를 탐지하는 도구 등은 반드시 당시 커밋의 별도 worktree를 사용한다.
- 보류 자료·복원 감사: `archive/legacy/project/cleanup/R-H_FINAL_REVIEW_20261222.md`. 원본 이력: `archive/legacy/project/HISTORY.md`. 이전 1단계 정본: `archive/legacy/docs/PHASE_1_SUMMARY.md`.
- main 직접 수정, 무단 파일 삭제, 기존 연구 및 고정 출처 변경, 역사적 Git 이력 재작성 금지. 별도 브랜치와 PR에서 검토한다.
- 공개 저장소에 권리·개인정보 문제 자료 또는 비공개 DB, ZIP, 비공개 위치를 새로 게시하지 않는다.
- 신규 연구를 수행할 때 NEW / INCREMENTAL / REVALIDATE / FRESH 구분을 유지한다.

- 커밋 메시지는 사용자가 탐색하기 쉽도록 변경 대상과 목적을 짧은 한국어로 작성한다. 여러 독립 영역을 수정하는 경우 실제 변경 단위별 커밋을 우선한다.
