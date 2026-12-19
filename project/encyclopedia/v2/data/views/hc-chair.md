# Handcrafted 참나무 의자 — S06/S07

정본 개정: E04-FURNITURE-01-CATALOG-1 · 승인된 역사 연구 범위. 직접 원본 이미지·현재 게임·사용자 검증을 수행하지 않았다.

## 핵심 구조와 제작 판단

Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]

재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다. [HC-CUSHION]

기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도. [HC-CUSHION]
- 적용 조건: D03-FURNITURE-01 historical selected cases (Selected historical report scope; not current runtime proof)
- 한계: No original payload, exact PZ target, current editor/game/user proof (Selected historical report scope; not current runtime proof)

## 사례별 버전과 상태

**S06** · Minecraft 1.21.1 · 원본 배포 버전 미확인
- state.block_id: handcrafted:oak_chair [HC-CUSHION]
- state.properties: {"color":"none","facing":"north","waterlogged":"false"} [HC-CUSHION]
- state.registered_state_status: UNKNOWN_FROM_STATIC_ROWS [HC-CUSHION]
- state.state_asset_ref: s06-state-asset [HC-CUSHION]
- state.state_id: s06 [HC-CUSHION]

**S07** · Minecraft 1.21.1 · 원본 배포 버전 미확인
- state.block_id: handcrafted:oak_chair [HC-CUSHION]
- state.properties: {"color":"white","facing":"north","waterlogged":"false"} [HC-CUSHION]
- state.registered_state_status: UNKNOWN_FROM_STATIC_ROWS [HC-CUSHION]
- state.state_asset_ref: s06-state-asset [HC-CUSHION]
- state.state_id: s07 [HC-CUSHION]

## 형상 및 부품
모든 치수는 기록된 좌표계의 모델 단위다. 부품의 의미는 추정 상태를 별도로 표시한다.

| 레코드 | 필드 | 값 | 단위 | 근거 |
|---|---|---|---|---|
| cushion | part.element_refs | ["s06-e12","s07-e12"] | — | HC-CUSHION |
| cushion | part.material_assignment_refs | ["cushion-material"] | — | HC-CUSHION |
| cushion | part.owner_ref | hc-chair | — | HC-CUSHION |
| cushion | part.part_id | cushion | — | HC-CUSHION |
| cushion | part.role | 쿠션 | — | HC-CUSHION |
| cushion | part.role_status | INFERRED | — | HC-CUSHION |
| cushion | part.semantic_evidence_ref | HC-CUSHION | — | HC-CUSHION |
| frame | geometry.axis_convention | {"order":["x","y","z"],"y":"height"} | — | AF-DELTA |
| frame | geometry.frame_id | frame | — | AF-DELTA |
| frame | geometry.unit_scale | {"model_units_per_block":16} | — | AF-DELTA |
| s06-b | geometry.bounds_frame_ref | frame | — | HC-CUSHION |
| s06-b | geometry.bounds_max | [15,27.94672272,17.20876682] | declared_coordinate_unit | HC-CUSHION |
| s06-b | geometry.bounds_min | [1,0,1] | declared_coordinate_unit | HC-CUSHION |
| s06-b | geometry.bounds_scope | application | — | HC-CUSHION |
| s06-b | geometry.bounds_subject_ref | s06-app | — | HC-CUSHION |
| s06-b | geometry.count_kind | applied_static_model_faces_and_elements | — | HC-CUSHION |
| s06-b | geometry.depth | 16.20876682 | declared_coordinate_unit | HC-CUSHION |
| s06-b | geometry.element_count | 13 | count | HC-CUSHION |
| s06-b | geometry.face_count | 78 | count | HC-CUSHION |
| s06-b | geometry.height | 27.94672272 | declared_coordinate_unit | HC-CUSHION |
| s06-b | geometry.width | 14 | declared_coordinate_unit | HC-CUSHION |
| s06-e12 | geometry.element_frame_ref | frame | — | HC-CUSHION |
| s06-e12 | geometry.element_id | s06-e12 | — | HC-CUSHION |
| s06-e12 | geometry.element_owner_ref | s06-app | — | HC-CUSHION |
| s06-e12 | geometry.local_size | [10,2,12] | declared_coordinate_unit | HC-CUSHION |
| s06-e12 | geometry.provider_element_index | 12 | — | HC-CUSHION |
| s06-e12 | geometry.zero_axes | [] | — | HC-CUSHION |
| s06-e12-b | geometry.bounds_frame_ref | frame | — | HC-CUSHION |
| s06-e12-b | geometry.bounds_max | [13,11,14] | declared_coordinate_unit | HC-CUSHION |
| s06-e12-b | geometry.bounds_min | [3,9,2] | declared_coordinate_unit | HC-CUSHION |
| s06-e12-b | geometry.bounds_scope | transformed_element | — | HC-CUSHION |
| s06-e12-b | geometry.bounds_subject_ref | s06-e12 | — | HC-CUSHION |
| s06-e12-b | geometry.count_kind | applied_static_model_faces | — | HC-CUSHION |
| s06-e12-b | geometry.face_count | 6 | count | HC-CUSHION |
| s07-b | geometry.bounds_frame_ref | frame | — | HC-CUSHION |
| s07-b | geometry.bounds_max | [15,27.94672272,17.20876682] | declared_coordinate_unit | HC-CUSHION |
| s07-b | geometry.bounds_min | [1,0,1] | declared_coordinate_unit | HC-CUSHION |
| s07-b | geometry.bounds_scope | application | — | HC-CUSHION |
| s07-b | geometry.bounds_subject_ref | s07-app | — | HC-CUSHION |
| s07-b | geometry.count_kind | applied_static_model_faces_and_elements | — | HC-CUSHION |
| s07-b | geometry.depth | 16.20876682 | declared_coordinate_unit | HC-CUSHION |
| s07-b | geometry.element_count | 13 | count | HC-CUSHION |
| s07-b | geometry.face_count | 78 | count | HC-CUSHION |
| s07-b | geometry.height | 27.94672272 | declared_coordinate_unit | HC-CUSHION |
| s07-b | geometry.width | 14 | declared_coordinate_unit | HC-CUSHION |
| s07-e12 | geometry.element_frame_ref | frame | — | HC-CUSHION |
| s07-e12 | geometry.element_id | s07-e12 | — | HC-CUSHION |
| s07-e12 | geometry.element_owner_ref | s07-app | — | HC-CUSHION |
| s07-e12 | geometry.local_size | [10,2,12] | declared_coordinate_unit | HC-CUSHION |
| s07-e12 | geometry.provider_element_index | 12 | — | HC-CUSHION |
| s07-e12 | geometry.zero_axes | [] | — | HC-CUSHION |
| s07-e12-b | geometry.bounds_frame_ref | frame | — | HC-CUSHION |
| s07-e12-b | geometry.bounds_max | [13,11,14] | declared_coordinate_unit | HC-CUSHION |
| s07-e12-b | geometry.bounds_min | [3,9,2] | declared_coordinate_unit | HC-CUSHION |
| s07-e12-b | geometry.bounds_scope | transformed_element | — | HC-CUSHION |
| s07-e12-b | geometry.bounds_subject_ref | s07-e12 | — | HC-CUSHION |
| s07-e12-b | geometry.count_kind | applied_static_model_faces | — | HC-CUSHION |
| s07-e12-b | geometry.face_count | 6 | count | HC-CUSHION |

## 제작 절차 및 적용 조건

### 부품 재질 교체
기하와 UV를 유지하며 지정 부품 면의 텍스처 변경 [HC-CUSHION]
- 1. 부품과 면 슬롯 고정 — D04 후보 기준과 일치 / 조건: 가림과 게임 표시 별도
- 2. 지정 면 텍스처 교체 — D04 후보 기준과 일치 / 조건: 가림과 게임 표시 별도
- 3. 6면 UV와 PNG 지문 대조 — D04 후보 기준과 일치 / 조건: 가림과 게임 표시 별도
- 선행 조건: 같은 기하·면 슬롯·UV를 비교할 수 있을 때
- 적용 조건: 지정 부품의 표면만 바꾸는 변형; 실제 가림·재질 의미·게임 표현 별도
- 제한: 가림과 게임 표시 별도
- 매개변수 changed_faces: 6 count (S06/S07 element 12 only)
- 반례/비교 사례: 명시적 반례 레코드 미확인; 적용 조건 밖으로 일반화 금지.

## 재질·UV 및 관련 비교

로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.

원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.

## 관련 부품·기법의 연결
- hc-chair → catalog_has_part → cushion
- s06-e12 → element_used_by → cushion
- s07-e12 → element_used_by → cushion
- swap → method_applications → swap-on-cushion
- swap-on-cushion → method_on_subject → cushion
- cushion → part_has_element → s06-e12
- cushion → part_has_element → s07-e12
- cushion → part_of → hc-chair
- cushion → subject_method_applications → swap-on-cushion
- swap-on-cushion → uses_method → swap

## 개별 근거 및 적용 한계

**AF-DELTA** (RECOMPUTED_FROM_REPORT_ROWS): All 10 paired element min/max endpoints move by (0,0,-9); local sizes, face counts and dimensions match. There are 16 model units per block.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 57–76 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/B/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 공통 단위와 비교 예시 / blob 624bab732591721da098fef28966a148be34469c

**AF-FACES** (HISTORICAL_STATIC): The historical face-diff report records no PNG ID, UV or RGBA fingerprint change across the 46 faces. The UV handoff confirms counts only.
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C02 / line 3 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 2–3 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501
- research/furniture_mods/phase_1-5/F/REPORT.md @ 176f7f34de2336eb7984c4734e97b6eb156c19f4 / 9–14 / blob bfd62c668e1d4eac973071e1cec1185cac9ad958

**AF-PARTS** (GEOMETRY_INFERENCE): Indices 0–3 are leg candidates, 4 seat candidate, 7 back plane candidate, 8–9 uprights. Indices 5 and 6 share assembly bounds; their semantic roles and possible merge remain UNKNOWN.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 57–66 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- project/integration/INT5_B31_B32_B33_THREE_PARALLEL_ORIGINAL_RESEARCH_REPORT_V1.md @ 492a146bd2b70b9e6c0c7346088570f4a0378c29 / B32/B33 / blob ca2e0d75d1a3f3f9f54b289eee648bc4bd4e2ff9

**HC-CUSHION** (HISTORICAL_STATIC_AND_RECOMPUTED_BOUNDS): S06/S07 match all 13 assembly boxes. Element 12 is 10×2×12. The comparison reports PNG IDs and RGBA changed on six faces of element 12 with unchanged UV.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 102–127 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C03 / line 4 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 7–8 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501

**STYLE-GUIDANCE** (DERIVED_PRACTICE): Separate placement anchor from visual bounds. Preserve identifiable parts and validate silhouette, scale and contacts before treating a visual comparison as transfer guidance.
- project/encyclopedia/v2/results/B02/experience_requirements.json @ 677a327895ae2cc325b95e212a374dc24a89c561 / B02-K02/03/04/06/07/09/11 / blob 02440c961a1dc982db553291df40a27e8d2aa228
- project/integration/INT4_H03_H05_MODELING_SCOPED_EXIT_REPORT_V1.md @ 83e310f58f55eb8bae91c1820a83635c800a8177 / 12–28 / blob 46c12d6068f1e4e7b31e58957c39fca0ea84333b
- research/furniture_mods/phase_1-5/C/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 의자·스툴 및 반례 / blob 70d8dc45834c8120079149b4e6ed90eb37913357

**UV-RULE** (HISTORICAL_METHOD_AND_DERIVATION): Convert normalized UV into frame texels before division by local face edge length; account for UV rotation. Zero-thickness geometry and zero-UV-area are different classifications.
- research/furniture_mods/phase_1-5/B/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 공통 단위와 비교 예시 / blob 624bab732591721da098fef28966a148be34469c
- research/furniture_mods/phase_1-4/F/REPORT.md @ 176f7f34de2336eb7984c4734e97b6eb156c19f4 / 11–14 / blob beb4a7f0954393666b7e32f9f353834cd0df6289
- project/integration/INT2_1_4_FULL_LINKS_REPORT.md @ 98c29aa824d5192c786adc8255f9287958163db3 / 33–57 / blob f2f870144bb99625ff40cdc62b9641e8c3b13764
- project/audits/tv001/TV001_T4_T8_CLOSURE_2026-11-28.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / T4 / blob 4e503a8cad455f2775d7f2da140b4ca8812a1a68

**V02-S13** (HISTORICAL_STATIC): V02 is one 16×8×16 element at Y=0–8. Macaw S13 is one 16×2×16 element at Y=14–16 while S12 adds a 4×14×4 support.
- research/furniture_mods/phase_1-5/B/CASES.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 3,28–29 / blob aebf449326b1e015c91b40417dde6e3e2dddd4f3
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 4,171–173 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C04 / line 5 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0

## 미확인 정보
빈칸은 연구 중 채울 항목이며 완료로 계산하지 않는다. 현재 PZ 대응·Blockbench 내보내기·게임 충돌·설치·사용자 검수 미확인.

| 레코드 | 필드 | 상태 | 이유 | 재개 조건 |
|---|---|---|---|---|
| AF-DELTA | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-DELTA | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-DELTA | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-FACES | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-FACES | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-FACES | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-FACES | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-PARTS | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-PARTS | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-PARTS | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-PARTS | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| HC-CUSHION | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| HC-CUSHION | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| HC-CUSHION | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| HC-CUSHION | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| STYLE-GUIDANCE | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| STYLE-GUIDANCE | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| STYLE-GUIDANCE | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| STYLE-GUIDANCE | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| UV-RULE | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| UV-RULE | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| UV-RULE | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| UV-RULE | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| V02-S13 | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| V02-S13 | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| V02-S13 | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| V02-S13 | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| VERSION-CONTEXT | evidence.method_ref | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| VERSION-CONTEXT | evidence.missing_reason | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| VERSION-CONTEXT | evidence.observed_at | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| VERSION-CONTEXT | evidence.resume_condition | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| cushion | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| cushion | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| env-hc-source | environment.environment_pin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-hc-source | environment.loader_version | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-hc-source | environment.resource_configuration | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-hc-source | environment.tool_versions | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| frame | geometry.frame_origin | UNKNOWN | Original pivot and placement origin not checked | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| hc-chair | assembly.base_furniture_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| hc-chair | assembly.candidate_ref | UNKNOWN | Exact PZ counterpart unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| hc-chair | assembly.category_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| hc-chair | assembly.variant_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-hc | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-hc | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-hc | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| release-hc-source | source.loader | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| release-hc-source | source.release_pin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| release-hc-source | source.source_version | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| rights-raw-payload | evidence.rights_basis | UNKNOWN | 해당 행위와 목적지의 명시적 승인 또는 권리 근거 미확정 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.applied_transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.condition_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.rule_kind | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.state_rotation | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.uvlock_declared | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-app | state.weight | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-e12 | geometry.raw_from | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12 | geometry.raw_to | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12 | geometry.rotation_origin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12 | geometry.rotation_raw | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12 | geometry.transform_ref | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12-b | geometry.depth | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12-b | geometry.element_count | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12-b | geometry.height | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-e12-b | geometry.width | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s06-model | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model-edge | reference.literal_target | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-model-edge | reference.resolution_chain | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.geometry_provider_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-provider-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-state-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s06-state-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.applied_transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.condition_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.rule_kind | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.state_rotation | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.uvlock_declared | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-app | state.weight | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-e12 | geometry.raw_from | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12 | geometry.raw_to | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12 | geometry.rotation_origin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12 | geometry.rotation_raw | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12 | geometry.transform_ref | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12-b | geometry.depth | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12-b | geometry.element_count | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12-b | geometry.height | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-e12-b | geometry.width | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| s07-model | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model-edge | reference.literal_target | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s07-model-edge | reference.resolution_chain | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| swap | method.alternative_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| swap | method.category_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| swap | method.counterexample_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| swap | method.implementation_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| swap | method.validation_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
- 재질·텍스처·UV: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 한계: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 관찰: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 검증: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
