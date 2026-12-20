# 3-G 3차 — 선행 가구 UV 및 바닐라 JSON·런타임 자료의 주제별 통합
기준 3-G 2차 DB SHA256 fec3f49d3a93a9875fbd2dc5baade0bbe5f1c3e527fc4dd2500e1c5fe75fbd8c.
고정 main 176f7f34de2336eb7984c4734e97b6eb156c19f4.
신규 345,982개(1-1 7,425; 1-2 151,501; 1-3 165,630; 1-5 21,426). 누적 2,198,285 / 2,366,870 = 92.8773%. 잔여 168,585 = 7.1227%, 모두 1-2 바닐라 모델·블록 구조.
가구 모드 초기 v17~23 원본 면/UV/PNG 증거, 1-5 정적 비교와 버전별 실제 실행 로그 및 판정, 바닐라의 기존 캐시/재현/교차 감사 자료를 주제별로 연결. 원본의 값·조건·출처·단위는 변경하지 않았다. 주제 색인이며 새 연구 사실 발견 또는 논리 의미 중복 병합을 뜻하지 않는다.
JSON의 root.field가 NULL이면 원본 JSON pointer를 규칙의 필드 키로 사용한다. 정확한 원본 위치/계약을 보존한다. 일부 복합 JSON 자료와 실행 로그는 문서상 출처 범위 수준의 주제로 분류했으며, 모든 개별 행을 독립적인 의미 단위로 신규 판정하지 않았다. 이 때문에 정확한 경로 규칙 수는 크게 늘어나지만 연구값 개수와 독립적인 지식 개수는 동일하지 않다.
3-D 보류 11 및 별도 3-I 보류 163773은 이 분모 외에 유지. 신규 추출·이미지 생성·main 및 정본 DB 변경 없음.
## 복원
이 ZIP은 DB 본체가 없는 복원용 증분이다. 3-G 2차 선행 패키지 MC_3G_Second_Delta_Checkpoint.zip (Library libfile_bbfec3fbdf38819195c1a13600369262, SHA256 f53dc7ce441842fe300b0f94d1436225768c525289fbb1818922c09ba21716c1)와 해당 안내서의 선행 패키지로 3-G 2차 DB를 확보한다.
1. 별도 디렉터리에 이 ZIP을 해제하고 sha256sum -c SHA256SUMS.txt
2. 3-G 2차 DB SHA256 확인
3. python build.py /path/MC_3G_Second.sqlite MC_3G_Third.sqlite
4. python verify.py MC_3G_Third.sqlite /path/MC_3G_Second.sqlite
5. db.sha256과 비교. SQLite 버전 차이에 따른 물리 바이트 차이 가능, 논리 검증 필수.
생성 DB SHA256 7693112c887e3714e465ac8568dd513fb7e19f8fcb7a2be9f07b4cfb9f9e75e2.
기존 DB 보존 및 새 DB 검증은 수행했으나 증분 자체의 별도 물리 재복원은 수행하지 않았다.
## 다음
1-2 잔여 168585개 원장 및 복합 JSON 검토. 3-G 이후 3-H 종합 검수, 3-I 별도 보류 자료.

## 검증 기록
{
  "preserved_tables": {
    "payload": {
      "before": 2369519,
      "after": 2369519,
      "missing_or_changed": 0
    },
    "recovery3_context": {
      "before": 37174,
      "after": 37174,
      "missing_or_changed": 0
    },
    "recovery3_source": {
      "before": 70,
      "after": 70,
      "missing_or_changed": 0
    },
    "recovery_row": {
      "before": 249227,
      "after": 249227,
      "missing_or_changed": 0
    },
    "recovery_source": {
      "before": 31,
      "after": 31,
      "missing_or_changed": 0
    },
    "root": {
      "before": 2366881,
      "after": 2366881,
      "missing_or_changed": 0
    },
    "selected": {
      "before": 2366870,
      "after": 2366870,
      "missing_or_changed": 0
    },
    "semantic_scope": {
      "before": 286401,
      "after": 286401,
      "missing_or_changed": 0
    },
    "semantic_source": {
      "before": 71,
      "after": 71,
      "missing_or_changed": 0
    },
    "semantic_value": {
      "before": 849971,
      "after": 849971,
      "missing_or_changed": 0
    },
    "source": {
      "before": 2911,
      "after": 2911,
      "missing_or_changed": 0
    },
    "source_citation": {
      "before": 2282,
      "after": 2282,
      "missing_or_changed": 0
    },
    "topic_catalog": {
      "before": 31,
      "after": 39,
      "missing_or_changed": 0
    },
    "topic_evidence": {
      "before": 58,
      "after": 98,
      "missing_or_changed": 0
    },
    "topic_knowledge": {
      "before": 29,
      "after": 39,
      "missing_or_changed": 0
    },
    "topic_member": {
      "before": 1852303,
      "after": 2198285,
      "missing_or_changed": 0
    },
    "topic_rule": {
      "before": 1034,
      "after": 73351,
      "missing_or_changed": 0
    }
  },
  "previous_topic_linked": 1852303,
  "new_topic_linked": 345982,
  "selected": 2366870,
  "topic_linked": 2198285,
  "remaining": 168585,
  "topic_count": 39,
  "rules": 73351,
  "evidence_documents": 98,
  "knowledge_statements": 39,
  "target_sources": 219,
  "target_remaining": 0,
  "stage_coverage": [
    [
      "1-1",
      149754,
      149754,
      0
    ],
    [
      "1-2",
      765232,
      596647,
      168585
    ],
    [
      "1-3",
      1131275,
      1131275,
      0
    ],
    [
      "1-4",
      299183,
      299183,
      0
    ],
    [
      "1-5",
      21426,
      21426,
      0
    ]
  ],
  "new_stage_coverage": [
    [
      "1-1",
      7425
    ],
    [
      "1-2",
      151501
    ],
    [
      "1-3",
      165630
    ],
    [
      "1-5",
      21426
    ]
  ],
  "new_target_sources": 106,
  "new_target_remaining": 0,
  "topic_coverage": [
    [
      "COLORMAP",
      "바이옴 컬러맵 원본",
      1670
    ],
    [
      "COMPARISON_FINDING",
      "비교 판정 및 적용 제한",
      105
    ],
    [
      "CROSS_AUDIT",
      "원본·선행 원장 교차 감사",
      20479
    ],
    [
      "ELEMENT_GEOMETRY",
      "요소 좌표·회전·경계",
      102690
    ],
    [
      "FACE_DECL",
      "면 방향 및 컬링 선언",
      44481
    ],
    [
      "FURNITURE_COMPARISON",
      "가구 표본 구조·재질 비교",
      30121
    ],
    [
      "INHERITANCE",
      "모델 상속",
      53343
    ],
    [
      "MODEL_GEOMETRY",
      "모델 적용 형상 및 경계",
      215384
    ],
    [
      "MODEL_REUSE",
      "기하 선언 재사용",
      897
    ],
    [
      "PALETTE_STATS",
      "PNG 색·명암·패턴 통계",
      5977
    ],
    [
      "PART_CANDIDATE",
      "후보 부품 분류",
      9525
    ],
    [
      "PIXEL_RGBA",
      "원본 PNG 개별 화소",
      7680
    ],
    [
      "PNG_PROPERTIES",
      "전체 PNG 원본 속성",
      28910
    ],
    [
      "PRIOR_FACE_EVIDENCE",
      "선행 면 근거 연결",
      12339
    ],
    [
      "RUNTIME_ENGINE_LOG",
      "실행 엔진 관찰 로그",
      10986
    ],
    [
      "RUNTIME_SPRITE",
      "런타임 스프라이트 관찰 및 후보",
      2049
    ],
    [
      "RUNTIME_VERTICES",
      "실행 정점·UV 관찰",
      720
    ],
    [
      "SEAM_PIXEL",
      "원본 화소 이음새 비교",
      23010
    ],
    [
      "SOURCE_ARCHIVED_OPTIONS",
      "선행 원본 상태 옵션 재검증",
      4236
    ],
    [
      "SOURCE_FACE_SCOPE",
      "원본 면·UV 연결 및 검증 범위",
      153803
    ],
    [
      "SOURCE_MODEL_JSON",
      "원본 모델 JSON 선언",
      27591
    ],
    [
      "STATE_CONNECTION",
      "연결 상태 분류",
      3466
    ],
    [
      "STATE_DOMAIN",
      "관찰된 상태 속성 범위",
      17757
    ],
    [
      "STATE_MULTIPART",
      "멀티파트 조건 조합",
      6336
    ],
    [
      "STATE_OPTION",
      "상태 모델 적용 옵션",
      510514
    ],
    [
      "STATE_RULE",
      "상태 선택 규칙",
      160356
    ],
    [
      "STATIC_FACE_PROJECTION",
      "정적 상태 면·좌표 투영",
      80220
    ],
    [
      "STATIC_STATE_TRANSITION",
      "정적 상태 전환 후보",
      4944
    ],
    [
      "STYLE_CANDIDATE",
      "원본 형상·시각 기반 제작 유형 후보",
      28788
    ],
    [
      "STYLE_REPLAY",
      "기존 제작 유형·시각 근거 재현",
      32606
    ],
    [
      "TEXTURE_BIND",
      "면의 텍스처 슬롯 연결",
      121942
    ],
    [
      "TEXTURE_USAGE",
      "텍스처 적용 범위 및 수량",
      47137
    ],
    [
      "UV_DECL",
      "면 UV 선언 및 회전",
      109194
    ],
    [
      "UV_EXCEPTION",
      "UV·텍스처 예외",
      15453
    ],
    [
      "UV_FRAME",
      "UV 프레임별 화소",
      538
    ],
    [
      "UV_PIXEL",
      "UV 사각형 원본 화소",
      263800
    ],
    [
      "UV_REGION_GEOMETRY",
      "UV 원본 사각형·픽셀 좌표",
      31708
    ],
    [
      "VERTEX_STATIC",
      "정점 계산 및 코드 근거",
      5766
    ],
    [
      "WEIGHTED_CHOICE",
      "가중치 선택 코드·확률",
      1764
    ]
  ],
  "held_3D": 11,
  "held_external_3I": 163773,
  "held_topic_members": 0,
  "incorrect_rules": 0,
  "missing_rule_members": 0,
  "integrity": "ok",
  "foreign_key_violations": 0
}
## Checkpoint
Library: libfile_3c45b99c25c48191b4c27d225a5eae99
ZIP SHA256: 5f669d0f4cb37694f6932f6e4bab04b8f407a76f39e2e4a1fa96c2a8db74b528
