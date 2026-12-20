# 3-I 1차 잔여 미확정 주소 처리
3-H 완료 기준 SQLite SHA256 2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab.
Bulk19 주소 원장과 검토 인덱스를 확보하여 163,773개 고유 보류 주소 및 1,288개 출처를 대조. 기존 10,188개 확정은 제외하고 현재 통합 root와 겹침 0. 이전 CSV가 검토 인덱스의 필요근거 문구를 추가 연장한 112,223건은 CSV의 상세 필요근거를 보존. 전수 주소 대조는 전수 의미 심사와 다르다.
## 신규 확정
SID 2536(v51 05_EFFECTIVE_FACE_APPLICATIONS_826.csv) 가마솥 174개 고유 면에 대해 두 필드씩 348개 주소 식별. 보존된 원본 행의 정확한 경로·blob·column·원본 값, 모델 및 provider asset pin, 독립 모델 원장 SID 1394의 원본 행, 기존 대표 sibling element_from의 versioned_leaf_source_face 조건, Bulk19의 C_TEXTURE_DECLARATION 대응 후보를 모두 대조했다.
- 174개 parent_or_self: own_source_geometry / direct_source_geometry를 동일 leaf/provider path+blob 및 원본 모델 원장의 own으로 확인.
- 174개 resolved_texture_source_ref: block/... / minecraft:block/...의 동일 자원 ID 및 기존 텍스처 asset pin 확인. PNG 화소·런타임은 재검증하지 않음.
원문 값, 조건, 기존 충돌 근거를 모두 유지하고 3-I 별도 SQLite overlay에만 확정. 3-H DB와 main, 원본 연구 수정 없음. 대표 연구값 2,366,870개 본체에 직접 합산하지 않는다. 3-B 식별 주소 누계(overlay 포함) 3,652,122/3,815,547=95.71686576%, 3-I 잔여 163,425개. 나머지 의미 보류 유지. 별도 3-D 보류 11 및 3-0 미추출 자료는 범위 밖.
## 복원 및 다음
MC_3I_First_Review.sqlite.zst를 zstd -d로 복원하고 verification.json의 review_sqlite_sha256 대조. queue는 최초 잔여 주소 전체, accepted는 독립 식별 증분, remaining 뷰는 남은 주소. SQLite integrity 및 FK 검사 통과; 별도 실제 압축 해제 및 해시 검사 완료.
다음 우선 후보는 기존 보존 원본행이 남아 있는 1,823개 주소(그 자체로 확정 근거는 아님). 1,010개 독립 원장 연결, 641개 불완전값, 127개 충돌, 31개 대상키 필요, 14개 적용 버전 검토. next_retained_row_candidates.csv 참고.
## 재현 입력
- MC_3B_Bulk19_Review_Checkpoint.sqlite.xz: Library libfile_9e2341ebed448191af1c36b35acfe64c. 압축 해제 SHA256 6b5da4540997f68a17dcca6d255336f7fe24c9f2f20ec320ddd88d2f35b142dd.
- MC_3B_Bulk19_Verified_Increment.zip: Library libfile_b74af87d49fc8191b9ec23d19776cd19. ZIP SHA256 06c02e435869162619614f29a6592621bb796f8575ff72f12e3f642e73d49356.
- 3-H 완료 DB (3-H 합본 및 3-F 7차에서 복원).
- python audit.py /path/bulk19.sqlite /path/unzipped_increment /path/MC_3G_Fourth.sqlite /path/new_output
- zstd -3 /path/new_output/MC_3I_First_Review.sqlite
- python verify.py /path/new_output /path/MC_3G_Fourth.sqlite

## verification.json
{
  "input_bulk19_review_sha256": "6b5da4540997f68a17dcca6d255336f7fe24c9f2f20ec320ddd88d2f35b142dd",
  "input_3h_db_sha256": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab",
  "input_unchanged": true,
  "old_pending_addresses": 173961,
  "prior_accepted_excluded": 10188,
  "baseline_remaining": 163773,
  "queue_address_reconciliation": 163773,
  "queue_unique": 163773,
  "source_ledgers": 1288,
  "overlap_existing_root": 0,
  "targeted_semantic_rechecks": 348,
  "newly_identified_overlay": 348,
  "remaining": 163425,
  "identified_3B_cumulative_including_overlay": 3652122,
  "universe": 3815547,
  "identification_rate_pct": 95.71686576000768,
  "rules": {
    "PINNED_SELF_PROVIDER_EQUIVALENCE": 174,
    "PINNED_TEXTURE_NAMESPACE_EQUIVALENCE": 174
  },
  "completion_class_before": {
    "additional_source_or_research": 161587,
    "no_individual_subject_or_value": 2186
  },
  "completion_class_remaining": {
    "additional_source_or_research": 161239,
    "no_individual_subject_or_value": 2186
  },
  "stage_progress": [
    [
      "1-1",
      37064,
      0,
      37064
    ],
    [
      "1-2",
      96271,
      348,
      95923
    ],
    [
      "1-3",
      28097,
      0,
      28097
    ],
    [
      "1-4",
      2182,
      0,
      2182
    ],
    [
      "1-5",
      159,
      0,
      159
    ]
  ],
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "review_sqlite_sha256": "eafa9770e325108a69f7db9b9d8dcd4a9b1cab6b92aa6529ded2254ccf640594",
  "master_modified": false,
  "limitations": "Only two exact address-level correspondence types at SID 2536 confirmed. No promotion of new observations, no semantic deduplication with existing representative values, no master write. All 163773 addresses reconciled, not semantically reverified. Other holds unchanged, including historically incomplete and no individual subject/value.",
  "compressed_sha256": "eda4c93fb37a336e2a0ecfd9bbbc8a192da3c2800c12345370695016516570d5",
  "independent_restore_hash_match": true,
  "distinct_face_subjects": 174,
  "independent_disposition_mismatches": 0,
  "next_existing_table_row_context_candidates": 1823,
  "next_existing_table_row_context_candidates_by_hold": {
    "ORIGINAL_SUBJECT_KEY_NEEDED": 31,
    "APPLICABILITY_OR_VERSION_NEEDS_CORROBORATION": 14,
    "INDEPENDENT_LEDGER_LINK_NEEDED": 1010,
    "CONFLICTING_RETAINED_EVIDENCE": 127,
    "UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE": 641
  }
}

## Checkpoint
Library: libfile_72701a6661008191a0eae7e14f443d65
ZIP SHA256: 6cb8dee3aecb542aa89046a71c30718f2748007eddb29bc50bbd83e7c9e47e22
