# 3-G 2차 — 바닐라 주제별 연구 지식 연결
기준: 3-G 1차 DB SHA256 43930cc5a7d5fdb710cb8a51ece03f770ecc85d103a06c9f878eaa93b5f52e5c.
고정 main: 176f7f34de2336eb7984c4734e97b6eb156c19f4.
신규 대표 연구값 587,475개: 1-1 142,329, 1-2 445,146. 누적 1,852,303 / 2,366,870 (78.2596%), 정식 분모 중 잔여 514,567.
1차 데이터와 기존 조건/출처/단위/의미 표현을 유지. 신규 규칙은 출처 SID·섹션·계약·필드 조합에 한정하고 연구 문서 근거의 SHA 검증을 수행했다. 원본 값이 아니라 주제 색인만 추가하였다. 과거 누적 원장 중복을 독립 실적 또는 동일 지식의 증거로 합산하지 않는다.
신규 주제 10, 규칙 709, 검증 근거 47개, 문서 기반 정의·기존 관찰 요약 11개. 누적 주제 31, 규칙 1034, 근거 58, 지식 요약 29.
정적 투영, 코드 기반 계산, 원본 픽셀, 시각 접촉시트와 실제 게임 관찰의 차이를 유지한다. 공식 JAR 인증 및 게임 런타임 미검증 상태를 성공으로 변경하지 않는다.
별도 보류 3-D 11개와 외부 3-I 163773개는 이 주제 연결 대상이 아니다. 신규 원본 추출 및 이미지 생성 없음. main 및 정본 DB 변경 없음.
## 복원
이 ZIP은 공간 절약형 증분 체크포인트로 완성 DB 본체가 포함되지 않는다.
선행 3-G 1차 완성 DB는 MC_3G_First_Delta_Checkpoint.zip (Library libfile_4428020251f08191bd65e24d54f21916, SHA256 16049c89de8e0b645995e5a27dc17228dfcbf760631e3a2b7f8417c86b9dc12a)과 해당 안내서에 명시된 3-F 선행 패키지에서 복원한다.
별도 작업 디렉터리에 이 ZIP을 해제한 뒤 다음을 수행한다.
1. sha256sum -c SHA256SUMS.txt
2. 선행 3-G 1차 DB의 SHA256 확인
3. python build.py /path/MC_3G_First.sqlite MC_3G_Second.sqlite
4. python verify.py MC_3G_Second.sqlite /path/MC_3G_First.sqlite
5. db.sha256과 비교. SQLite 버전 차이로 물리 바이트가 달라질 수 있으므로 논리 검증도 확인한다.
원래 생성 DB의 SHA256: fec3f49d3a93a9875fbd2dc5baade0bbe5f1c3e527fc4dd2500e1c5fe75fbd8c
완성 DB는 실제 생성 및 논리/무결성 검증을 수행했으나 증분 ZIP에서 별도 물리 재복원하지 않았다.
## 다음
1-2 잔여 320086, 1-3 잔여 165630, 1-1 잔여 7425, 1-5 잔여 21426에 대한 문서 근거 검토 및 주제 통합. 근거 부족은 보류.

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
      "before": 21,
      "after": 31,
      "missing_or_changed": 0
    },
    "topic_evidence": {
      "before": 11,
      "after": 58,
      "missing_or_changed": 0
    },
    "topic_knowledge": {
      "before": 18,
      "after": 29,
      "missing_or_changed": 0
    },
    "topic_member": {
      "before": 1264828,
      "after": 1852303,
      "missing_or_changed": 0
    },
    "topic_rule": {
      "before": 325,
      "after": 1034,
      "missing_or_changed": 0
    }
  },
  "previous_topic_linked": 1264828,
  "new_topic_linked": 587475,
  "selected": 2366870,
  "topic_linked": 1852303,
  "remaining": 514567,
  "topic_count": 31,
  "rules": 1034,
  "evidence_documents": 58,
  "knowledge_statements": 29,
  "target_sources": 113,
  "target_remaining": 0,
  "stage_coverage": [
    [
      "1-1",
      149754,
      142329,
      7425
    ],
    [
      "1-2",
      765232,
      445146,
      320086
    ],
    [
      "1-3",
      1131275,
      965645,
      165630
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
      0,
      21426
    ]
  ],
  "new_stage_coverage": [
    [
      "1-1",
      142329
    ],
    [
      "1-2",
      445146
    ]
  ],
  "new_target_sources": 68,
  "new_target_remaining": 0,
  "topic_coverage": [
    [
      "COLORMAP",
      "바이옴 컬러맵 원본",
      1280
    ],
    [
      "ELEMENT_GEOMETRY",
      "요소 좌표·회전·경계",
      98642
    ],
    [
      "FACE_DECL",
      "면 방향 및 컬링 선언",
      44481
    ],
    [
      "FURNITURE_COMPARISON",
      "가구 표본 구조·재질 비교",
      21209
    ],
    [
      "INHERITANCE",
      "모델 상속",
      53033
    ],
    [
      "MODEL_GEOMETRY",
      "모델 적용 형상 및 경계",
      212558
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
      26011
    ],
    [
      "PRIOR_FACE_EVIDENCE",
      "선행 면 근거 연결",
      12339
    ],
    [
      "RUNTIME_SPRITE",
      "런타임 스프라이트 관찰 및 후보",
      1564
    ],
    [
      "SEAM_PIXEL",
      "원본 화소 이음새 비교",
      21360
    ],
    [
      "SOURCE_FACE_SCOPE",
      "원본 면·UV 연결 및 검증 범위",
      82017
    ],
    [
      "STATE_CONNECTION",
      "연결 상태 분류",
      2316
    ],
    [
      "STATE_DOMAIN",
      "관찰된 상태 속성 범위",
      16657
    ],
    [
      "STATE_MULTIPART",
      "멀티파트 조건 조합",
      6336
    ],
    [
      "STATE_OPTION",
      "상태 모델 적용 옵션",
      491927
    ],
    [
      "STATE_RULE",
      "상태 선택 규칙",
      159472
    ],
    [
      "STATIC_FACE_PROJECTION",
      "정적 상태 면·좌표 투영",
      78996
    ],
    [
      "STATIC_STATE_TRANSITION",
      "정적 상태 전환 후보",
      4944
    ],
    [
      "STYLE_CANDIDATE",
      "원본 형상·시각 기반 제작 유형 후보",
      20000
    ],
    [
      "TEXTURE_BIND",
      "면의 텍스처 슬롯 연결",
      113160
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
      320
    ],
    [
      "UV_PIXEL",
      "UV 사각형 원본 화소",
      180846
    ],
    [
      "VERTEX_STATIC",
      "정점 계산 및 코드 근거",
      5208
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
Library: libfile_bbfec3fbdf38819195c1a13600369262
ZIP SHA256: f53dc7ce441842fe300b0f94d1436225768c525289fbb1818922c09ba21716c1
