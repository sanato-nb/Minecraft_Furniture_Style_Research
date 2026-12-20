# 3-I 잔여 연구 통합 검토본

3-H 정본에 대한 별도 SQLite 증분이다. 3-I 시작 주소 163,773개를 모두 담고 주소별 확인 수준과 출처를 단일 파일에서 조회할 수 있다. 출처는 고정 원장 경로와 Git blob으로 연결된다.

| 뷰 | 포함 범위 | 주소 |
|---|---|---:|
| verified_identity | 기존 3-I 식별 증분 | 1,147 |
| linked_evidence | 기존 UV 좌표·텍스처 끝점에 연결한 대조 근거 | 510 |
| intra_ledger_review | 동일 원장 내부 합계·텍스처 연결의 일치 기록 | 2,612 |
| further_review | 추가 근거 필요 또는 기존 증거 충돌 | 124,998 |
| archive_records | 미검사·해당 없음·불완전·문서 범위 기록 | 34,506 |

master_link에는 510개 주소의 정본 근거 위치 680건이 포함된다. UV 340개는 원본 UV에, 재질 연결 170개는 기존 시작 슬롯과 끝 텍스처에 각각 연결된다. 재질 체인의 중간 단계까지 검증한 것은 아니다. 원장 내부 대조 2,612곳은 기존 확정 수치에 합산하지 않는다. 별도로 원장 내용 분석 383개 주소의 근거와 제작 지식 4항목을 포함한다. 주소가 중복되는 근거 층은 증거 테이블에서 각각 보존된다.

progress 뷰는 분야별로 집계하고, further_review 뷰는 후속 검토 주소를 제공한다. 이 보완본은 정본에 병합하기 전에도 독립적으로 열 수 있다. 원본 파일의 폐기와 이동은 전체 작업 종료 이후로 보류한다.
{
  "counts": {
    "address": 163773,
    "verified_identity": 1147,
    "linked_evidence": 510,
    "intra_ledger_review": 2612,
    "further_review": 124998,
    "archive_records": 34506,
    "evidence": 4652,
    "production_note": 4,
    "master_link": 680
  },
  "address_overlap_with_master": 0,
  "sqlite_integrity": "ok",
  "foreign_key_errors": 0,
  "master_mode": "read_only",
  "review_sha256": "c197ab5d1fd66307d483ece3d89918888e59bfce0568c6c7f93c65a1cafc2b08"
}

Library: libfile_7c4a7d390b748191955c6bd11d3c0b7a
ZIP SHA256: a9d166f2a4763af3b5704cb80fa4ba7eb7dc00127641ba6fea0f4f7c90cfef45
