# 3-H 종합 검수 2차 — 대안 조건 및 넓은 주제 세분 탐색 검수
기준: 3-G 완료 SQLite SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab. 3-H 1차 체크포인트와 고정 main 176f7f34de2336eb7984c4734e97b6eb156c19f4.
읽기 전용. 신규 원본 추출·정본 DB 수정·기존 연구값 병합/삭제·이미지 생성 없음.
- 36개 v48 조건 대안을 두 payload 및 보존 CSV 원본 행에 각각 대조: 모델 전체 경로, 원본 Git blob, 원장 blob, 필드, 값, 13개 확장 맥락(468개 필드 대조) 일치. 원본 자체 요소 14, 명시 UV 면 68 집계가 기존 v48 보고서와 일치. 상속 기하와 PNG 측정을 새로 확인한 것이 아니다. 양쪽 조건 표현은 보존.
- 넓은 주제 7개, 119426개 대표 주소, 60614개 정확 주소/필드 규칙을 실제 SQL로 전수 조회. 원장·section·계약·필드/포인터·대표 payload·정규화 연결·JSON 파싱 및 출처 분야를 대조. 1차 목록과 주제-출처-보고서별 수량 일치. 기존 분류는 그대로 둔다.
- 1088개 필드 서명에 대한 보조 검색 후보 태그를 규칙별 기록. 태그는 필드명·포인터 및 명시 계약 기반 탐색 보조로만 사용한다. 개별 의미 재확정이나 공식 주제 재분류가 아니다. 복수 태그 합계는 중복 포함. 보고서 140개 실제 바이트 해시 확인, 이번 후보에는 58개 문서/266개 조합. 78개 조합(42200개 주소)은 원장 파일명이 문서에 실제 명시되고 나머지 188개(77226개 주소)는 문서 범위 연결로만 유지한다. 파일명 명시도 개별 값의 직접 증거를 뜻하지 않는다.
- DB 전후 SHA256 동일. 기존 3-D 보류 11, 3-I 보류 163773 유지.
## 파일
context_36.csv, broad_rule_audit.csv, field_signature_audit.csv, source_report_audit.csv, topic_summary.csv, secondary_facet_summary.csv, verification.json, audit.py
## 재현
본 ZIP은 별도 검수 기록으로 DB 본체나 증분 수정이 없음. 기존 3-G 완료 DB 및 3-H 1차 폴더, 3-G의 g1/g2/g3/g4 evidence 폴더를 준비한다.
sha256sum -c SHA256SUMS.txt
python audit.py /path/MC_3G_Fourth.sqlite /path/h1 /path/3G_evidence_root /path/output
## 다음
3-H 3차: 검색/조회·근거 추적 실용성 검사 및 독립 복원 검증. 현재 3-H 2차의 지정 후보 전수 검사는 종료했지만 모든 값의 의미 및 출처 원본을 재검증했다는 뜻은 아니다. 3-H 전체 종료 선언 금지.
{
  "db_sha256_before": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "db_sha256_after": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "db_unchanged": true,
  "prior_audit_checksum_verified": true,
  "docs_byte_verified": 140,
  "context_candidates": 36,
  "context_full_row_matches": 36,
  "context_expanded_fields": 468,
  "context_own_elements_total": 14,
  "context_explicit_faces_total": 68,
  "broad_members_checked": 119426,
  "broad_rules_checked": 60614,
  "broad_topic_source_report_groups": 266,
  "broad_report_count": 58,
  "exact_filename_report_groups": 78,
  "exact_filename_report_members": 42200,
  "field_signatures": 1088,
  "secondary_facet_candidate_members": 119426,
  "broad_only_members": 0,
  "topic_members": {
    "RUNTIME_ENGINE_LOG": 10986,
    "CROSS_AUDIT": 31678,
    "STYLE_REPLAY": 37344,
    "PINNED_SOURCE_DECLARATION": 16582,
    "REVIEW_SCOPE": 10858,
    "EXCEPTION_SCOPE": 172,
    "LEGACY_RESEARCH_LEDGER": 11806
  },
  "summary": [
    {
      "topic": "CROSS_AUDIT",
      "disposition": "candidate_search_facets",
      "members": 31678
    },
    {
      "topic": "EXCEPTION_SCOPE",
      "disposition": "candidate_search_facets",
      "members": 172
    },
    {
      "topic": "LEGACY_RESEARCH_LEDGER",
      "disposition": "candidate_search_facets",
      "members": 11806
    },
    {
      "topic": "PINNED_SOURCE_DECLARATION",
      "disposition": "candidate_search_facets",
      "members": 16582
    },
    {
      "topic": "REVIEW_SCOPE",
      "disposition": "candidate_search_facets",
      "members": 10858
    },
    {
      "topic": "RUNTIME_ENGINE_LOG",
      "disposition": "candidate_search_facets",
      "members": 10986
    },
    {
      "topic": "STYLE_REPLAY",
      "disposition": "candidate_search_facets",
      "members": 37344
    }
  ],
  "reclassified_primary_members": 0,
  "new_research_values": 0,
  "held_3D": 11,
  "held_3I": 163773,
  "limits": "Facet candidates are field-name navigation only, not verified alternate semantic classification. Report associations are scope-level unless exact filename mentioned; no proof of individual value from filename alone. All prior values/contexts and broad topics remain unchanged."
}


## Checkpoint
Library: libfile_e9c88dad6f4c8191985722e9e99c1155
ZIP SHA256: 41377305b8d41c53dbbfced55311da546a469c0a2aaca2274b8c43a6570d4762
