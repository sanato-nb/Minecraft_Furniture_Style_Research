# 참나무 하단 반 블록 — 바닐라 V02

상태: C05 실제 근거 기반 대표 초안 (정본 이관 미승인). ID sample:vanilla:slab / sample:revision:C05:1.

## 핵심 설명
1.21.11의 하단 반 블록은 가로·높이·깊이 16×8×16 모델 단위의 단일 직육면체이다. 16단위=1블록 기준 상판·판재 비교에 쓸 수 있으나 완성 책상의 크기 규격은 아니다.

## 제작 활용
얇은 판재를 만들 때 대상에 맞는 두께를 선택한다. Macaw 중앙형 커피 테이블 판재는 같은 폭·깊이에도 높이 0.125블록으로 보고되었다. 반 블록을 책상의 깊이 또는 상판 두께 규격으로 강제하지 않는다.

### V02 — 실제 역사 표본
- 상태: {"type":"bottom"}
- 모델: assets/minecraft/models/block/oak_slab.json; 기하 공급: assets/minecraft/models/block/slab.json
- 외형 bounds: 0, 0, 0, 16, 8, 16 (모델 단위). 폭×높이×깊이 16 × 8 × 16. 요소 1, 면 6, 로컬 1×1 밀도 6/6.
- 요소 0: 크기 16×8×16, 적용 경계 0,0,0,16,8,16, 면 6




## 양식 섹션 및 미확인
- identity: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- summary: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- evidence: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- quality: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- related: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- object: type=bottom; one static application; model oak_slab.json, provider slab.json; literal blockstate/parent declaration not reread. (PARTIAL_OR_BOUNDED)
- observations: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- structure: 16×8×16, 1 element, 6 faces; model units per block 16. Raw from/to, actual placement and collision not determined. (PARTIAL_OR_BOUNDED)
- appearance: 6/6 local density 1×1 from source aggregate. Exact UV coordinates, PNG size, palette and grain not read. (NOT_RESEARCHED_OR_UNKNOWN)
- technique: Single slab as comparison geometry, not literal furniture. No actual separate method application recorded for slab. (NOT_RESEARCHED_OR_UNKNOWN)
- game: Actual placement anchor/rotation/interaction not tested; scope static only. (PARTIAL_OR_BOUNDED)
- limits: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)

## 검증 상태
6개 평가축 모두 C05 자체 실제 시험 미수행. 기존 측정/비교 기록만 참조. 원본 자산·현재 실제 게임/편집·사용자 승인 미확인.

## 근거
- sample:claim:slab: V02 lower slab, 16×8×16 model units, 1 element and 6 faces; 6/6 local density 1×1; provider slab.json. (SOURCE, cases:3; apps:3; elements:4; measure:common units). 범위: Historical V02 static source measurement; 1.21.11 only
- sample:claim:slab-guidance: Slab is a thin rectangular component reference, not a desk size rule. Thickness depends on use; Macaw central table plate comparison is 1/8 block. (INFERRED, cases:3; compare:5; measure:common units). 범위: V02 vs C04 comparison only

관련 페이지: sample:case:experience. 상세 값·권리·누락·source pin: ../sample_pages.json.
