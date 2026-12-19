# C03 — 백과사전 12부 목차 및 교차 연결
판정 PASS: 기존 V1 목차 유지, 24그룹/342개 필드의 논리 정본 위치 지정. 실제 페이지/DB 구현이나 최종 lock이 아님.

## 전체 목차
| 부 | 이름 | 역할 | 페이지 종류 |
|---|---|---|---|
| 01 | 기본 환경 | 출처·버전·좌표·형식·사용 권리의 공통 설명 | env, release, coordinate, format-guide |
| 02 | Minecraft 디자인·스타일 | 바닐라와 각 모드의 스타일, 비율·단순화·비교 | style, comparison |
| 03 | 바닐라 도감 | 버전별 바닐라 블록/가구의 구조와 실제 표현 | vanilla, vanilla-variant |
| 04 | 가구 모드 도감 | 모드·릴리스별 개별 가구/변형의 구조와 실제 표현 | mod-furniture, mod-variant |
| 05 | 가구 유형별 지식 | 의자·테이블·수납 등 유형 및 하위 구조의 종합 설명 | type, subtype |
| 06 | 부품 사전 | 좌판·다리·등받이·손잡이 등 공통 역할과 연결 | part-guide, connection-guide |
| 07 | 재질·텍스처 사전 | 재질의 표현과 텍스처/UV 관련 비교 지식 | material-guide, texture-guide |
| 08 | 제작 방식 사전 | 독립 기법의 원리·절차·적용 조건·대안·반례 | method, method-category |
| 09 | 게임 적용 | 설치·회전·블록상태·충돌·기능·실제 적용 방식 | game-guide |
| 10 | 성공·실패 사례 | 구체적 사례의 문제·원인·변경·결과·승인 범위 | case |
| 11 | 품질 검증 | 검사 방법·평가 축·예외·실행 증거·성능 | qa-guide, test-record |
| 12 | 검색·색인 | 정본에서 파생한 유형/부품/재질/기법/환경 검색 | index |

## 개별 도감과 공통 지식
개별 가구 페이지는 대상의 구조·치수·부품·재질·UV·설치·상태·기능 및 해당 대상에서의 제작 기법을 이해할 수 있는 자체 설명과 실제 값/근거를 보여 준다. 공통 기법 절차는 08부 정본을 링크한다. 동일 설명을 가구마다 복사하지 않지만 개별 페이지를 링크 목록으로 대체하지 않는다. 05~07부는 유형/부품/재질의 비교 및 공통 지식, 02부는 스타일의 비교 조건, 09부는 게임 적용, 10~11부는 사례와 검증의 원장·설명. 12부 색인은 정본에서 생성한다.

## ID와 정본 소유
Internal stable ID registry. Namespace separates entity kind; opaque stable identifier assigned once after identity checks. Natural lookup keys (release+resource, source occurrence, parent+variant, topic concept) have explicit uniqueness scope. Never use mutable title, category, file basename, or content hash alone as page ID.
Vanilla block identity and model asset identity are different. Mod releases remain separate; cross-version similarity or same digest gives relation, not automatic identity merge.
- source: 01 / source-record — release/asset occurrence registry; individual catalog pages reference
- evidence: 11 / claim-rights-record — claim/rights record shared by all pages; public view redaction
- environment: 01 / environment-record — environment profile record
- format: 01 / model-record — source model and geometry-provider identity; catalog renders values
- observation: CATALOG / observation-record — scoped observation belongs to subject; non-catalog observation routed to owning case/test
- assembly: CATALOG / furniture-record — release-specific furniture and variant/membership records
- geometry: CATALOG / geometry-record — coordinate definitions shared 01, concrete geometry scoped to model/application/assembly
- part: CATALOG / part-record — actual part belongs to specific furniture; 06 is common explanation only
- connection: CATALOG / connection-record — actual scoped connections; 06 explains common connection concepts
- material: 07 / material-record — concept 07; specific assignment owned by target catalog record
- texture: 07 / texture-record — source texture occurrence/frame/atlas record; pages show linked actual values
- uv: CATALOG / face-record — face occurrence belongs to model/application/special provider; 07 explains UV principles
- reference: 01 / reference-edge — one scoped reference edge graph; catalog presents linked resolution
- state: 09 / state-record — version/state/rule/application record shared with catalog pages
- placement: 09 / placement-record — target/context-specific placement and collision, catalog links
- function: 09 / function-record — target/version specific applicability, declarations and observations
- method: 08 / method-record — independent method definition and version; actual applications owned by target
- style: 02 / style-record — style/comparison record; other pages reference
- render: 11 / render-record — actual render slot/run record; observation/camera reference
- validation: 11 / validation-record — one axis/scope/test record; no result replication
- revision: 10 / revision-record — actual revision/event records shared with subject; representative resolved by ID
- performance: 11 / performance-record — actual measurement/test record
- synthesis: SUBJECT / knowledge-record — one subject/topic-specific explanation and claim set; routed to subject chapter, not duplicated
- search: 12 / index-record — derived from canonical current revision; not source of truth
CATALOG 및 SUBJECT 경로는 대상별 단일 소유 위치로 해석한다. 모든 342개 필드의 소유는 toc_links.json의 field_ownership에 명시.

## 교차 연결
| 관계 | 대상 | 역조회 | 규칙 |
|---|---|---|---|
| catalog_has_model | vanilla/mod-furniture/variant → model-record | model_used_by | one furniture may use multiple model files; shared provider may be used by multiple furniture |
| catalog_has_state | vanilla/mod-furniture/variant → state-record | state_used_by | distinct registered state, rule, option and applied instance |
| catalog_has_variant | vanilla/mod-furniture → vanilla-variant/mod-variant | variant_of | release-specific identity; no cross-release implicit merge |
| catalog_has_part | vanilla/mod-furniture/variant → part-record | part_of | actual component instance distinct from common part concept |
| part_has_role | part-record → part-guide | role_examples | semantic interpretation may be uncertain |
| part_has_element | part-record → geometry-record | element_used_by | exact scoped geometry, no raw duplication |
| part_connection | part-record → connection-record | connects_parts | direction and frame retained; relation may be intentional gap |
| part_material | part-record → material-assignment | material_applied_to | actual material assignment has own evidence |
| material_concept | material-assignment → material-guide | material_examples | common concept distinct from actual palette/pattern |
| texture_use | material-assignment/face-record/model-record → texture-record | texture_used_by | face mapping and frame context retained |
| face_geometry | face-record → geometry-record/model-record | geometry_faces | special mesh provider allowed |
| asset_reference | reference-edge → source-record/model-record/texture-record/state-record/face-record | referenced_by | literal, resolved, missing/cycle/fallback; unresolved endpoint can be null |
| type_membership | vanilla/mod-furniture/variant → type/subtype | type_examples | vanilla comparative construction can be reference case, not asserted literal furniture |
| uses_method | method-application → method | method_applications | application points to exact method revision |
| method_on_subject | method-application → vanilla/mod-furniture/variant/part-record/face-record/state-record/case/knowledge-record | subject_method_applications | multiple methods per subject and method used by many subjects |
| method_alternative | method → method | alternative_to | alternatives/variants relation typed; no duplicate procedure |
| categorized_as | method/type/subtype/part-guide/material-guide → method-category/type/subtype/part-guide/material-guide | category_members | classification open; no category required for candidate method; taxonomy broader links acyclic |
| compared_in | vanilla/mod-furniture/variant/part-record/knowledge-record → comparison | compares_subjects | same scope and conditions; distinct release versions |
| style_evidence | style/comparison → case/claim-rights-record/test-record | supports_style | preference distinct from observation/inference |
| game_record | vanilla/mod-furniture/variant/state-record → placement-record/function-record | game_subject | target/version/neighbor context |
| case_about | case → vanilla/mod-furniture/variant/part-record/method/knowledge-record | related_cases | success, failure, counterexample, mixed scope |
| claim_support | knowledge-record/method/style/comparison/case/model-record/geometry-record/face-record → claim-rights-record | claim_used_by | every factual assertion must resolve to scoped claim; all other record kinds use same typed claim mechanism |
| test_subject | validation-record/render-record/performance-record → any_scoped_canonical_record | subject_tests | one axis/scope/actual run; never promote across axes |
| revision_of | revision-record → any_scoped_canonical_record | subject_revisions | immutable revision, representative pointer is separate |
| index_of | index-record → any_public_or_authorized_canonical_page | derived_index_entries | index carries revision and visibility; no private leakage |
정방향 관계를 한 번만 저장하고 역방향은 조회로 제공한다. 가구/부품별 기법 사용은 정확한 기법 개정에 다대다 연결한다.

## 새 기법 추가
초기 분류: 형상 · 연결·조립 · 단순화 · 텍스처 · UV · 재질 · 상태 · 최적화.
Seed category labels are starting points only; new category nodes, aliases, and multiple memberships can be added without changing the global field catalog. Candidate method can have zero categories. Review equivalence by principle, actual steps, applicable conditions and effects: same method => link additional case/revision; variant => typed variant/alternative relation; distinct principle => new stable method ID. Preserve conflicting evidence; promotion requires actual scoped evidence, not taxonomy approval. New semantic field need is a separate versioned schema decision, not prohibited.

## 검색 키
- type: exact category plus descendants/synonyms
- furniture: release and variant constrained
- release: do not mix versions silently
- part: common role and instance distinct
- material: only observed/claimed scope
- method: procedure/conditions full text and application links
- geometry: range only when units/frame comparable
- texture_uv: actual PNG dimensions vs atlas; density known status
- game: environment and scope constrained
- evidence: unknown distinct, historic vs current
- question: B03 judgment and canonical explanations
- text: authorized canonical prose; derived index only

C04에서 고정 양식 후보·필드 전수 대응·상태/분모·링크 대상의 구체 조건을 작성한다. C05에서 실제 자료 표본을 사용해 페이지와 활용 질문을 검증한 뒤 설계를 확정한다. D단계 Work 활용은 사용자의 제안이며 아직 실행 환경 변경/생산 승인이 아니다. 별도 Work 이전에도 동일 승인/권리/체크포인트 및 지식 중심 계약을 적용한다.
