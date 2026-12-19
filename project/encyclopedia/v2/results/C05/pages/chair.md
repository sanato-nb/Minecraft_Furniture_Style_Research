# Another Furniture 참나무 의자 — S01/S02

상태: C05 실제 근거 기반 대표 초안 (정본 이관 미승인). ID sample:mod:chair / sample:revision:C05:1.

## 핵심 설명
1.21.1 비교 자료의 AF 4.0.3 고정 소스, 북향 variant=1의 펼친/넣은 상태. 두 상태 모두 10요소·46면, 12×16×12 모델 단위. S01 요소 배치에서 다리·좌판·하부 지지·등받이 판·등받이 기둥 후보가 구분된다. 의미는 추정이며 실제 재질 배정은 미확인.

## 제작 활용
좌판 후보 요소4의 12×2×12, 등받이 판 후보 요소7의 8×9×0, 기둥 후보 8/9의 2×9×2를 구조 참고로 사용한다. S01 46/46 면의 로컬 밀도가 1×1인 역사 표본은 범용 기준이 아니다. S02는 Z -9 이동, 원래 폭·깊이·높이와 면 PNG·UV·RGBA 유지. 기법 사전의 위치 변경 방식을 참고하되 실제 착석·충돌·설치 기준점은 확인하지 않았다.

### S01 — 실제 역사 표본
- 상태: {"facing":"north","tucked":"false","variant":"1"}
- 모델: common/src/main/resources/assets/another_furniture/models/block/chair/oak_1.json; 기하 공급: common/src/main/resources/assets/another_furniture/models/block/template/chair.json
- 외형 bounds: 2, 0, 2, 14, 16, 14 (모델 단위). 폭×높이×깊이 12 × 16 × 12. 요소 10, 면 46, 로컬 1×1 밀도 46/46.
- 요소 0: 크기 2×5×2, 적용 경계 2,0,2,4,5,4, 면 5
- 요소 1: 크기 2×5×2, 적용 경계 12,0,12,14,5,14, 면 5
- 요소 2: 크기 2×5×2, 적용 경계 12,0,2,14,5,4, 면 5
- 요소 3: 크기 2×5×2, 적용 경계 2,0,12,4,5,14, 면 5
- 요소 4: 크기 12×2×12, 적용 경계 2,5,2,14,7,14, 면 6
- 요소 5: 크기 10×2×10, 적용 경계 3,2,3,13,4,13, 면 4
- 요소 6: 크기 10×2×10, 적용 경계 3,2,3,13,4,13, 면 4
- 요소 7: 크기 8×9×0, 적용 경계 4,7,13,12,16,13, 면 2
- 요소 8: 크기 2×9×2, 적용 경계 12,7,12,14,16,14, 면 5
- 요소 9: 크기 2×9×2, 적용 경계 2,7,12,4,16,14, 면 5

### S02 — 실제 역사 표본
- 상태: {"facing":"north","tucked":"true","variant":"1"}
- 모델: common/src/main/resources/assets/another_furniture/models/block/chair/oak_1_tucked.json; 기하 공급: common/src/main/resources/assets/another_furniture/models/block/template/chair_tucked.json
- 외형 bounds: 2, 0, -7, 14, 16, 5 (모델 단위). 폭×높이×깊이 12 × 16 × 12. 요소 10, 면 46, 로컬 1×1 밀도 46/46.
- 요소 0: 크기 2×5×2, 적용 경계 2,0,-7,4,5,-5, 면 5
- 요소 1: 크기 2×5×2, 적용 경계 12,0,3,14,5,5, 면 5
- 요소 2: 크기 2×5×2, 적용 경계 12,0,-7,14,5,-5, 면 5
- 요소 3: 크기 2×5×2, 적용 경계 2,0,3,4,5,5, 면 5
- 요소 4: 크기 12×2×12, 적용 경계 2,5,-7,14,7,5, 면 6
- 요소 5: 크기 10×2×10, 적용 경계 3,2,-6,13,4,4, 면 4
- 요소 6: 크기 10×2×10, 적용 경계 3,2,-6,13,4,4, 면 4
- 요소 7: 크기 8×9×0, 적용 경계 4,7,4,12,16,4, 면 2
- 요소 8: 크기 2×9×2, 적용 경계 12,7,3,14,16,5, 면 5
- 요소 9: 크기 2×9×2, 적용 경계 2,7,3,4,16,5, 면 5

## 부품 해석 (추정)
- 다리 후보: 요소 0, 1, 2, 3. 근거 sample:claim:part-roles. 재질/실제 기능 미확인.
- 좌판 후보: 요소 4. 근거 sample:claim:part-roles. 재질/실제 기능 미확인.
- 하부 지지 후보: 요소 5, 6. 근거 sample:claim:part-roles. 재질/실제 기능 미확인.
- 등받이 판 후보: 요소 7. 근거 sample:claim:part-roles. 재질/실제 기능 미확인.
- 등받이 기둥 후보: 요소 8, 9. 근거 sample:claim:part-roles. 재질/실제 기능 미확인.


## 양식 섹션 및 미확인
- identity: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- summary: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- evidence: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- quality: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- related: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- object: S01 tucked=false, S02 tucked=true, both north variant=1; separate model/provider; source AF 4.0.3 vs historical runtime 4.0.2 distinct. (PARTIAL_OR_BOUNDED)
- observations: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- structure: Five inferred semantic groups from all ten S01 elements, no invented contact or part material. (PARTIAL_OR_BOUNDED)
- appearance: S01 three texture IDs, 46 static faces, 46/46 density 1×1, two faces include alpha zero pixels. Individual PNG dimensions/UV coordinates and assignment not established. (NOT_RESEARCHED_OR_UNKNOWN)
- technique: State-specific position shift, linked to method application; no general movement amount. (PARTIAL_OR_BOUNDED)
- game: Historical static state pair does not establish actual occupied cells, collision, seat anchor or runtime interaction. (PARTIAL_OR_BOUNDED)
- limits: No current visual render or user judgment; source measurements only. (NOT_RESEARCHED_OR_UNKNOWN)

## 검증 상태
6개 평가축 모두 C05 자체 실제 시험 미수행. 기존 측정/비교 기록만 참조. 원본 자산·현재 실제 게임/편집·사용자 승인 미확인.

## 근거
- sample:claim:chair: S01/S02 selected north variant=1 AF oak chair; 10 elements, 46 faces, one zero-thickness element, 3 texture IDs in S01; 46/46 local density 1×1. (SOURCE, cases:17–18; apps:24–25; elements:57–76; measure:common units; uv:2). 범위: Historical static comparison; source model version 4.0.3 according to runtime report; no current game execution
- sample:claim:release: AF source 4.0.3 and runtime distribution Fabric 4.0.2 have matching model/blockstate JSON structure; runtime function limited to executed version. (SOURCE, runtime:reproduction materials). 범위: Historical release comparison, not proof for specific tuck interaction
- sample:claim:part-roles: Four lower cuboids are leg candidates, element 4 is seat candidate, 5/6 under-seat support candidates, 7 back panel candidate, 8/9 rear uprights. Semantic assignments inferred from measured locations; material and actual purpose not proven. (INFERRED, elements:57–66). 범위: S01 geometry only
- sample:claim:shift: S01/S02 use different geometry providers; bounds move Z -9; all 46 local faces keep resource ID, UV, RGBA signature. (SOURCE, compare:3; cross:C02; cases:17–18; apps:24–25). 범위: Selected two AF states only; static source comparison
- sample:claim:delta: Both min/max Z shift -9, all 10 matching element AABBs shift equally; local size, element/face counts unchanged. (CALCULATED, cases:17–18; elements:57–76; compare:3). 범위: Matched element index in S01/S02; derived arithmetic, not runtime transform

관련 페이지: sample:method:shift, sample:case:experience. 상세 값·권리·누락·source pin: ../sample_pages.json.
