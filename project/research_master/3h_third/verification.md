# 3-H 종합 검수 3차 — 검색·조회·출처 역추적 실용성
기준 DB: 3-G 완료 SQLite SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab.
선행 3-H 2차 체크포인트 확인. 고정 main 176f7f34de2336eb7984c4734e97b6eb156c19f4.
읽기 전용 검사이며 신규 원본 추출·신규 연구값 생성·정본 및 본체 DB 수정 없음.
## 실제 검사
- topic_values 뷰 2,366,870개 전수 집계. 규칙 121,731개별 기준 물리 topic_member 수량과 비교: 불일치 0.
- 주제 45개, 출처 541개. 출처별 첫/마지막 주소 1,082회, 주제별 2개 90회 등 표본 1,193회(고유 주소 1,172개)의 직접 대표 payload, 조건, 정규화, 단위, 대안, 주제 보고서 및 출처 인용 역추적 검사.
- 2,282개 출처 단위 인용 뷰를 원장과 전수 비교. 기존 근거 문서 140개 실제 바이트 해시 확인, 49개 지식 요약의 근거 및 제한 필드 확인.
- 3-D 보류 주소 11개는 명시적으로 held를 반환하고 대표값을 발급하지 않음. 존재하지 않는 주소와 구별.
- 단어 기반 메타데이터 검색 12개, 한글/주제명 검색 5개, 출처 내부 모델명 검색 4개, 전체 저장된 값/조건 문자열 검색 추가 검사. 실제 가구의 개별 정체나 대응이 확정된 것은 아니다.
## 조회 도구
Python 표준 라이브러리만 사용. DB는 mode=ro, query_only. 모든 CLI 출력은 JSON; 원본 조건/값 및 정규화 표현을 분리한다. 결과 limit은 1~1000.
```bash
python query.py /path/MC_3G_Fourth.sqlite topics 텍스처
python query.py /path/MC_3G_Fourth.sqlite sources shelf --limit 20
python query.py /path/MC_3G_Fourth.sqlite rules uv --topic UV_DECL --limit 10
python query.py /path/MC_3G_Fourth.sqlite values --topic UV_DECL --limit 3
python query.py /path/MC_3G_Fourth.sqlite asset template_shelf_body.json --sid 2298
python query.py /path/MC_3G_Fourth.sqlite content cabinet --limit 5
python query.py /path/MC_3G_Fourth.sqlite trace 150 table 1911 8 ''
python query.py /path/MC_3G_Fourth.sqlite held
```
검색 용어는 제목·필드·계약·경로 또는 실제 저장된 값/조건의 문자열 일치로만 취급한다. 전역 내용 검색은 전체 DB 스캔 가능, 느릴 수 있다. 검색 결과 0은 해당 문자열을 조회 위치에서 찾지 못했다는 뜻이지 관련 연구 부재가 아니다. 출처 단위 인용이나 주제 보고서만으로 개별 값의 증명을 강제하지 않는다. raw_hash, evidence_json 등 부재는 전체 근거 부재와 동일하지 않다. 3-H 2차 검색 후보 태그는 기존 별도 감사 CSV를 참조.
## 재현
본 ZIP은 감사 자료와 조회 스크립트이며 DB 본체가 없다. 3-G 완료 DB, 3-H 2차 폴더, g1/g2/g3/g4의 evidence 폴더를 준비.
sha256sum -c SHA256SUMS.txt
python audit.py /path/MC_3G_Fourth.sqlite /path/h2 /path/3G_evidence_root /path/output
python content_audit.py /path/MC_3G_Fourth.sqlite /path/output
## 다음
3-H 4차: 선행 체크포인트 독립 재복원·논리/물리 검증·최종 감사. 이번에는 실제 독립 재복원 미실시. 3-I 163773개는 별도 보류.

## 추가 전역 검색 결과
cabinet 5,505, sofa 30,514, chair 82,713, shelf 124,566, bed 178,378, lamp 10,996 주소의 저장된 값/조건에서 해당 문자열을 찾음. 6개 비어 있지 않은 결과의 미리보기 30건 역추적 성공. 이는 부분 문자열 검색이므로 bed가 embedded 등의 단어 내부에도 포함될 수 있고, 중복 및 참고 자료 포함 가능. 가구 종류별 고유 개수나 독립 근거 수로 계산하지 않는다.

## verification.json
{
  "db_sha256_before": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "prior_checkpoint_verified": true,
  "all_topic_view_rows": 2366870,
  "all_rule_count": 121731,
  "all_rule_count_mismatches": 0,
  "named_semantic": 849971,
  "raw_hash_present": 794596,
  "payload_evidence_json_present": 1616102,
  "definition_receipt_present": 849971,
  "recorded_unit": 584096,
  "db_sha256_after": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "db_unchanged": true,
  "source_endpoints_tested": 1082,
  "distinct_sources_tested": 541,
  "topic_navigation_tests": 90,
  "distinct_topics_tested": 45,
  "keyword_tests": 12,
  "korean_or_topic_label_tests": 5,
  "asset_literal_tests": 4,
  "trace_samples": 1193,
  "distinct_sample_addresses": 1172,
  "source_citations": 2282,
  "report_bytes_verified": 140,
  "knowledge_statements_checked": 49,
  "held_address_tests": 11,
  "not_found_test": true,
  "timings_seconds": {
    "all_rule_view_aggregate": 9.373,
    "topic_catalog_lookup": 0.254,
    "source_endpoint_traces": 0.438,
    "topic_navigation_traces": 5.303,
    "all_source_citations": 0.003
  },
  "external_3I_held": 163773,
  "limitations": "Literal metadata, SID-restricted and global content searches only; results are candidate occurrences, not complete semantic object search. Source-level citations and topic-level reports are not individual-value proof. No new source extraction, no actual independent restoration in this stage.",
  "global_literal_search_tests": 7,
  "global_literal_search_counts": {
    "cabinet": 5505,
    "sofa": 30514,
    "chair": 82713,
    "shelf": 124566,
    "bed": 178378,
    "lamp": 10996,
    "__no_such_research_keyword_3h__": 0
  },
  "global_search_preview_trace_tests": 30,
  "global_search_seconds_including_previews": 32.488
}

## Checkpoint
Library: libfile_2f98baf5a42c8191a6ba2c04032774b5
ZIP SHA256: 33eff4109a44b6f300c963ac304e8a75dbef25ac1f1205de4ff526a2f41d1f58
