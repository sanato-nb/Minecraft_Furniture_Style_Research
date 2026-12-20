# 3-H 종합 검수 최종 — 4차 독립 복원 및 논리 대조
기준: 3-G 종료 DB SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab.
고정 main 176f7f34de2336eb7984c4734e97b6eb156c19f4. 3-H 4차는 정본을 변경하지 않는 독립 복원 검수.
## 결과
- 3-F 7차 전체 압축 SQLite 및 3-F 종료 증분, 3-G 1~4차 증분을 실제 원본 ZIP에서 독립 디렉터리에 해제하고 기존 build.py를 순차 실행했다. 3-H 1~3차 검수 ZIP도 CRC 및 체크섬을 확인했다.
- 복원 단계 6/6의 물리 SHA256이 기존 기대값과 일치. 최종 파일 크기 3,181,694,976바이트, SQLite 3.55.0.
- 원래 최종 DB와 독립 복원본의 SQLite 스키마 및 모든 17개 물리 테이블의 전체 행/열을 PK 순서로 직접 비교: 11,020,243행, 불일치 0.
- 최종 독립 복원본 integrity_check=ok, foreign_key_check 위반 0.
- 대표값 2,366,870개, 주제 색인 2,366,870개, 주제 45, 규칙 121,731, 근거 보고서 140, 지식 요약 49. 3-D 보류 11 유지.
- 3-H 완료는 통합 자료의 정리·구조화·조회·복원 검수 완료이며 모든 과거 원장 값의 독립 재측정, 원본 2,911개 전부의 신규 추출·공식 백과 이관 완료를 뜻하지 않는다. 3-0 및 3-I 보류는 별도 유지.
## 이 합본의 구성과 필요 선행 파일
본 ZIP에는 감사 기록과 3-F 종료 증분, 3-G 1~4차 증분, 3-H 1~3차 감사 ZIP을 포함한다. 대용량 3-F 7차 전체 압축 DB는 중복 저장하지 않는다.
필수 선행 파일: MC_3F_Seventh_Checkpoint.zip (Library libfile_e88ac978ffe08191ae22ad82c1cd9fb9), SHA256 c7f89fc0cdf85225c92e94464cb6e47edd707b0b95adee74ef537a4d63616c6f.
## 독립 복원 안내
Python 3, zstd, unzip 필요. 동시에 2개 DB 사본을 두기 위해 최소 약 7 GB 여유 필요. 아래는 실제 검수에서 실행된 순서이며 파일을 원본과 분리해서 작업한다. 각 패키지는 파일명이 겹치므로 반드시 서로 다른 폴더에 해제한다.
1. 본 합본을 해제하고 SHA256SUMS.txt를 체크한다. 선행 F7 ZIP을 같은 폴더에 놓는다.
2. F7을 f7/, 3-F 종료 증분을 f8/, 3-G 각 증분을 g1/, g2/, g3/, g4/에 해제한다. f8은 DELTA_SHA256SUMS.txt, g1~g4는 SHA256SUMS.txt로 검증한다. f7의 원본 DB 해시는 압축 해제 후 확인한다.
3. 아래 순서대로 원래 패키지의 스크립트를 실행한다. 작업 DB가 이미 존재하지 않아야 한다.
```sh
zstd -d f7/MC_3F_Structured_Seventh.sqlite.zst -o f7.sqlite
python f8/build.py f7.sqlite f8.sqlite
python g1/build.py f8.sqlite g1.sqlite
python g2/build.py g1.sqlite g2.sqlite
python g3/build.py g2.sqlite g3.sqlite
python g4/build.py g3.sqlite MC_3G_Fourth.sqlite
```
각 단계의 결과 해시는 restore_stages.csv와 비교한다. 전체 단계의 원본 DB를 유지하려면 약 19GB 이상이 필요하며, 공간 절약을 위해 각 정상 해시 확인 후 자신이 새로 만든 이전 단계 사본만 정리할 수 있다. 기존 보관 파일은 삭제하지 않는다. SQLite 버전에 따라 물리 해시가 달라질 수 있으며, 불일치 시 동일하다고 확정하지 않는다.
4. 최종 SHA256 확인. SQLite PRAGMA integrity_check 및 foreign_key_check 검사. 3-H 3차 ZIP의 query.py로 검색한다.
5. 본 회차 감사 코드를 재실행하려면 별도의 원래 완료 DB를 포함한 작업 경로 구조와 선행 ZIP 전체가 필요하다. `python restore_audit.py <원래 작업경로> <출력폴더> <임시공간A> <임시공간B>` (기본 /tmp, /dev/shm). 각각 3.3GB 이상의 임시공간을 제공해야 한다. 감사 코드는 새 임시 파일을 만든 뒤 비교하고 정리한다.
## 후속
3-H 정규 종합 검수를 종료한다. 3-I 미확정 주소 163,773개 및 3-0 미추출/미분류 자료는 별도 보존하고, 근거 없이 확정하지 않는다. 정본 백과사전 수정 및 신규 추출은 이번 회차 범위가 아니다.

## verification.json
{
  "sqlite_version": "3.55.0",
  "archive_count": 9,
  "archive_crc_verified": 9,
  "manifest_files_verified": 427,
  "restore_stages": 6,
  "stage_byte_identical": 6,
  "restored_final_sha256": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "reference_final_sha256": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "original_db_unchanged": true,
  "logical_tables_equal": 17,
  "logical_rows_compared": 11020243,
  "mismatched_rows": 0,
  "schema_equal": true,
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "counts": {
    "payload": 2369519,
    "recovery3_context": 37174,
    "recovery3_source": 70,
    "recovery_row": 249227,
    "recovery_source": 31,
    "root": 2366881,
    "selected": 2366870,
    "semantic_scope": 286401,
    "semantic_source": 71,
    "semantic_value": 849971,
    "source": 2911,
    "source_citation": 2282,
    "topic_catalog": 45,
    "topic_evidence": 140,
    "topic_knowledge": 49,
    "topic_member": 2366870,
    "topic_rule": 121731
  },
  "selected_topic_members": 2366870,
  "topic_view_rows": 2366870,
  "missing_topic_member": 0,
  "incorrect_rule": 0,
  "report_bytes_verified": 140,
  "query_smoke_tests": [
    [
      "topic_search",
      3
    ],
    [
      "asset_search",
      5
    ],
    [
      "held_search",
      11
    ]
  ],
  "held_3D": 11,
  "held_external_3I": 163773,
  "limits": "Restoration starts from archived 3-F seventh full SQLite; not reconstruction from all original research files. 3-0 and 3-I held datasets are external to this SQLite. No new extraction, no official encyclopedia transfer, no reference DB changes."
}

## Checkpoint
Library: libfile_1f13fd94c4f88191b34e802b66dadc02
ZIP SHA256: 44a205dfe0db99498a2e698ed3d0a733f86209d5f3ad53dbb055cacc9d816d40
