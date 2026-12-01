# VAN-001 P05-H 통합 종료 재심사 및 실제 적용성 감사

검수 기준 102c09a514e76b450cf84ef20ceae006f15c3fe9, PR #139 draft. scope/plan blob 불변. **P05 PARTIAL_READ_ONLY, 11-A 3/6(50%), 11-B BLOCKED.** 신규 Actions/렌더/원본 실행 0.

## 1. 원장 직접 재검수
범위 ZIP 15290564154 및 계획 ZIP 15290849959 직접 다운로드. SHA256 2/2, CRC 14/14, JSONL 12개 hash와 행수 잠금 일치. canonical [group,path,key,view] ID 15284/15284 재계산, 중복 0, candidate 순서/그룹/ID 일치. RENDER 120 batch(128개 119개, 마지막 52개)의 연속 start 및 unit ID digest 일치.

| 그룹 | 슬롯 | 양의 기하 후보 | 무기하 후보 | 후보 면 |
|---|---:|---:|---:|---:|
| MODEL | 4780 | 4608 | 172 | 46180 |
| STATE_OPTION | 7592 | 7414 | 178 | 73610 |
| MULTIPART_ASSEMBLY | 2912 | 2912 | 0 | 49050 |
| 합계 | 15284 | 14934 | 350 | 168840 |

요소 42955, instance 24497, unresolved instance 350. 양의 기하 후보는 지원 판정이 아니며 무기하 350개도 자동 N/A 금지. STATE_OPTION은 모든 선언 옵션(variant 및 multipart alternate 포함), assembly는 문법 배정과 canonical 첫 옵션이지 runtime registry 아님.

## 2. 실제 코드 제한
정적 PNG 1057개: 16×16 1041개, 32×32 16개, 8×8 0개. 애니메이션 PNG 54개는 sheet 차원만 확인. 실제 frame/alpha/layer 전수 판정 아님.

- `scripts/vanilla_presurvey/van001_render_input_bridge.py` (ef7dbcf, line 107,115,123,129,132): default opaque; metadata/tint/outside UV/degenerate face rejected.
- `scripts/vanilla_presurvey/van001_render_bridge_blender.py` (ddf48e6, line 12-13,35,45,62): fixed 6/5 case counts and named negative.
- `scripts/vanilla_presurvey/van001_render_bridge_audit.py` (85a5957, line 20,24,59): 8x8 sampling and fixture input pins.
- `scripts/vanilla_presurvey/van001_render_cutout_frame.py` (95127d7, line 29-41): 8x8 frames only, partial alpha/interpolation/all transparent HOLD.
- `scripts/vanilla_presurvey/van001_common_render_writer.py` (a974223, line 18,54,57,61,150,173-174): fixed archive sets, 17 synthetic cases, synthetic identities.
- `scripts/vanilla_presurvey/van001_render_domain.py` (b25ce83, line 10,35,62-73): acacia-specific original render contract.
- `scripts/vanilla_presurvey/van001_queue_writer.py` (0f0a235, line 14,222,241,327,437): old original path 128 test slots, 2 generated, accuracy HOLD128.

현재 cutout_frame material_loader는 크기만으로 정적 텍스처 1057개를 모두 거절한다. 별도 opaque 기본 입력이 정적 텍스처를 읽는 것과 다르게, 공통 oracle의 8×8 샘플러와 fixture 실행기가 전수 연구에 연결되지 않는다. 따라서 14934개 기하 후보의 렌더 지원률 추정 금지.

## 3. 기존 증거 통합
동일 OCI의 이기종 호스트 재현 및 256px cube 2방향 정확 일치, 과거 라이브러리 314/339 일치. 정상 opaque 6 + cutout/frame 4 합성 렌더 655360 pixels, 내부 606786 일치/오류0, 경계 차이12, strict4/10, bounded10/10. 음성2 검출. 동일 자료의 writer 기록17(생성12, 미생성5), PASS4/HOLD11/의도 FAIL2, evidence31, 51 tables, checkpoint17, replay0. 저장 자료를 신규 렌더로 중복 합산하지 않음. 기존 실제 원본 writer 128 slots 중 생성2, accuracy HOLD128. 공식 연구 슬롯 완료 0/15284.

| 단계 | 판정 | 잔여 |
|---|---|---|
| A | PASS_BOUNDED | 기존 조사 |
| B | PARTIAL | 새 OCI 기준 승인 또는 엄격 고정 호스트 및 보존 |
| C | PASS_BOUNDED | 제한 카메라/ID |
| D | PASS_BOUNDED | 제한 외곽 |
| E | PASS_BOUNDED | 제한 UV/텍스처 |
| F | PARTIAL | 일반 크기, 실제 입력/독립 oracle, 미지원 명시 |
| G | PARTIAL | 합성 writer 통과, 원본 queue·승인 저장소 복원 |
| H | REVIEW_COMPLETED_WITH_BLOCKERS | 심사 수행, 관문 미통과 |

다층 반투명, tint, 특수 shader, runtime interpolation 및 주변 배치의 Java 상태 결정은 근거 없이 구현하지 않는다. 지원 불가 HOLD와 증거 기반 N/A 구분. 기존 엄격 및 경계 기준 유지.

## 4. 후속 기술/승인 분리
T1/T2: frame 크기·texel index·gradient를 width/height에서 도출(16×16/32×32 및 비정방형 합성 대조), fixture 전용 case count/negative를 실행 harness로 분리. 공통 core는 전달된 slot ID/재질/카메라/환경/근거를 처리하도록 설계. 기존 8×8 회귀 보존, 시험 분모/종료 조건 선잠금. 새 엔진·카메라 튜닝 금지.
T3/T4: 실제 queue writer의 model/texture/state ID 및 evidence linkage 재사용, 원본 독립 기하/UV/pixel oracle 연결, 모든 슬롯의 생성/정확성/미지원 disposition 유지. 승인된 원본 preflight에서 eligibility 집계 및 실제 queue 복원. 기존 합성 writer를 전수 승인하지 않는다.
A1 새 OCI baseline 채택 또는 엄격 호스트 제공 승인(이전 기록 보존); A2 원본/파생 권리 및 release provenance와 승인 비공개 장기 위치; A3 담당자/접근/보존/복구; A4 격리 원본 preflight 허용. 이번 심사는 어떠한 승인도 대체하지 않는다.

## 5. 보존
관련 artifact 11개 API metadata 미만료 확인, 범위/계획 ZIP 두 개만 이번에 직접 다운로드. 가장 이른 확인 만료 범위 ZIP **2026-12-29 11:17:57 KST**, 계획 ZIP 11:31:51 KST. 공통 writer final 2026-12-31 15:31:01 KST. 현재 cache 조회는 지원되지 않아 현존 확인 못함; 이전 성공한 재사용과 구분. 임시 artifact는 장기 보존 아님. 승인 없는 원본/파생 외부 이전, 권한 변경, main 병합 금지.

P05 심사 8/8, 제한 PASS4/8, 공식 11-A 3/6. 이전 기능별 11/14는 합성 기능 제한 집계이지 전수 운영 준비율이 아님. 실제 원본 신규 실행 및 본 연구 진도 증가 없음.

[기계 판독 결과](PREFLIGHT_P05_APPLICATION_CLOSURE_REVIEW.json)
