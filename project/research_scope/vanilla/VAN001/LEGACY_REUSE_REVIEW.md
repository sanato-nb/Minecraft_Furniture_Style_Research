# VAN-001 기존 연구 근거 재사용 검수

2026-12-02 KST. 1단계 5/5와 1-2 G 6/6은 2026-11-19에 종료한 과거 범위의 기록이다. RQ-001은 감사 절차 9/9를 완료했고 품질 판정은 FAIL이다. 두 기록을 보고 대상과 검증 기준에 따라 함께 보존한다. VAN-001은 사전검증 상태이며 본 연구 배치는 0/275다.

## 원본 식별 대조

| Java 1.21.11 원본 종류 | 고정 분모 | 실제 일치 |
|---|---:|---:|
| 블록 모델 JSON | 2,390 | 2,390 |
| 블록상태 JSON | 1,168 | 1,168 |
| 블록 PNG | 1,111 | 1,111 |
| 블록 PNG 메타데이터 | 99 | 99 |
| 합계 | **4,768** | **4,768** |

G의 4,669행과 99행 원장, VAN-001 고정 CORE 원장, 공식 클라이언트 JAR에서 경로·종류·크기·Git blob SHA-1과 SHA-256을 대조했다. 공식 JAR 및 범위 원장에 바이트를 하나씩 바꾼 대조 2/2를 거부했다. 문법상 상태 9,193과 적용 19,440은 그 단위로 보존한다. 선언의 원본 동일성이 목적에 맞는 모델 해석·렌더링·의미 주장 검증을 대신하지 않는다.

## RQ-001과 가구 모드 대조

RQ-001은 연구 파일 3,167개의 해시를 확인했다. 형식 3,165건 통과·2건 실패, 제한 재사용 11건, 재검증 2,268건, 역사 874건, 중복 후보 14건이다. 형식에 실패한 `TEX05-R004/SOURCE_LEDGER.csv`와 `TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv`의 원본은 유지하고 자동 이관에서 제외한다. SQLite 9개 경로/8개 고유 실물을 확인한 사실은 그 안의 주장 검증과 구별한다.

Another Furniture, Handcrafted, Macaw’s Furniture의 과거 16,572개 모델과 1,158개 블록상태는 버전이 붙은 비교 근거로 유지한다. 1-4의 592,312면 중 원본 픽셀 연결 585,969면과 예외 6,343면을 구분한다. 1-5의 9개 가구 분류, 모드 상태 47개와 바닐라 대조군 15개, 제작 기법 후보 14건과 제한·반례 7건을 11-F의 검수 대상으로 연결한다. 타 릴리스 모드 근거는 VAN-001 공식 원장·운영 분모 밖이다.

## 14개 영역과 SQLite 수용 위치

기존 DBD001 스모크를 임시 v4 복제본에서 실행했다. 14/14 영역의 엔터티가 존재했고 무결성·외래 키 검사가 통과했다. v4 원본 파일은 같은 SHA-256으로 검증했다. 운영 DB 이관 0건.

| 영역 | 우선 처리 | 기존 스키마 연결 | 승계 범위와 남은 검증 |
|---|---|---|---|
| 1 연구 대상·버전·출처 | 그대로 재사용 가능 | `release`, `release_provenance`, `upstream_observation` | 공식 Java 1.21.11 JAR, 고정 릴리스·버전 및 원본 SHA를 출처 근거로 승계. 권리·검수자 접근 판정은 따로 증명. 가구 모드 및 다른 릴리스는 별도 계보 유지. |
| 2 원본 파일 색인 | 그대로 재사용 가능 | `asset`, `asset_hash`, `unregistered_source`, `scope_source`, `source_inventory_view` | G 원장과 VAN-001 고정 CORE 사이 4,768/4,768 파일 경로·종류·크기·Git blob·SHA-256 일치. 기존 원장 보존. 스키마 등록 및 idempotency 검수는 승인된 11-B에서 수행. |
| 3 모델 기본 구조 | 형식 변환 및 DB 이관 필요 | `research_object`, `model_definition`, `model_slot`, `reference_edge` | 2,390 모델 선언의 원본 경로·부모·텍스처 슬롯을 release별 키와 참조로 이관 가능. 부모 체인·추상 템플릿·순환·정의 누락과 상속 후 해석을 명시적으로 구분. |
| 4 3D 요소·형상 | 형식 변환 및 DB 이관 필요 | `model_element`, `model_face`, `geometry_instance`, `measurement` | 요소 5,689 / 면 23,090의 선언 원장에 요소 순서·구조·출처 보존. 회전·rescale·합성 변환의 실제 결과는 별도 기대값과 비교. |
| 5 면별 UV | 일부 정확성 보완 필요 | `model_face`, `model_slot`, `face_binding`, `texture_frame`, `measurement` | 명시 UV 18,808 / UV 키 미기재 4,282와 PNG 연결 21,590 / 템플릿 미연결 1,500의 근거 보존. 기본 UV·면 회전·UV lock·애니메이션 프레임은 표시 해석 검증. 미연결 면에 임의 텍스처를 지정하지 않음. |
| 6 텍스처·픽셀 스타일 | 원본 해시 및 출처 재확인 필요 | `texture_definition`, `texture_frame`, `measurement`, `claim` | PNG 1,111 / 메타데이터 99의 원본 바이트가 고정됨. 과거 C RGBA 근거는 해당 1,073건에 한정. 나머지 38 PNG의 과거 파일 동일성을 RGBA 계산으로 간주하지 않음. 파생 프레임·알파·픽셀 측정은 lineage와 권리 재확인. |
| 7 블록상태 | 형식 변환 및 DB 이관 필요 | `state_definition`, `state_rule`, `state_option`, `state_application`, `geometry_instance` | 블록상태 1,168 / 옵션 7,592 / 문법상 조합 9,193 / 적용 행 19,440을 각각의 단위로 유지. 19,440 적용 행을 15,284 렌더 슬롯에 일괄 매핑하지 않음. 문법상 상태는 Java 등록 상태·이웃 계산과 구분. |
| 8 참조 그래프 | 일부 정확성 보완 필요 | `reference_edge`, `release_delta` | 과거 부모·텍스처·블록상태 참조, 미해결·예외 목록을 재사용. 현 고정 원본으로 정방향·역방향, 미연결, 타 릴리스 경계를 확인. |
| 9 오프라인 렌더링 | 일부 정확성 보완 필요 | `render_case`, `render_output`, `validation_requirement`, `validation_result`, `evidence_item` | 기존 Blender 결과·독립 oracle 및 전문 렌더러의 제한 사전검증을 재사용. 렌더 슬롯·카메라·백엔드·출력과 검증 근거를 연결. 영상만 있는 사례는 확인 판정에서 제외. |
| 10 가구 종류·부품 의미 | 형식 변환 및 DB 이관 필요 | `research_object`, `semantic_term`, `claim`, `claim_evidence`, `claim_relation` | 과거 9개 비교 분류의 객체·부품·역할 주장과 반례는 후보로 이관 가능. 11-F에서 릴리스별 구조와 상태를 독립 검수하는 창구 확보. 상태·기능 유사성을 근거 없이 동치 처리하지 않음. |
| 11 형태·비율·스타일 | 일부 정확성 보완 필요 | `measurement`, `claim`, `claim_relation`, `semantic_term` | 기존 형태·경계·비율·시각 스타일 비교는 객체와 상태 단위로 재사용. 측정 단위·프레임·좌표계와 표본 범위를 확인. 소수 사례 관찰의 보편 타당성은 별도 검증. |
| 12 재사용 가능한 제작 기법 | 신규 연구 필요 | `technique`, `technique_step`, `claim`, `claim_evidence`, `claim_relation` | 과거 1-5 후보 14건과 제한·반례 7건은 신규 기법 검증의 입력. 11-F에서 부품·조건·순서·변수·한계가 있는 제작 기법 레코드와 독립 근거·반례 신규 등록. |
| 13 검증·예외·완료 | 형식 변환 및 DB 이관 필요 | `research_scope`, `scope_unit`, `research_task`, `research_attempt`, `task_checkpoint`, `validation_requirement`, `validation_result`, `run_assessment`, `legacy_disposition`, `evidence_item`, `research_followup` | 예전 G 6/6 및 1단계 5/5는 legacy_disposition의 역사 기록으로 보존. RQ-001 FAIL, 문제 CSV 두 개, 혼동·중복 후보를 원형으로 유지. 새 검증에는 새 assessment가 필요. |
| 14 AI용 지식 검색 색인 | 신규 연구 필요 | `knowledge_search_view`, `semantic_term`, `claim`, `measurement`, `technique`, `claim_evidence`, `run_assessment` | 기존 DBD001 검색 뷰/검수 계약과 verified provenance 이용. 11-G에서 실제 확정 행으로 부품·비율·제작 기법 질의와 후보·반례·권리 제한·낡은 판정 차단 검증. |

11-F에서는 가구 부품과 제작 기법을 검색할 수 있도록 측정값, 적용 상태, 제작 순서, 검증 가능한 원본, 반례를 함께 기록한다. 11-G에서는 확정 주장·근거를 기본으로 검색하고, 예전 판정과 권리가 미확인된 데이터의 확정 검색 유입을 막는다. 운영 이관과 11-B 착수는 별도 승인 후 수행한다.

[1단계 전체 종료](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/176f7f34de2336eb7984c4734e97b6eb156c19f4/docs/PHASE_1_SUMMARY.md) · [1-2 종료](../../../../research/vanilla_models/phase_1-2-G/final/G_FINAL_EXIT_REPORT.md) · [1-2 재검수](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/176f7f34de2336eb7984c4734e97b6eb156c19f4/research/vanilla_models/phase_1-2-review/REPORT.md) · [RQ-001](../../../audits/research_quality/RQ001/RQ001_FINAL_REPORT.md) · [DBD001 영역 맵](../../../design/research_db/DBD001/area_map.json) · [경량 검증 결과](LEGACY_REUSE_REVIEW.json)
