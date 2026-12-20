# 3-I 값 이름 기반 일괄 검증
162,626개 주소를 자동 규칙에 통과시켰다. 574개 원장 행의 3,122개 주소에서 구체적인 일치 근거를 기록했다. 기존 확정 증분 1,147곳을 제외한 범위다. 이전 내용 검토와 이번 수치 검증은 서로 겹칠 수 있다.

- 셔터 UV 플래그 340곳은 통합 DB의 같은 행에 기록된 원본 UV 사각형에서 반전 및 면적 0 여부를 계산하여 대조했다.
- 셔터 텍스처 체인 170곳은 통합 DB의 시작 슬롯과 최종 경로가 일치한다. 중간 경로는 검증 범위에 포함하지 않는다.
- Another Furniture 재질 원장 112행·448주소는 원장의 체인 양 끝과 원본 슬롯, 최종 참조, 정규화 참조가 서로 일치한다. 동일 원장 내부 검증이다. 양 끝 조건이 일치한 행만 포함한다.
- 면과 UV 수량 2,164곳은 원장 내부 합계·세부 항목 합을 대조했다. 이 중 2,008곳은 바닐라 상태별 면과 UV 영역 집계, 156곳은 의자 면 집계다.
- 34,506곳은 기존 보류 사유를 사용해 미검사·불완전·해당 없음 및 문서 집계 기록으로 따로 보존했다. 내용과 출처는 원장에 남겨 둔다.
- 5,095곳은 기존 충돌 유지, 119,903곳은 추가 증거 필요 상태다.

address_decisions.csv.gz는 전수 주소별 결과를, checked_evidence.jsonl.gz는 계산의 입력 또는 기존 기록을 보존한다. 동일 원장 내부 일치 결과는 독립 검증이나 신규 고유값으로 간주하지 않는다. 실행 시간은 자동 대조 스크립트만 측정했다. 통합용 증분으로 저장하며 정본에 적용하지 않았다. 폐기와 이동은 전체 작업 종료 후로 보류한다.
{
  "all_addresses": 162626,
  "decision_counts": {
    "needs_additional_evidence": 119903,
    "prior_conflict": 5095,
    "archive_context_or_unmeasured": 34506,
    "ledger_chain_corroborated": 448,
    "existing_chain_endpoints_corroborated": 170,
    "existing_uv_corroborated": 340,
    "ledger_arithmetic_corroborated": 2164
  },
  "rule_counts": [
    [
      "existing_chain_endpoints_corroborated",
      "chain_first_and_last",
      170
    ],
    [
      "existing_uv_corroborated",
      "uv_rectangle_calculation",
      340
    ],
    [
      "ledger_arithmetic_corroborated",
      "partition_sum",
      1674
    ],
    [
      "ledger_arithmetic_corroborated",
      "source_breakdown_sum",
      490
    ],
    [
      "ledger_chain_corroborated",
      "chain_first_and_last",
      448
    ]
  ],
  "unique_rows_crosschecked": 574,
  "source_counts": {
    "ledger_chain_corroborated": 112,
    "existing_chain_endpoints_corroborated": 170,
    "existing_uv_corroborated": 170,
    "ledger_arithmetic_corroborated": 292
  },
  "stage_counts": [
    [
      "1-1",
      "archive_context_or_unmeasured",
      552
    ],
    [
      "1-1",
      "ledger_arithmetic_corroborated",
      2008
    ],
    [
      "1-1",
      "needs_additional_evidence",
      34487
    ],
    [
      "1-1",
      "prior_conflict",
      17
    ],
    [
      "1-2",
      "archive_context_or_unmeasured",
      33926
    ],
    [
      "1-2",
      "needs_additional_evidence",
      56584
    ],
    [
      "1-2",
      "prior_conflict",
      4614
    ],
    [
      "1-3",
      "archive_context_or_unmeasured",
      16
    ],
    [
      "1-3",
      "existing_chain_endpoints_corroborated",
      170
    ],
    [
      "1-3",
      "existing_uv_corroborated",
      340
    ],
    [
      "1-3",
      "ledger_arithmetic_corroborated",
      156
    ],
    [
      "1-3",
      "ledger_chain_corroborated",
      448
    ],
    [
      "1-3",
      "needs_additional_evidence",
      26503
    ],
    [
      "1-3",
      "prior_conflict",
      464
    ],
    [
      "1-4",
      "archive_context_or_unmeasured",
      8
    ],
    [
      "1-4",
      "needs_additional_evidence",
      2174
    ],
    [
      "1-5",
      "archive_context_or_unmeasured",
      4
    ],
    [
      "1-5",
      "needs_additional_evidence",
      155
    ]
  ],
  "batch_elapsed_seconds": 1.32
}

Library: libfile_05bc7190da2c8191b7f583fde5e6700f
ZIP SHA256: a2e0f1f89bc6598cbb34fcf0adb90cba5d31d70bb416be61217fb01d7c6e5d7b
