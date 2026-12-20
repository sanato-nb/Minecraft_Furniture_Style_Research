# 3-G 1차 — 주제별 연구 지식 연결
기준: 3-F 종료 DB, SHA256 efc67722557659a9bcf4bf4eb478833cdc7050763a243f986786c24cc7650850.
고정 main: 176f7f34de2336eb7984c4734e97b6eb156c19f4.
1,264,828 / 2,366,870 대표 연구값 (53.4389%) 주제 연결. 45개 연구 원장의 선택 주소 전수 연결, 325개 정확한 출처·섹션·계약·필드 규칙, 21개 주제, 원본 근거 문서 11개 및 정의·기존 관찰 요약 18개. 1-3 965645 / 1131275, 1-4 299183 / 299183. 잔여 1102042.
주제 연결은 연구값의 통합 조회용 색인이다. 기존 값·조건·출처·단위를 변경하거나 서로 다른 조건을 병합하지 않았다. 18개 지식 문장은 출처 문서 범위와 한계를 함께 저장한다. 주제 멤버가 곧 모든 지식 문장의 증거라는 의미는 아니다.
기존 12개 물리 테이블 전체 행·열 비교 불일치 0, 무결성 ok, FK 위반 0, 미검사 보류 11 및 외부 3-I 163773 유지. 신규 추출, 이미지 생성, main·정본 변경 없음.
## 복원
이 ZIP은 용량 절약형 증분이며 완성 DB 본체는 포함하지 않는다.
필수 3-F 종료 DB는 MC_3F_Seventh_Checkpoint.zip (libfile_e88ac978ffe08191ae22ad82c1cd9fb9) 및 MC_3F_Completed_Delta_Checkpoint.zip (libfile_05ac90e645ac81919e3ce7a1fdea9dbb)의 복원 안내를 별도 폴더에서 실행해 확보한다.
이 ZIP은 다른 폴더에 풀고 다음을 실행한다.
1. sha256sum -c SHA256SUMS.txt
2. 복원한 MC_3F_Completed.sqlite의 SHA256 확인
3. python build.py /path/MC_3F_Completed.sqlite MC_3G_First.sqlite
4. python verify.py MC_3G_First.sqlite /path/MC_3F_Completed.sqlite
5. db.sha256과 비교한다. SQLite 버전 차이로 파일 바이트 차이가 가능한 경우 독립 논리 검증을 실행한다.
원래 실제 생성 DB SHA256: 43930cc5a7d5fdb710cb8a51ece03f770ecc85d103a06c9f878eaa93b5f52e5c.
## 조회
SELECT * FROM topic_coverage;
SELECT * FROM topic_knowledge WHERE topic_id='UV_PIXEL';
SELECT sid,sec,loc,col,ptr,field,effective_value_json,effective_condition_json,representation FROM topic_values WHERE topic_id='UV_PIXEL' LIMIT 20;
다음 작업: 1-2, 1-1 및 1-3 잔여, 1-5 주제 연결. 신규 근거 없이 확정하지 않는다.

## 검증 기록
{
  "unchanged_tables": {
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
    }
  },
  "selected": 2366870,
  "topic_linked": 1264828,
  "remaining": 1102042,
  "topic_count": 21,
  "rules": 325,
  "evidence_documents": 11,
  "knowledge_statements": 18,
  "target_sources": 45,
  "target_remaining": 0,
  "stage_coverage": [
    [
      "1-1",
      149754,
      0,
      149754
    ],
    [
      "1-2",
      765232,
      0,
      765232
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
  "topic_coverage": [
    [
      "ELEMENT_GEOMETRY",
      "요소 좌표·회전·경계",
      27959
    ],
    [
      "FACE_DECL",
      "면 방향 및 컬링 선언",
      12540
    ],
    [
      "FURNITURE_COMPARISON",
      "가구 표본 구조·재질 비교",
      21209
    ],
    [
      "INHERITANCE",
      "모델 상속",
      49495
    ],
    [
      "MODEL_GEOMETRY",
      "모델 적용 형상 및 경계",
      165094
    ],
    [
      "MODEL_REUSE",
      "기하 선언 재사용",
      897
    ],
    [
      "PART_CANDIDATE",
      "후보 부품 분류",
      9525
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
      470752
    ],
    [
      "STATE_RULE",
      "상태 선택 규칙",
      156912
    ],
    [
      "TEXTURE_BIND",
      "면의 텍스처 슬롯 연결",
      12922
    ],
    [
      "TEXTURE_USAGE",
      "텍스처 적용 범위 및 수량",
      47137
    ],
    [
      "UV_DECL",
      "면 UV 선언 및 회전",
      39186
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
      170204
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
Library: libfile_4428020251f08191bd65e24d54f21916
ZIP SHA256: 16049c89de8e0b645995e5a27dc17228dfcbf760631e3a2b7f8417c86b9dc12a
