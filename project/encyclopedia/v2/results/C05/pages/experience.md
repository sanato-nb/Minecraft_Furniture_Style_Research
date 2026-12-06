# 기존 제작 경험 — 부품·재질·설치 오류 예방

상태: C05 실제 근거 기반 대표 초안 (정본 이관 미승인). ID sample:case:experience / sample:revision:C05:1.

## 핵심 설명
B02가 분석한 역사 보고서에서는 RW-389 목재 좌판을 쿠션으로 오해했다가 목재 좌판/하부를 유지하고 세로 등받이만 패딩으로 정정했다. 설치 그리드를 외형 깊이 변경으로 혼동한 경험도 있었다. 이는 보고서 유래의 사례이며 원본 자산을 이번에 다시 검증하지 않았다.

## 제작 활용
부품별 보호 범위와 재질을 먼저 정한다. 목재 결 방향/굵기와 천의 낮은 대비를 별도 검토하고 원본 색 확인 전 확정 금지. 접합은 지지 관계·접점/끝단·정렬·의도적 틈을 비교하며 역사 허용오차를 일반화하지 않는다. 면의 연속 UV 폭·높이를 실제 PNG 프레임 픽셀로 환산하고 대응 로컬 면 길이로 나눠 축별 밀도를 산출, 90/270도 UV 회전의 축 교환과 위치 기반 무늬 오프셋을 점검한다. 점유 칸·bounds·anchor·pivot·정면·변환을 분리; 동일 카메라·배율·좌표계에서 비교하고 실제 설치·착석·사용자 검수는 별개. 과거 특정 좌판/책상 시안 치수는 보편 기준 아님.






## 양식 섹션 및 미확인
- identity: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- summary: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- evidence: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- quality: No record established in selected source scope; check relevant source/rights before use. (NOT_RESEARCHED_OR_UNKNOWN)
- related: Bounded actual values and scoped missing slots shown in linked records; not all fields verified. (PARTIAL_OR_BOUNDED)
- problem: Report-derived incorrect semantic material assignment and installation/depth confusion. (PARTIAL_OR_BOUNDED)
- before-after: No original model/texture bytes or exact revision files rechecked; historical correction only. (NOT_RESEARCHED_OR_UNKNOWN)
- resolution: Derived proposed checks, actual fix effectiveness and current user approval remain unverified. (NOT_RESEARCHED_OR_UNKNOWN)

## 검증 상태
6개 평가축 모두 C05 자체 실제 시험 미수행. 기존 측정/비교 기록만 참조. 원본 자산·현재 실제 게임/편집·사용자 승인 미확인.

## 근거
- sample:claim:material-case: B02 derived report records RW-389 wooden seat/lower frame vs padded vertical back correction, material pattern and UV failures. Underlying original not independently checked. (SOURCE, experience:B02-K02/K08/K09). 범위: Historical report-derived only
- sample:claim:placement-case: B02 derived report describes mistaken grid-vs-depth changes and trial desk/seat sizes; same-scale comparison and actual pose/anchor remain necessary. (SOURCE, experience:B02-K03/K04/K11). 범위: Historical report-derived only
- sample:claim:contact-case: B02 derived report describes contact check vs visual joint quality, intended gaps, and historical tolerance; not a universal threshold. (SOURCE, experience:B02-K06). 범위: Historical report-derived only
- sample:claim:guidance-case: Separate protected wood from padded part; compare support, texture pattern and local UV density; separate installation from bounds and use common camera/scale, then actual game test. (INFERRED, experience:B02-K02/K03/K04/K06/K08/K09/K11; measure:common units). 범위: Candidate production guidance, not actual new model or universal numeric rule

관련 페이지: sample:mod:chair, sample:vanilla:slab, sample:method:shift. 상세 값·권리·누락·source pin: ../sample_pages.json.
