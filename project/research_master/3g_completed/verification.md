# 3-G 4차·종료 — 잔여 바닐라 모델 및 블록 구조 주제 연결
기준 3-G 3차 DB SHA256 7693112c887e3714e465ac8568dd513fb7e19f8fcb7a2be9f07b4cfb9f9e75e2.
고정 main 176f7f34de2336eb7984c4734e97b6eb156c19f4.
신규 168585개, 잔여 0개. 대표 연구값 2366870/2366870 (100%). 1-1 149754, 1-2 765232, 1-3 1131275, 1-4 299183, 1-5 21426.
신규 322개 잔여 원장, 42개 추가 출처 보고서, 48380개 정확한 주소/필드 규칙, 6개 추가 주제, 10개 문서 기반 지식 요약. 누적 주제 45, 규칙 121731, 근거 보고서 140, 지식 요약 49.
모든 주제 색인의 PK는 대표 연구 주소에 연결되며 기존 값·조건·원본·단위·출처를 수정하지 않았다. 복합 아카이브/캐시/SQLite 스냅샷과 이력 자료는 원래 출처 및 검증 계약 범위의 주제에 배치하였다. 이것은 출처 기반 색인 완료율이며, 새 개별 지식 발견이나 원본 엔진 검증 완료율이 아니다. 각 원장 및 계약의 분류 근거를 source_scope_audit.csv에 보존.
JSON의 NULL field에서는 원본 pointer를 정확한 규칙 키로 사용한다. 기존 3-D 보류 11개와 외부 3-I 보류 163773개는 이 분모 밖이며 유지한다. 신규 추출·이미지 생성·main 및 정본 DB 변경 없음.
## 복원
본 ZIP은 용량 절약형 증분이며 완료 DB 본체가 없다. 선행 3-G 3차 DB는 MC_3G_Third_Delta_Checkpoint.zip (Library libfile_3c45b99c25c48191b4c27d225a5eae99, SHA256 5f669d0f4cb37694f6932f6e4bab04b8f407a76f39e2e4a1fa96c2a8db74b528) 및 안내서에 명시된 이전 체크포인트로 복원한다.
1. 이 ZIP을 독립 폴더에 해제, sha256sum -c SHA256SUMS.txt
2. 선행 DB SHA256 확인
3. python build.py /path/MC_3G_Third.sqlite MC_3G_Fourth.sqlite
4. python verify.py MC_3G_Fourth.sqlite /path/MC_3G_Third.sqlite
5. db.sha256 비교. SQLite 버전 차이에 따른 물리 바이트 차이 가능; 독립 논리 검증 실행.
원래 생성 DB SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab.
실제로 생성한 DB의 보존·무결성 검증은 수행했으나 별도 증분 재복원 검사는 이번 회차에 수행하지 않았다.
## 다음
3-H 종합 검수: 전체 2366870개 색인 및 기존 연구값·조건·출처·정체 교차 검사, 주제 중복 및 광범위 분류의 적절성 검토, 조회 및 복원 검증. 3-I는 별도 보류.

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
      "before": 39,
      "after": 45,
      "missing_or_changed": 0
    },
    "topic_evidence": {
      "before": 98,
      "after": 140,
      "missing_or_changed": 0
    },
    "topic_knowledge": {
      "before": 39,
      "after": 49,
      "missing_or_changed": 0
    },
    "topic_member": {
      "before": 2198285,
      "after": 2366870,
      "missing_or_changed": 0
    },
    "topic_rule": {
      "before": 73351,
      "after": 121731,
      "missing_or_changed": 0
    }
  },
  "previous_topic_linked": 2198285,
  "new_topic_linked": 168585,
  "selected": 2366870,
  "topic_linked": 2366870,
  "remaining": 0,
  "topic_count": 45,
  "rules": 121731,
  "evidence_documents": 140,
  "knowledge_statements": 49,
  "target_sources": 541,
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
      765232,
      0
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
      "1-2",
      168585
    ]
  ],
  "new_target_sources": 322,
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
      31678
    ],
    [
      "ELEMENT_GEOMETRY",
      "요소 좌표·회전·경계",
      111943
    ],
    [
      "EXCEPTION_SCOPE",
      "일반 JSON 기하 부재 및 렌더러 예외 범위",
      172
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
      53357
    ],
    [
      "LEGACY_RESEARCH_LEDGER",
      "선행 연구 원장 및 증거 이력",
      11806
    ],
    [
      "MODEL_GEOMETRY",
      "모델 적용 형상 및 경계",
      224013
    ],
    [
      "MODEL_REUSE",
      "기하 선언 재사용",
      1878
    ],
    [
      "PALETTE_STATS",
      "PNG 색·명암·패턴 통계",
      6727
    ],
    [
      "PART_CANDIDATE",
      "후보 부품 분류",
      9525
    ],
    [
      "PINNED_SOURCE_DECLARATION",
      "고정 원본 선언 및 출처 확인",
      16582
    ],
    [
      "PIXEL_RGBA",
      "원본 PNG 개별 화소",
      7680
    ],
    [
      "PNG_PROPERTIES",
      "전체 PNG 원본 속성",
      38568
    ],
    [
      "PRIOR_FACE_EVIDENCE",
      "선행 면 근거 연결",
      12339
    ],
    [
      "REVIEW_SCOPE",
      "검사 범위·수량 및 기존 완료 상태",
      10858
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
      4629
    ],
    [
      "SOURCE_FACE_SCOPE",
      "원본 면·UV 연결 및 검증 범위",
      179947
    ],
    [
      "SOURCE_MODEL_JSON",
      "원본 모델 JSON 선언",
      30528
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
      517932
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
      "STATIC_STATE_ASSEMBLY",
      "정적 상태 조립 및 모델 선택",
      20745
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
      37344
    ],
    [
      "TEXTURE_BIND",
      "면의 텍스처 슬롯 연결",
      129372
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
      270012
    ],
    [
      "UV_REGION_GEOMETRY",
      "UV 원본 사각형·픽셀 좌표",
      34669
    ],
    [
      "VERTEX_STATIC",
      "정점 계산 및 코드 근거",
      5766
    ],
    [
      "VISUAL_FIRST_FRAME",
      "기존 PNG 첫 프레임 시각 관찰",
      9705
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
Library: libfile_40a6eeaa9fa881919fd3f49811eae16b
ZIP SHA256: 6487589cf1ef4fdb1b8fed45e3e8a565287eb94234e5baf450090336a30bf31b
