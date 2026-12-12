# 연구 인수인계 — 현재 상태
- 브랜치 work/enc-encyclopedia-20261206, PR #140. 최신 HEAD 조회 후 HANDOFF.md 및 STATUS.json을 같은 커밋에서 읽는다.
- V2 ACTIVE. A01~A04, B01~B03 및 C01~C05 PASS. 핵심 21/29 PASS, 신규 연구 지원 0/3, 별도 VAN 생산 0/1 미승인. V1 역사 15 PASS/3 PARTIAL/150 NOT_STARTED 보존. 지식 확보율 미측정.
- 결과: results/A01/approval.json, results/A02/preservation.json, results/A03/access_dispositions.json, results/A04/van_reconciliation.json, results/B01/requirements.json, results/B02/experience_requirements.json, results/B03/judgment_requirements.json, results/C01/field_catalog_1.json, results/C02/field_catalog_2.json, results/C03/toc_links.json, results/C04/templates.json, results/C05/DESIGN_LOCK.json. A02 고정 원장 147 ref, 140 PR, 12,187 runs 유지. A03 접근/권리 처분 완료, 원본 byte 복원 미검증.
- A04 중요 업데이트: 비공개 저장소의 최신 원장 및 종료 심사에서 공식 SOURCE 41/41, 전체 공식 41/275 배치와 10,308/32,750 단위 확인. 11-C 3,600/3,600 receipt, 11-D 1,168/1,168 receipt, 11-E 15,284/15,284 후보 처리; 12,557 후보 통과, 2,721 HOLD(530 제외 포함), 6 FAIL. 11-C/D/E 공식 HOLD. 11-F 미착수. 공식 큐 MODEL-0001은 실제 후보 연구의 다음 분석 위치와 다름. 최신 실제 연구는 가구 잔여 정확성 HOLD. 원본 복원/권리/게임 정확성 새 승인 없음. H01에서 기존 원장 재사용 및 필요한 범위만 재검토; H02 별도 승인 전 실행 금지. 비공개 locator/자산 상세는 공개 저장 금지.
- D01 PASS: results/D01/inventory.json 및 checkpoint.json. 147 ref/12,187 runs 재수집 없이 W01 원장 유지. 지정 경로 53개, Actions 2실행/2job/2artifact 메타데이터 대조. 제한·보류는 결과 원장 참조. C05 baseline과 overlay 적용, 대표 초안은 비정본.
- D02 PASS (초기 직접 판독 범위): 20개 원문·기존 원장 대조 완료. results/D02/D02-01.json 및 D02-02.json 참조. 비공개/혼합 SQLite/원본 바이트는 별도 권리·복원 보류. 전체 커버리지 미측정. D03 PASS: D03-FURNITURE-01 rev 1의 16개 근거 범위와 고유·참조 분모 고정. results/D03/scope_FURNITURE-01.json 참조. D04 PASS: results/D04/furniture_reading.md 및 claims.json. 고정 범위에서 AF 의자 좌표·부품, HC 쿠션, 바닐라·Macaw 판재를 비교하고 주장별 근거·미확인과 양방향 연결을 기록. 다음 D05: 후보 필드 매핑과 승인 처분. 정본 이관 승인 없음.
- V2-04 해당 작업 착수 전 FINAL_AUDIT_RESPONSE.json과 CONTRACT 확인. V2-05 선택 사항.
- 목적: 좀보이드 가구 정체성을 보존하고 MC에 어울리는 Blockbench 제작 지식을 하나의 백과사전으로 통합. 기존 자료 정리는 하네스 비종속; 신규 분석 기존 하네스 우선, 실제 문제만 수정.
- 재개: HEAD → HANDOFF/STATUS → INDEX/현재 unit → CONTRACT/직접 입력. 작업 결과·진행·인계 같은 커밋. main/PR139/V1 원본 불변.

- D05 PARTIAL: 기존 r1 보존. results/D05/candidate_mapping_FURNITURE-01_r2.json 후보 보완, 147레코드/1521슬롯/86연결, 7종합 설명·9근거 주장. 235 기존 누락 및 enum/참조 보완; 미확인 근거 유지. results/D05/APPROVAL_PROPOSAL.md의 제안 목적지·행위·후보 r2를 명시 승인받은 뒤 최종 gate. 정본 이관 0, E01 미착수, 전체 지식 범위 미측정. 원본 payload/비공개/신규 생산 제외.

- D05 재개 전 점검: results/D05/preapproval_recheck.json 및 checkpoint.json의 r2_preflight 참조. 고정 근거 16개 blob 및 AF 10쌍/HC 13쌍 재계산, 후보 147레코드/1521슬롯/86링크 재검사. r1 보존. 승인 대기 유지; E01 미착수. 원본/현재 게임 미검증. 후보 내 버전·HC 요소 연결 등 최종 처분 필요.

- 추가: C04 method-record↔method 명칭 불일치 12연결 발견. 좁은 대응안 적용 검사 86/86; 원래 검사 74/86. preapproval_recheck.json에 후보 대응안 기록, C05 lock 및 r2는 불변. 최종 gate 전 명시 처분.

- D05 PASS (approved FURNITURE-01 scope): approval.json, approved_set_FURNITURE-01.json, final_checkpoint.json. 147 r2 + 15 necessary support records; explicit scoped rights; method-record alias; HC element 12 geometry linked, separate static version contexts. HC/Macaw static releases unknown. Actual import 0, E01 next; C05 lock and historical r2 unchanged; no production.

- E01 PASS (설계만): results/E01/schema.sql, field_mapping.json, schema_contract.json, summary.md. 342필드/36양식/23페이지/25관계 전수 대응; page/record endpoint 역할 M:N 명시. 실제 SQLite 구문/제약·writer/query·복원 시험 미수행, E02에서 scratch 실행/실제 증거 및 canonical empty DB 생성. E03 첫 정본 이관. 승인 162레코드, 실제 이관 0. 기존 DB/원본/신규 생산 불변.

- E02 RUNNING: db/init_db.py, validate.py, writer.py, query.py, test_db.py 및 전용 read-only Actions workflow 추가. 실제 시험 결과 확인 전 PASS 금지. 정본 이관 없음.

- E02 PASS (first approved scope): results/E02/execution.json 및 summary.md; 실행 HEAD abdea5e7543f3ad4dd47c13406787614adfad14e, Actions run 47651811204 / job 146089345065, SQLite 3.46.1, 12/12 실제 시험. 162레코드/1664슬롯/88링크 scratch 저장/재조회/백업복원. data/encyclopedia.sqlite 빈 정본 생성·해시 확인, 정본 데이터 0/162. 필수 미확인 3개 유지. 최초 범위의 5 structured subtype만 허용, 나머지 35 신규 known subtype fail closed. E03 다음: units/E03.json 및 D05 승인 세트/approval, E02 실행 증거를 읽고 정확한 source/manifest pin 및 의존 닫힌 vanilla/AF pilot 고정, 실제 canonical writer와 이관·멱등성/질의 시험, 미이관 분모 유지. 원본/신규 생산/main 금지.

- E03 RUNNING: results/E03/pilot_plan.json의 승인·source pin·의존 닫힌 ID·3페이지·C05 원질의 고정. 실제 정본 이관/질의 전, 현재 정본 빈 DB. 비교 의존 레코드는 도감 승격 아님.

- E03 실행 결과 저장: run 47654071600/job 146096371259, 146/162 레코드, 1486 슬롯, 81 연결, 3페이지. 정본 DB와 SQL readback/query_receipt.json을 실제 실행 바이너리/문서 blob으로 반영. E03 RUNNING, C05 동일 질의 답변·근거 추적 및 최종 판정 전.

- E03 PASS (실제 승인 pilot 이관): results/E03/execution.json, query_receipt.json, query_trial.json, pilot_plan.json. 정본 146/162, 1486 슬롯/81링크/7 case context/3페이지, 미이관 16. run 47654071600/job 146096371259, exact pin 26, 멱등·무결성·재조회 통과. C05 동일 질의는 5 PASS/5 PARTIAL; 세부 지식 누락 및 추가 승인 필요 범위 query_trial.json. E03 실행 PASS≠질의 지식 충분성. E04 다음: 현재 승인 16 잔여 및 도감 자체 설명 우선, 필요한 추가 지식은 D02–D05 scope/승인 후 이관. E06 조기 pilot 열람 가능, 최종 E06 별도. 신규 VAN/원본/외부 감사/게임 시험 미실행.

- E04 RUNNING: results/E04/batch_plan.json, db/migrate_catalog.py. 16 remaining approved rows, immutable E03 parent; 6 total pages, no new topic. Actual execution and binary readback before PASS.

- E04 PASS (first approved FURNITURE-01 only): results/E04/batch_plan.json, execution.json, commit_receipt.json; current E04-FURNITURE-01-CATALOG-1 162/162, 1664 slots/1070 known/594 unknown/88 links/7 contexts/6 pages, E03 immutable and idempotent. Actions 47655080914/job 146099551999, 12/12 regression. 5 catalog pages include Macaw 2 state cases; 1 existing method. S12 direct part/method application missing; query trial 5 PASS/5 PARTIAL retained. E05 next: approved synthesis and method dictionary, no new approval or raw data, no production.

- E05 RUNNING: results/E05/dictionary_plan.json, db/build_dictionary.py. Same 162 approved rows, 9 new page mappings, 6 existing mappings retained, one combined dictionary MD/JSON, actual backup/restore pending.

- E05 PASS (first approved FURNITURE-01 only): results/E05/dictionary_plan.json, execution.json, commit_receipt.json. 15 page mappings (9 added), shared methods 3, synthesis 7, application chains 7, graded claims 10. 162/162 records, 1664 slots/1070 known/594 unknown/88 links unchanged across 12 research tables. E03/E04 history immutable; six E04 views equivalent; dictionary.md/json one consolidated view. Actual backup/restore same logical fingerprint and 15-page query; 34 pins and 12/12 regression. Execution run 47657056590, exact artifact transfer run 47657402929 (four approved files only; one-use workflow removed). Failure record count 0, S12 direct application missing, C05 5 PASS/5 PARTIAL. No production. E06 next: common read/search/export across current page mappings and equivalent E04 snapshots; validate actual queries, no new facts.

- E06 PASS (FURNITURE-01): db/read_encyclopedia.py provides 12-chapter index, literal search, and JSON/Markdown readback from the sealed SQLite. 15 current pages and 6 equivalent E04 snapshots verified across records, values, unknowns, links, sources and contexts. 5 E06 + 12 E02 tests PASS, canonical DB byte hash unchanged. See results/E06/preflight.json and execution.json. Four chapters have zero approved pages; 594 UNKNOWN and C05 5 PASS/5 PARTIAL retained. Core 21/29. Next F01 independent preservation, SQL/search and claim-to-source trace.

- F01 RUNNING: results/F01/answer_lock.json. C05 two questions answered using only committed derived catalog/dictionary pages before reopening historical sources; provisional 5 PASS/5 PARTIAL. Same-assistant, not external blinded audit. Next independently verify exact Git pins, DB rows and claims, search and bidirectional links. No canonical change.

- F01 PARTIAL (execution completed): results/F01/answer_lock.json, execution.json, gaps.json, summary.md. Technical independent SQL/reader comparison PASS, 162/1664/1105 field-claim edges/10 claims/27 source locators/16 report pins/88 links/176 directed/7 cases/15 pages, E03/E04 historical rows unchanged, DB bytes unchanged, 17 tests. Actions 47665864024/job 146133548309. Original C05 criteria 5 PASS/5 PARTIAL; existing report evidence missing in current approved knowledge, actual target unknown. No scope/approval change. Core actual A–E 23/29 PASS, correction of prior 21/29 arithmetic. Next F02 independent update/recovery fixture; F01 gaps reopen only approved scope, F04 disposition. No production/main merge.

- F02 RUNNING: results/F02/preflight.json, db/audit_f02.py, read-only workflow. Fixed synthetic fixture on temporary copy; no production approval or canonical changes. Await actual execution and regression evidence before disposition.

- F02 PASS (fixed scratch integration only): results/F02/preflight.json, execution.json, verification.log, summary.md. Execution dab43e76a8f59210d67d201a36298384df0f9532; Actions 47668597309/job 146142192450, 11/11 integration + 17/17 regression. Actual E05 DB copied; 166 records/1705 slots/91 links/16 pages in scratch, approved denominator 162/162 unchanged; 8 negative rejections, 2 atomic rollbacks, history and backup/restore exact. Canonical unchanged, synthetic rows never promoted, general production writer and 35 future structured subtypes not certified. F01 PARTIAL/gaps unchanged. Core 24/29. Next F03: read unit and apply dependency/approval/production limits; no main merge.

- F03 RUNNING: fixed PZ Medium Table carpentry_02/5 existing contact sheet, candidate geometry/texture, decisions, trial-only rights limits and acceptance in results/F03/preflight.json; db/trial_f03.py static, db/render_f03.py adapter for pinned TV001 renderer. Current editor/game/user HOLD unless actually tested. No new research production or canonical change; no original assets copied. Await execution evidence.

- F03 static stage executed: run 47671383353/job 146151072083 success; results/F03/static_result.json, trial/ (exact generated model/PNG/UV layout blobs). 9 cuboids, 54/54 density/UV/opaque mapped faces, 16 positive contacts, zero volume overlap, 12 judgment field references, 25 trace edges / 15 report pins, canonical unchanged. Previous failure 47671291810 wrong page pointer fixed without changing geometry. Render job pending, editor/game/user not verified. F03 RUNNING.

- F03 PARTIAL (executed): results/F03/preflight.json, static_result.json, execution.json, summary.md, trial/, renders/ (six exact PNG blobs), render_receipt.json and failed_render/ preserved. Medium Table carpentry_02/5, single historical PZ contact sheet; original ID/hidden parts/actual dimensions/placement unknown. One authored Java block candidate, 9 cuboids/54 faces/16 contacts/0 overlap/64x64 atlas/54 density 1:1, 5 search queries/12 judgment field refs/25 trace edges/15 pinned report/row files. Static/repeat success, existing TV001 Blender 4.0.2 render repaired by reset_scene; final 6/6 actual images, direct visual qualitative only. EDIT/GAME/USER HOLD; identity/style PARTIAL. C05 5 PASS/5 PARTIAL remains. No raw asset transfer, production, canonical change or main merge. Core 24/29 PASS; F04 next consumes F01/F02/F03 dispositions and independent closure requirement.

- F04 RUNNING: separate read-only cross-check; no independent human/blind reviewer. F01/F03 gaps remain open. Await actual execution.

- F04 PARTIAL (executed): results/F04/preflight.json, execution.json, verification.log, summary.md. Separate read-only audit 10/10 actual checks (run 47673104175/job 146156590844), 4 historical source spot checks; same assistant, not external/blind. F01/F03 PARTIAL and F02 scoped PASS unchanged. Eight gap dispositions and bounded public scope recorded; canonical E05 hash unchanged. Core 24/29 PASS, 3 PARTIAL, 2 not started. Next G01 recommended; H01 independently eligible under actual disposition and pass gates; no new VAN/H02 production or main merge.

## Work F-stage revalidation (2026-12-07 KST)

- Work F01-W/F02-W/F03-W/F04-W each PARTIAL. The historical F02 fixed-fixture PASS remains in effect. Read `results/WORK_REVALIDATION/final_report.md` and `final_verdict.json` for Work dispositions and evidence. Official core PASS remains 24/29.
- Two authored single-cell visual prototypes (Medium Table and Washing Machine) passed static face checks and six-direction offline rendering each. Blockbench WebGL initialization, actual game, and user acceptance remain HOLD.
- Resume at the bounded F01 integration candidate and F03 actual editor/game checks already identified in the Work F04 record. No approved SQLite revision change followed this audit.

- 2026-12-07 F01 보완 재개(사용자 합의): 기존 공식 STATUS 및 단계 계약 유지, G01 추천 커서는 신규 연구용 역사 상태이며 현재 우선 작업은 F01-R01. results/F01/R01/requirements.json 및 summary.md에 기존 B03 18개 판단을 30개 제작 질문으로 구체화. R01 PARTIAL: 필요 지식 정의 초안 완료, Work 61개 상세 ZIP 미접근으로 후보별 대응 미완료. R01 상세 대조 후 R02~R08 순서 유지. 기존 자료 재사용 우선, 새 검증 도구/정본 변경/신규 생산 금지. 공식 core 24/29 및 F01 PARTIAL 불변.

- F01-R01 정의 및 후보 비교 범위 완료: 사용자 제공 Work ZIP 실제 61개 판독, 30개 요구사항 의미 대응. results/F01/R01/comparison_index.json, comparison_summary.md; 제한 5개 상세는 공개하지 않음. 25 종합 우선, 3 부분, 1 대상 정보, 1 추가 연구 후보; 충분성 및 승인 이관은 미확정. 공식 F01 PARTIAL/core 24/29 유지. 다음 F01-R02 기존 자료의 필요 범위 확인; 기존 합의 순서 유지. 신규 도구/생산/정본 변경 없음.

- F01-R02 선별 기존 자료 조사 PASS: results/F01/R02/source_findings.json 및 summary.md. Work 후보 재사용, 17 직접 판독 근거 핀(기존 연구 보고·원장 및 HC 실제 모델/상태 선언), 10 제작 근거 묶음. HC oven 4.0.3/MC1.21.1 모델 2개/상태 8개에서 표면 슬롯 분리 발견. 가전 표면 재질/원본 비율 미확인 유지. R03 부족 원인 및 충분성 분류 다음. 비공개 파생 자료/원본 자산/정본 변경/신규 생산 없음. 공식 F01 PARTIAL/core 24/29 유지.

- F01-R03 원인 분석 PASS(30개 요구사항 분류 범위): results/F01/R03/gap_causes.json, summary.md. 주원인 {"TARGET":1,"TRANSFER":8,"SYNTHESIS":16,"KNOWLEDGE_GAP":1,"CONDITIONAL":3,"RETRIEVAL":1}. 기존 이관/종합 우선, 대상 원본/직접 재질/검색/조건부 문제 분리. 충분성 및 인과 확정 아님. R04 재질·텍스처 다음, R01~R08 순서 유지. 원본/비공개 자료/정본/공식 STATUS/main 변경 없음; F01 PARTIAL/core 24/29 유지.

- F01-R04 후보 작성 PASS (8개 요구사항, 13개 재질/텍스처/UV 종합 후보). results/F01/R04/material_texture_knowledge.json 및 material_texture_dictionary.md. 사용자 지시: 근거 부족 필드는 null/UNKNOWN으로 유지하고 다음 단계 진행; 29개 고유 미확인 필드 키, 비차단. 도장 금속/플라스틱/가죽 레시피 미확인; 기존 비교 근거만 활용. R05 형상·부품 비율 다음. 신규 실험/검증 도구/정본 변경 없음. F01 PARTIAL/core 24/29 유지.

- F01-R05 후보 작성 PASS (11개 담당 요구사항, 13개 형상·부품·비율/조립 종합 후보). results/F01/R05/geometry_part_knowledge.json 및 geometry_part_dictionary.md. 기존 실측 원장/보고서 11개 재사용, 46개 미확인 필드 키는 null/UNKNOWN 비차단; 기존 R04 29개 보존. Work 세탁기 4요소 시안 수치와 실제 PZ 목표 치수 구분. R06 디자인·정체성 다음. 정본/공식 STATUS/main 변경, 신규 제작·검증 도구 없음. F01 PARTIAL/core 24/29 유지.

- F01-R06 후보 작성 PASS (8개 담당 요구사항, 13개 디자인/정체성·유형·편집/게임 적용 및 품질 종합 후보). results/F01/R06/design_identity_knowledge.json 및 design_identity_dictionary.md. 기존 9유형/62구성/21판정 및 고정 런타임 사례 재사용, 가전은 R02 오븐 추가 사례. 43개 미확인 키 null/UNKNOWN 비차단. R04/R05 보존. 다음 R07 검색 및 지식 연결(K26/K29/K30). 정본·공식 STATUS/main 변경, 신규 생산/도구 개발 없음. F01 PARTIAL/core 24/29 유지. 승인 전 이관 금지.

- F01-R07 후보 색인·제작 절차 PASS: results/F01/R07/knowledge_links.json 및 knowledge_index.md. 기존 39+신규 절차 3=42 후보, 30 요구사항, 34 주제, 198 별칭. 직접/보조/정본 페이지 참조 분리. 정확 별칭 자체 확인 17/17 (정본 검색 재시험 아님). 7개 추가 UNKNOWN 비차단; R04~R06 보존. R08 승인 범위/권리/기존 ID 중복 검토 후 기존 이관 경로 적용. 승인 전 정본 쓰기 금지. F01 PARTIAL/core 24/29, reader/STATUS/main 불변.

- F01-R08 PARTIAL (42개 후보 정본 대조·이관안 작성 완료, 별도 배치 승인 대기). results/F01/R08/integration_candidates.json, integration_preview.md, APPROVAL_PROPOSAL.md. 39 신규 종합 후보, 3 확장 후보(2 기존 ID), 125 단계별 UNKNOWN 비차단, 신규 페이지 9 제안. 기존 D05 승인 및 writer 고정 범위는 신규 배치 미포함; 명시 승인 후 실제 기존 schema/검증 경로 최소 적응 및 새 sealed revision 게시. 원본·비공개·로컬 권리 미확정 상세 제외. 이관 0, 정본/STATUS/main 불변. F01 PARTIAL/core 24/29 유지.

- F01-R08 user explicitly approved F01-R08-DERIVED-01-r1 (42 candidate IDs, verified public derived knowledge only). approval.json / preflight.json; scoped scratch migration path db/import_r08.py, actual publication pending execution receipt. No main merge or raw/private assets. F01 PARTIAL/core 24/29 unchanged.

- F01-R08 PASS (실제 승인 배치 이관): approval.json / preflight.json / execution.json / summary.md / attempt_01.json / attempt_02.json. Actions 47783258788 success, publish 4c7e1be371800ce701e13dcd453982d934679fb2, DB revision F01-R08-DERIVED-01-1, blob c6d014bc13e50f9836f8910acb1eb3ca80095aad, sha256 13afdf184d019706046321b645e68ada579ab3c6470582369fd10da09a80d97b. 42/42 포함(39 신규 종합 + 3 확장 후보→2 기존 지식), 84 주장+1 권리 기록 신규. 286 레코드/3346 슬롯/2258 KNOWN/1088 UNKNOWN/24 페이지/94 주장. 단계별 UNKNOWN 125개 보존, 기존 역사 개정 유지. 49 고정 source pins 0 실패, 실제 rollback/idempotence/history/integrity/FK/backup/read 확인. R08 전용 일회성 쓰기 workflow 제거. data/views/CURRENT.md 및 r08_dictionary/index MD/JSON 현재 열람, 기존 E05 view 역사. 기존 typed_link 88 유지; R07 별칭 별도. 다음 원래 F01 C05 제작 질문 재시험(실제 검색/활용), 영향 범위만 F02/F03/F04 후속. F01 공식 PARTIAL/core 24/29 그대로. 원본/비공개/신규 생산/main 병합 없음.

- F01 R08 재시험 PARTIAL: results/F01/retest_r08/answer_lock.json, execution.json, summary.md. 정본 F01-R08-DERIVED-01-1 기준 C05 두 질문의 답변 내용 5/10→10/10, 실제 기존 Reader Actions 47785417062 성공(24페이지, 34개 기준별 필드 참조, 무결성/FK/해시 불변). 24 주장/81 연결/46 앵커 해석, 주요 8 보고 및 3 후보 파일 실열람. 10개 안내 주장 중 8개 같은 파일의 잘못된 레코드 locator 재사용 확인; R07 별칭 미통합으로 3개 제작 표현 검색 0건. 답변 충족과 역추적/검색 판정 분리, F01 공식 PARTIAL/core 24/29 유지. 다음 F02 신규 이관 영향 범위(locator 최소 보완 및 기존 이관/검색 경로), 영향 범위 F01 재확인 후 F03. 신규 연구/생산/main 병합/정본 변경 없음.

## Minecraft 독립 백과사전 전환 (2026-12-07)

사용자 지시에 따라 Minecraft 바닐라·가구 모드 연구 지식과 PZ 원본 지식/개별 제작을 분리한다. 기존 시험용 F01-R08-DERIVED-01-1 및 F단계 이력/공식 상태는 그대로 보존한다. 현재 새 작업 순서 MC-ENC-01 범위 논의 → MC-ENC-02 목차 검토 완료 → **MC-ENC-03 분류별 저장 양식 확정** → 04 기존 연구 전수 대조 → 05 SQLite 구조 정비(기존 locator/검색 오류 포함) → 06 바닐라 → 07 모드 → 08 종합 제작 지식 → 09 시각 자료 → 10 정식 백과 확인 → 11 지속 확장. 설계 문서 results/MC_ENC/02/summary.md 및 taxonomy.json. 12분류/5영역, 기존 C03 대응, 1-1~1-5 종료 근거 대조; 모든 데이터 이관이나 새 실행 승인 아님. 실제 원본과 정본 변경 없음. 기존 단계 진행률을 전체 지식 이관율로 표시 금지.

- MC-ENC-03 논리 저장 양식 확정 완료: results/MC_ENC/03/storage_formats.json 및 summary.md. 기존 C04 36종 양식 재사용, 12분류 대응, 실제 기존 자료 6개 사례의 수용성 확인. 원본/등록/모델/상태/적용 ID 구분, 정확한 행 locator, 실제 연구 이미지 권리·조건, UNKNOWN 및 근거 분리. 다음 **MC-ENC-04 기존 연구 자료 전수 대조**. 물리 DB·원본·공식 STATUS/main 변경 없음. 실제 이관 승인 아님.

- MC-ENC-04A PARTIAL: results/MC_ENC/04/{inventory.json,research_file_inventory.csv,summary.md}. 공개 Git tree 전수 목록 2911 연구 파일, 4,669 원본 path/blob/size 대조 0 불일치, 12 주요 원장 키·행수 확인 및 5 추가 본문 조회, 3 압축 DB는 역사 schema/audit만 확인. 별도 비공개 저장소의 상세 내용 복제 금지. 다음 **MC-ENC-04B** 남은 주요 원장/DB 키-필드 연결과 pilot 커버리지 확인 후 05. 원본/정본/STATUS/main 불변, 신규 연구·생산·검증 하네스 없음.

- MC-ENC-04B 주요 최종 원장/DB 상세 연결 기준 완료: results/MC_ENC/04B/{readback.json,summary.md}. 실제 Actions 47820481592 및 47820798341 성공(첫 실행 heredoc 오류 수정), 압축 DB 3/3 열람 무결성 OK/FK 0, 150/150 측정행 join, B/F 2390/2390, C 23090면, D 19440 적용, 1-3/1-4 텍스처 2256/2256, UV 영역·프레임 29957 고유, 비교 62/62·21/21. pilot 사례 ID 7/62, 전체 지식 통합율 UNKNOWN. 04 주요 출처 연결 범위 완료, 실제 모든 필드/권리/이미지 이관은 별도. 다음 MC-ENC-05 SQLite 구조 정비(좀보이드 종속 정보, locator, 검색). 일회성 workflow 제거, 정본/원본/STATUS/main 불변. 신규 연구·생산 없음.

- MC-ENC-05 구조 준비 완료 (지식 이관 0): results/MC_ENC/05/{summary.md,preflight.md,schema.sql,execution.json}. 새 독립 DB data/minecraft_encyclopedia.sqlite 생성·원격 확인, 기존 시험용 정본 불변. 12장/95 하위 주제/36 기존 template/29 탐색 주제/158 별칭. R08 주장 84개 중 49개 locator 차이(84 발생 위치), 역사 조회에서 교정, sealed 기록 자체 불변. 역사 별칭 3개 실제 검색 확인. E05/R08 혼동으로 기존 테스트 첫 7 실패→개정 명시 수정 후 17 tests OK, Actions 47822922097/47822922120 성공. 일회성 workflow 제거. 다음 **MC-ENC-06 바닐라 이관**: 실제 승인 배치/권리 범위 고정 및 1-1/1-2 지식 이관. 원본/STATUS/main 불변, 신규 연구·생산 없음.

- MC-ENC-06A 바닐라 핵심 원장 후보 준비 완료(06 전체 PARTIAL, 실제 이관 0). results/MC_ENC/06A/{manifest.json,execution.json,summary.md}. 33개 공개 원장, 56,714 후보·65,220 근거·92,989 연결, 임시 SQLite integrity OK/FK0. 첫 PNG 열 이름 불일치 수정 후 Actions 47824191835 성공. manifest blob a45167a08f9b639a0844a37402763a40c3438ecb; candidate SHA256 1617aa8ab433a5c864a68c1b0d19b2ba3c162b221107b927ce0face48aae6198. 다음 **06B: 이 정확한 공개 파생 배치의 명시 승인 후 정식 minecraft_encyclopedia.sqlite 실제 이관**, 권리 보류·자료형 검증·재생성 digest 일치 확인. 나머지 1-1/1-2 보조 원장은 별도 후속. 기존 두 SQLite/원본/STATUS/main 불변. 일회성 workflow 제거.

- MC-ENC-06B 사용자 명시 승인 기록: results/MC_ENC/06B/approval.json. 33 공개 원장/56,714 후보, 정확한 06A manifest/digest, 기존 제외 조건 유지. 실제 정식 DB 이관 실행 전 준비; 완료 판정은 성공 원격 DB/receipt 확인 후. 기존 역사판/main 보호.

- MC-ENC-06B 실제 승인 배치 완료: results/MC_ENC/06B/{approval.json,execution.json,summary.md}; Actions 47829862666 성공, 실제 발행 a9f74720d811cdc9c831f3b3aa834905a09f9a32. 56,714/56,714, 33 원장, 근거 65,220/관계 92,989/주제 연결 82,416, 보류 0, null 70,130 보존. 153,042,944 bytes SQLite → 무손실 XZ 9,083,288 bytes, 복원 SHA256 cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db, 압축 blob 8b92737040b64893e512bddb2af49edac7ce0fd2. 05 빈 구조는 minecraft_encyclopedia.structure.sqlite로 보존, 현재 data/CURRENT_MC.md. 실제 조회/복원/idempotence/integrity/FK0, 역사 DB/main/원본/STATUS 불변. 초기 크기 제한 2회와 조회 기대치 1회 오류 수정. 06 전체 PARTIAL; 다음 **06C 남은 1-1/1-2 보조·상세 원장 대조 및 추가 이관 후보 준비**, 기존 승인 범위 넘는 정본 쓰기 금지. 일회성 workflow 제거.


## MC-ENC-06C 부분 체크포인트 (2026-12-07)
- [06C 결과](results/MC_ENC/06C/summary.md): 목재 및 D Entry1 후보 준비 279행. 정본 미변경, 승인 대기. 06 전체 PARTIAL, 5/11 PASS 유지. 다음 06C 계속.

- 06C 후속 체크포인트: B 요소 5,689행 추가 저장, 후보 누적 5,968행(8개 원장). 정본 미변경. 다음 06C 잔여 상세 원장 및 정본 대조.

- 06C 후속 체크포인트: D Entry2~6 규칙 7,425행 추가, 누적 D 선언 7,592/7,592 및 blockstate 경로 1,168/1,168, 전체 후보 13,393행. 정본 미변경. 06C 잔여 재질·UV 및 정본 대조 계속.

- 06C 재질 체크포인트: 8개 상세 원장 후보 330행 추가, 보류 0, 누적 13723행. 정본 불변. 다음 06C 잔여 상세 원장 및 UV·직접 DB 대조.

- 06C 재질 배치3: 기존 6원장 후보 93행, 보류 2, 누적 13816행. 정본 불변, 06C PARTIAL. 다음 UV와 잔여 상세 원장 및 직접 대조.

- 06C UV 배치1: 기존 8원장 후보 705행, 보류 0, 누적 14521행. 정본 불변, 06C PARTIAL. 다음 잔여 상세 원장·보류 해결·정본 직접 대조.

- 06C 재질/UV 배치4: 이전 용광로 보류 2행 원본 토큰 유지 및 원본 식별자 해결, 추가 151행, 보류 0, 누적 14674행. 정본 56,714개 불변. 06C PARTIAL, 다음 잔여 상세 원장 및 정본 직접 대조/승인 범위 확정.
