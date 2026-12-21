# Minecraft Furniture Style Research — 작업 진입 안내

- 이 프로젝트는 Minecraft 가구 제작에 필요한 백과사전 및 제작 지식을 중심으로 한다. 실제 가구 제작·PZ 맵 변환 완료를 주장하지 않는다.
- 최초 진입: `encyclopedia/README.md`, `research_tools/README.md`, `research_tools/REUSE_GUIDE.md`. 기존 보존본과 보류 자료의 경계는 `project/cleanup/R-G_REPOSITORY_LAYOUT_20261222.md`에서 확인한다.
- 백과 및 제작 지식 먼저 사용한다. 추가 연구가 명시적으로 필요한 경우에만 수동 도구와 기존 근거를 이용하며, 연구 하네스의 스케줄/API 호출/자동 실행을 기본값으로 사용하지 않는다. 유료 API 호출은 별도 승인 없이 금지.
- 기존 하네스의 정책·프로필·출처 설정은 복원 및 수동 재현용이다. 해당 도구를 사용할 때만 `harness/vanilla/instructions.md`, `harness/mods/instructions.md`, `harness/shared/README.md` 및 `project/STATUS.md`(이전 운영 기록)를 확인한다.
- 과거 근거·인수인계는 `project/HISTORY.md` 및 고정 Git 커밋에서 찾는다. 기존 1단계 종료 범위의 정본은 `docs/PHASE_1_SUMMARY.md`.
- 처음에는 관련 범위·증거만 읽고 무관한 원본을 컨텍스트에 싣지 않는다.
- 원본 확인 / 정적 계산 / 런타임 관찰 / AI 추론을 구분하고, 추론을 확정 판정으로 승격하지 않는다. 보류를 임의로 해제하지 않는다.
- `main` 직접 수정, 기존 연구·검증 스크립트 또는 출처 경로의 임의 삭제·이동, 역사적 Git 이력 재작성 금지. 별도 작업 브랜치·PR을 사용한다.
- 공개 저장소에 권리·개인정보 문제가 있는 파일, 비공개 DB 및 비공개 저장 위치를 등록하지 않는다. 기존 `inbox/`는 역사적 정책 보존용이며 기본 신규 제출 경로로 안내하지 않는다.
- 새로운 연구를 수행할 시 별도 회차에 기록하고 NEW / INCREMENTAL / REVALIDATE / FRESH를 서로 구분한다.
