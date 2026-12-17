# 3-D 잔여 의미 판정 6차

Draft PR #140의 `9575d24af9f6e15aadb568cd7ce0d88a47bdd2bc`와 5차 통합 SQLite를 기준으로 잔여 361,794곳을 분류했다. 신규 판정 **116,529곳**, 누적 **3,406,509 / 3,651,774곳(93.2837%)**, 잔여 **245,265곳**이다. 최소 목표 180,000곳에 63,471곳 미달했다.

| 단계 | 신규 확정 | 잔여 |
|---|---:|---:|
| 1-1 | 25,511 | 47,106 |
| 1-2 | 54,565 | 155,840 |
| 1-3 | 12,568 | 31,996 |
| 1-4 | 22,779 | 8,436 |
| 1-5 | 1,106 | 1,887 |

기존 리터럴 연결 확인은 11,646곳이다. 6차에 추가한 동일 의미 통합 순감은 2,827곳이며, 통합 후 논리적 연구 관계는 2,386,349개다. 바이트가 동일한 v4 텍스처 원장과 승계본, 그리고 분할 매니페스트 및 바이트 재조립이 일치한 상태 어셈블리에 한해 원장 계약과 필드 역할·값 형식까지 동일한 새 판정을 통합했다.

## 규칙별 판정

| 규칙 | 신규 확정 |
|---|---:|
| `archive_json` | 10,303 |
| `assemble_jsonl` | 10,008 |
| `glaze_seams` | 8,960 |
| `retained_texture_metrics` | 8,670 |
| `existing_literal_citations` | 8,174 |
| `mod_png_ledger` | 8,024 |
| `vanilla_state_projection` | 8,014 |
| `raw_state_rows` | 6,564 |
| `support_pixels` | 5,561 |
| `png_frames` | 4,316 |
| `vanilla_face` | 4,051 |
| `geometry_recount` | 3,877 |
| `vanilla_elements` | 3,036 |
| `mod_face_batch` | 2,782 |
| `mod_template_batch` | 2,724 |
| `uv_exception_counts` | 2,588 |
| `bookshelf_options` | 2,560 |
| `c_scope_rollup` | 2,430 |
| `geometry_catalog` | 2,304 |
| `state_variants` | 2,286 |
| `explicit_uv_png` | 2,260 |
| `mod_nonface_counts` | 2,256 |
| `mod_chair_faces` | 1,794 |
| `mod_state_rule_count` | 1,158 |
| `runtime_records` | 1,106 |
| `existing_literal_citations_new_rules` | 570 |
| `sample_options` | 153 |

## 남은 근거

| 사유 | 잔여 주소 |
|---|---:|
| `requires_field_specific_evidence_rule` | 180,893 |
| `requires_matching_pinned_document_and_field_projection` | 35,061 |
| `scheduled_rule_could_not_prove_value_or_applicability` | 20,191 |
| `native_snapshot_rule_or_source_needed` | 9,118 |
| `prior_component_needs_resolution` | 2 |

원장과 필드별 잔여 내역 및 예측 처리량은 증분에 보관했다. 지금 구현한 검증 경로에서 원본값·적용 범위·대표 관계를 확인하지 못한 주소를 보류했다. 캡처 판정은 보관된 클라이언트 관측 기록을 읽은 결과다.

증분은 SQLite 무결성 및 외래 키 검사를 통과했다. 통합 DB 복사본에 적용한 뒤 신규 116,529곳의 대표 주소를 전수 대조했다. 기존 확정과 겹치는 주소와 3-I 보류 자료 혼입은 각각 0곳이다.

- 5차 통합 DB SHA-256 `4472035728de56880364db32667b4684d6d1a863b38a98e91e33488c0f92f2b3`
- 6차 적용 DB SHA-256 `7638c3b2c3734ca9c65c062856b7f693ae25a2a1403dffcdb9074126c04e0c40`
