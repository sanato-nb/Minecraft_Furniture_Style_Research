# VAN-001 — 11-A 1차 사전검증 결과

[실제 Actions #46217106737](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46217106737) SUCCESS, 실행 commit 5d3b7913e870e9003dac40702d956823def26aaa, producer 141203593084, consumer 141203680588. 기존 범위·계획·DBD 설계 불변. 실제 연구 데이터/운영 DB 미사용. 합성 6단위 결과를 대상으로 한 제한 writer 실험.

| 관문 | 상태 | 근거/잔여 |
|---|---|---|
| P01 | PASS | 11 source pins, 4 scope and 8 plan ledger full summary reproduced; execution tool/environment pins recorded; full future research tools not yet built |
| P02 | PARTIAL | fresh v4+43 proposal tables and 14 mapped areas; 6 synthetic results/checkpoints actual writer; real research typed result ingestion and area validation still required |
| P03 | PARTIAL | actual distinct GitHub Jobs synthetic transfer restored 3→6; tamper and retry controls; real research data and durable rights-approved recovery location not verified |
| P04 | NOT_EXECUTED | independent model/UV/state/pixel oracle pending |
| P05 | NOT_EXECUTED | Blender and real image correctness/storage pending |
| P06 | NOT_EXECUTED | authorized durable research storage and rights/reviewer controls pending |

- P01: 11/11 원본 pin, 4/4 범위 원장, 8/8 세부 원장 실제 재생성 및 전체 census 일치. Python 3.12.16, SQLite 3.45.1; 현재 실행 코드·설정·입력 SHA 보존.
- P02: 별도 v4 파일에 43 제안 테이블 추가(총 51), 기존 8 schema/identity 보존 및 14영역 매핑 확인. 합성 결과·checkpoint 동시 commit, 의도 실패 rollback, orphan 1 격리, 동일 재실행 no-op, 충돌/순서 건너뛰기 거부.
- P03: 별도 producer Job에서 위치3 snapshot, consumer Job에서 다운로드·복구하여 6/6 결과/6 checkpoint, 중복 0, 전체 재실행 쓰기 0. code/config/input/plan/scope/evidence tamper/missing 7/7 거부. 동일 manifest SHA d3fd08360ffd7c76d48c461ef7089ec730f7a6e9ae20706e8767374fa2e014f6. 두 별도 Job은 확인, 실제 연구 writer·장기 복구/권한과 실제 runner crash·병렬 writer는 미검증.
- [합성 전달 artifact](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46217106737/artifacts/15292206385) (30일, 원본/실제 연구 이미지 미포함). 실제 consumer가 실물 DB/근거/논리 digest 검증. 이 심사에서 ZIP 자체 별도 다운로드 없음.

11-A **PARTIAL**. P01 PASS, P02/P03 PARTIAL, P04~06 미실행. P02/P03 합성 회귀 성공은 운영/본 연구 승인으로 승격하지 않는다. 다음 실제 구조·UV·상태·PNG 독립 oracle 및 렌더 검증과 실제 연구 writer/권리·복구 조건을 이어서 확인. 11-B 착수 금지. [기계 증거](PREFLIGHT_A1_EVIDENCE.json).
