# 3-I 분류 전환 — 잔여 주소 일괄 분류
3-I 2차 이후 163,336개 잔여 주소 전수 분류(1,288개 원장, 5,894개 출처·필드·보류사유 그룹). 3-H 정본의 기존 selected 2,366,870개 주소를 한 번 스캔하여 동일 원장·섹션·필드명, 동일 분야·필드명 보유 수를 계산. JSON은 마지막 비수치 경로 토큰을 필드명으로 사용. 이는 어휘적 분류/범위 비교이며 정확한 대상·단위·조건·값의 의미적 중복이나 누락 증명이 아니다.
## 분류
A: 제작 관련 후보 필드, 동일 원장의 같은 섹션·필드명 selected 없음 73,779.
B: 제작 관련 후보 필드, 동일 원장 같은 섹션·필드명 selected 존재 12,602. 동일 대상/값을 보장하지 않는다.
C: 집계·맥락·검수·출처 메타데이터 후보 12,278. 증거 자료로 보존.
D: 필드명 불명확, 규칙 미분류, null 의미 확인 필요 30,171. 필요 시 검토.
E1: not_rechecked 명시 31,299. 실제 연구값이 아님.
E2: 기존 원장에서 개별 대상/값이 없거나 N/A, 그룹/문서 범위 판정 2,186. 기존 분류 유지.
E3: 미관찰·불완전값 1,021. 새로운 연구값으로 승격하지 않음.
C/E 총 46,784개는 개별 식별률 향상을 위한 반복 검토에서 후순위화한다. 삭제 결정이 아니다.
## 우선 검토 제안
가구 모드 A (1-3·1-4) 19,313개, 895개 출처·필드·보류사유 그룹 중 같은 분야의 동일 필드명도 없는 11,725개/530개 그룹을 먼저 검토. 별칭/동의어·다른 출처의 동일 의미가 충분히 있을 수 있으므로 실제 누락 추정치 아님. 개인 주소 확정 반복이 아니라 원장/필드 그룹 단위로 기존 45개 주제 도감 범위와 대응검사 권장. B와 D는 필요시 검토; 모든 주소 원문은 3-I 1차 queue와 2차 delta에서 보존.
## 산출물
classified_addresses.csv.gz 모든 잔여 주소의 정확한 키와 분류, source_field_groups.csv 그룹별 집계, priority_mod_field_groups.csv 우선 후보, existing_topic_coverage.csv 기존 주제별 member 주소 수. 주제별 중복 소속 가능: 합산 금지.
검증: 부모 체크포인트와 3-H 정본의 SHA256 전후 동일, 주소 중복 0, 163,336개 분류/재독출 일치, 신규 식별 0, 폐기 0. 원본 연구/정본 DB/main 변경 없음. classify.py는 작업 디렉터리 입력 세 파일을 사용해 원장 단위 분류를 재현한다(후속 우선순위 집계는 priority_mod_field_groups.csv).

## verification.json
{
  "input_hashes": {
    "i1/MC_3I_First_Review.sqlite": "eafa9770e325108a69f7db9b9d8dcd4a9b1cab6b92aa6529ded2254ccf640594",
    "i2/MC_3I_Second_Delta.sqlite": "e223f465f8bc7d3a5ab4e23ce0445f9172ccaca3d1a565e9e3596e7539e5fe36",
    "g4/MC_3G_Fourth.sqlite": "2cd63a7327ec0564d8202fc8eafa068e759eed909aa4cfd974d6559d0e570bab"
  },
  "remaining_addresses": 163336,
  "classified_addresses": 163336,
  "classification_rate_pct": 100,
  "source_ledgers": 1288,
  "source_field_groups": 5894,
  "existing_selected_addresses": 2366870,
  "classification_counts": {
    "A": 73779,
    "C": 12278,
    "D": 30171,
    "B": 12602,
    "E2": 2186,
    "E3": 1021,
    "E1": 31299
  },
  "priority_counts": {
    "A1_mod_model_texture": 19313,
    "A2_vanilla_other": 54466
  },
  "classification_by_stage": [
    [
      "1-1",
      "A",
      20197
    ],
    [
      "1-1",
      "B",
      2196
    ],
    [
      "1-1",
      "C",
      4897
    ],
    [
      "1-1",
      "D",
      9222
    ],
    [
      "1-1",
      "E2",
      491
    ],
    [
      "1-1",
      "E3",
      61
    ],
    [
      "1-2",
      "A",
      34190
    ],
    [
      "1-2",
      "B",
      5863
    ],
    [
      "1-2",
      "C",
      5640
    ],
    [
      "1-2",
      "D",
      16215
    ],
    [
      "1-2",
      "E1",
      31299
    ],
    [
      "1-2",
      "E2",
      1679
    ],
    [
      "1-2",
      "E3",
      948
    ],
    [
      "1-3",
      "A",
      18423
    ],
    [
      "1-3",
      "B",
      3939
    ],
    [
      "1-3",
      "C",
      1128
    ],
    [
      "1-3",
      "D",
      4591
    ],
    [
      "1-3",
      "E2",
      16
    ],
    [
      "1-4",
      "A",
      890
    ],
    [
      "1-4",
      "B",
      602
    ],
    [
      "1-4",
      "C",
      574
    ],
    [
      "1-4",
      "D",
      108
    ],
    [
      "1-4",
      "E3",
      8
    ],
    [
      "1-5",
      "A",
      79
    ],
    [
      "1-5",
      "B",
      2
    ],
    [
      "1-5",
      "C",
      39
    ],
    [
      "1-5",
      "D",
      35
    ],
    [
      "1-5",
      "E3",
      4
    ]
  ],
  "newly_identified": 0,
  "remaining_after_classification": 163336,
  "existing_data_deleted": 0,
  "inputs_unchanged": true,
  "duplicate_classification_addresses": 0,
  "limitations": "Classification uses lexical field and exact same-source section/field selected address coverage, not subject equivalence or semantic proof. A candidate absent in same source is not proven missing in the integrated knowledge base; B is not proven duplicate. Contextual group remains preserved. No new extraction, no source deletion or master modification.",
  "mod_priority_source_groups": 895,
  "mod_priority_source_ledgers": 199,
  "mod_priority_stage_name_gap_groups": 530,
  "mod_priority_stage_name_gap_addresses": 11725,
  "mod_priority_stage_name_gap_ledgers": 175,
  "context_and_non_observation_deprioritized": 46784
}

## Checkpoint
Library: libfile_f2bef4f2f79c8191818604013f56633d
ZIP SHA256: a62c2717ccd8cbfaec8a60adc48812cf81bf91cea5dd34dcfb3c726d0b90c11d
Independent restore and full address-set comparison passed.
