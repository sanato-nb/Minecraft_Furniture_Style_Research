# 동일 형상·로컬 UV를 유지하는 상태별 위치 변경

상태: C05 실제 근거 기반 대표 초안 (정본 이관 미승인). ID sample:method:shift / sample:revision:C05:1.

## 핵심 설명
AF 의자의 두 상태에서 크기와 로컬 면 서명을 유지하면서 모델 요소 위치만 바뀐 기존 연구에서 추출한 제한적 기법. 일반 규칙이나 실제 게임 이동 인증이 아니다.

## 제작 활용
상태/모델 제공자 지정 → 같은 좌표계에서 위치 차 계산 → 요소별 크기·위치와 면별 텍스처·UV·RGBA 비교 → 설치/충돌/게임 시험 분리. S01/S02 예시는 Z -9, 다른 대상 이동량은 별도 근거로 결정.




## 제작 절차
1. Define base and alternate blockstate/model provider; keep same subject, variant and orientation. 결과: Two scoped state/model references
2. Preserve element sizes; derive alternate target position in the same coordinate frame. In this example shift Z -9 units. 결과: Alternate element bounds with same spans
3. Compare matched face texture ID, local UV and RGBA signature; do not assume world UV equivalence. 결과: Document changed face list; S01/S02 none
4. Verify actual target placement, collision and interaction separately if required. 결과: Runtime evidence or explicit UNKNOWN

실제 적용 사례: S01/S02. 모든 10요소의 경계 차 [0,0,-9,0,0,-9]와 같은 local size/face count를 이번에 계산했다. 46면 PNG/UV/RGBA 서명 불변은 기존 C02 원장에 기록된 결과.

## 양식 섹션 및 미확인
- identity: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- summary: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- evidence: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- quality: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- related: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- principle: Bounded existing source comparison; recipe is derived guidance, not newly executed method. (PARTIAL_OR_BOUNDED)
- steps: Four concrete steps with example delta -9. Exact implementation path not verified. (PARTIAL_OR_BOUNDED)
- alternatives: No independent alternative/counterexample for this exact technique established; do not apply blindly. (PARTIAL_OR_BOUNDED)
- applications: One actual historical chair state pair; forward method application and inverse subject query. (PARTIAL_OR_BOUNDED)

## 검증 상태
6개 평가축 모두 C05 자체 실제 시험 미수행. 기존 측정/비교 기록만 참조. 원본 자산·현재 실제 게임/편집·사용자 승인 미확인.

## 근거
- sample:claim:shift: S01/S02 use different geometry providers; bounds move Z -9; all 46 local faces keep resource ID, UV, RGBA signature. (SOURCE, compare:3; cross:C02; cases:17–18; apps:24–25). 범위: Selected two AF states only; static source comparison
- sample:claim:delta: Both min/max Z shift -9, all 10 matching element AABBs shift equally; local size, element/face counts unchanged. (CALCULATED, cases:17–18; elements:57–76; compare:3). 범위: Matched element index in S01/S02; derived arithmetic, not runtime transform
- sample:claim:guidance: For a position-only alternate model, preserve shape and local UV while changing intended position; compare matching geometry and face signatures, then test actual states and collision separately. (INFERRED, compare:3; measure:common units). 범위: Proposed reusable method from bounded historical example; not general guarantee

관련 페이지: sample:mod:chair. 상세 값·권리·누락·source pin: ../sample_pages.json.
