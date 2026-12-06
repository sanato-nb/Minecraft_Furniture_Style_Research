# Another Furniture 참나무 의자 — S01/S02

정본 E03-FURNITURE-01-PILOT-1 · 승인된 역사 연구의 제한적 대표 페이지. 실제 제작/인게임 시험 없음.

## knowledge-af
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다.
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.

## knowledge-style
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다.
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.

## knowledge-uv
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다.
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.

## 구조·상태·버전 (정본 값)
| 레코드 | 필드 | 값 | 단위 | 근거 |
|---|---|---|---|---|
| back | part.element_refs | ["s01-e7","s02-e7"] | — | AF-PARTS |
| back | part.owner_ref | "af-chair" | — | AF-PARTS |
| back | part.part_id | "back" | — | AF-PARTS |
| back | part.role | "등받이 면 후보" | — | AF-PARTS |
| back | part.role_status | "INFERRED" | — | AF-PARTS |
| back | part.semantic_evidence_ref | "AF-PARTS" | — | AF-PARTS |
| frame | geometry.axis_convention | {"order":["x","y","z"],"y":"height"} | — | AF-DELTA |
| frame | geometry.frame_id | "frame" | — | AF-DELTA |
| frame | geometry.unit_scale | {"model_units_per_block":16} | — | AF-DELTA |
| legs | part.element_refs | ["s01-e0","s02-e0","s01-e1","s02-e1","s01-e2","s02-e2","s01-e3","s02-e3"] | — | AF-PARTS |
| legs | part.owner_ref | "af-chair" | — | AF-PARTS |
| legs | part.part_id | "legs" | — | AF-PARTS |
| legs | part.role | "다리 후보" | — | AF-PARTS |
| legs | part.role_status | "INFERRED" | — | AF-PARTS |
| legs | part.semantic_evidence_ref | "AF-PARTS" | — | AF-PARTS |
| release-af-source | source.minecraft_version | "1.21.1" | — | VERSION-CONTEXT |
| release-af-source | source.release_id | "release-af-source" | — | VERSION-CONTEXT |
| release-af-source | source.source_kind | "mod" | — | VERSION-CONTEXT |
| release-af-source | source.source_version | "4.0.3" | — | VERSION-CONTEXT |
| release-af-source | source.target_id | "another_furniture" | — | VERSION-CONTEXT |
| s01 | state.block_id | "another_furniture:oak_chair" | — | AF-STATE |
| s01 | state.properties | {"facing":"north","tucked":"false","variant":"1"} | — | AF-STATE |
| s01 | state.state_asset_ref | "af-state-asset" | — | AF-STATE |
| s01 | state.state_id | "s01" | — | AF-STATE |
| s01-b | geometry.bounds_frame_ref | "frame" | — | AF-STATE |
| s01-b | geometry.bounds_max | [14,16,14] | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.bounds_min | [2,0,2] | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.bounds_scope | "application" | — | AF-STATE |
| s01-b | geometry.bounds_subject_ref | "s01-app" | — | AF-STATE |
| s01-b | geometry.count_kind | "applied_static_model_faces_and_elements" | — | AF-STATE |
| s01-b | geometry.depth | 12 | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.element_count | 10 | count | AF-STATE |
| s01-b | geometry.face_count | 46 | count | AF-STATE |
| s01-b | geometry.height | 16 | declared_coordinate_unit | AF-STATE |
| s01-b | geometry.width | 12 | declared_coordinate_unit | AF-STATE |
| s01-e0 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e0 | geometry.element_id | "s01-e0" | — | AF-DELTA |
| s01-e0 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e0 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e0 | geometry.provider_element_index | 0 | — | AF-DELTA |
| s01-e0 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e0-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e0-b | geometry.bounds_max | [4,5,4] | declared_coordinate_unit | AF-DELTA |
| s01-e0-b | geometry.bounds_min | [2,0,2] | declared_coordinate_unit | AF-DELTA |
| s01-e0-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e0-b | geometry.bounds_subject_ref | "s01-e0" | — | AF-DELTA |
| s01-e0-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e0-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e1 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e1 | geometry.element_id | "s01-e1" | — | AF-DELTA |
| s01-e1 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e1 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e1 | geometry.provider_element_index | 1 | — | AF-DELTA |
| s01-e1 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e1-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e1-b | geometry.bounds_max | [14,5,14] | declared_coordinate_unit | AF-DELTA |
| s01-e1-b | geometry.bounds_min | [12,0,12] | declared_coordinate_unit | AF-DELTA |
| s01-e1-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e1-b | geometry.bounds_subject_ref | "s01-e1" | — | AF-DELTA |
| s01-e1-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e1-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e2 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e2 | geometry.element_id | "s01-e2" | — | AF-DELTA |
| s01-e2 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e2 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e2 | geometry.provider_element_index | 2 | — | AF-DELTA |
| s01-e2 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e2-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e2-b | geometry.bounds_max | [14,5,4] | declared_coordinate_unit | AF-DELTA |
| s01-e2-b | geometry.bounds_min | [12,0,2] | declared_coordinate_unit | AF-DELTA |
| s01-e2-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e2-b | geometry.bounds_subject_ref | "s01-e2" | — | AF-DELTA |
| s01-e2-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e2-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e3 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e3 | geometry.element_id | "s01-e3" | — | AF-DELTA |
| s01-e3 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e3 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e3 | geometry.provider_element_index | 3 | — | AF-DELTA |
| s01-e3 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e3-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e3-b | geometry.bounds_max | [4,5,14] | declared_coordinate_unit | AF-DELTA |
| s01-e3-b | geometry.bounds_min | [2,0,12] | declared_coordinate_unit | AF-DELTA |
| s01-e3-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e3-b | geometry.bounds_subject_ref | "s01-e3" | — | AF-DELTA |
| s01-e3-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e3-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e4 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e4 | geometry.element_id | "s01-e4" | — | AF-DELTA |
| s01-e4 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e4 | geometry.local_size | [12,2,12] | declared_coordinate_unit | AF-DELTA |
| s01-e4 | geometry.provider_element_index | 4 | — | AF-DELTA |
| s01-e4 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e4-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e4-b | geometry.bounds_max | [14,7,14] | declared_coordinate_unit | AF-DELTA |
| s01-e4-b | geometry.bounds_min | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s01-e4-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e4-b | geometry.bounds_subject_ref | "s01-e4" | — | AF-DELTA |
| s01-e4-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e4-b | geometry.face_count | 6 | count | AF-DELTA |
| s01-e5 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e5 | geometry.element_id | "s01-e5" | — | AF-DELTA |
| s01-e5 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e5 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s01-e5 | geometry.provider_element_index | 5 | — | AF-DELTA |
| s01-e5 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e5-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e5-b | geometry.bounds_max | [13,4,13] | declared_coordinate_unit | AF-DELTA |
| s01-e5-b | geometry.bounds_min | [3,2,3] | declared_coordinate_unit | AF-DELTA |
| s01-e5-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e5-b | geometry.bounds_subject_ref | "s01-e5" | — | AF-DELTA |
| s01-e5-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e5-b | geometry.face_count | 4 | count | AF-DELTA |
| s01-e6 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e6 | geometry.element_id | "s01-e6" | — | AF-DELTA |
| s01-e6 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e6 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s01-e6 | geometry.provider_element_index | 6 | — | AF-DELTA |
| s01-e6 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e6-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e6-b | geometry.bounds_max | [13,4,13] | declared_coordinate_unit | AF-DELTA |
| s01-e6-b | geometry.bounds_min | [3,2,3] | declared_coordinate_unit | AF-DELTA |
| s01-e6-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e6-b | geometry.bounds_subject_ref | "s01-e6" | — | AF-DELTA |
| s01-e6-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e6-b | geometry.face_count | 4 | count | AF-DELTA |
| s01-e7 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e7 | geometry.element_id | "s01-e7" | — | AF-DELTA |
| s01-e7 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e7 | geometry.local_size | [8,9,0] | declared_coordinate_unit | AF-DELTA |
| s01-e7 | geometry.provider_element_index | 7 | — | AF-DELTA |
| s01-e7 | geometry.zero_axes | ["z"] | — | AF-DELTA |
| s01-e7-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e7-b | geometry.bounds_max | [12,16,13] | declared_coordinate_unit | AF-DELTA |
| s01-e7-b | geometry.bounds_min | [4,7,13] | declared_coordinate_unit | AF-DELTA |
| s01-e7-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e7-b | geometry.bounds_subject_ref | "s01-e7" | — | AF-DELTA |
| s01-e7-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e7-b | geometry.face_count | 2 | count | AF-DELTA |
| s01-e8 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e8 | geometry.element_id | "s01-e8" | — | AF-DELTA |
| s01-e8 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e8 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s01-e8 | geometry.provider_element_index | 8 | — | AF-DELTA |
| s01-e8 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e8-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e8-b | geometry.bounds_max | [14,16,14] | declared_coordinate_unit | AF-DELTA |
| s01-e8-b | geometry.bounds_min | [12,7,12] | declared_coordinate_unit | AF-DELTA |
| s01-e8-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e8-b | geometry.bounds_subject_ref | "s01-e8" | — | AF-DELTA |
| s01-e8-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e8-b | geometry.face_count | 5 | count | AF-DELTA |
| s01-e9 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s01-e9 | geometry.element_id | "s01-e9" | — | AF-DELTA |
| s01-e9 | geometry.element_owner_ref | "s01-app" | — | AF-DELTA |
| s01-e9 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s01-e9 | geometry.provider_element_index | 9 | — | AF-DELTA |
| s01-e9 | geometry.zero_axes | [] | — | AF-DELTA |
| s01-e9-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s01-e9-b | geometry.bounds_max | [4,16,14] | declared_coordinate_unit | AF-DELTA |
| s01-e9-b | geometry.bounds_min | [2,7,12] | declared_coordinate_unit | AF-DELTA |
| s01-e9-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s01-e9-b | geometry.bounds_subject_ref | "s01-e9" | — | AF-DELTA |
| s01-e9-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s01-e9-b | geometry.face_count | 5 | count | AF-DELTA |
| s02 | state.block_id | "another_furniture:oak_chair" | — | AF-STATE |
| s02 | state.properties | {"facing":"north","tucked":"true","variant":"1"} | — | AF-STATE |
| s02 | state.state_asset_ref | "af-state-asset" | — | AF-STATE |
| s02 | state.state_id | "s02" | — | AF-STATE |
| s02-b | geometry.bounds_frame_ref | "frame" | — | AF-STATE |
| s02-b | geometry.bounds_max | [14,16,5] | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.bounds_min | [2,0,-7] | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.bounds_scope | "application" | — | AF-STATE |
| s02-b | geometry.bounds_subject_ref | "s02-app" | — | AF-STATE |
| s02-b | geometry.count_kind | "applied_static_model_faces_and_elements" | — | AF-STATE |
| s02-b | geometry.depth | 12 | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.element_count | 10 | count | AF-STATE |
| s02-b | geometry.face_count | 46 | count | AF-STATE |
| s02-b | geometry.height | 16 | declared_coordinate_unit | AF-STATE |
| s02-b | geometry.width | 12 | declared_coordinate_unit | AF-STATE |
| s02-e0 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e0 | geometry.element_id | "s02-e0" | — | AF-DELTA |
| s02-e0 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e0 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e0 | geometry.provider_element_index | 0 | — | AF-DELTA |
| s02-e0 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e0-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e0-b | geometry.bounds_max | [4,5,-5] | declared_coordinate_unit | AF-DELTA |
| s02-e0-b | geometry.bounds_min | [2,0,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e0-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e0-b | geometry.bounds_subject_ref | "s02-e0" | — | AF-DELTA |
| s02-e0-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e0-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e1 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e1 | geometry.element_id | "s02-e1" | — | AF-DELTA |
| s02-e1 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e1 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e1 | geometry.provider_element_index | 1 | — | AF-DELTA |
| s02-e1 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e1-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e1-b | geometry.bounds_max | [14,5,5] | declared_coordinate_unit | AF-DELTA |
| s02-e1-b | geometry.bounds_min | [12,0,3] | declared_coordinate_unit | AF-DELTA |
| s02-e1-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e1-b | geometry.bounds_subject_ref | "s02-e1" | — | AF-DELTA |
| s02-e1-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e1-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e2 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e2 | geometry.element_id | "s02-e2" | — | AF-DELTA |
| s02-e2 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e2 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e2 | geometry.provider_element_index | 2 | — | AF-DELTA |
| s02-e2 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e2-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e2-b | geometry.bounds_max | [14,5,-5] | declared_coordinate_unit | AF-DELTA |
| s02-e2-b | geometry.bounds_min | [12,0,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e2-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e2-b | geometry.bounds_subject_ref | "s02-e2" | — | AF-DELTA |
| s02-e2-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e2-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e3 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e3 | geometry.element_id | "s02-e3" | — | AF-DELTA |
| s02-e3 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e3 | geometry.local_size | [2,5,2] | declared_coordinate_unit | AF-DELTA |
| s02-e3 | geometry.provider_element_index | 3 | — | AF-DELTA |
| s02-e3 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e3-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e3-b | geometry.bounds_max | [4,5,5] | declared_coordinate_unit | AF-DELTA |
| s02-e3-b | geometry.bounds_min | [2,0,3] | declared_coordinate_unit | AF-DELTA |
| s02-e3-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e3-b | geometry.bounds_subject_ref | "s02-e3" | — | AF-DELTA |
| s02-e3-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e3-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e4 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e4 | geometry.element_id | "s02-e4" | — | AF-DELTA |
| s02-e4 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e4 | geometry.local_size | [12,2,12] | declared_coordinate_unit | AF-DELTA |
| s02-e4 | geometry.provider_element_index | 4 | — | AF-DELTA |
| s02-e4 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e4-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e4-b | geometry.bounds_max | [14,7,5] | declared_coordinate_unit | AF-DELTA |
| s02-e4-b | geometry.bounds_min | [2,5,-7] | declared_coordinate_unit | AF-DELTA |
| s02-e4-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e4-b | geometry.bounds_subject_ref | "s02-e4" | — | AF-DELTA |
| s02-e4-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e4-b | geometry.face_count | 6 | count | AF-DELTA |
| s02-e5 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e5 | geometry.element_id | "s02-e5" | — | AF-DELTA |
| s02-e5 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e5 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s02-e5 | geometry.provider_element_index | 5 | — | AF-DELTA |
| s02-e5 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e5-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e5-b | geometry.bounds_max | [13,4,4] | declared_coordinate_unit | AF-DELTA |
| s02-e5-b | geometry.bounds_min | [3,2,-6] | declared_coordinate_unit | AF-DELTA |
| s02-e5-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e5-b | geometry.bounds_subject_ref | "s02-e5" | — | AF-DELTA |
| s02-e5-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e5-b | geometry.face_count | 4 | count | AF-DELTA |
| s02-e6 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e6 | geometry.element_id | "s02-e6" | — | AF-DELTA |
| s02-e6 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e6 | geometry.local_size | [10,2,10] | declared_coordinate_unit | AF-DELTA |
| s02-e6 | geometry.provider_element_index | 6 | — | AF-DELTA |
| s02-e6 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e6-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e6-b | geometry.bounds_max | [13,4,4] | declared_coordinate_unit | AF-DELTA |
| s02-e6-b | geometry.bounds_min | [3,2,-6] | declared_coordinate_unit | AF-DELTA |
| s02-e6-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e6-b | geometry.bounds_subject_ref | "s02-e6" | — | AF-DELTA |
| s02-e6-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e6-b | geometry.face_count | 4 | count | AF-DELTA |
| s02-e7 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e7 | geometry.element_id | "s02-e7" | — | AF-DELTA |
| s02-e7 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e7 | geometry.local_size | [8,9,0] | declared_coordinate_unit | AF-DELTA |
| s02-e7 | geometry.provider_element_index | 7 | — | AF-DELTA |
| s02-e7 | geometry.zero_axes | ["z"] | — | AF-DELTA |
| s02-e7-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e7-b | geometry.bounds_max | [12,16,4] | declared_coordinate_unit | AF-DELTA |
| s02-e7-b | geometry.bounds_min | [4,7,4] | declared_coordinate_unit | AF-DELTA |
| s02-e7-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e7-b | geometry.bounds_subject_ref | "s02-e7" | — | AF-DELTA |
| s02-e7-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e7-b | geometry.face_count | 2 | count | AF-DELTA |
| s02-e8 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e8 | geometry.element_id | "s02-e8" | — | AF-DELTA |
| s02-e8 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e8 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s02-e8 | geometry.provider_element_index | 8 | — | AF-DELTA |
| s02-e8 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e8-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e8-b | geometry.bounds_max | [14,16,5] | declared_coordinate_unit | AF-DELTA |
| s02-e8-b | geometry.bounds_min | [12,7,3] | declared_coordinate_unit | AF-DELTA |
| s02-e8-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e8-b | geometry.bounds_subject_ref | "s02-e8" | — | AF-DELTA |
| s02-e8-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e8-b | geometry.face_count | 5 | count | AF-DELTA |
| s02-e9 | geometry.element_frame_ref | "frame" | — | AF-DELTA |
| s02-e9 | geometry.element_id | "s02-e9" | — | AF-DELTA |
| s02-e9 | geometry.element_owner_ref | "s02-app" | — | AF-DELTA |
| s02-e9 | geometry.local_size | [2,9,2] | declared_coordinate_unit | AF-DELTA |
| s02-e9 | geometry.provider_element_index | 9 | — | AF-DELTA |
| s02-e9 | geometry.zero_axes | [] | — | AF-DELTA |
| s02-e9-b | geometry.bounds_frame_ref | "frame" | — | AF-DELTA |
| s02-e9-b | geometry.bounds_max | [4,16,5] | declared_coordinate_unit | AF-DELTA |
| s02-e9-b | geometry.bounds_min | [2,7,3] | declared_coordinate_unit | AF-DELTA |
| s02-e9-b | geometry.bounds_scope | "transformed_element" | — | AF-DELTA |
| s02-e9-b | geometry.bounds_subject_ref | "s02-e9" | — | AF-DELTA |
| s02-e9-b | geometry.count_kind | "applied_static_model_faces" | — | AF-DELTA |
| s02-e9-b | geometry.face_count | 5 | count | AF-DELTA |
| seat | part.element_refs | ["s01-e4","s02-e4"] | — | AF-PARTS |
| seat | part.owner_ref | "af-chair" | — | AF-PARTS |
| seat | part.part_id | "seat" | — | AF-PARTS |
| seat | part.role | "좌판 후보" | — | AF-PARTS |
| seat | part.role_status | "INFERRED" | — | AF-PARTS |
| seat | part.semantic_evidence_ref | "AF-PARTS" | — | AF-PARTS |
| under-seat | part.element_refs | ["s01-e5","s02-e5","s01-e6","s02-e6"] | — | AF-PARTS |
| under-seat | part.owner_ref | "af-chair" | — | AF-PARTS |
| under-seat | part.part_id | "under-seat" | — | AF-PARTS |
| under-seat | part.role_status | "UNKNOWN" | — | AF-PARTS |
| under-seat | part.semantic_evidence_ref | "AF-PARTS" | — | AF-PARTS |
| uprights | part.element_refs | ["s01-e8","s02-e8","s01-e9","s02-e9"] | — | AF-PARTS |
| uprights | part.owner_ref | "af-chair" | — | AF-PARTS |
| uprights | part.part_id | "uprights" | — | AF-PARTS |
| uprights | part.role | "등받이 기둥 후보" | — | AF-PARTS |
| uprights | part.role_status | "INFERRED" | — | AF-PARTS |
| uprights | part.semantic_evidence_ref | "AF-PARTS" | — | AF-PARTS |

## 제작 기법 — 상태별 요소 이동
동일 형상의 조립 좌표를 이동
1. 부품과 기준 좌표 고정 — D04 후보 기준과 일치
2. 각 요소의 시작점과 끝점 Z에서 9 빼기 — D04 후보 기준과 일치
3. 로컬 UV·PNG와 배치 대조 — D04 후보 기준과 일치

## 근거 및 제한
- AF-DELTA: All 10 paired element min/max endpoints move by (0,0,-9); local sizes, face counts and dimensions match. There are 16 model units per block. (RECOMPUTED_FROM_REPORT_ROWS)
- AF-FACES: The historical face-diff report records no PNG ID, UV or RGBA fingerprint change across the 46 faces. The UV handoff confirms counts only. (HISTORICAL_STATIC)
- AF-PARTS: Indices 0–3 are leg candidates, 4 seat candidate, 7 back plane candidate, 8–9 uprights. Indices 5 and 6 share assembly bounds; their semantic roles and possible merge remain UNKNOWN. (GEOMETRY_INFERENCE)
- AF-STATE: S01 and S02 north/variant 1 select separate model/provider keys with a shared state-document digest. Each has 10 elements, 46 faces and spans 12×16×12 model units. (HISTORICAL_STATIC)
- AF-VERSION: Source 4.0.3 versus runtime 4.0.2 structure comparison is reported; tuck trigger and present-game behavior remain unverified. (HISTORICAL_RUNTIME_BOUNDARY)
- HC-CUSHION: S06/S07 match all 13 assembly boxes. Element 12 is 10×2×12. The comparison reports PNG IDs and RGBA changed on six faces of element 12 with unchanged UV. (HISTORICAL_STATIC_AND_RECOMPUTED_BOUNDS)
- STYLE-GUIDANCE: Separate placement anchor from visual bounds. Preserve identifiable parts and validate silhouette, scale and contacts before treating a visual comparison as transfer guidance. (DERIVED_PRACTICE)
- UV-RULE: Convert normalized UV into frame texels before division by local face edge length; account for UV rotation. Zero-thickness geometry and zero-UV-area are different classifications. (HISTORICAL_METHOD_AND_DERIVATION)
- V02-S13: V02 is one 16×8×16 element at Y=0–8. Macaw S13 is one 16×2×16 element at Y=14–16 while S12 adds a 4×14×4 support. (HISTORICAL_STATIC)
- VERSION-CONTEXT: V02/S12/S13 MC 1.21.11; S01/S02/S06/S07 MC 1.21.1; AF source 4.0.3; historical runtime AF 4.0.2, HC 4.0.3, Macaw 3.4.2. HC/Macaw static exact releases unconfirmed. (HISTORICAL_REPORT_CONTEXT)

## 미확인/누락
- 현재 대상의 실제 PNG·면별 UV·재질·설치·게임 동작과 사용자 검증을 확정하지 않는다.
- 세부 상태와 이유는 같은 이름의 JSON 페이지에 보존.
- appearance: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- limits: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- observations: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
- quality: No approved record for this section in the pilot; not N/A. No current editor/game/user test.
