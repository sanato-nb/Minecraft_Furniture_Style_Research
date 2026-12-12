# C02 — 제작 기법·스타일·품질·종합 지식 필드
판정 PASS (논리 설계 및 추적표 자체 검사). C01 214개 + 관계 보완 8개 + C02 신규 120개 = 342개 논리 필드, 24그룹. 물리 SQL 컬럼 수 또는 지식 확보량 아님. C05 전 후보 설계.

## 제작 방식 사전
기법의 category_refs는 다대다 확장 가능한 분류 참조. 새 기법은 기존 분류 선택 없이 CANDIDATE 등록 가능; 유사 기법 중복 검토 후 분류/동의어 등록, 실제 원리/단계/조건/근거를 작성. 카테고리가 없는 것은 연구 차단 사유 아님.
방법 항목은 원리·순서·파라미터·조건·한계·반례·근거·대체 기법과 실제 적용 사례를 설명한다. 가구/부품은 method의 정확한 개정에 다대다 연결하며 공통 설명을 반복하지 않는다. 분류 없는 신규 기법의 가상 fixture는 설계 검토용, 실제 발견이나 DB 시험 아님.

## 추가 정보 그룹
### 제작 기법과 적용 사례 (method, 21개)
기록 단위: 독립 기법의 개정 및 개별 적용 사례; 다대다
- `method.method_id` (id, required_key): 기법의 안정 ID
- `method.title` (text, required): 구체적인 제작 기법 명칭
- `method.category_refs` (ref_list, nullable): 확장 가능한 분류·동의어 참조
- `method.principle` (text, required): 작동 원리와 해결하는 제작 문제
- `method.steps` (ordered_steps, required): 순서·입력·실행·기대 산출·주의점
- `method.prerequisites` (condition_list, required): 적용 전 필요한 형태·환경·지원
- `method.parameters` (parameter_list, nullable): 의미·단위·근거·범위·미확인 상태
- `method.applicability` (condition_list, required): 대상별 적용 가능 조건
- `method.limitations` (condition_list, required): 한계·부적합 조건
- `method.counterexample_refs` (ref_list, nullable): 반례와 거절 사례; 미확인도 기록
- `method.alternative_refs` (ref_list, nullable): 대체 기법 및 관계
- `method.source_case_refs` (ref_list, required_if_supported): 기법의 실제 사용 근거 사례
- `method.implementation_refs` (ref_list, nullable): 권리 확인된 코드/모델/실행 경로
- `method.validation_refs` (ref_list, nullable): 기법 주장별 검증 근거
- `method.knowledge_status` (enum, required): CANDIDATE/BOUNDED/REVIEWED/REJECTED/HOLD; 범위별
- `method.application_id` (id, required_key_for_application): 특정 대상의 기법 적용 기록
- `method.subject_ref` (ref, required_for_application): 가구·부품·표면·상태 적용 대상
- `method.application_method_ref` (ref, required_for_application): 기법의 정확한 개정 참조
- `method.application_parameters` (structured, nullable): 실제 적용 파라미터 및 근거
- `method.application_result_refs` (ref_list, nullable): 적용된 형상·UV·상태·관측·실패 결과
- `method.tradeoff` (text, nullable): 선택 이유와 외형/호환/복잡도 손익

### 형태·비율·스타일 비교 (style, 17개)
기록 단위: 공통/개별 모드 프로필 및 비교 단위
- `style.profile_id` (id, required_key): 스타일 프로필 ID
- `style.profile_kind` (enum_open, required): 공통 기반/바닐라/모드/특정 시안
- `style.profile_scope` (text, required): 버전·가구 유형·대상 환경 범위
- `style.profile_source_refs` (ref_list, required_if_supported): 대조 사례·원본 및 검증 참조
- `style.comparison_id` (id, required_key): 비교 사례 ID
- `style.subject_refs` (ref_list, required): 비교하는 가구·상태·부품 참조
- `style.comparison_basis` (structured, required): 공통 좌표·배율·카메라·조명·조건
- `style.ratio_metrics` (metric_list, nullable): 비율과 분자/분모 정의·기준 단위
- `style.symmetry_observation` (structured, nullable): 대칭 축·반복·비대칭의 근거
- `style.silhouette_notes` (text, nullable): 실루엣·비례·가독성 관찰
- `style.detail_strategy` (text, nullable): 단순화·디테일 및 형상/표면 분담 설명
- `style.appearance_refs` (ref_list, nullable): 재질/UV/패턴/색상 원시 필드 참조
- `style.complexity_refs` (ref_list, nullable): 요소·면·텍스처·성능의 실제 기록
- `style.comparison_findings` (text, required): 공통점·차이와 선택 이유
- `style.scope_limits` (condition_list, required): 적용 범위·차이·반례·한계
- `style.counterexample_refs` (ref_list, nullable): 반례·거절된 표현
- `style.judgment_refs` (ref_list, nullable): 독립 STYLE/IDENTITY/USER 판정 참조

### 렌더링 실행 및 정확성 (render, 12개)
기록 단위: 입력 상태/카메라/환경별 실제 실행 및 산출
- `render.render_id` (id, required_key): 렌더 실행/슬롯 ID
- `render.subject_ref` (ref, required_ref): 모델·상태·조립 및 개정 참조
- `render.environment_ref` (ref, required_ref): renderer/backend 및 실제 환경 프로필
- `render.observation_ref` (ref, required_if_observed): 카메라/투영/배율/출력 관측
- `render.render_settings` (structured, nullable): 조명·tint·alpha·필터·프레임·해상도
- `render.render_path` (enum_open, required): static/special/runtime/unsupported 등
- `render.input_pins` (ref_list, required_for_execution): 정확한 입력 및 config pin
- `render.output_asset_refs` (ref_list, nullable): 출력 이미지/로그의 안전한 참조·해시
- `render.generation_status` (enum, required): 생성 시도/성공/실패/미지원/미실행
- `render.accuracy_validation_refs` (ref_list, nullable): 독립 oracle·정확성 시험 결과 참조
- `render.failure_reason` (text, required_if_unresolved): 실패·미지원·보류 원인
- `render.scope_limit` (text, required): 지원 범위와 미검증 범위

### 품질 검증·실패·예외 (validation, 24개)
기록 단위: 개별 검증 주장/시험/범위별 판정; 렌더 생성과 분리
- `validation.validation_id` (id, required_key): 검증 레코드 ID
- `validation.subject_ref` (ref, required_ref): 판정 대상의 정확한 개정·범위
- `validation.axis` (enum, required): IDENTITY/STYLE/TECH/EDIT/GAME/USER
- `validation.test_kind` (enum_open, required): 정적/계산/시각/실행/독립 oracle/사용자 등
- `validation.scope_ref` (ref, required_ref): 잠긴 검증 범위 및 분모 참조
- `validation.environment_ref` (ref, nullable): 실행 환경 및 버전
- `validation.criterion` (text, required): 사전 정의 완료 조건
- `validation.fixture_refs` (ref_list, required_for_execution): 사전 고정 fixture·입력 pin
- `validation.expected` (typed_value, required_for_execution): 사전 고정 예상값
- `validation.tolerance` (typed_value, required_if_applicable): 사전 고정 허용범위; 근거 별도
- `validation.oracle_ref` (ref, nullable): 독립 비교 근거/검사 방법
- `validation.actual` (typed_value, required_if_executed): 실제 관측/측정 결과
- `validation.execution_ref` (ref, required_if_executed): 명령·코드/config·환경·exit·로그 pin
- `validation.executed` (boolean, required): 실제 해당 시험 수행 여부
- `validation.verdict` (enum, required): NOT_STARTED/PASS/PARTIAL/HOLD/FAIL/N/A
- `validation.verifier` (text, nullable): 실제 검증 행위자/독립성
- `validation.reason` (text, required_if_not_pass): 실패·부분·비적용 및 미수행 근거
- `validation.resume_condition` (text, required_if_unresolved): 재검증 조건과 영향 범위
- `validation.evidence_refs` (ref_list, required_if_claimed): 근거 claim 참조; evidence가 정본
- `validation.scope_total` (integer, nonnegative_nullable): 잠긴 전체 대상 수
- `validation.attempted` (integer, nonnegative_nullable): 실제 시도 수
- `validation.passed` (integer, nonnegative_nullable): 필수 기준 통과 수
- `validation.disposition_counts` (structured, nullable): 서로 배타적인 상태별 개수와 미시도/제외 정의
- `validation.scope_ids_ref` (ref, required_if_counts_known): 분모 구성 ID 및 각 처분 원장

### 개정·대표본·사용자 승인 (revision, 13개)
기록 단위: 불변 개정 및 대상/축별 승인 이벤트
- `revision.revision_id` (id, required_key): 개정 ID
- `revision.subject_ref` (ref, required_ref): 가구/기법/지식 항목 ID
- `revision.parent_revision_refs` (ref_list, nullable): 이전 개정·병합 이력
- `revision.artifact_refs` (ref_list, required_if_artifacts_exist): 같은 개정의 모델·PNG·비교표·원장 pin
- `revision.change_scope` (text, required): 변경 이유·대상·유지 범위
- `revision.protected_part_refs` (ref_list, nullable): 보호할 부품/승인 범위; part에서 참조
- `revision.representative_ref` (ref, nullable): 현재 대표 개정의 참조; 이력 보존
- `revision.promotion_state` (enum, required): CANDIDATE/CURRENT/SUPERSEDED/HOLD
- `revision.approval_event_id` (id, required_key_for_approval): 사용자 또는 지정 검수 승인 이벤트
- `revision.approval_scope` (text, required_for_approval): 개정·부위·평가축·허용된 행위
- `revision.approval_validation_ref` (ref, required_for_approval): 실제 USER/기타 판정 참조
- `revision.feedback_ref` (ref, nullable): 실제 승인/거절 메모·표시 참조
- `revision.supersedes_claim_refs` (ref_list, nullable): 정정된 주장 및 기존 이력

### 복잡도 및 실제 성능 (performance, 9개)
기록 단위: 환경·배치 조건별 실측; 구조 수치 참조
- `performance.performance_id` (id, required_key): 성능 시험 ID
- `performance.subject_ref` (ref, required_ref): 대상 개정·모델/장면
- `performance.environment_ref` (ref, required_ref): 실제 하드웨어·게임·설정 프로필
- `performance.complexity_refs` (ref_list, nullable): geometry/source/texture의 요소·면·크기 참조
- `performance.scenario` (structured, required): 배치 수·거리·시야·장면/시간·대조군
- `performance.metric_values` (metric_list, nullable): FPS/프레임타임/메모리 등 실제 측정 및 단위
- `performance.comparison_ref` (ref, nullable): 동일 조건의 최적화 전후 비교
- `performance.validation_ref` (ref, nullable): 실제 시험 판정·실행 증거
- `performance.tradeoff_ref` (ref, nullable): 형상 손실/기법 비교 지식 참조

### 주제별 종합 지식 (synthesis, 15개)
기록 단위: 개별 가구·유형·부품·재질·기법을 이해할 수 있는 정본 설명
- `synthesis.knowledge_id` (id, required_key): 정본 지식 항목 ID
- `synthesis.topic_ref` (ref, required_ref): 주제/가구/부품/재질/기법 참조
- `synthesis.summary` (text, required): 원본 보고서를 열지 않아도 이해 가능한 설명
- `synthesis.claim_refs` (ref_list, required_if_supported): 구체적 설명·수치·판단의 근거 주장
- `synthesis.decision_refs` (ref_list, required): 해결하는 B03 제작 판단
- `synthesis.application_guidance` (text, required): 실제 제작에서 어떻게 선택하고 사용하는지
- `synthesis.case_refs` (ref_list, nullable): 구체적 관련 사례 및 서로 다른 자료
- `synthesis.comparison` (text, required_if_multiple_cases): 같은 점·다른 점과 비교 근거
- `synthesis.applicability` (condition_list, required): 적용 범위·환경·조건
- `synthesis.limitations` (condition_list, required): 한계·예외·반례·미검증 범위
- `synthesis.conflict_refs` (ref_list, nullable): 충돌 주장·해결/미해결 근거
- `synthesis.related_method_refs` (ref_list, nullable): 공통 기법 정본 참조; 절차 복사 금지
- `synthesis.related_knowledge_refs` (ref_list, nullable): 연관 정본 항목 참조
- `synthesis.open_questions` (condition_list, nullable): 미확인 이유 및 재개 조건
- `synthesis.synthesis_status` (enum, required): CANDIDATE/BOUNDED/REVIEWED/HOLD/REJECTED

### 검색 및 색인 (search, 9개)
기록 단위: 정본/개정으로부터 파생되는 검색 항목
- `search.entry_id` (id, required_key): 색인 레코드 ID
- `search.canonical_ref` (ref, required_ref): 정본 페이지/지식·정확한 개정
- `search.title` (text, derived): 표시 제목(정본으로부터 파생)
- `search.keywords` (text_list, derived): 유형·부품·재질·기법·동의어
- `search.decision_refs` (ref_list, derived): 제작 판단 ID
- `search.facet_refs` (ref_list, derived): 환경·구조·재질·범위·근거 상태 검색 참조
- `search.snippet` (text, derived): 정본에서 추출한 간략 설명
- `search.index_revision_ref` (ref, required_ref): 어느 정본 개정에서 생성됐는지
- `search.visibility_scope` (text, required): 권리 및 접근 범위에 맞는 결과만 노출

## 기존 필드의 관계 보완
- `geometry.element_owner_ref`: 요소의 모델/적용 인스턴스 소유자
- `geometry.element_frame_ref`: 요소 원본 좌표계 참조
- `geometry.bounds_subject_ref`: bounds의 실제 대상 및 인스턴스
- `state.application_state_ref`: 적용 인스턴스가 속한 상태/규칙
- `uv.face_owner_ref`: 정적 요소 또는 특수/메쉬 제공자 소유자
- `texture.frame_texture_ref`: 프레임/atlas occurrence의 소속 텍스처
- `placement.shape_measure_refs`: 충돌/선택 상자의 치수만 확인된 경우 별도 근거 주장 참조
- `assembly.member_owner_ref`: 구성원 소속 조립/가구 참조
C01 원본은 변경하지 않고 통합 시 위 overlay를 사용한다.

## 제작 판단별 입력 추적
### B03-J01
- 목표 게임/모드/로더 버전 → source.minecraft_version, source.source_version, source.loader, environment.game_version, environment.mod_release_refs, environment.loader_version
- 리소스/모델 형식, 렌더 방식 → format.model_format, format.format_version, format.geometry_kind, render.render_path, environment.resource_configuration
- Blockbench/codec 지원 및 버전별 근거 → format.codec_profile_ref, format.rotation_support, environment.tool_versions, validation.axis, validation.verdict, evidence.evidence_refs
검증 축: EDIT, GAME, TECH. 미확보: 목표 버전 미선정은 백과사전 필드 설계를 차단하지 않음; 해당 실제 제작/호환 판정 HOLD

### B03-J02
- 원본 타일/후보 ID와 버전 → source.asset_id, source.resource_id, source.source_version, assembly.candidate_ref, assembly.furniture_id, assembly.variant_id
- 관측 이미지/정면·후면·측면 및 가림 → observation.source_image_ref, observation.view_kind, observation.view_status, observation.occlusion
- 다중 타일 조립·좌표·층·방향 → assembly.member_ref, assembly.member_owner_ref, assembly.member_offset, observation.map_context, assembly.assembly_frame_ref, observation.view_status
- 출처·확신도 → source.release_pin, evidence.evidence_refs, evidence.certainty, evidence.value_status
검증 축: IDENTITY. 미확보: 확정 불가한 ID/방향만 UNKNOWN/HOLD; 확인된 관측은 보존

### B03-J03
- 부품 ID/역할/재질 → part.part_id, part.role, part.role_status, part.material_assignment_refs, material.assignment_status, material.material_family
- 원본에서 확인한 구조 및 추정 → part.element_refs, geometry.raw_from, geometry.raw_to, observation.subject_ref, evidence.evidence_kind
- 연결 관계와 보호 대상 → connection.from_part_ref, connection.to_subject_ref, connection.relation_kind, part.protected_scope
- 가구별 비교 사례 → style.subject_refs, style.comparison_findings, synthesis.case_refs
검증 축: IDENTITY, TECH, STYLE. 미확보: 미확인 부품 역할은 가설로 보존; 해당 재질/구조 확정 HOLD

### B03-J04
- 축/단위 → geometry.axis_convention, geometry.unit_scale, geometry.frame_id
- 폭·깊이·높이, 부품 치수 → geometry.width, geometry.depth, geometry.height, geometry.local_size, part.element_refs, geometry.bounds_subject_ref
- 동일 축척의 유사 가구·플레이어 사례 → style.subject_refs, style.comparison_basis, style.ratio_metrics, observation.scale_basis
- 측정/계산/추정 구분 → evidence.evidence_kind, evidence.method_ref, evidence.certainty
검증 축: IDENTITY, STYLE, TECH. 미확보: 보이지 않는 치수는 null/추정 구분; 사례별 허용 범위 미확보 상태 유지

### B03-J05
- 설치 anchor/원점 → placement.anchor, placement.frame_ref, geometry.frame_origin
- 점유 칸과 모델 bounds → placement.occupied_cells, placement.bounds_ref, geometry.bounds_min, geometry.bounds_max
- pivot/정면 벡터/지지면 → placement.pivot, placement.front_vector, placement.support_faces
- 블록상태·게임 좌표 변환 → state.properties, state.applied_transform_ref, placement.placement_transform_ref, environment.game_version
검증 축: TECH, GAME. 미확보: 설치 변환/대상 환경 불명 시 게임 배치 HOLD; 형상 연구 독립

### B03-J06
- 부품 형상과 기능/실루엣 → part.role, part.element_refs, geometry.bounds_min, geometry.bounds_max, style.silhouette_notes, function.intended_behavior
- 사용 가능한 회전/요소/형식 → format.rotation_support, format.model_format, geometry.rotation_raw, geometry.element_id
- 비교할 기법의 절차·조건·반례 → method.steps, method.prerequisites, method.applicability, method.counterexample_refs, method.limitations
- 가구 크기와 스타일 사례 → geometry.width, geometry.depth, geometry.height, style.profile_scope, style.subject_refs, style.comparison_findings
검증 축: IDENTITY, STYLE, TECH, EDIT. 미확보: 근거 없는 기법은 후보; 필요한 회전/형식 지원 미확인 시 해당 적용 HOLD

### B03-J07
- 부품 연결/지지 그래프 → connection.from_part_ref, connection.to_subject_ref, connection.relation_kind
- 접점·접촉면·단면·회전 → connection.contact_geometry, geometry.rotation_raw, connection.frame_ref
- 의도적 틈·겹침 → connection.gap_distance, connection.intent_status, connection.relation_kind
- 원본 구조 및 사례별 허용오차 근거 → observation.subject_ref, evidence.evidence_refs, connection.tolerance_ref, validation.criterion, validation.tolerance
검증 축: IDENTITY, TECH, STYLE. 미확보: 의도 여부 미확인 틈은 UNKNOWN; 무조건 보강하거나 성공 승격 금지

### B03-J08
- 실루엣/깊이/구멍/빈 공간 → style.silhouette_notes, geometry.bounds_min, geometry.bounds_max, part.element_refs, observation.occlusion, synthesis.summary
- 재질의 표면 특징 → material.surface_treatment, material.pattern_kind, material.alpha_mode
- 형상/표면 비교 사례 및 복잡도 → style.detail_strategy, style.comparison_findings, style.complexity_refs, method.tradeoff
- 대상 기능 요구 → function.applicability, function.intended_behavior
검증 축: IDENTITY, STYLE, TECH. 미확보: 선택 근거 부족 시 비교 후보 유지; 단일 표현을 보편 규칙으로 확정 금지

### B03-J09
- 부품별 재질 → part.material_assignment_refs, material.subject_ref, material.material_family
- 원본 색상 근거/팔레트 → material.palette, observation.source_image_ref, evidence.evidence_refs
- 결·패턴 크기/방향·대비·alpha → material.pattern_scale, material.pattern_direction, material.contrast, material.alpha_mode
- 재질별 실제 비교 사례 및 보호 영역 → style.subject_refs, style.comparison_findings, part.protected_scope
검증 축: IDENTITY, STYLE, TECH. 미확보: 원본 색 미확인 또는 재질 추정은 가설로 기록, 해당 승인 미부여

### B03-J10
- 면별 UV/회전/참조 → uv.uv_declared, uv.uv_resolved, uv.uv_rotation, uv.texture_edge_ref, reference.resolved_target_ref
- 실제 디코딩된 PNG 크기와 atlas/UV 좌표계 → texture.decoded_width, texture.decoded_height, texture.decode_status, texture.atlas_dimensions, uv.uv_space
- 면 치수/단위 → uv.surface_dimensions, geometry.unit_scale
- 밀도·결 방향·패턴 위상 → uv.density_axes, uv.density_status, material.pattern_direction, uv.pattern_continuity, material.pattern_scale
검증 축: TECH, STYLE, EDIT. 미확보: 실제 PNG/UV 미확보 시 수치 null; 이전 메타데이터 숫자로 대체 금지

### B03-J11
- 바닐라·개별 모드 사례와 스타일 범위 → style.profile_kind, style.profile_scope, style.profile_source_refs
- 실루엣·비율·단순화·패턴·재질 비교 → style.silhouette_notes, style.ratio_metrics, style.detail_strategy, style.appearance_refs, style.comparison_findings, method.tradeoff
- 동일 축척/카메라와 승인·거절 사례 → observation.camera_frame, observation.scale_basis, style.comparison_basis, revision.feedback_ref, revision.approval_validation_ref, style.counterexample_refs
검증 축: IDENTITY, STYLE, USER. 미확보: 실제 대조 근거/사용자 응답 없음은 각각 UNKNOWN/미검수; 기술 PASS와 무관

### B03-J12
- 편집 프로젝트/출력/텍스처 pin → revision.artifact_refs, source.content_digest, source.asset_kind, format.asset_ref, texture.asset_ref
- 지원 환경·codec·rotation/참조 → environment.tool_versions, format.codec_profile_ref, format.rotation_support, reference.resolution_status
- 시험 fixture/예상값·허용오차/실제 로그 → validation.fixture_refs, validation.expected, validation.tolerance, validation.actual, validation.execution_ref
검증 축: TECH, EDIT. 미확보: 파일/환경 미접근 또는 미실행은 해당 시험 HOLD, 문서 검토 PASS와 구별

### B03-J13
- 후보/기본 모델/변형/개정/대표 ID → assembly.candidate_ref, assembly.base_furniture_ref, assembly.variant_id, revision.revision_id, revision.representative_ref
- 변경 범위·보호 대상 → revision.change_scope, part.protected_scope, revision.protected_part_refs
- 파일·비교표·원장 pin → revision.artifact_refs, source.content_digest
- 승인/거절 대상·시점·검증자 → revision.approval_scope, revision.approval_validation_ref, validation.verifier, evidence.observed_at, revision.feedback_ref
검증 축: TECH, USER, IDENTITY, STYLE, EDIT, GAME. 미확보: 미승인 상태를 유지; 응답 부재를 승인으로 간주 금지

### B03-J14
- 목표 게임·리소스/모드/개정 → environment.game_version, environment.mod_release_refs, environment.resource_configuration, revision.revision_id
- 블록상태·배치/방향/변환 → state.properties, placement.anchor, placement.front_vector, placement.placement_transform_ref
- 실제 실행 환경과 비교 기준 → validation.environment_ref, validation.criterion, validation.expected, validation.actual, validation.execution_ref
검증 축: GAME. 미확보: 실제 게임 미실행은 HOLD; 기존 지식 통합 전체 중단 금지

### B03-J15
- 기능별 원본 근거 및 목표 사용 방식 → function.function_kind, function.declared_parameters, function.intended_behavior, evidence.evidence_refs
- 착석 pose/anchor, 상호작용/충돌/선택 영역 → function.pose_ref, function.interaction_anchor, placement.collision_boxes, placement.selection_boxes
- 용량·상태 전환·구현 지원 → function.declared_parameters, function.state_transition_refs, function.support_status, validation.verdict
검증 축: IDENTITY, GAME, TECH. 미확보: 적용성 미확인 UNKNOWN; 기능 요구가 없다는 근거가 있을 때만 N/A

### B03-J16
- alpha/재질·렌더 유형 → material.alpha_mode, material.material_family, render.render_path
- 상태/프레임/tint/조명 → state.properties, texture.frame_index, texture.frame_timing, uv.tint_index, render.render_settings
- 대상 형식·backend 지원 및 정확성 근거 → format.model_format, render.environment_ref, render.scope_limit, render.accuracy_validation_refs, validation.verdict
검증 축: TECH, STYLE, GAME. 미확보: 미지원/미확인 기능만 HOLD; 조건부 제외와 미연구 분리

### B03-J17
- 요소/면/텍스처 수 및 파일 크기 → geometry.element_count, geometry.face_count, geometry.count_kind, texture.texture_id, source.byte_count
- 대상 환경·배치 수·거리·성능 비교 조건 → performance.environment_ref, performance.scenario, performance.comparison_ref, performance.metric_values
- 형상 단순화의 손실/대안 → method.tradeoff, style.detail_strategy, performance.tradeoff_ref, validation.criterion
검증 축: TECH, STYLE, GAME. 미확보: 성능 미측정 UNKNOWN; 임의 최대 요소 수 금지

### B03-J18
- 실제 요구 기능·대상 버전 → function.applicability, function.intended_behavior, environment.game_version
- 관련 표현/동작 자료와 권리 → function.observed_behavior, evidence.evidence_refs, evidence.rights_status, evidence.allowed_action, evidence.destination_scope
- 구현 방식 및 검증 조건 → method.steps, function.support_status, validation.criterion, validation.verdict
검증 축: GAME, TECH. 미확보: 필요성 불명 UNKNOWN; 미포함 기능은 근거 있는 N/A 또는 보류

## 중복 소유 방지
- 원본 자산/동일 바이트: source. 바이트 해시와 occurrence 분리; 개정은 참조만
- 개별 주장·출처·권리: evidence. claim/evidence ref 연결; 권리 판단 복제 금지
- 모델 좌표·치수·요소/면 집계: geometry. format은 선언/상속 모델 수준 집계; geometry는 실제 scope별 집계. style은 비율 정의와 참조, performance는 실측
- 실제 PNG·atlas·UV: texture / uv. texture는 이미지/프레임; uv는 면 매핑과 밀도; 재질은 해석 및 연결
- 참조 해석: reference. literal/target/chain 정본 한 곳; application은 참조
- 설치·충돌·선택 vs 렌더 크기: placement / geometry. 외형 geometry, 공간/문맥 placement; 수치만 있는 경우 claim 연결
- 카메라·축척: observation. 관측 frame 참조; 비교 조건은 실제 비교 맥락만
- 실행·정확성·승인: validation. 생성 상태는 render, 정확성과 평가 verdict는 validation, 승인 이벤트/범위 revision
- 공통 제작 절차: method. 개별 적용값/결과는 application; 방법 단계 복사 금지
- 공통 설명/비교: synthesis / style. style은 비교 근거·프로필, synthesis는 주제별 종합; method가 제작 절차 정본. 검색은 파생

## 기존 연구 사례
- 1-5-C C08–C09: 통/AF 서랍의 열림 상태는 경계와 UV가 같고 PNG 한 면이 달랐다는 보고; Macaw 서랍은 별도 손잡이 요소. 개방 공간·충돌과 동일시 금지.
- 1-5-C C10–C12: 바닐라와 Macaw 책장에 동일 SHA256의 PNG, 요소 1개 vs 10개. 공통 텍스처와 동일 형상은 다른 주장.
- 1-5-C C15–C16 / C01 S04: 바닐라 침대 일반 JSON 요소 0은 전용 렌더 부재가 아니다. 실제 렌더 정확성은 별도.
- 1-5-E: 21개 비교 판정 중 14개 규칙 검토 후보, 7개 반례/범위 제한. 일반 제작 규칙으로 승격 금지.

## 우선순위와 남은 조건
- REQUIRED: 96개 논리 필드 (적용 대상 기준)
- CONDITIONAL: 233개 논리 필드 (적용 대상 기준)
- RECOMMENDED: 13개 논리 필드 (적용 대상 기준)
필요할 때만 추가 자료 수집. 무관한 자료의 중복 복사 제외, 원본 삭제 금지. JSON에 전체 필드별 유형·수집/검증 조건, 14영역 및 18판단/64개 입력 대응 기록. 실제 지식 작성·조회 검증 및 필드 lock은 C05; 실제 DB E01 이후. 다음 C03.
