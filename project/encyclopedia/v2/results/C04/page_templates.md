# 백과사전 고정 양식 후보 — C04
현재 상태: CANDIDATE_NOT_LOCKED. 실제 값 없는 공란은 의도적인 양식 자리이며 연구 결과가 아니다. 원문·근거와 권리를 확인한 자료로만 C05에서 채운다.

## 공통 양식 (COMMON-1)
- 페이지 ID: [stable ID]
- 유형/부: [page kind / chapter]
- 개정/범위: [revision / scope]
- 출처·버전·환경: [refs]
- 핵심 설명: [대상의 구체적인 구조·의미·제작 활용을 자체 설명; 링크만 나열 금지]
- 적용성/미확인: [필드/범위, 이유, 재개 조건]
- 주장별 근거: [claim ID, 정확한 출처 구간, 행위자, 버전·범위, 권리]
- 검증: [IDENTITY / STYLE / TECH / EDIT / GAME / USER 각각 상태 및 근거]
- 관련 항목: [typed links / 정확한 개정]

## 개별 양식
### common-environment — env, release, coordinate, format-guide
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 출처·원본 목록
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: release, asset, reference.

#### 환경·좌표계·형식
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: environment, coordinate, model.

#### 지원 범위와 예외
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: render, validation.

### catalog — vanilla, vanilla-variant, mod-furniture, mod-variant
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 대상·모델·상태·변형
[블록 ID, 모델 ID, 버전 및 변형을 분리. 각 개별 도감에 실제 값과 의미를 설명.]

정본 연결: furniture, assembly-member, model, state, state-application, reference.

#### 원본 관측 및 방향
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: observation.

#### 형상·치수·부품·접합
[외형 폭·깊이·높이 및 단위/좌표계, 부품별 역할·요소·접합을 표와 설명으로 제시.]

정본 연결: coordinate, element, bounds-count, part, connection.

#### 재질·텍스처·UV
[부품별 재질, 이미지·UV·밀도·패턴 연속성. 전체 면 원장은 연결하되 대표 실제 값과 의미를 페이지에 표시.]

정본 연결: material-concept, material-assignment, texture, texture-frame, atlas-region, face.

#### 이 가구의 제작 방법
[무슨 부품에 어떤 기법과 적용값을 사용했는지 자체 설명, 공통 절차는 독립 기법 링크.]

정본 연결: method-application, method, style-comparison.

#### 설치·기능·게임 적용
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: placement, function, state, state-application, environment.

#### 시각적 비교와 확인 한계
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: style-profile, style-comparison, render, performance, validation.

### type — type, subtype
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 유형과 하위 구조
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: knowledge, furniture.

#### 복수 사례와 구조·비율 비교
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: style-comparison, bounds-count, part, connection, material-assignment.

#### 유형별 제작 선택과 반례
[사례 간 차이·공통점·제작 선택 조건을 설명. 단일 사례는 보편 규칙 아님.]

정본 연결: knowledge, method, method-application.

### part — part-guide, connection-guide
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 공통 부품 의미·형상
[부품 개념과 실제 요소 인스턴스 구분. 해당 페이지의 공통 설명은 knowledge 정본.]

정본 연결: knowledge, part, element, bounds-count.

#### 접합·지지·재질
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: connection, material-assignment, placement.

#### 실제 가구별 적용 및 실패
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: method, method-application, style-comparison, validation.

### material — material-guide, texture-guide
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 재질의 특징과 표현
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: material-concept, knowledge.

#### 실제 색·결·대비·패턴·픽셀
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: material-assignment, texture, texture-frame, atlas-region.

#### UV·밀도·연속성
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: face, coordinate, bounds-count.

#### 제작 권장과 관측 비교
[관측된 재질/패턴과 권장 표현을 별도 주장으로 관리.]

정본 연결: style-comparison, method, method-application.

### method — method, method-category
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 원리·문제·적용 조건
[기법 ID/명칭/원리/전제/조건/제한. 범용 수치 강제 금지. method-category는 분류 설명과 사례만.]

정본 연결: method.

#### 실제 제작 단계·좌표·변수·코드
[기법 정본의 단계 및 파라미터 직접 설명; 실제 코드·좌표가 없으면 UNKNOWN. 분류 페이지는 기법별 링크와 차이를 설명.]

정본 연결: method, coordinate, element, face, reference.

#### 변형·대체·실패 사례
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: method, knowledge, style-comparison, validation.

#### 실제 가구/부품별 적용
[기법 정본과 적용 대상의 정확한 개정 연결. 역조회 가능.]

정본 연결: method-application, furniture, part.

### style — style, comparison
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 스타일 프로필 및 비교 조건
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: style-profile, style-comparison, observation, environment.

#### 형상·비율·재질·복잡도 비교
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: bounds-count, material-assignment, face, performance.

#### 모드별 차이·선호·반례
[관측/추론/사용자 취향을 분리. 공통 기준의 일반화 근거 명시.]

정본 연결: knowledge, method, style-comparison, validation, approval-event.

### game — game-guide
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 설치·방향·회전·상태
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: placement, coordinate, state, state-application.

#### 기능·충돌·사용 조건
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: function, placement, environment.

#### 실제 적용 증거 및 한계
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: observation, render, validation.

### case — case
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 문제·관찰·원인 가설
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: knowledge, observation, claim.

#### 변경 전후 및 보호 범위
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: revision, part, bounds-count, face, material-assignment.

#### 수정 방법·결과·반례
[문제-원인-수정-결과 자체 설명. 원인 가설과 확인된 원인 분리, 승인 축·개정·범위 보존.]

정본 연결: method-application, method, validation, approval-event.

### quality — qa-guide, test-record
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 시험 범위·기준·환경·fixture
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: validation, environment.

#### 실제 결과·렌더·성능
[해당 범위의 정본 값/근거를 표시하고 모르는 값은 상태와 이유를 명시]

정본 연결: validation, render, performance, observation.

#### 실패·보류·예외 및 재개
[수행하지 않은 시험은 미실행; 역사 검증과 현재 재실행 구분.]

정본 연결: claim, validation, revision.

### search — index
공통 양식 사용. 아래 각 섹션은 해당 레코드의 실제 값/설명 또는 근거 있는 미확인 처분을 표시한다.
#### 검색 기준·정본 개정·권리
[검색용 파생 데이터. 독립 지식 입력 금지. 검색 결과는 접근 허용 정본과 근거로 연결.]

정본 연결: index.

## 레코드 입력 양식
각 슬롯은 {field_id, applicability, research_state, value_status, value, claim_refs, reason, resume_condition, source_presence, review_state}. 세부 구조와 조건은 templates.json. 미확인 수치를 임의로 입력하지 않는다.
### release — 배포별 출처 식별
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| source.release_id | id | [ ] | [ ] |
| source.target_id | text | [ ] | [ ] |
| source.source_kind | enum_open | [ ] | [ ] |
| source.source_version | text | [ ] | [ ] |
| source.minecraft_version | text | [ ] | [ ] |
| source.loader | text | [ ] | [ ] |
| source.release_pin | digest_ref | [ ] | [ ] |

### asset — 원본 occurrence
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| source.asset_id | id | [ ] | [ ] |
| source.resource_id | text | [ ] | [ ] |
| source.source_path | safe_ref | [ ] | [ ] |
| source.asset_kind | enum_open | [ ] | [ ] |
| source.content_digest | digest_ref | [ ] | [ ] |
| source.byte_count | integer | [ ] | [ ] |
| source.access_status | enum_open | [ ] | [ ] |
| source.rights_ref | ref | [ ] | [ ] |
| source.occurrence_context | text | [ ] | [ ] |

### claim — 필드 또는 설명 구절별 근거
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| evidence.claim_id | id | [ ] | [ ] |
| evidence.subject_field_ref | ref | [ ] | [ ] |
| evidence.evidence_kind | enum | [ ] | [ ] |
| evidence.evidence_refs | ref_list | [ ] | [ ] |
| evidence.actor | text | [ ] | [ ] |
| evidence.observed_at | datetime | [ ] | [ ] |
| evidence.applicable_scope | text | [ ] | [ ] |
| evidence.method_ref | ref | [ ] | [ ] |
| evidence.certainty | enum_open | [ ] | [ ] |
| evidence.historical_status | text | [ ] | [ ] |
| evidence.missing_reason | text | [ ] | [ ] |
| evidence.resume_condition | text | [ ] | [ ] |
| evidence.value_status | enum | [ ] | [ ] |

### rights — 자료·행위·목적지별 권리
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| evidence.rights_id | id | [ ] | [ ] |
| evidence.allowed_action | enum_open | [ ] | [ ] |
| evidence.destination_scope | text | [ ] | [ ] |
| evidence.rights_status | enum | [ ] | [ ] |
| evidence.rights_basis | ref_list | [ ] | [ ] |

### environment — 환경 프로필
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| environment.environment_id | id | [ ] | [ ] |
| environment.purpose | enum | [ ] | [ ] |
| environment.game_edition | text | [ ] | [ ] |
| environment.game_version | text | [ ] | [ ] |
| environment.mod_release_refs | ref_list | [ ] | [ ] |
| environment.loader_version | text | [ ] | [ ] |
| environment.resource_configuration | structured | [ ] | [ ] |
| environment.tool_versions | structured | [ ] | [ ] |
| environment.environment_pin | digest_ref | [ ] | [ ] |

### model — 출처별 모델 선언/형식
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| format.model_id | id | [ ] | [ ] |
| format.asset_ref | ref | [ ] | [ ] |
| format.model_format | text | [ ] | [ ] |
| format.format_version | text | [ ] | [ ] |
| format.parent_edge_ref | ref | [ ] | [ ] |
| format.geometry_provider_ref | ref | [ ] | [ ] |
| format.geometry_kind | enum_open | [ ] | [ ] |
| format.declared_element_count | integer | [ ] | [ ] |
| format.resolved_element_count | integer | [ ] | [ ] |
| format.display_transforms | structured | [ ] | [ ] |
| format.rotation_support | structured | [ ] | [ ] |
| format.codec_profile_ref | ref | [ ] | [ ] |
| format.special_renderer_ref | ref | [ ] | [ ] |

### observation — 대상·시점별 관측
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| observation.observation_id | id | [ ] | [ ] |
| observation.subject_ref | ref | [ ] | [ ] |
| observation.view_kind | enum_open | [ ] | [ ] |
| observation.view_status | enum | [ ] | [ ] |
| observation.source_image_ref | ref | [ ] | [ ] |
| observation.projection | text | [ ] | [ ] |
| observation.camera_frame | structured | [ ] | [ ] |
| observation.scale_basis | structured | [ ] | [ ] |
| observation.occlusion | structured | [ ] | [ ] |
| observation.map_context | structured | [ ] | [ ] |

### furniture — 가구/변형
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| assembly.furniture_id | id | [ ] | [ ] |
| assembly.candidate_ref | ref | [ ] | [ ] |
| assembly.variant_id | id | [ ] | [ ] |
| assembly.base_furniture_ref | ref | [ ] | [ ] |
| assembly.category_ref | ref | [ ] | [ ] |
| assembly.association_status | enum | [ ] | [ ] |
| assembly.assembly_frame_ref | ref | [ ] | [ ] |

### assembly-member — 조립 구성원
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| assembly.member_ref | ref | [ ] | [ ] |
| assembly.member_offset | vector3 | [ ] | [ ] |
| assembly.member_role | text | [ ] | [ ] |
| assembly.member_owner_ref | ref | [ ] | [ ] |

### coordinate — 좌표계
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| geometry.frame_id | id | [ ] | [ ] |
| geometry.axis_convention | structured | [ ] | [ ] |
| geometry.unit_scale | structured | [ ] | [ ] |
| geometry.frame_origin | vector3 | [ ] | [ ] |

### element — 모델 요소/인스턴스
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| geometry.element_id | id | [ ] | [ ] |
| geometry.provider_element_index | integer | [ ] | [ ] |
| geometry.raw_from | vector3 | [ ] | [ ] |
| geometry.raw_to | vector3 | [ ] | [ ] |
| geometry.rotation_origin | vector3 | [ ] | [ ] |
| geometry.rotation_raw | structured | [ ] | [ ] |
| geometry.transform_ref | ref | [ ] | [ ] |
| geometry.local_size | vector3 | [ ] | [ ] |
| geometry.zero_axes | axis_list | [ ] | [ ] |
| geometry.element_owner_ref | ref | [ ] | [ ] |
| geometry.element_frame_ref | ref | [ ] | [ ] |

### bounds-count — 대상·좌표계·집계 종류별 측정
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| geometry.bounds_min | vector3 | [ ] | [ ] |
| geometry.bounds_max | vector3 | [ ] | [ ] |
| geometry.bounds_scope | enum | [ ] | [ ] |
| geometry.bounds_frame_ref | ref | [ ] | [ ] |
| geometry.width | number | [ ] | [ ] |
| geometry.depth | number | [ ] | [ ] |
| geometry.height | number | [ ] | [ ] |
| geometry.face_count | integer | [ ] | [ ] |
| geometry.element_count | integer | [ ] | [ ] |
| geometry.count_kind | text | [ ] | [ ] |
| geometry.bounds_subject_ref | ref | [ ] | [ ] |

### part — 개별 가구 부품
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| part.part_id | id | [ ] | [ ] |
| part.owner_ref | ref | [ ] | [ ] |
| part.role | enum_open | [ ] | [ ] |
| part.role_status | enum | [ ] | [ ] |
| part.element_refs | ref_list | [ ] | [ ] |
| part.material_assignment_refs | ref_list | [ ] | [ ] |
| part.symmetry_group | ref | [ ] | [ ] |
| part.protected_scope | structured | [ ] | [ ] |
| part.semantic_evidence_ref | ref | [ ] | [ ] |

### connection — 접합·지지 관계
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| connection.connection_id | id | [ ] | [ ] |
| connection.from_part_ref | ref | [ ] | [ ] |
| connection.to_subject_ref | ref | [ ] | [ ] |
| connection.relation_kind | enum_open | [ ] | [ ] |
| connection.contact_geometry | structured | [ ] | [ ] |
| connection.frame_ref | ref | [ ] | [ ] |
| connection.gap_distance | number | [ ] | [ ] |
| connection.intent_status | enum | [ ] | [ ] |
| connection.tolerance_ref | ref | [ ] | [ ] |
| connection.connection_evidence_ref | ref | [ ] | [ ] |

### material-concept — 공통 재질 개념
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| material.material_id | id | [ ] | [ ] |
| material.material_family | enum_open | [ ] | [ ] |

### material-assignment — 부품/면별 실제 재질 적용
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| material.assignment_id | id | [ ] | [ ] |
| material.subject_ref | ref | [ ] | [ ] |
| material.assignment_status | enum | [ ] | [ ] |
| material.texture_refs | ref_list | [ ] | [ ] |
| material.palette | structured | [ ] | [ ] |
| material.contrast | structured | [ ] | [ ] |
| material.pattern_kind | enum_open | [ ] | [ ] |
| material.pattern_direction | structured | [ ] | [ ] |
| material.pattern_scale | structured | [ ] | [ ] |
| material.surface_treatment | text | [ ] | [ ] |
| material.alpha_mode | enum_open | [ ] | [ ] |

### texture — 원본 이미지
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| texture.texture_id | id | [ ] | [ ] |
| texture.asset_ref | ref | [ ] | [ ] |
| texture.decoded_width | integer | [ ] | [ ] |
| texture.decoded_height | integer | [ ] | [ ] |
| texture.decode_status | enum_open | [ ] | [ ] |
| texture.declared_dimensions | vector2 | [ ] | [ ] |
| texture.alpha_counts | structured | [ ] | [ ] |
| texture.sidecar_ref | ref | [ ] | [ ] |
| texture.fallback_status | enum_open | [ ] | [ ] |

### texture-frame — 텍스처·프레임
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| texture.frame_index | integer | [ ] | [ ] |
| texture.frame_rect | rect2 | [ ] | [ ] |
| texture.frame_timing | structured | [ ] | [ ] |
| texture.frame_texture_ref | ref | [ ] | [ ] |

### atlas-region — 텍스처/프레임의 atlas occurrence
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| texture.atlas_ref | ref | [ ] | [ ] |
| texture.atlas_kind | enum_open | [ ] | [ ] |
| texture.atlas_dimensions | vector2 | [ ] | [ ] |
| texture.atlas_region | rect2 | [ ] | [ ] |

### face — 정적/특수 모델의 면·프레임별 매핑
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| uv.face_id | id | [ ] | [ ] |
| uv.element_ref | ref | [ ] | [ ] |
| uv.face_direction | text | [ ] | [ ] |
| uv.texture_edge_ref | ref | [ ] | [ ] |
| uv.uv_declared | structured | [ ] | [ ] |
| uv.uv_origin_kind | enum | [ ] | [ ] |
| uv.uv_resolved | structured | [ ] | [ ] |
| uv.uv_space | structured | [ ] | [ ] |
| uv.uv_rotation | number | [ ] | [ ] |
| uv.cullface | text | [ ] | [ ] |
| uv.tint_index | integer | [ ] | [ ] |
| uv.surface_dimensions | structured | [ ] | [ ] |
| uv.sample_pixel_region | structured | [ ] | [ ] |
| uv.region_kind | enum_open | [ ] | [ ] |
| uv.uvlock_application_ref | ref | [ ] | [ ] |
| uv.density_axes | structured | [ ] | [ ] |
| uv.density_status | enum_open | [ ] | [ ] |
| uv.pattern_continuity | structured | [ ] | [ ] |
| uv.face_owner_ref | ref | [ ] | [ ] |

### reference — 참조 해석 edge
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| reference.edge_id | id | [ ] | [ ] |
| reference.from_ref | ref | [ ] | [ ] |
| reference.edge_kind | enum_open | [ ] | [ ] |
| reference.literal_target | text | [ ] | [ ] |
| reference.resolved_target_ref | ref | [ ] | [ ] |
| reference.provider_ref | ref | [ ] | [ ] |
| reference.resolution_context | structured | [ ] | [ ] |
| reference.resolution_status | enum_open | [ ] | [ ] |
| reference.resolution_chain | ref_list | [ ] | [ ] |

### state — 버전별 상태
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| state.state_id | id | [ ] | [ ] |
| state.state_asset_ref | ref | [ ] | [ ] |
| state.block_id | text | [ ] | [ ] |
| state.properties | structured | [ ] | [ ] |
| state.registered_state_status | enum_open | [ ] | [ ] |

### state-application — 상태 규칙·선택지·적용 인스턴스
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| state.rule_kind | enum_open | [ ] | [ ] |
| state.condition_raw | structured | [ ] | [ ] |
| state.rule_index | integer | [ ] | [ ] |
| state.option_index | integer | [ ] | [ ] |
| state.application_id | id | [ ] | [ ] |
| state.model_edge_ref | ref | [ ] | [ ] |
| state.weight | integer | [ ] | [ ] |
| state.state_rotation | structured | [ ] | [ ] |
| state.uvlock_declared | boolean | [ ] | [ ] |
| state.applied_transform_ref | ref | [ ] | [ ] |
| state.application_state_ref | ref | [ ] | [ ] |

### placement — 환경·문맥별 설치 정보
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| placement.placement_id | id | [ ] | [ ] |
| placement.subject_ref | ref | [ ] | [ ] |
| placement.frame_ref | ref | [ ] | [ ] |
| placement.anchor | vector3 | [ ] | [ ] |
| placement.pivot | vector3 | [ ] | [ ] |
| placement.front_vector | vector3 | [ ] | [ ] |
| placement.occupied_cells | vector3_list | [ ] | [ ] |
| placement.bounds_ref | ref | [ ] | [ ] |
| placement.support_faces | structured | [ ] | [ ] |
| placement.placement_transform_ref | ref | [ ] | [ ] |
| placement.collision_boxes | box_list | [ ] | [ ] |
| placement.selection_boxes | box_list | [ ] | [ ] |
| placement.world_context | structured | [ ] | [ ] |
| placement.shape_measure_refs | ref_list | [ ] | [ ] |

### function — 대상 기능별 선언/동작
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| function.function_id | id | [ ] | [ ] |
| function.subject_ref | ref | [ ] | [ ] |
| function.function_kind | enum_open | [ ] | [ ] |
| function.applicability | enum | [ ] | [ ] |
| function.declared_parameters | structured | [ ] | [ ] |
| function.intended_behavior | text | [ ] | [ ] |
| function.interaction_anchor | vector3 | [ ] | [ ] |
| function.pose_ref | ref | [ ] | [ ] |
| function.state_transition_refs | ref_list | [ ] | [ ] |
| function.observed_behavior | structured | [ ] | [ ] |
| function.runtime_environment_ref | ref | [ ] | [ ] |
| function.support_status | enum_open | [ ] | [ ] |

### method — 기법 개정
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| method.method_id | id | [ ] | [ ] |
| method.title | text | [ ] | [ ] |
| method.category_refs | ref_list | [ ] | [ ] |
| method.principle | text | [ ] | [ ] |
| method.steps | ordered_steps | [ ] | [ ] |
| method.prerequisites | condition_list | [ ] | [ ] |
| method.parameters | parameter_list | [ ] | [ ] |
| method.applicability | condition_list | [ ] | [ ] |
| method.limitations | condition_list | [ ] | [ ] |
| method.counterexample_refs | ref_list | [ ] | [ ] |
| method.alternative_refs | ref_list | [ ] | [ ] |
| method.source_case_refs | ref_list | [ ] | [ ] |
| method.implementation_refs | ref_list | [ ] | [ ] |
| method.validation_refs | ref_list | [ ] | [ ] |
| method.knowledge_status | enum | [ ] | [ ] |

### method-application — 대상별 기법 사용
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| method.application_id | id | [ ] | [ ] |
| method.subject_ref | ref | [ ] | [ ] |
| method.application_method_ref | ref | [ ] | [ ] |
| method.application_parameters | structured | [ ] | [ ] |
| method.application_result_refs | ref_list | [ ] | [ ] |
| method.tradeoff | text | [ ] | [ ] |

### style-profile — 스타일 프로필
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| style.profile_id | id | [ ] | [ ] |
| style.profile_kind | enum_open | [ ] | [ ] |
| style.profile_scope | text | [ ] | [ ] |
| style.profile_source_refs | ref_list | [ ] | [ ] |

### style-comparison — 대조 사례
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| style.comparison_id | id | [ ] | [ ] |
| style.subject_refs | ref_list | [ ] | [ ] |
| style.comparison_basis | structured | [ ] | [ ] |
| style.ratio_metrics | metric_list | [ ] | [ ] |
| style.symmetry_observation | structured | [ ] | [ ] |
| style.silhouette_notes | text | [ ] | [ ] |
| style.detail_strategy | text | [ ] | [ ] |
| style.appearance_refs | ref_list | [ ] | [ ] |
| style.complexity_refs | ref_list | [ ] | [ ] |
| style.comparison_findings | text | [ ] | [ ] |
| style.scope_limits | condition_list | [ ] | [ ] |
| style.counterexample_refs | ref_list | [ ] | [ ] |
| style.judgment_refs | ref_list | [ ] | [ ] |

### render — 실제 렌더 실행/슬롯
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| render.render_id | id | [ ] | [ ] |
| render.subject_ref | ref | [ ] | [ ] |
| render.environment_ref | ref | [ ] | [ ] |
| render.observation_ref | ref | [ ] | [ ] |
| render.render_settings | structured | [ ] | [ ] |
| render.render_path | enum_open | [ ] | [ ] |
| render.input_pins | ref_list | [ ] | [ ] |
| render.output_asset_refs | ref_list | [ ] | [ ] |
| render.generation_status | enum | [ ] | [ ] |
| render.accuracy_validation_refs | ref_list | [ ] | [ ] |
| render.failure_reason | text | [ ] | [ ] |
| render.scope_limit | text | [ ] | [ ] |

### validation — 평가축·실행·범위별 검증
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| validation.validation_id | id | [ ] | [ ] |
| validation.subject_ref | ref | [ ] | [ ] |
| validation.axis | enum | [ ] | [ ] |
| validation.test_kind | enum_open | [ ] | [ ] |
| validation.scope_ref | ref | [ ] | [ ] |
| validation.environment_ref | ref | [ ] | [ ] |
| validation.criterion | text | [ ] | [ ] |
| validation.fixture_refs | ref_list | [ ] | [ ] |
| validation.expected | typed_value | [ ] | [ ] |
| validation.tolerance | typed_value | [ ] | [ ] |
| validation.oracle_ref | ref | [ ] | [ ] |
| validation.actual | typed_value | [ ] | [ ] |
| validation.execution_ref | ref | [ ] | [ ] |
| validation.executed | boolean | [ ] | [ ] |
| validation.verdict | enum | [ ] | [ ] |
| validation.verifier | text | [ ] | [ ] |
| validation.reason | text | [ ] | [ ] |
| validation.resume_condition | text | [ ] | [ ] |
| validation.evidence_refs | ref_list | [ ] | [ ] |
| validation.scope_total | integer | [ ] | [ ] |
| validation.attempted | integer | [ ] | [ ] |
| validation.passed | integer | [ ] | [ ] |
| validation.disposition_counts | structured | [ ] | [ ] |
| validation.scope_ids_ref | ref | [ ] | [ ] |

### revision — 불변 개정
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| revision.revision_id | id | [ ] | [ ] |
| revision.subject_ref | ref | [ ] | [ ] |
| revision.parent_revision_refs | ref_list | [ ] | [ ] |
| revision.artifact_refs | ref_list | [ ] | [ ] |
| revision.change_scope | text | [ ] | [ ] |
| revision.protected_part_refs | ref_list | [ ] | [ ] |
| revision.representative_ref | ref | [ ] | [ ] |
| revision.promotion_state | enum | [ ] | [ ] |
| revision.supersedes_claim_refs | ref_list | [ ] | [ ] |

### approval-event — 개정·축·범위별 승인 이벤트
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| revision.approval_event_id | id | [ ] | [ ] |
| revision.approval_scope | text | [ ] | [ ] |
| revision.approval_validation_ref | ref | [ ] | [ ] |
| revision.feedback_ref | ref | [ ] | [ ] |

### performance — 실제 측정 장면
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| performance.performance_id | id | [ ] | [ ] |
| performance.subject_ref | ref | [ ] | [ ] |
| performance.environment_ref | ref | [ ] | [ ] |
| performance.complexity_refs | ref_list | [ ] | [ ] |
| performance.scenario | structured | [ ] | [ ] |
| performance.metric_values | metric_list | [ ] | [ ] |
| performance.comparison_ref | ref | [ ] | [ ] |
| performance.validation_ref | ref | [ ] | [ ] |
| performance.tradeoff_ref | ref | [ ] | [ ] |

### knowledge — 주제별 통합 설명
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| synthesis.knowledge_id | id | [ ] | [ ] |
| synthesis.topic_ref | ref | [ ] | [ ] |
| synthesis.summary | text | [ ] | [ ] |
| synthesis.claim_refs | ref_list | [ ] | [ ] |
| synthesis.decision_refs | ref_list | [ ] | [ ] |
| synthesis.application_guidance | text | [ ] | [ ] |
| synthesis.case_refs | ref_list | [ ] | [ ] |
| synthesis.comparison | text | [ ] | [ ] |
| synthesis.applicability | condition_list | [ ] | [ ] |
| synthesis.limitations | condition_list | [ ] | [ ] |
| synthesis.conflict_refs | ref_list | [ ] | [ ] |
| synthesis.related_method_refs | ref_list | [ ] | [ ] |
| synthesis.related_knowledge_refs | ref_list | [ ] | [ ] |
| synthesis.open_questions | condition_list | [ ] | [ ] |
| synthesis.synthesis_status | enum | [ ] | [ ] |

### index — 정본에서 파생된 색인
레코드 ID / 대상 / 범위 / 개정: [ ]
| 필드 | 유형 | 값 | 근거/미확인 |
|---|---|---|---|
| search.entry_id | id | [ ] | [ ] |
| search.canonical_ref | ref | [ ] | [ ] |
| search.title | text | [ ] | [ ] |
| search.keywords | text_list | [ ] | [ ] |
| search.decision_refs | ref_list | [ ] | [ ] |
| search.facet_refs | ref_list | [ ] | [ ] |
| search.snippet | text | [ ] | [ ] |
| search.index_revision_ref | ref | [ ] | [ ] |
| search.visibility_scope | text | [ ] | [ ] |
