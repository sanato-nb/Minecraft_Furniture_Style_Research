# VAN-001 — P02 통합 검수 및 사전검증 종료 심사

**판정: PASS_PREFLIGHT_ONLY.** 잠금 EXECUTION_PLAN_V1의 P02 필수 조건인 별도 연구 SQLite 새 파일, DBD001 기반 schema/호환성/무결성, 실제 writer 및 실패 rollback/idempotency/충돌 차단을 제한 시험에서 충족했다. **본 연구/운영 승인 아님.** P03/P05/P06 남음, 11-B BLOCKED. 기존 보고서의 당시 PARTIAL은 역사 기록으로 보존한다.

## 고정 범위 및 실물 감사

시험 commit cfae1f0ea8e8288dc665498177b35056f7f70a17, [통합 및 회귀 Actions #46361870592](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46361870592) 7/7 SUCCESS. [기존 영역 #46358329694](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46358329694) 6/6 및 [렌더 #46353544407](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46353544407) 1/1 실물 산출물을 대조했다. 최신 통합 DB 외 이전 7개 DB는 해당 이전 시험 commit의 결과이며 최신 회귀 전체의 실물을 다시 받았다는 의미가 아니다.

| profile | ZIP artifact | 단위 | PASS / HOLD | checkpoint | 근거 |
|---|---:|---:|---:|---:|---:|
| texture | 15349521663 | 192 | 177 / 15 | 12 | 17 |
| geometry | 15349516582 | 64 | 63 / 1 | 4 | 9 |
| baseline | 15349197308 | 448 | 428 / 20 | 28 | 33 |
| state | 15348902419 | 64 | 52 / 12 | 4 | 9 |
| combinations | 15348779469 | 192 | 166 / 26 | 12 | 17 |
| semantic | 15348779433 | 128 | 0 / 128 | 8 | 16 |
| render | 15347491158 | 128 | 0 / 128 | 8 | 15 |
| integrated | 15351006216 | 256 | 172 / 84 | 16 | 24 |
| 합계(중복 포함) | 8 | 1472 | 1058 / 414 | 92 | 140 |

8개 ZIP 직접 다운로드, CRC/ZIP/DB/manifest SHA256, SQLite schema와 51개 논리 테이블씩 재계산(408회), FK 위반 0, integrity ok, 근거 140개 occurrence 해시/크기 및 UNKNOWN, 92개 checkpoint의 연속 cursor(최대16)와 결과/evidence/고정 unit 연결을 검사. 공통 asset/unregistered_source/scope_source/scope_unit 논리 지문 및 scope/plan/queue/P04 config/원장 pin 일치. 중복 단위 448개는 단위/원본/판정/typed 근거/config의 base payload 동일, domain 추가 내용 전체 동일 주장 아님. 12배치·1024 고유 단위는 기존 분모 유지, 새 범위 확장 없음. 전체 275배치·32750단위.

## 같은 DB 통합 시험

MODEL-0001, TEXTURE-0001, STATE-0001, SEMANTIC-0001 각 64단위, 256결과(172 PASS/84 HOLD), 16 checkpoint. 동일 STATE 원본에 옵션별 회전/UV와 전체 문법 조합을 별도 snapshot으로 저장. 기존 4배치/Job 상한과 16단위 checkpoint 유지.

| 직접 SQL 비교 | 수량 |
|---|---:|
| 모델·의미 동일 원본 | 64쌍 |
| 모델·의미 구조 행 비교 | 3994 |
| 상태 옵션·변환 동일 선언 | 595쌍 |
| 상태 적용 후보 연결 | 906 |
| 교차 lane 동일 texture path | 59 |
| 교차 lane texture row | 1018 |
| 독립 TEXTURE writer와 연결되는 경로 | 58 |

다운로드 SQL에서 위 수치 재계산, 실제 851 snapshot, 2085 model_definition, 1190 state_option, 1501 state_application, 1431 geometry_instance, 1182 texture_definition, 307 claim, 1 technique. snapshot별 중복 선언 포함. 교차 문맥 변조 거부 1/1, rollback/replay/partial replay/collision/gap/cap 각 4/4 및 operation/dependency/probe 차단. 확정 export 0, 권리 차단 claim 307, 릴리스 제한 검증. 11-G 검색 10개 전수 승인 아님.

## 종료 조건과 남은 범위

- P02 원래 세 필수 조건에 한해 사전검증 PASS. 기존 v4 및 DBD001 51테이블/14영역 mapping, 실제 6 lane writer 제한 시험 및 주요 4 lane 동일 DB. 기존 운영 DB 쓰기/병합/원본 변경 없음. 잠금 scope/plan 변경 없음.
- 통합 DB에 SOURCE/RENDER 실행까지 포함된 것은 아니다. 렌더 별도 DB 128 슬롯, 실제 PNG 2개, 정확성 HOLD. 완전한 ordered runner 및 실제 연구 큐 선행 task, 2 독립 Job 복원, 실제 35분 중단/재시도/운영 단일 writer는 미승인.
- 모델 UV PARTIAL/HOLD, 의미 UNKNOWN/ESTIMATED, 기법 CANDIDATE, P04 기존 판정 보존. 권리 UNKNOWN, artifact 30일 전달 전용. 원본 PNG 독립 재디코딩/실제 렌더 전수 검증/장기 보존 승인 아님.
- P01 PASS, **P02 PASS_PREFLIGHT_ONLY**, P03 PARTIAL, P04 PASS_PREFLIGHT_ONLY, P05/P06 NOT_EXECUTED. 필수 관문 3/6(50%), 실제 11-B~H 연구 시작 금지. 다음: P03 실제 서로 다른 Job 간 checkpoint 복원 및 변경 입력·코드·설정·근거 거부, 권리·복구 위치 확인.

[기계 판독 근거](PREFLIGHT_P02_INTEGRATION_CLOSURE.json).
