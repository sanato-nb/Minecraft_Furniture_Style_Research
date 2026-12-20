# 3-I 2차 — 원본 행이 보존된 미확정 주소 검토
3-I 1차 checkpoint 기준 163,425개 잔여 중 원본 행이 보존된 1,823개를 전수 대조했다. 주소·컬럼·값 원문·고정 원장 blob/SHA256 영수증 일치 확인. 89개 신규 주소 식별(모두 1-2), 1,734개 여전히 보류. 누적 437/163,773, 잔여 163,336.
- SID 2555 v52 face ledger 81개: geometry_is_inherited
- SID 2536 v51 face ledger 8개: parent_or_self
- 원본 leaf/provider의 정확한 경로+blob, 독립 모델 기하 원장(다른 SID)의 상태·요소 수, 기존 Bulk19 캐시의 동일 leaf/provider 상태(1397 source_records 근거), 기존 대표 sibling의 원문 값을 동시에 대조했다. 런타임 렌더링, PNG 픽셀, 실제 UV 등은 새로 확인하지 않았다.
- 641개 not_rechecked 등의 미검사 표시는 실제 연구값으로 승격하지 않음. 127개 충돌, 14개 적용 조건, 31개 UV 원본 대상, 기타 독립 근거 부족 모두 보류. 710개는 해당 모델/기하 제공자 조합의 기존 캐시 일치 근거 부재 또는 충돌로 보류.
- 89개는 주소 수준의 식별 증분이며 새로운 연구값 추출이나 통합 대표값 개수의 증가로 간주하지 않는다. 3-H 정본 DB, main, 3-I 1차 모두 변경하지 않았다.
## 복원
이 ZIP은 독립 증분이며 기존 3-I 1차 체크포인트(보관함 libfile_72701a6661008191a0eae7e14f443d65)가 필요. 1차 review SQLite의 accepted와 2차 Delta의 accepted를 주소 기준으로 합산하고 중복 검사. reviewed 테이블은 심사한 원문 주소와 사유를 기록한다.
python verify.py /path/this_extracted_dir /path/MC_3I_First_Review.sqlite /path/MC_3G_Fourth.sqlite
audit.py는 작업 디렉터리의 i1/ 및 g4/ 입력을 기준으로 i2/에 신규 결과를 만든다. 기존 산출물에는 덮어쓰지 않는다.
## 다음 후보
710개 캐시 일치 근거 부족/충돌 주소를 우선 분리(실제 독립 원장 추가 확보 및 동일 의미 검증 필요). 그 밖의 보류는 별도 사유 유지.

## verification.json
{
  "input_hashes": {
    "i1/MC_3I_First_Review.sqlite": "eafa9770e325108a69f7db9b9d8dcd4a9b1cab6b92aa6529ded2254ccf640594",
    "i1/bulk19.sqlite": "6b5da4540997f68a17dcca6d255336f7fe24c9f2f20ec320ddd88d2f35b142dd",
    "g4/MC_3G_Fourth.sqlite": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab"
  },
  "prior_remaining": 163425,
  "reviewed": 1823,
  "reviewed_prior_holds": {
    "ORIGINAL_SUBJECT_KEY_NEEDED": 31,
    "APPLICABILITY_OR_VERSION_NEEDS_CORROBORATION": 14,
    "INDEPENDENT_LEDGER_LINK_NEEDED": 1010,
    "CONFLICTING_RETAINED_EVIDENCE": 127,
    "UNSPECIFIED_OR_INCOMPLETE_RESEARCH_VALUE": 641
  },
  "newly_identified": 89,
  "reviewed_still_held": 1734,
  "holds_by_reason": {
    "uv_measurement_context_not_independent_uv_source_confirmation": 31,
    "renderer_certification_not_inferred_from_source_model": 14,
    "no_general_elements_scope_not_equated_to_no_elements": 52,
    "empty_or_zero_geometry_scope_requires_independent_exact_metric": 74,
    "prior_conflict_requires_predicate_specific_resolution": 127,
    "archived_cache_absent_or_conflict": 710,
    "texture_binding_requires_exact_independent_slot_and_resolution": 47,
    "no_rule_for_exact_predicate": 20,
    "historical_not_rechecked_marker_not_observation": 641,
    "measurement_scope_not_inferred_from_png_status": 18
  },
  "rules": {
    "PINNED_FACE_PROVIDER_STATUS": 89
  },
  "remaining": 163336,
  "cumulative_3i": 437,
  "cumulative_identified_including_overlay": 3652211,
  "universe": 3815547,
  "identification_pct": 95.71919832202302,
  "stage_progress": [
    [
      "1-1",
      37064,
      0,
      37064
    ],
    [
      "1-2",
      95923,
      89,
      95834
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
  "distinct_subject_field_keys": 89,
  "prior_accepted_overlap": 0,
  "master_root_overlap": 0,
  "integrity_check": "ok",
  "foreign_key_violations": 0,
  "inputs_unchanged": true,
  "delta_sha256": "e223f465f8bc7d3a5ab4e23ce0445f9172ccaca3d1a565e9e3596e7539e5fe36"
}

## Checkpoint
Library: libfile_4624a9a075d88191847ada86b8672e29
ZIP SHA256: 11ac6de2a45e501b3d075b0f6cdf7c0770f42a47e0e492e0ac76f750c23533c0
Independent ZIP restore and hash checks passed.
