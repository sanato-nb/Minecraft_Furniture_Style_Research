# Another Furniture 참나무 의자 — S01/S02

정본 개정: E04-FURNITURE-01-CATALOG-1 · 승인된 역사 연구 범위. 직접 원본 이미지·현재 게임·사용자 검증을 수행하지 않았다.

## 핵심 구조와 제작 판단

AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]

다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]

두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
- 적용 조건: D03-FURNITURE-01 historical selected cases (Selected historical report scope; not current runtime proof)
- 한계: No original payload, exact PZ target, current editor/game/user proof (Selected historical report scope; not current runtime proof)

## 사례별 버전과 상태

**S01** · Minecraft 1.21.1 · 원본 배포 버전 4.0.3
- state.block_id: another_furniture:oak_chair [AF-STATE]
- state.properties: {"facing":"north","tucked":"false","variant":"1"} [AF-STATE]
- state.state_asset_ref: af-state-asset [AF-STATE]
- state.state_id: s01 [AF-STATE]

**S02** · Minecraft 1.21.1 · 원본 배포 버전 4.0.3
- state.block_id: another_furniture:oak_chair [AF-STATE]
- state.properties: {"facing":"north","tucked":"true","variant":"1"} [AF-STATE]
- state.state_asset_ref: af-state-asset [AF-STATE]
- state.state_id: s02 [AF-STATE]

## 형상 및 부품
모든 치수는 기록된 좌표계의 모델 단위다. 부품의 의미는 추정 상태를 별도로 표시한다.

| 레코드 | 필드 | 값 | 단위 | 근거 |
|---|---|---|---|---|
| back | part.element_refs | ["s01-e7","s02-e7"] | — | AF-PARTS |
| back | part.owner_ref | af-chair | — | AF-PARTS |
| back | part.part_id | back | — | AF-PARTS |
| back | part.role | 등받이 면 후보 | — | AF-PARTS |
| back | part.role_status | INFERRED | — | AF-PARTS |
| back | part.semantic_evidence_ref | AF-PARTS | — | AF-PARTS |
| frame | geometry.axis_convention | {"order":["x","y","z"],"y":"height"} | — | AF-DELTA |
| frame | geometry.frame_id | frame | — | AF-DELTA |
| frame | geometry.unit_scale | {"model_units_per_block":16} | — | AF-DELTA |
| legs | part.element_refs | ["s01-e0","s02-e0","s01-e1","s02-e1","s01-e2","s02-e2","s01-e3","s02-e3"] | — | AF-PARTS |
| legs | part.owner_ref | af-chair | — | AF-PARTS |
| legs | part.part_id | legs | — | AF-PARTS |
| legs | part.role | 다리 후보 | — | AF-PARTS |
| legs | part.role_status | INFERRED | — | AF-PARTS |
| legs | part.semantic_evidence_ref | AF-PARTS | — | AF-PARTS |
| s01-b | geometry.bounds_frame_ref | frame | — | AF-STATE |
| s01-b | geometry.bounds_max | [14,16,14] | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.bounds_min | [2,0,2] | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.bounds_scope | application | — | AF-STATE |
| s01-b | geometry.bounds_subject_ref | s01-app | — | AF-STATE |
| s01-b | geometry.count_kind | applied_static_model_faces_and_elements | — | AF-STATE |
| s01-b | geometry.depth | 12 | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.element_count | 10 | count | AF-STATE |
| s01-b | geometry.face_count | 46 | count | AF-STATE |
| s01-b | geometry.height | 16 | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.width | 12 | declared_coordinate_unit | AF-STATE |
| s01-e0 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e0 | geometry.element_id | s01-e0 | — | AF-DELTA |
| s01-e0 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e0 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e0 | geometry.provider_element_index | 0 | — | AF-DELTA |
| s01-e0 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e0-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e0-b | geometry.bounds_max | [4,5,4] | declared_coordinate_unit | AF-DELTA |
| s01-e0-b | geometry.bounds_min | [2,0,2] | declared_coordinate_unit | AF-DELTA |
| s01-e0-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e0-b | geometry.bounds_subject_ref | s01-e0 | — | AF-DELTA |
| s01-e0-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e0-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e1 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e1 | geometry.element_id | s01-e1 | — | AF-DELTA |
| s01-e1 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e1 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e1 | geometry.provider_element_index | 1 | — | AF-DELTA |
| s01-e1 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e1-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e1-b | geometry.bounds_max | [14,5,14] | declared_coordinate_unit | AF-DELTA |
| s01-e1-b | geometry.bounds_min | [12,0,12] | declared_coordinate_unit | AF-DELTA |
| s01-e1-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e1-b | geometry.bounds_subject_ref | s01-e1 | — | AF-DELTA |
| s01-e1-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e1-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e2 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e2 | geometry.element_id | s01-e2 | — | AF-DELTA |
| s01-e2 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e2 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e2 | geometry.provider_element_index | 2 | — | AF-DELTA |
| s01-e2 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e2-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e2-b | geometry.bounds_max | [14,5,4] | declared_coordinate_unit | AF-DELTA |
| s01-e2-b | geometry.bounds_min | [12,0,2] | declared_coordinate_unit | AF-DELTA |
| s01-e2-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e2-b | geometry.bounds_subject_ref | s01-e2 | — | AF-DELTA |
| s01-e2-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e2-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e3 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e3 | geometry.element_id | s01-e3 | — | AF-DELTA |
| s01-e3 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e3 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e3 | geometry.provider_element_index | 3 | — | AF-DELTA |
| s01-e3 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e3-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e3-b | geometry.bounds_max | [4,5,14] | declared_coordinate_unit | AF-DELTA |
| s01-e3-b | geometry.bounds_min | [2,0,12] | declared_coordinate_unit | AF-DELTA |
| s01-e3-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e3-b | geometry.bounds_subject_ref | s01-e3 | — | AF-DELTA |
| s01-e3-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e3-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e4 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e4 | geometry.element_id | s01-e4 | — | AF-DELTA |
| s01-e4 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e4 | geometry.local_size | [12,2,12] | declared_coordinate_unit | AF-DELTA |
| s01-e4 | geometry.provider_element_index | 4 | — | AF-DELTA |
| s01-e4 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e4-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e4-b | geometry.bounds_max | [14,7,14] | declared_coordinate_unit | AF-DELTA |
| s01-e4-b | geometry.bounds_min | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e4-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e4-b | geometry.bounds_subject_ref | s01-e4 | — | AF-DELTA |
| s01-e4-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e4-b | geometry.face_count | 6 | count | AF-DELTA |
| s01-e5 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e5 | geometry.element_id | s01-e5 | — | AF-DELTA |
| s01-e5 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e5 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s01-e5 | geometry.provider_element_index | 5 | — | AF-DELTA |
| s01-e5 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e5-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e5-b | geometry.bounds_max | [13,4,13] | declared_coordinate_unit | AF-DELTA |
| s01-e5-b | geometry.bounds_min | [3,2,3] | declared_coordinate_unit | AF-DELTA |
| s01-e5-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e5-b | geometry.bounds_subject_ref | s01-e5 | — | AF-DELTA |
| s01-e5-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e5-b | geometry.face_count | 4 | count | AF-DELTA |
| s01-e6 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e6 | geometry.element_id | s01-e6 | — | AF-DELTA |
| s01-e6 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e6 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s01-e6 | geometry.provider_element_index | 6 | — | AF-DELTA |
| s01-e6 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e6-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e6-b | geometry.bounds_max | [13,4,13] | declared_coordinate_unit | AF-DELTA |
| s01-e6-b | geometry.bounds_min | [3,2,3] | declared_coordinate_unit | AF-DELTA |
| s01-e6-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e6-b | geometry.bounds_subject_ref | s01-e6 | — | AF-DELTA |
| s01-e6-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e6-b | geometry.face_count | 4 | count | AF-DELTA |
| s01-e7 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e7 | geometry.element_id | s01-e7 | — | AF-DELTA |
| s01-e7 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e7 | geometry.local_size | [8,9,0] | declared_coordinate_unit | AF-DELTA |
| s01-e7 | geometry.provider_element_index | 7 | — | AF-DELTA |
| s01-e7 | geometry.zero_axes | ["z"] | — | AF-DELTA |
| s01-e7-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e7-b | geometry.bounds_max | [12,16,13] | declared_coordinate_unit | AF-DELTA |
| s01-e7-b | geometry.bounds_min | [4,7,13] | declared_coordinate_unit | AF-DELTA |
| s01-e7-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e7-b | geometry.bounds_subject_ref | s01-e7 | — | AF-DELTA |
| s01-e7-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e7-b | geometry.face_count | 2 | count | AF-DELTA |
| s01-e8 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e8 | geometry.element_id | s01-e8 | — | AF-DELTA |
| s01-e8 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e8 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s01-e8 | geometry.provider_element_index | 8 | — | AF-DELTA |
| s01-e8 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e8-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e8-b | geometry.bounds_max | [14,16,14] | declared_coordinate_unit | AF-DELTA |
| s01-e8-b | geometry.bounds_min | [12,7,12] | declared_coordinate_unit | AF-DELTA |
| s01-e8-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e8-b | geometry.bounds_subject_ref | s01-e8 | — | AF-DELTA |
| s01-e8-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e8-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e9 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s01-e9 | geometry.element_id | s01-e9 | — | AF-DELTA |
| s01-e9 | geometry.element_owner_ref | s01-app | — | AF-DELTA |
| s01-e9 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s01-e9 | geometry.provider_element_index | 9 | — | AF-DELTA |
| s01-e9 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e9-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s01-e9-b | geometry.bounds_max | [4,16,14] | declared_coordinate_unit | AF-DELTA |
| s01-e9-b | geometry.bounds_min | [2,7,12] | declared_coordinate_unit | AF-DELTA |
| s01-e9-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s01-e9-b | geometry.bounds_subject_ref | s01-e9 | — | AF-DELTA |
| s01-e9-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s01-e9-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-b | geometry.bounds_frame_ref | frame | — | AF-STATE |
| s02-b | geometry.bounds_max | [14,16,5] | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.bounds_min | [2,0,-7] | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.bounds_scope | application | — | AF-STATE |
| s02-b | geometry.bounds_subject_ref | s02-app | — | AF-STATE |
| s02-b | geometry.count_kind | applied_static_model_faces_and_elements | — | AF-STATE |
| s02-b | geometry.depth | 12 | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.element_count | 10 | count | AF-STATE |
| s02-b | geometry.face_count | 46 | count | AF-STATE |
| s02-b | geometry.height | 16 | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.width | 12 | declared_coordinate_unit | AF-STATE |
| s02-e0 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e0 | geometry.element_id | s02-e0 | — | AF-DELTA |
| s02-e0 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e0 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e0 | geometry.provider_element_index | 0 | — | AF-DELTA |
| s02-e0 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e0-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e0-b | geometry.bounds_max | [4,5,-5] | declared_coordinate_unit | AF-DELTA |
| s02-e0-b | geometry.bounds_min | [2,0,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e0-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e0-b | geometry.bounds_subject_ref | s02-e0 | — | AF-DELTA |
| s02-e0-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e0-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e1 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e1 | geometry.element_id | s02-e1 | — | AF-DELTA |
| s02-e1 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e1 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e1 | geometry.provider_element_index | 1 | — | AF-DELTA |
| s02-e1 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e1-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e1-b | geometry.bounds_max | [14,5,5] | declared_coordinate_unit | AF-DELTA |
| s02-e1-b | geometry.bounds_min | [12,0,3] | declared_coordinate_unit | AF-DELTA |
| s02-e1-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e1-b | geometry.bounds_subject_ref | s02-e1 | — | AF-DELTA |
| s02-e1-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e1-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e2 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e2 | geometry.element_id | s02-e2 | — | AF-DELTA |
| s02-e2 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e2 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e2 | geometry.provider_element_index | 2 | — | AF-DELTA |
| s02-e2 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e2-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e2-b | geometry.bounds_max | [14,5,-5] | declared_coordinate_unit | AF-DELTA |
| s02-e2-b | geometry.bounds_min | [12,0,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e2-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e2-b | geometry.bounds_subject_ref | s02-e2 | — | AF-DELTA |
| s02-e2-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e2-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e3 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e3 | geometry.element_id | s02-e3 | — | AF-DELTA |
| s02-e3 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e3 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e3 | geometry.provider_element_index | 3 | — | AF-DELTA |
| s02-e3 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e3-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e3-b | geometry.bounds_max | [4,5,5] | declared_coordinate_unit | AF-DELTA |
| s02-e3-b | geometry.bounds_min | [2,0,3] | declared_coordinate_unit | AF-DELTA |
| s02-e3-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e3-b | geometry.bounds_subject_ref | s02-e3 | — | AF-DELTA |
| s02-e3-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e3-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e4 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e4 | geometry.element_id | s02-e4 | — | AF-DELTA |
| s02-e4 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e4 | geometry.local_size | [12,2,12] | declared_coordinate_unit | AF-DELTA |
| s02-e4 | geometry.provider_element_index | 4 | — | AF-DELTA |
| s02-e4 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e4-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e4-b | geometry.bounds_max | [14,7,5] | declared_coordinate_unit | AF-DELTA |
| s02-e4-b | geometry.bounds_min | [2,5,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e4-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e4-b | geometry.bounds_subject_ref | s02-e4 | — | AF-DELTA |
| s02-e4-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e4-b | geometry.face_count | 6 | count | AF-DELTA |
| s02-e5 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e5 | geometry.element_id | s02-e5 | — | AF-DELTA |
| s02-e5 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e5 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s02-e5 | geometry.provider_element_index | 5 | — | AF-DELTA |
| s02-e5 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e5-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e5-b | geometry.bounds_max | [13,4,4] | declared_coordinate_unit | AF-DELTA |
| s02-e5-b | geometry.bounds_min | [3,2,-6] | declared_coordinate_unit | AF-DELTA |
| s02-e5-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e5-b | geometry.bounds_subject_ref | s02-e5 | — | AF-DELTA |
| s02-e5-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e5-b | geometry.face_count | 4 | count | AF-DELTA |
| s02-e6 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e6 | geometry.element_id | s02-e6 | — | AF-DELTA |
| s02-e6 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e6 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s02-e6 | geometry.provider_element_index | 6 | — | AF-DELTA |
| s02-e6 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e6-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e6-b | geometry.bounds_max | [13,4,4] | declared_coordinate_unit | AF-DELTA |
| s02-e6-b | geometry.bounds_min | [3,2,-6] | declared_coordinate_unit | AF-DELTA |
| s02-e6-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e6-b | geometry.bounds_subject_ref | s02-e6 | — | AF-DELTA |
| s02-e6-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e6-b | geometry.face_count | 4 | count | AF-DELTA |
| s02-e7 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e7 | geometry.element_id | s02-e7 | — | AF-DELTA |
| s02-e7 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e7 | geometry.local_size | [8,9,0] | declared_coordinate_unit | AF-DELTA |
| s02-e7 | geometry.provider_element_index | 7 | — | AF-DELTA |
| s02-e7 | geometry.zero_axes | ["z"] | — | AF-DELTA |
| s02-e7-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e7-b | geometry.bounds_max | [12,16,4] | declared_coordinate_unit | AF-DELTA |
| s02-e7-b | geometry.bounds_min | [4,7,4] | declared_coordinate_unit | AF-DELTA |
| s02-e7-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e7-b | geometry.bounds_subject_ref | s02-e7 | — | AF-DELTA |
| s02-e7-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e7-b | geometry.face_count | 2 | count | AF-DELTA |
| s02-e8 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e8 | geometry.element_id | s02-e8 | — | AF-DELTA |
| s02-e8 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e8 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s02-e8 | geometry.provider_element_index | 8 | — | AF-DELTA |
| s02-e8 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e8-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e8-b | geometry.bounds_max | [14,16,5] | declared_coordinate_unit | AF-DELTA |
| s02-e8-b | geometry.bounds_min | [12,7,3] | declared_coordinate_unit | AF-DELTA |
| s02-e8-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e8-b | geometry.bounds_subject_ref | s02-e8 | — | AF-DELTA |
| s02-e8-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e8-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e9 | geometry.element_frame_ref | frame | — | AF-DELTA |
| s02-e9 | geometry.element_id | s02-e9 | — | AF-DELTA |
| s02-e9 | geometry.element_owner_ref | s02-app | — | AF-DELTA |
| s02-e9 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s02-e9 | geometry.provider_element_index | 9 | — | AF-DELTA |
| s02-e9 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e9-b | geometry.bounds_frame_ref | frame | — | AF-DELTA |
| s02-e9-b | geometry.bounds_max | [4,16,5] | declared_coordinate_unit | AF-DELTA |
| s02-e9-b | geometry.bounds_min | [2,7,3] | declared_coordinate_unit | AF-DELTA |
| s02-e9-b | geometry.bounds_scope | transformed_element | — | AF-DELTA |
| s02-e9-b | geometry.bounds_subject_ref | s02-e9 | — | AF-DELTA |
| s02-e9-b | geometry.count_kind | applied_static_model_faces | — | AF-DELTA |
| s02-e9-b | geometry.face_count | 5 | count | AF-DELTA |
| seat | part.element_refs | ["s01-e4","s02-e4"] | — | AF-PARTS |
| seat | part.owner_ref | af-chair | — | AF-PARTS |
| seat | part.part_id | seat | — | AF-PARTS |
| seat | part.role | 좌판 후보 | — | AF-PARTS |
| seat | part.role_status | INFERRED | — | AF-PARTS |
| seat | part.semantic_evidence_ref | AF-PARTS | — | AF-PARTS |
| under-seat | part.element_refs | ["s01-e5","s02-e5","s01-e6","s02-e6"] | — | AF-PARTS |
| under-seat | part.owner_ref | af-chair | — | AF-PARTS |
| under-seat | part.part_id | under-seat | — | AF-PARTS |
| under-seat | part.role_status | UNKNOWN | — | AF-PARTS |
| under-seat | part.semantic_evidence_ref | AF-PARTS | — | AF-PARTS |
| uprights | part.element_refs | ["s01-e8","s02-e8","s01-e9","s02-e9"] | — | AF-PARTS |
| uprights | part.owner_ref | af-chair | — | AF-PARTS |
| uprights | part.part_id | uprights | — | AF-PARTS |
| uprights | part.role | 등받이 기둥 후보 | — | AF-PARTS |
| uprights | part.role_status | INFERRED | — | AF-PARTS |
| uprights | part.semantic_evidence_ref | AF-PARTS | — | AF-PARTS |

## 제작 절차 및 적용 조건

### 상태별 요소 이동
동일 형상의 조립 좌표를 이동 [AF-DELTA, AF-FACES, AF-VERSION]
- 1. 부품과 기준 좌표 고정 — D04 후보 기준과 일치 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증
- 2. 각 요소의 시작점과 끝점 Z에서 9 빼기 — D04 후보 기준과 일치 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증
- 3. 로컬 UV·PNG와 배치 대조 — D04 후보 기준과 일치 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증
- 선행 조건: 같은 가구·변형·방향의 상태 및 좌표계가 비교 가능할 때
- 적용 조건: 위치만 변경하는 상태에서 크기 및 로컬 UV 유지; 다른 상태나 실제 충돌에는 일반화 금지
- 제한: 두 북향 상태. 다른 variant 및 게임 배치는 미검증
- 매개변수 delta_z: -9 model_unit (S01/S02 only)
- 반례/비교 사례: 명시적 반례 레코드 미확인; 적용 조건 밖으로 일반화 금지.

## 재질·UV 및 관련 비교

로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.

원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.

## 관련 부품·기법의 연결
- af-chair → catalog_has_part → back
- af-chair → catalog_has_part → legs
- af-chair → catalog_has_part → seat
- af-chair → catalog_has_part → under-seat
- af-chair → catalog_has_part → uprights
- s01-e0 → element_used_by → legs
- s01-e1 → element_used_by → legs
- s01-e2 → element_used_by → legs
- s01-e3 → element_used_by → legs
- s01-e4 → element_used_by → seat
- s01-e5 → element_used_by → under-seat
- s01-e6 → element_used_by → under-seat
- s01-e7 → element_used_by → back
- s01-e8 → element_used_by → uprights
- s01-e9 → element_used_by → uprights
- s02-e0 → element_used_by → legs
- s02-e1 → element_used_by → legs
- s02-e2 → element_used_by → legs
- s02-e3 → element_used_by → legs
- s02-e4 → element_used_by → seat
- s02-e5 → element_used_by → under-seat
- s02-e6 → element_used_by → under-seat
- s02-e7 → element_used_by → back
- s02-e8 → element_used_by → uprights
- s02-e9 → element_used_by → uprights
- offset → method_applications → offset-on-back
- offset → method_applications → offset-on-legs
- offset → method_applications → offset-on-seat
- offset → method_applications → offset-on-uprights
- offset-on-back → method_on_subject → back
- offset-on-legs → method_on_subject → legs
- offset-on-seat → method_on_subject → seat
- offset-on-uprights → method_on_subject → uprights
- back → part_has_element → s01-e7
- back → part_has_element → s02-e7
- legs → part_has_element → s01-e0
- legs → part_has_element → s01-e1
- legs → part_has_element → s01-e2
- legs → part_has_element → s01-e3
- legs → part_has_element → s02-e0
- legs → part_has_element → s02-e1
- legs → part_has_element → s02-e2
- legs → part_has_element → s02-e3
- seat → part_has_element → s01-e4
- seat → part_has_element → s02-e4
- under-seat → part_has_element → s01-e5
- under-seat → part_has_element → s01-e6
- under-seat → part_has_element → s02-e5
- under-seat → part_has_element → s02-e6
- uprights → part_has_element → s01-e8
- uprights → part_has_element → s01-e9
- uprights → part_has_element → s02-e8
- uprights → part_has_element → s02-e9
- back → part_of → af-chair
- legs → part_of → af-chair
- seat → part_of → af-chair
- under-seat → part_of → af-chair
- uprights → part_of → af-chair
- back → subject_method_applications → offset-on-back
- legs → subject_method_applications → offset-on-legs
- seat → subject_method_applications → offset-on-seat
- uprights → subject_method_applications → offset-on-uprights
- offset-on-back → uses_method → offset
- offset-on-legs → uses_method → offset
- offset-on-seat → uses_method → offset
- offset-on-uprights → uses_method → offset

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

**AF-STATE** (HISTORICAL_STATIC): S01 and S02 north/variant 1 select separate model/provider keys with a shared state-document digest. Each has 10 elements, 46 faces and spans 12×16×12 model units.
- research/furniture_mods/phase_1-5/B/CASES.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 17–18 / blob aebf449326b1e015c91b40417dde6e3e2dddd4f3
- research/furniture_mods/phase_1-5/B/APPLICATIONS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 24–25 / blob 56e6f4c21c50714b97079ec61f7219bea845f179
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 2–3 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501

**AF-VERSION** (HISTORICAL_RUNTIME_BOUNDARY): Source 4.0.3 versus runtime 4.0.2 structure comparison is reported; tuck trigger and present-game behavior remain unverified.
- research/furniture_mods/phase_1-5/runtime_followup/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 재현 자료 / blob e52be567bd08324e4d9e0dcf893e3e59a5b970af
- project/integration/INT5_B31_B32_B33_THREE_PARALLEL_ORIGINAL_RESEARCH_REPORT_V1.md @ 492a146bd2b70b9e6c0c7346088570f4a0378c29 / B32 / blob ca2e0d75d1a3f3f9f54b289eee648bc4bd4e2ff9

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
| AF-STATE | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-STATE | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-STATE | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-STATE | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-VERSION | evidence.method_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-VERSION | evidence.missing_reason | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-VERSION | evidence.observed_at | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| AF-VERSION | evidence.resume_condition | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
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
| af-chair | assembly.base_furniture_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| af-chair | assembly.candidate_ref | UNKNOWN | Exact PZ counterpart unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| af-chair | assembly.category_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| af-chair | assembly.variant_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| af-state-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| af-state-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| back | part.material_assignment_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| back | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| back | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| env-af-source | environment.environment_pin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-af-source | environment.loader_version | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-af-source | environment.resource_configuration | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| env-af-source | environment.tool_versions | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| frame | geometry.frame_origin | UNKNOWN | Original pivot and placement origin not checked | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-af | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-af | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-af | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-style | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.conflict_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.open_questions | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| knowledge-uv | synthesis.related_knowledge_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| legs | part.material_assignment_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| legs | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| legs | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| offset | method.alternative_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| offset | method.category_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| offset | method.counterexample_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| offset | method.implementation_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| offset | method.validation_refs | UNKNOWN | 해당 조건/반례/실행 증거가 고정 근거에 없음; 범용 기법으로 승격 금지 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| release-af-source | source.loader | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| release-af-source | source.release_pin | UNKNOWN | Not established within selected historical report scope; do not substitute runtime or raw source facts. | Verify exact permitted source in later scoped revision. |
| rights-raw-payload | evidence.rights_basis | UNKNOWN | 해당 행위와 목적지의 명시적 승인 또는 권리 근거 미확정 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01 | state.registered_state_status | UNKNOWN | Static selected report; registry not read | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.applied_transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.condition_raw | UNKNOWN | Raw source not inspected | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.rule_kind | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.state_rotation | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.uvlock_declared | UNKNOWN | Raw source not inspected | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-app | state.weight | UNKNOWN | Effective summary is not literal source | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e0-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e1-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e2-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e3-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e4-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e5-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e6-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e7-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e8-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-e9-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model-edge | reference.literal_target | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-model-edge | reference.resolution_chain | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.geometry_provider_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s01-provider-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02 | state.registered_state_status | UNKNOWN | Static selected report; registry not read | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.applied_transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.condition_raw | UNKNOWN | Raw source not inspected | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.rule_kind | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.state_rotation | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.uvlock_declared | UNKNOWN | Raw source not inspected | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-app | state.weight | UNKNOWN | Effective summary is not literal source | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e0-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e1-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e2-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e3-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e4-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e5-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e6-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e7-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e8-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9 | geometry.raw_from | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9 | geometry.raw_to | UNKNOWN | Only applied assembly bounds verified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9 | geometry.rotation_origin | UNKNOWN | Raw pivot unverified | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9 | geometry.rotation_raw | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9 | geometry.transform_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9-b | geometry.depth | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9-b | geometry.element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9-b | geometry.height | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-e9-b | geometry.width | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model-edge | reference.literal_target | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-model-edge | reference.resolution_chain | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.codec_profile_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.declared_element_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.display_transforms | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.format_version | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.geometry_provider_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.model_format | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.parent_edge_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.rotation_support | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider | format.special_renderer_ref | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider-asset | source.byte_count | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| s02-provider-asset | source.resource_id | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| seat | part.material_assignment_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| seat | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| seat | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| under-seat | part.material_assignment_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| under-seat | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| under-seat | part.role | UNKNOWN | Same bounds alone do not establish semantic role | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| under-seat | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| uprights | part.material_assignment_refs | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| uprights | part.protected_scope | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
| uprights | part.symmetry_group | UNKNOWN | 고정 첫 배치의 보고서에서 해당 값 또는 적용성을 확정하지 못함 | 해당 근거·적용성·권리 확인 후 해당 범위만 갱신 |
- 재질·텍스처·UV: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 한계: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 관찰: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- 검증: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
