# C01 — 백과사전 필드 카탈로그 1

판정 PASS: 기초 필드 논리 설계 및 기존 자료 표본 대응. 16개 그룹, 214개 논리 필드. 실제 DB 테이블 수/컬럼 수 또는 지식 확보율이 아니다. C02 통합, C04 양식, C05 대표 페이지 검증 후 설계 확정.

## 설계 원칙
- C01 logical catalog, candidate until C05; no SQL DDL or DB mutation
- Stable namespaced record IDs; source content digest separate from occurrence/release/context. Each group has a grain; repeated/list fields are logical, not mandatory JSON columns.
- id/ref stable string; digest_ref algorithm+digest+kind; number finite numeric, integer exact integer; structured typed concept expanded in C02/E01; vectors explicit axis/order/unit, rect2 includes origin and boundary convention, box_list contains frame-linked min/max. enum_open retains original literal and mapped code.
- Identity and applicability metadata required for a record. Unknown physical values remain null plus claim status/reason; N/A requires positive applicability rationale. 0, false, empty observed list, omitted source field and unknown are distinct. Never synthesize values to satisfy required field.
- Every asserted value or explanation links to evidence claim and scope; historical report values separate from independently checked raw evidence. Rights assessed by asset/use/destination; non-public locators not exported. Claims with conflicting evidence coexist pending comparison.
- Raw geometry, texture, UV and state values stored once at appropriate grain. Derived dimensions, density and counts retain method/scope. Semantic parts link elements; placement links bounds; reference graph owns resolution; C02 owns style, technique, evaluation and revision not duplicate raw data.
- C02 completes judgment-field trace and detailed types/conditions; C04 templates and C05 real representative pages/queries determine lock. E01 chooses physical schema and reuse. Actual measurements, rights, target environment and tool/game access remain unverified where absent.

## 필드 목록
### 출처·원본 식별 (source, 16개)
기록 단위: 원본 대상/배포/파일 occurrence 및 내용 식별; 환경과 별도

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| source.release_id | id | 출처 배포의 고유 ID | required_key | — |
| source.target_id | text | 게임·모드·원본 대상 ID | required | — |
| source.source_kind | enum_open | vanilla/mod/PZ/report 등 | required | — |
| source.source_version | text | 대상 자체 버전 | nullable | — |
| source.minecraft_version | text | 해당 배포의 MC 버전 | nullable | — |
| source.loader | text | 실제 배포 로더 | nullable | — |
| source.release_pin | digest_ref | 배포·커밋 고정 식별 | nullable | — |
| source.asset_id | id | 버전별 원본 occurrence ID | required_key | — |
| source.resource_id | text | namespaced 원본 리소스 식별 | nullable | — |
| source.source_path | safe_ref | 배포 내부 상대 경로/안전한 참조 | nullable | — |
| source.asset_kind | enum_open | model/state/texture/sidecar/report 등 | required | — |
| source.content_digest | digest_ref | 실제 바이트 또는 provider digest; 종류 구분 | nullable | — |
| source.byte_count | integer | 원본 길이; 0과 null 구분 | nonnegative_nullable | byte |
| source.access_status | enum_open | 메타데이터/원본 열람/복원 가능 상태 | required | — |
| source.rights_ref | ref | 사용 행위 및 저장 목적지별 권리 판정 참조 | required_ref | — |
| source.occurrence_context | text | 같은 바이트의 별도 버전/경로/용도 | nullable | — |

### 공통 근거·권리·미확인 (evidence, 18개)
기록 단위: 개별 주장/값 및 권리 판단; 모든 그룹에 연결

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| evidence.claim_id | id | 개별 값 또는 설명의 주장 ID | required_key | — |
| evidence.subject_field_ref | ref | 대상 레코드·필드 또는 설명 구절 참조 | required_ref | — |
| evidence.evidence_kind | enum | SOURCE/CALCULATED/OBSERVED/INFERRED/UNKNOWN/NOT_APPLICABLE | required | — |
| evidence.evidence_refs | ref_list | 근거 파일·구간·행·상태·검사 결과 | required_if_known | — |
| evidence.actor | text | 관찰/계산/추론을 한 주체 | nullable | — |
| evidence.observed_at | datetime | 근거 관찰 시점 | nullable | — |
| evidence.applicable_scope | text | 버전·환경·부품·조건 범위 | required | — |
| evidence.method_ref | ref | 계산/관찰 절차·코드·설정 | required_if_calculated_or_observed | — |
| evidence.certainty | enum_open | 확정/추정/미확인 및 근거 | required | — |
| evidence.historical_status | text | 과거 판정 원문 및 범위 | nullable | — |
| evidence.rights_id | id | 권리 판정 레코드 ID | required_key_for_rights | — |
| evidence.allowed_action | enum_open | 읽기/분석/이관/공개 등 행위 | required_for_rights | — |
| evidence.destination_scope | text | 허용 목적지 및 자료 종류 | required_for_rights | — |
| evidence.rights_status | enum | ALLOWED/DENIED/UNKNOWN/NOT_APPLICABLE | required_for_rights | — |
| evidence.rights_basis | ref_list | 권리 근거 및 적용 범위 | required_if_allowed_or_denied | — |
| evidence.missing_reason | text | 미확인·미적용의 구체적 이유 | required_if_unknown_or_na | — |
| evidence.resume_condition | text | 해당 값/범위 확인 재개 조건 | required_if_hold | — |
| evidence.value_status | enum | KNOWN/UNKNOWN/NOT_APPLICABLE | required | — |

### 실행·대상 환경 (environment, 9개)
기록 단위: 목표 환경 또는 실제 실행 환경 프로필; 출처 배포와 구분

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| environment.environment_id | id | 환경 프로필 ID | required_key | — |
| environment.purpose | enum | source_analysis/target_production/actual_test | required | — |
| environment.game_edition | text | Java 등 실제 에디션 | nullable | — |
| environment.game_version | text | 해당 환경 게임 버전 | nullable | — |
| environment.mod_release_refs | ref_list | 실제로 적용된 모드 배포 | nullable | — |
| environment.loader_version | text | 로더와 버전 | nullable | — |
| environment.resource_configuration | structured | 리소스팩/설정/우선순위 | nullable | — |
| environment.tool_versions | structured | Blockbench/renderer/codec/runtime 등 실제 버전 | nullable | — |
| environment.environment_pin | digest_ref | 실행 환경/설정 고정값 | nullable | — |

### 모델 기본 구조·형식 (format, 13개)
기록 단위: 모델 선언과 실제 해석·출력 형식

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| format.model_id | id | 버전별 모델 식별 | required_key | — |
| format.asset_ref | ref | 원본 모델 occurrence | required_ref | — |
| format.model_format | text | Java block/item, free, special 등 | nullable | — |
| format.format_version | text | 명시된 포맷 버전 | nullable | — |
| format.parent_edge_ref | ref | 부모 연결; reference가 정본 | nullable | — |
| format.geometry_provider_ref | ref | 실제 요소 공급 모델 | nullable | — |
| format.geometry_kind | enum_open | static JSON/baked/special/dynamic/unknown | required | — |
| format.declared_element_count | integer | 원본 선언 요소 수 | nonnegative_nullable | count |
| format.resolved_element_count | integer | 상속 해석 요소 수 | nonnegative_nullable | count |
| format.display_transforms | structured | 원본 display 변환 및 문맥 | nullable | — |
| format.rotation_support | structured | 환경별 허용 표현/제약, 근거 참조 | nullable | — |
| format.codec_profile_ref | ref | 실제 출력 환경·코덱 프로필 | nullable | — |
| format.special_renderer_ref | ref | 전용 렌더 경로/모델 레이어 | nullable | — |

### 원본 관측·방향 (observation, 10개)
기록 단위: 관측 이미지/맵 위치/방향 사례별

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| observation.observation_id | id | 관측 기록 ID | required_key | — |
| observation.subject_ref | ref | 타일/가구/부품/모델/상태 대상 | required_ref | — |
| observation.view_kind | enum_open | front/back/side/top/bottom/isometric 등 | required | — |
| observation.view_status | enum | CONFIRMED/INFERRED/UNKNOWN | required | — |
| observation.source_image_ref | ref | 이미지/캡처의 권리 확인된 참조 | nullable | — |
| observation.projection | text | 등각/직교/원근/미확인 | nullable | — |
| observation.camera_frame | structured | 카메라 방향·위치·투영·크롭 | nullable | — |
| observation.scale_basis | structured | 배율·단위·비교 기준 | nullable | — |
| observation.occlusion | structured | 가림·관측 불가 범위 | nullable | — |
| observation.map_context | structured | 맵 ID·층·좌표·레이어·sprite_grid_pos | nullable | — |

### 대상·변형·타일 조립 (assembly, 10개)
기록 단위: 가구 후보/조합/변형, 단일 모델과 다대다 관계

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| assembly.furniture_id | id | 가구/블록 지식 대상 ID | required_key | — |
| assembly.candidate_ref | ref | 기존 PZ 후보 식별 참조 | nullable | — |
| assembly.variant_id | id | 색/형태/기능 변형 ID | nullable | — |
| assembly.base_furniture_ref | ref | 공통 기본형 참조 | nullable | — |
| assembly.category_ref | ref | 가구 유형 분류 참조 | nullable | — |
| assembly.member_ref | ref | 구성 타일/모델/상태 참조 | required_for_member | — |
| assembly.member_offset | vector3 | 조립 원점 기준 구성원의 위치 | nullable | declared_coordinate_unit |
| assembly.member_role | text | 머리/발치/좌우/부분 등 | nullable | — |
| assembly.association_status | enum | CONFIRMED/INFERRED/UNKNOWN | required | — |
| assembly.assembly_frame_ref | ref | 조립 좌표계 정의 | required_if_coordinates_known | — |

### 좌표·형상·계산 치수 (geometry, 23개)
기록 단위: 모델/요소/상태 적용/조립 수준별; frame 필수

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| geometry.frame_id | id | 좌표계 ID | required_key | — |
| geometry.axis_convention | structured | 축·양의 방향·handedness | required_for_frame | — |
| geometry.unit_scale | structured | 모델 단위와 블록/월드 단위 관계 | required_for_frame | — |
| geometry.frame_origin | vector3 | 원점 정의 | required_for_frame | — |
| geometry.element_id | id | 모델 제공 요소/인스턴스 식별 | required_key | — |
| geometry.provider_element_index | integer | 원본 요소 index | nonnegative_nullable | — |
| geometry.raw_from | vector3 | 원본 from; 정렬·수정하지 않음 | nullable | source_model_unit |
| geometry.raw_to | vector3 | 원본 to; 역방향도 보존 | nullable | source_model_unit |
| geometry.rotation_origin | vector3 | 요소 회전 중심 | nullable | source_model_unit |
| geometry.rotation_raw | structured | 원본 축/각도/다축/rescale 표현 | nullable | — |
| geometry.transform_ref | ref | 적용 변환 및 계산 방법 | nullable | — |
| geometry.local_size | vector3 | 회전 이전 축별 치수 | nullable | declared_coordinate_unit |
| geometry.zero_axes | axis_list | 영두께 축; 결손으로 오인 금지 | nullable | — |
| geometry.bounds_min | vector3 | 계산/관측 AABB 최소 좌표 | nullable | declared_coordinate_unit |
| geometry.bounds_max | vector3 | 계산/관측 AABB 최대 좌표 | nullable | declared_coordinate_unit |
| geometry.bounds_scope | enum | local_element/transformed_element/model/application/assembly/runtime | required_if_bounds_known | — |
| geometry.bounds_frame_ref | ref | bounds의 좌표계 | required_if_bounds_known | — |
| geometry.width | number | 정면 기준 폭 | nullable | declared_coordinate_unit |
| geometry.depth | number | 정면 기준 깊이 | nullable | declared_coordinate_unit |
| geometry.height | number | 수직 높이 | nullable | declared_coordinate_unit |
| geometry.face_count | integer | 해당 scope의 face/quad 수; 종류 명시 | nonnegative_nullable | count |
| geometry.element_count | integer | 해당 계산 scope의 요소 수 | nonnegative_nullable | count |
| geometry.count_kind | text | declared/resolved/applied/baked/renderer 등 집계 정의 | required_if_count_known | — |

### 부품 의미·재질 연결 (part, 9개)
기록 단위: 가구 내 부품 의미 및 실제 요소 참조

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| part.part_id | id | 부품 ID | required_key | — |
| part.owner_ref | ref | 소속 가구/변형/모델 | required_ref | — |
| part.role | enum_open | 좌판/등받이/다리 등 확장 가능 의미 | nullable | — |
| part.role_status | enum | CONFIRMED/INFERRED/UNKNOWN | required | — |
| part.element_refs | ref_list | 부품을 구성하는 요소/면 참조 | nullable | — |
| part.material_assignment_refs | ref_list | 부품 재질 연결 | nullable | — |
| part.symmetry_group | ref | 대칭/반복 그룹 | nullable | — |
| part.protected_scope | structured | 수정 금지 대상·승인된 범위 | nullable | — |
| part.semantic_evidence_ref | ref | 의미 해석 근거 주장 | required_if_role_known | — |

### 연결·지지·접합 (connection, 10개)
기록 단위: 두 부품 또는 부품-지지면 사이 관계

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| connection.connection_id | id | 관계 ID | required_key | — |
| connection.from_part_ref | ref | 출발 부품 | required_ref | — |
| connection.to_subject_ref | ref | 연결 부품 또는 바닥/벽/기준면 | required_ref | — |
| connection.relation_kind | enum_open | contact/support/overlap/gap/attachment 등 | required | — |
| connection.contact_geometry | structured | 접점·면·방향·단면 범위 | nullable | — |
| connection.frame_ref | ref | 접점 좌표계 | required_if_coordinates_known | — |
| connection.gap_distance | number | 관찰/계산된 틈 | nullable | declared_coordinate_unit |
| connection.intent_status | enum | INTENTIONAL/UNINTENTIONAL/UNKNOWN | required | — |
| connection.tolerance_ref | ref | 해당 시험에 사전 고정한 오차 조건 | nullable | — |
| connection.connection_evidence_ref | ref | 계산·관찰·추론 근거 | required_if_known | — |

### 재질·색·표면 표현 (material, 13개)
기록 단위: 재질 개념과 부품/면에 대한 적용 레코드

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| material.material_id | id | 재질 개념 ID | required_key | — |
| material.material_family | enum_open | 목재/금속/천/유리 등 | nullable | — |
| material.assignment_id | id | 실제 재질 적용 ID | required_key | — |
| material.subject_ref | ref | 부품 또는 면 | required_ref | — |
| material.assignment_status | enum | CONFIRMED/INFERRED/UNKNOWN | required | — |
| material.texture_refs | ref_list | 실제 텍스처/프레임 참조 | nullable | — |
| material.palette | structured | 색상 집계/기준 색과 색공간/알파 조건 | nullable | — |
| material.contrast | structured | 대비 값·계산 정의·표본 영역 | nullable | — |
| material.pattern_kind | enum_open | 결/직조/얼룩 등 | nullable | — |
| material.pattern_direction | structured | 무늬 방향과 기준면 | nullable | — |
| material.pattern_scale | structured | 무늬 반복/덩어리의 크기와 단위 | nullable | — |
| material.surface_treatment | text | 도장/마모/광택 등 확인된 표현 | nullable | — |
| material.alpha_mode | enum_open | opaque/cutout/blend/unknown 등 | nullable | — |

### PNG·프레임·atlas (texture, 16개)
기록 단위: 원본 이미지, 애니메이션 프레임, 런타임 atlas 영역별

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| texture.texture_id | id | 텍스처 레코드 ID | required_key | — |
| texture.asset_ref | ref | 원본 이미지 occurrence | required_ref | — |
| texture.decoded_width | integer | 실제 decode PNG 폭 | positive_nullable | px |
| texture.decoded_height | integer | 실제 decode PNG 높이 | positive_nullable | px |
| texture.decode_status | enum_open | 정상/실패/미시도 등 | required | — |
| texture.declared_dimensions | vector2 | 선언된 크기; decode와 독립 | nullable | px |
| texture.alpha_counts | structured | 0/부분/완전 불투명 픽셀 집계·분모 | nullable | count |
| texture.sidecar_ref | ref | 애니메이션 선언/메타데이터 | nullable | — |
| texture.frame_index | integer | 실제 또는 선언 프레임 ID | nonnegative_nullable | — |
| texture.frame_rect | rect2 | 원본 내 프레임 사각형 | nullable | px |
| texture.frame_timing | structured | 시간/순서/보간·단위 | nullable | — |
| texture.atlas_ref | ref | 실제 관측 atlas 또는 제작용 atlas | nullable | — |
| texture.atlas_kind | enum_open | project_atlas/runtime_atlas/source_sheet | nullable | — |
| texture.atlas_dimensions | vector2 | 해당 atlas 이미지 크기 | nullable | px |
| texture.atlas_region | rect2 | 해당 텍스처 atlas 영역 | nullable | px |
| texture.fallback_status | enum_open | resolved/missing/fallback/unknown | required | — |

### 면·UV·표면 밀도 (uv, 18개)
기록 단위: 선언 면 및 해석된 면 인스턴스/프레임별

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| uv.face_id | id | 면 인스턴스 ID | required_key | — |
| uv.element_ref | ref | 해당 요소 인스턴스 | nullable | — |
| uv.face_direction | text | 원본 면 방향 또는 실제 normal 참조 | nullable | — |
| uv.texture_edge_ref | ref | 텍스처 별칭/해석 참조 edge | nullable | — |
| uv.uv_declared | structured | 원본 UV 값; 생략도 명시 | nullable | declared_uv_unit |
| uv.uv_origin_kind | enum | EXPLICIT/DEFAULT/INHERITED/UNKNOWN | required | — |
| uv.uv_resolved | structured | 해석된 사각형/정점 UV | nullable | declared_uv_unit |
| uv.uv_space | structured | 원점·축·canvas 크기·정규화 여부 | required_if_uv_known | — |
| uv.uv_rotation | number | 면별 선언/해석 회전과 단계 명시 | nullable | degree |
| uv.cullface | text | 선언 cullface; 관측 가림과 별개 | nullable | — |
| uv.tint_index | integer | 선언 tint index; -1 보존 | nullable | — |
| uv.surface_dimensions | structured | 대응 표면 두 축 길이 또는 메쉬 측정법 | nullable | declared_coordinate_unit |
| uv.sample_pixel_region | structured | 실제 PNG/프레임상의 점·선·사각형·부분 영역 | nullable | px |
| uv.region_kind | enum_open | rect/line/point/partial/outside/unresolved | required | — |
| uv.uvlock_application_ref | ref | 실제 상태 적용/변환 참조; 선언 자체와 별도 | nullable | — |
| uv.density_axes | structured | 표면별 U/V 텍셀 밀도와 계산 분모 | nullable | texel_per_declared_surface_unit |
| uv.density_status | enum_open | measured/degenerate/unresolved/unknown | required | — |
| uv.pattern_continuity | structured | 인접 부품/면·패턴 위상·방향의 비교 결과 | nullable | — |

### 참조 및 해석 그래프 (reference, 9개)
기록 단위: 원본 occurrence 사이의 선언 edge 및 해석 결과

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| reference.edge_id | id | 참조 edge ID | required_key | — |
| reference.from_ref | ref | 참조 출발 자산/모델/면/상태 | required_ref | — |
| reference.edge_kind | enum_open | parent/texture_alias/model_application/sidecar 등 | required | — |
| reference.literal_target | text | 원본 참조 문자열 | nullable | — |
| reference.resolved_target_ref | ref | 해석된 실제 대상 occurrence | nullable | — |
| reference.provider_ref | ref | 상속/별칭의 실제 제공자 | nullable | — |
| reference.resolution_context | structured | namespace·버전·리소스 우선순위 | nullable | — |
| reference.resolution_status | enum_open | resolved/missing/cycle/fallback/unknown | required | — |
| reference.resolution_chain | ref_list | 순서가 있는 해석 경로 | nullable | — |

### 블록상태·모델 적용 (state, 15개)
기록 단위: 상태 정의/규칙/옵션 및 실제 상태별 적용 인스턴스

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| state.state_id | id | 상태 정의 또는 적용 상태 ID | required_key | — |
| state.state_asset_ref | ref | blockstate 원본 occurrence | nullable | — |
| state.block_id | text | namespaced 블록 ID | required | — |
| state.properties | structured | 상태 속성 및 값; 연결 상태 포함 | nullable | — |
| state.rule_kind | enum_open | variants/multipart/special 등 | nullable | — |
| state.condition_raw | structured | 원본 조건식 | nullable | — |
| state.rule_index | integer | 선언 규칙 index | nonnegative_nullable | — |
| state.option_index | integer | 선언 선택지 index | nonnegative_nullable | — |
| state.application_id | id | 상태별 모델 적용 인스턴스 ID | required_key | — |
| state.model_edge_ref | ref | 모델 참조 edge | nullable | — |
| state.weight | integer | 선언 weight, 생략 여부 보존 | positive_nullable | — |
| state.state_rotation | structured | 선언 x/y 등 상태 회전 | nullable | — |
| state.uvlock_declared | boolean | 선언 UV lock; 생략과 false 분리 | nullable | — |
| state.applied_transform_ref | ref | 실제 적용된 변환 | nullable | — |
| state.registered_state_status | enum_open | 등록/미등록/미확인; 선언과 별개 | required | — |

### 설치·점유·충돌·선택 (placement, 13개)
기록 단위: 설치 대상/상태/환경/문맥별 공간 정보

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| placement.placement_id | id | 설치 사양/관측 ID | required_key | — |
| placement.subject_ref | ref | 가구·블록상태·조립 대상 | required_ref | — |
| placement.frame_ref | ref | 설치/월드 좌표계 | required_if_coordinates_known | — |
| placement.anchor | vector3 | 설치 기준점 | nullable | declared_coordinate_unit |
| placement.pivot | vector3 | 가구/설치 회전 중심; 요소 pivot과 별도 | nullable | declared_coordinate_unit |
| placement.front_vector | vector3 | 정면 방향 벡터 | nullable | — |
| placement.occupied_cells | vector3_list | 실제/계획 점유 격자 셀 | nullable | block_cell |
| placement.bounds_ref | ref | 외형 bounds는 geometry에서 참조 | nullable | — |
| placement.support_faces | structured | 바닥·벽·천장 지지 위치 및 법선 | nullable | — |
| placement.placement_transform_ref | ref | 모델에서 설치 좌표로 변환 | nullable | — |
| placement.collision_boxes | box_list | 충돌 형상; 관측 문맥 별도 | nullable | declared_coordinate_unit |
| placement.selection_boxes | box_list | 선택 형상; 충돌과 별도 | nullable | declared_coordinate_unit |
| placement.world_context | structured | 이웃 상태·위치·뷰·환경 참조 | nullable | — |

### 게임 기능·실제 동작 (function, 12개)
기록 단위: 기능별 적용성/원본 선언/실제 런타임 관측

| 필드 | 유형 | 의미 | 조건 | 단위 |
|---|---|---|---|---|
| function.function_id | id | 기능 기록 ID | required_key | — |
| function.subject_ref | ref | 대상 가구/상태/변형 | required_ref | — |
| function.function_kind | enum_open | seat/storage/open/light/animation/interaction 등 | required | — |
| function.applicability | enum | APPLICABLE/NOT_APPLICABLE/UNKNOWN | required | — |
| function.declared_parameters | structured | 원본 명시 속성·단위 | nullable | — |
| function.intended_behavior | text | 목표 제작 기능; 실제 동작과 구분 | nullable | — |
| function.interaction_anchor | vector3 | 착석/상호작용 위치 | nullable | declared_coordinate_unit |
| function.pose_ref | ref | 실제 확인된 플레이어 포즈/환경 | nullable | — |
| function.state_transition_refs | ref_list | 기능 상태 변환 참조 | nullable | — |
| function.observed_behavior | structured | 실제 관측값/단위/환경; 판정은 C02 검증 레코드 | nullable | — |
| function.runtime_environment_ref | ref | 실제 게임 환경 | required_if_observed | — |
| function.support_status | enum_open | 지원/미지원/미확인 | required | — |

## 기존 14영역 대응
| 영역 | C01 | C02 후속 |
|---|---|---|
| 1. 연구 대상·버전·출처 | source, evidence, environment | — |
| 2. 원본 파일 색인 | source, evidence, observation, reference | — |
| 3. 모델 기본 구조 | environment, format, assembly, geometry, reference, state | — |
| 4. 3D 요소·형상 | assembly, geometry, part, connection, uv, placement | — |
| 5. 면별 UV | texture, uv, reference | — |
| 6. 텍스처·픽셀 스타일 | material, texture, uv | — |
| 7. 블록상태 | environment, assembly, reference, state, placement, function | — |
| 8. 참조 그래프 | format, texture, uv, reference, state | — |
| 9. 오프라인 렌더링 | environment, observation, function | render, validation |
| 10. 가구 종류·부품 의미 | observation, assembly, part, connection, material, placement, function | — |
| 11. 형태·비율·스타일 | observation, geometry, connection, material | style, method |
| 12. 제작 기법 | — | method |
| 13. 검증·예외·완료 | evidence | validation, revision |
| 14. AI 지식 검색 | — | search |

## 실제 기존 자료 표본의 적용
- **S01 V02 oak_slab bottom, Minecraft 1.21.11**: bbox 0|0|0|16|8|16; span 1|0.5|1; one element, six faces; provider slab.json; local_size 16|8|16. Historical derived CSV values only; raw from/to, exact source frame orientation, actual runtime bounds and rights not inferred; sample references illustrative, not real FK rows.
- **S02 V03 oak_fence / S01 AF oak_chair**: V03 has separate rule 0 post and rule 1 side applications; S01 handoff has 46 static faces and uvlock 0. Rule indices refer to V03; face count and uvlock 0 to S01 only. No combined case record; do not copy count to fence or claim observed UV lock.
- **S03 UV coverage closure exceptions**: 6,343 unsupported original-pixel faces: 6,202 slots unresolved, 139 PNG missing, 2 no overlap; zero-area support includes point/line. Aggregate and categories from report; no per-face value inferred or automatic zero-area FAIL.
- **S04 vanilla white bed north V11**: Regular block JSON element count 0; special renderer 6 cuboids/36 quads; size 1×0.5625×2 blocks (width×height×depth); PNG 64×64. Report says 0 for general JSON model path; whether declared/resolved not established in sample, retain reported 0 with scope rather than set declared count. PNG dimensions reported, not decoded now. Runtime history not rerun.
- **S05 Macaw drawer and AF lamp**: Drawer render width 1.00625 vs collision width 0.875 blocks; lamp observed block light 0→3/8/13 at fixed observation location. Separate drawer and lamp records; only collision width reported, exact box coordinates unavailable. Light observation position is in WORLD_READBACK; no inference of light source level from observed light.
- **S06 existing schema v4 catalog code / initial DDL**: release_key and (release_key,source_path) keys; distinct pin algorithm/digest; nullable byte_count; historical catalog schema upgrades to v4. Existing code/initial DDL read only. E01 determines exact reuse and migration; no existing DB opened or altered.

## C02 후속
- render: 실제 렌더·정확성·카메라/결과 검증 레코드; 관측 좌표계/캡처 참조는 C01
- style: 형태/비율 비교 및 스타일 종합; 원시 치수/색은 C01
- method: 재사용 제작 기법·조건·반례·단계
- validation: 검증 실행·기대/관측/판정·분모; C01 근거 envelope와 구분
- revision: 개정·대표본·승인/거절 이력
- performance: 실측 성능·비교 조건; 요소 수는 geometry
- search: 검색 색인과 통합 설명 요구; C03/C04 이후 구조화
B03 18개 판단의 그룹 대응은 모두 기록하였으나 개별 입력-필드 완전성은 C02에서 검사한다. 출처 pin·상세 구조·예시 매핑은 field_catalog_1.json. 원본 보존, 권리/미확인 유지. 다음 C02.
