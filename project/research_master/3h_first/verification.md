# 3-H 종합 검수 1차 — 대표 연구값 및 출처/조건/정규화 독립 검증
기준 DB: 3-G 완료 SQLite, SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab.
비교 기준: 3-F 완료 SQLite, SHA256 efc67722557659a9bcf4bf4eb478833cdc7050763a243f986786c24cc7650850.
고정 main: 176f7f34de2336eb7984c4734e97b6eb156c19f4.
본 회차는 읽기 전용 검수이며, 신규 원본 추출/이미지 생성/DB 변경/정본 수정은 수행하지 않았다.
## 전수 검수
- 3-F 완료 원장의 12개 물리 테이블을 3-G 완료 DB와 직접 행·열 대조. 변경·누락 0.
- 대표 연구값 2366870개 및 주제 색인, 주소·규칙 조합, JSON 구문 및 값/조건 타입, 뷰 연결 검사.
- 3-F 정규화 849971개를 보존된 원문 값과 재현 가능한 변환, 보존된 원본 행/JSON 맥락에 독립 대조.
- 140개 주제 근거 문서 로컬 실제 바이트의 Git blob SHA1과 SHA256 및 원장 등록 출처 대조.
- 동일 대표 주소의 대안 후보 2649개를 개별 비교: 값 차이 0, 조건 형식 차이 2649, 선택 우선순위 위반 0.
  * 20개 모델 선언의 출처 경로/해시/포인터 일치.
  * 2593개 P1 관찰의 경로/해시/선행 SID/선행 blob/필드 일치.
  * 36개는 경로/해시/필드 일치, 조건 확장 맥락 구조가 다름. 추가 검토 대상으로 보존한다.
- 같은 SHA를 공유하는 별도 경로 그룹은 별도 출처로 보존하며 삭제나 병합하지 않는다.
- 3-D 보류 대표주소 11개와 외부 3-I 보류 163773개는 별도 유지.
## 검수 한계 및 다음 회차
기존 대표값에는 raw_hash 또는 별도 evidence_json을 갖지 않는 legacy 계열이 있으며, 이 회차는 이를 신규 원문 해시 확보로 바꾸지 않았다. 별도 evidence_json 부재는 반드시 출처 전체 부재를 뜻하지 않는다. 정규화 849971개 이외의 1516899개는 기존 계약 tuple을 보존한다. 140개 근거 문서 바이트 대조는 전체 2911개 기록 출처의 원본을 새로 다운로드한 작업이 아니다.
broad_scope_followup.csv는 넓은 주제 7개에 속한 119426개 값의 재분류 적정성 검토 후보이며 오류 수나 추가 의미 통합 확정 수는 아니다. knowledge_context_only.csv의 2개 지식 문장은 문서 범위 설명이며 동일 문서의 동일 주제 규칙을 독립 값의 증거로 강제하지 않는다.
다음 3-H 2차: 36개 조건 맥락 차이 및 119426개 넓은 주제 후보를 세부 근거와 교차 점검. 이후 복원·조회 검증. 근거 부족 보류.
## 재실행
이 ZIP은 DB 변경이나 본체가 없는 감사 결과 패키지이다. 3-G 완료 및 3-F 종료 DB를 선행 체크포인트의 안내에 따라 준비한다.
- 3-G 완료 증분: MC_3G_Completed_Delta_Checkpoint.zip (Library libfile_40a6eeaa9fa881919fd3f49811eae16b)
- 3-F 종료 증분: MC_3F_Completed_Delta_Checkpoint.zip (Library libfile_05ac90e645ac81919e3ce7a1fdea9dbb)
sha256sum -c SHA256SUMS.txt
python audit.py /path/MC_3G_Fourth.sqlite /path/MC_3F_Completed.sqlite /path/3G-evidence /path/output
python audit_links.py /path/MC_3G_Fourth.sqlite /path/output
이 회차는 선행 증분 패키지의 실제 별도 재복원 검사를 수행하지 않았다.

## 검증 기록
{
  "database_sha256": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "baseline_sha256": "efc67722557659a9bcf4bf4eb478833cdc7050763a243f986786c24cc7650850",
  "direct_3F_table_compare": {
    "payload": [
      2369519,
      2369519,
      0
    ],
    "recovery3_context": [
      37174,
      37174,
      0
    ],
    "recovery3_source": [
      70,
      70,
      0
    ],
    "recovery_row": [
      249227,
      249227,
      0
    ],
    "recovery_source": [
      31,
      31,
      0
    ],
    "root": [
      2366881,
      2366881,
      0
    ],
    "selected": [
      2366870,
      2366870,
      0
    ],
    "semantic_scope": [
      286401,
      286401,
      0
    ],
    "semantic_source": [
      71,
      71,
      0
    ],
    "semantic_value": [
      849971,
      849971,
      0
    ],
    "source": [
      2911,
      2911,
      0
    ],
    "source_citation": [
      2282,
      2282,
      0
    ]
  },
  "counts": {
    "source": 2911,
    "root": 2366881,
    "payload": 2369519,
    "selected": 2366870,
    "semantic_value": 849971,
    "semantic_scope": 286401,
    "topic_catalog": 45,
    "topic_member": 2366870,
    "topic_rule": 121731,
    "topic_evidence": 140,
    "topic_knowledge": 49,
    "source_citation": 2282
  },
  "held_3D": 11,
  "held_3I_external_prior_handoff": 163773,
  "origins": [
    [
      "3C_prior_group",
      717508,
      717508,
      0,
      0,
      0,
      0,
      0
    ],
    [
      "3D_component",
      33260,
      33260,
      0,
      0,
      0,
      0,
      0
    ],
    [
      "3D_literal_review",
      3771,
      0,
      0,
      0,
      0,
      0,
      0
    ],
    [
      "3D_residual",
      762360,
      0,
      0,
      0,
      0,
      0,
      0
    ],
    [
      "3F_existing_source_recovery_third",
      91688,
      0,
      0,
      0,
      0,
      0,
      0
    ],
    [
      "3F_existing_source_row_recovery",
      758283,
      0,
      0,
      0,
      0,
      0,
      0
    ]
  ],
  "raw_hash_missing": 1572274,
  "raw_hash_bad_length": 0,
  "raw_hash_null_with_typed_root": 0,
  "same_blob_distinct_paths_groups": 6,
  "topic_document_byte_verified": 140,
  "recorded_source_receipts_consistent": 251,
  "alternative_condition_pairs": [
    [
      "byte_pinned_source_declaration",
      "pinned_model_declaration",
      "source_path_hash_pointer_match",
      true,
      false,
      20
    ],
    [
      "retained_P1_declared_field",
      "P1_preserved_observation",
      "source_path_hash_prior_sid_blob_field_match",
      true,
      false,
      2593
    ],
    [
      "retained_P1_declared_field",
      "P1_v48_archived_observation",
      "path_hash_field_match_context_shape_diff",
      true,
      false,
      36
    ]
  ],
  "semantic_value_checked": 849971,
  "semantic_checks_passed": 849971,
  "semantic_issues": 0,
  "semantic_type_pass": {
    "recorded_source_face_direction": 1300,
    "recorded_texture_slot": 3173,
    "boolean": 58912,
    "integer": 433431,
    "recorded_source_cullface": 455,
    "declared_model_reference": 16351,
    "ordered_model_key_list": 16351,
    "source_geometry_status": 783,
    "exact_decimal_vector": 59298,
    "exact_pipe_decimal_vector": 6159,
    "exact_decimal": 18293,
    "declaration_form": 78456,
    "recorded_parent_model_reference": 784,
    "recorded_comparison_face_direction": 1522,
    "recorded_prior_face_direction": 4113,
    "ordered_color_frequency_pairs": 1286,
    "exact_rational_vector": 27239,
    "integer_vector": 20130,
    "ordered_rgba_pixel_counts": 17863,
    "integer_pipe_vector": 397,
    "static_projected_direction": 5680,
    "source_model_reference": 2078,
    "ordered_source_parent_paths": 2360,
    "source_element_comment_text": 3,
    "source_face_direction": 16478,
    "ordered_texture_slot_chain": 18532,
    "recorded_resolved_texture_reference": 10123,
    "source_uv_declaration_status": 17444,
    "source_texture_reference": 5477,
    "recorded_geometry_archetype": 738,
    "source_rotation_absent": 3899,
    "recorded_unresolved_slot_list": 378,
    "historical_source_geometry_status": 153,
    "historical_renderer_unverified_status": 102,
    "source_uv_key_absent": 168,
    "historical_source_parent_reference": 28,
    "historical_blockstate_source_reference_list": 34
  },
  "scope_checks": {
    "recorded_sectioned_ledger_row": 7945,
    "model_source_identity": 32815,
    "blockstate_declared_condition": 158070,
    "recorded_static_research_ledger_row": 10695,
    "texture_uv_frame_identity": 29117,
    "vanilla_static_source_ledger_row": 46341,
    "recorded_json_parent": 1418
  },
  "stage_audit": [
    [
      "1-1",
      149754,
      21232,
      9134,
      30366
    ],
    [
      "1-2",
      765232,
      124842,
      192107,
      297056
    ],
    [
      "1-3",
      1131275,
      512090,
      504199,
      1016289
    ],
    [
      "1-4",
      299183,
      191807,
      36756,
      228563
    ],
    [
      "1-5",
      21426,
      0,
      8572,
      0
    ]
  ],
  "topic_granularity": [
    [
      "COLORMAP",
      "바이옴 컬러맵 원본",
      1670,
      0,
      1670,
      2,
      2
    ],
    [
      "COMPARISON_FINDING",
      "비교 판정 및 적용 제한",
      105,
      0,
      105,
      3,
      2
    ],
    [
      "CROSS_AUDIT",
      "원본·선행 원장 교차 감사",
      31678,
      62,
      31616,
      105,
      22
    ],
    [
      "ELEMENT_GEOMETRY",
      "요소 좌표·회전·경계",
      111943,
      12697,
      99246,
      25,
      22
    ],
    [
      "EXCEPTION_SCOPE",
      "일반 JSON 기하 부재 및 렌더러 예외 범위",
      172,
      0,
      172,
      4,
      3
    ],
    [
      "FACE_DECL",
      "면 방향 및 컬링 선언",
      44481,
      16852,
      27629,
      7,
      7
    ],
    [
      "FURNITURE_COMPARISON",
      "가구 표본 구조·재질 비교",
      30121,
      4620,
      25501,
      10,
      6
    ],
    [
      "INHERITANCE",
      "모델 상속",
      53357,
      50245,
      3112,
      5,
      4
    ],
    [
      "LEGACY_RESEARCH_LEDGER",
      "선행 연구 원장 및 증거 이력",
      11806,
      499,
      11307,
      25,
      22
    ],
    [
      "MODEL_GEOMETRY",
      "모델 적용 형상 및 경계",
      224013,
      130729,
      93284,
      30,
      28
    ],
    [
      "MODEL_REUSE",
      "기하 선언 재사용",
      1878,
      0,
      1878,
      2,
      2
    ],
    [
      "PALETTE_STATS",
      "PNG 색·명암·패턴 통계",
      6727,
      0,
      6727,
      4,
      4
    ],
    [
      "PART_CANDIDATE",
      "후보 부품 분류",
      9525,
      0,
      9525,
      1,
      1
    ],
    [
      "PINNED_SOURCE_DECLARATION",
      "고정 원본 선언 및 출처 확인",
      16582,
      0,
      16582,
      98,
      26
    ],
    [
      "PIXEL_RGBA",
      "원본 PNG 개별 화소",
      7680,
      0,
      7680,
      1,
      1
    ],
    [
      "PNG_PROPERTIES",
      "전체 PNG 원본 속성",
      38568,
      4698,
      33870,
      30,
      22
    ],
    [
      "PRIOR_FACE_EVIDENCE",
      "선행 면 근거 연결",
      12339,
      4113,
      8226,
      2,
      2
    ],
    [
      "REVIEW_SCOPE",
      "검사 범위·수량 및 기존 완료 상태",
      10858,
      1187,
      9671,
      16,
      13
    ],
    [
      "RUNTIME_ENGINE_LOG",
      "실행 엔진 관찰 로그",
      10986,
      0,
      10986,
      6,
      3
    ],
    [
      "RUNTIME_SPRITE",
      "런타임 스프라이트 관찰 및 후보",
      2049,
      0,
      2049,
      6,
      2
    ],
    [
      "RUNTIME_VERTICES",
      "실행 정점·UV 관찰",
      720,
      0,
      720,
      1,
      1
    ],
    [
      "SEAM_PIXEL",
      "원본 화소 이음새 비교",
      23010,
      0,
      23010,
      10,
      7
    ],
    [
      "SOURCE_ARCHIVED_OPTIONS",
      "선행 원본 상태 옵션 재검증",
      4629,
      0,
      4629,
      4,
      3
    ],
    [
      "SOURCE_FACE_SCOPE",
      "원본 면·UV 연결 및 검증 범위",
      179947,
      23055,
      156892,
      80,
      42
    ],
    [
      "SOURCE_MODEL_JSON",
      "원본 모델 JSON 선언",
      30528,
      3,
      30525,
      41,
      4
    ],
    [
      "STATE_CONNECTION",
      "연결 상태 분류",
      3466,
      0,
      3466,
      2,
      2
    ],
    [
      "STATE_DOMAIN",
      "관찰된 상태 속성 범위",
      17757,
      5790,
      11967,
      3,
      2
    ],
    [
      "STATE_MULTIPART",
      "멀티파트 조건 조합",
      6336,
      0,
      6336,
      1,
      1
    ],
    [
      "STATE_OPTION",
      "상태 모델 적용 옵션",
      517932,
      170636,
      347296,
      29,
      18
    ],
    [
      "STATE_RULE",
      "상태 선택 규칙",
      160356,
      156912,
      3444,
      3,
      3
    ],
    [
      "STATIC_FACE_PROJECTION",
      "정적 상태 면·좌표 투영",
      80220,
      21232,
      58988,
      11,
      8
    ],
    [
      "STATIC_STATE_ASSEMBLY",
      "정적 상태 조립 및 모델 선택",
      20745,
      0,
      20745,
      27,
      15
    ],
    [
      "STATIC_STATE_TRANSITION",
      "정적 상태 전환 후보",
      4944,
      0,
      4944,
      2,
      1
    ],
    [
      "STYLE_CANDIDATE",
      "원본 형상·시각 기반 제작 유형 후보",
      28788,
      0,
      28788,
      10,
      6
    ],
    [
      "STYLE_REPLAY",
      "기존 제작 유형·시각 근거 재현",
      37344,
      4681,
      32663,
      12,
      7
    ],
    [
      "TEXTURE_BIND",
      "면의 텍스처 슬롯 연결",
      129372,
      32014,
      97358,
      24,
      13
    ],
    [
      "TEXTURE_USAGE",
      "텍스처 적용 범위 및 수량",
      47137,
      27324,
      19813,
      14,
      3
    ],
    [
      "UV_DECL",
      "면 UV 선언 및 회전",
      109194,
      27280,
      81914,
      8,
      8
    ],
    [
      "UV_EXCEPTION",
      "UV·텍스처 예외",
      15453,
      0,
      15453,
      4,
      3
    ],
    [
      "UV_FRAME",
      "UV 프레임별 화소",
      538,
      279,
      259,
      3,
      3
    ],
    [
      "UV_PIXEL",
      "UV 사각형 원본 화소",
      270012,
      154559,
      115453,
      29,
      19
    ],
    [
      "UV_REGION_GEOMETRY",
      "UV 원본 사각형·픽셀 좌표",
      34669,
      504,
      34165,
      6,
      6
    ],
    [
      "VERTEX_STATIC",
      "정점 계산 및 코드 근거",
      5766,
      0,
      5766,
      2,
      1
    ],
    [
      "VISUAL_FIRST_FRAME",
      "기존 PNG 첫 프레임 시각 관찰",
      9705,
      0,
      9705,
      9,
      6
    ],
    [
      "WEIGHTED_CHOICE",
      "가중치 선택 코드·확률",
      1764,
      0,
      1764,
      1,
      1
    ]
  ],
  "integrity": [
    [
      "ok"
    ]
  ],
  "foreign_key_errors": []
}
## Granularity audit
{
  "topic_evidence_stage_matrix": [
    [
      "1-1",
      "1-1",
      533,
      149754
    ],
    [
      "1-2",
      "1-2",
      116910,
      765232
    ],
    [
      "1-3",
      "1-3",
      4031,
      1131275
    ],
    [
      "1-4",
      "1-4",
      216,
      299183
    ],
    [
      "1-5",
      "1-5",
      41,
      21426
    ]
  ],
  "knowledge_statement_count": 49,
  "knowledge_with_no_matching_topic_rule_same_doc": [
    [
      40,
      "PINNED_SOURCE_DECLARATION",
      1362,
      "definition"
    ],
    [
      45,
      "VISUAL_FIRST_FRAME",
      2008,
      "definition"
    ]
  ],
  "broad_scope_followup_topics": [
    "CROSS_AUDIT",
    "LEGACY_RESEARCH_LEDGER",
    "REVIEW_SCOPE",
    "STYLE_REPLAY",
    "PINNED_SOURCE_DECLARATION",
    "EXCEPTION_SCOPE",
    "RUNTIME_ENGINE_LOG"
  ],
  "broad_scope_followup_member_count": 119426,
  "broad_scope_followup_rule_count": 60614,
  "note": "Broad scope group is not a data defect; candidate for 3-H second granularity review. Knowledge is document-level, no same-doc rule required."
}
## Checkpoint
Library: libfile_0d708cea03108191a68584177ac0af79
ZIP SHA256: 958c352dbfa6737deabe65812ddb8a411a17e96e6fe6088f84140cd443c538d8
