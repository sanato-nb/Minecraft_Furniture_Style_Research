# D단계 연구 작업 재개 — Minecraft Furniture Style Research
기존 GitHub 연구를 이어서 실제 작업을 수행한다. 새 계획을 다시 만들지 않는다.

- 저장소: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research
- 브랜치: work/enc-encyclopedia-20261206
- PR: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/pull/140
- 경로: project/encyclopedia/v2/
- 목표: 좀보이드 가구의 정체성을 보존하고 Minecraft에 자연스럽게 어울리는 Blockbench 제작에 필요한 지식을 하나의 백과사전에 통합한다.

## 시작 절차
실제 최신 HEAD를 읽고 STATUS.json, HANDOFF.md, INDEX.json, CONTRACT.md 및 현재 unit과 필요한 직접 입력만 조회한다. C05 DESIGN_LOCK.json의 고정 baseline과 design_overlay.json을 적용한다. C05의 대표 페이지는 실제 근거 기반 초안이지 D05 이관 승인이나 정본이 아니다.
현재 다음은 D01이다. W01 고정 원장 및 A02/A03/A04 결과를 재사용하며 147 ref/12,187 실행 기록 전수 재수집을 하지 않는다. D01에서 누락된 필요한 tree/path/blob/size 및 run/job/artifact 범위만 확인하고 페이지/truncation/LFS/만료/접근 제한을 기록한다.
D02 시작 전 V2-03을 실제 계약과 unit에 보완·검증한다. D03/D05 범위 고정 전에 V2-02를 보완한다. 독립 감사 원문과 대응 원장을 참고한다. 승인된 주제/배치 범위와 전체 커버리지 분리, 기존 E06의 조기 열람 경로를 명확히 하고 무관한 작업을 막지 않는다.

## 대량 작업 방법
- 목록·해시·중복·CSV/JSON/SQLite 구조는 프로그램 일괄 처리, AI는 원문 실제 판독·의미 해석·비교·종합에 집중한다. 기존 자료 정리는 하네스 비종속.
- D01~D05를 각각 실행하고 대량 원문은 주제/배치 단위로 나눈다. 결과·cursor·input SHA·코드/config/env·출력 hash·성공/격리/보류/잔여 및 다음 ID를 GitHub에 원자적으로 체크포인트한다. 현재 작업 이외의 광범위한 원문 반복 조회 금지.
- 개별 가구 도감은 링크 목록이나 파일 분류로 끝내지 않고 실제 수치·부품·제작 방법·조건·반례·한계·근거를 자체 설명으로 작성한다. 공통 기법은 독립 정본에 기록하고 가구/부품과 양방향 연결. 미확인 값은 빈칸/상태/이유. 판독·종합과 단순 파일 이관은 별개.
- 기존 private locator/원본 자산 공개 금지. 자료별 접근/권리/복원 검증, 메타데이터 접근과 실제 바이트 사용 권리를 구분한다. 신규 VAN 생산, 신규 모드/버전 분석, main 병합, 원본 삭제 금지. V2-04 및 별도 승인 조건 유지.
- 작업 단위와 저장 가능한 배치마다 실제 결과를 커밋하고 STATUS/HANDOFF를 동시에 갱신한 뒤 최신 HEAD 재조회. 실패와 미실행을 사실대로 표시하고 사용량 부족 시 마지막 검증된 커밋부터 재개한다. 완료했다고 가정하거나 계획서만 작성하지 않는다.
- D01부터 실제 수행하되 각 후속 단위의 선행 조건·승인 범위·자료 접근을 준수한다. 사용량 절약을 위해 필요한 범위만 읽는다. Work 활용은 실행 환경 선택이며 새로운 생산 승인 또는 연구 범위 확대가 아니다.
