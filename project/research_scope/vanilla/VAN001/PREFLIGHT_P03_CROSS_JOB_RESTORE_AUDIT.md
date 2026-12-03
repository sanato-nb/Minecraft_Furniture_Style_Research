# VAN-001 P03 — 독립 Actions Job 체크포인트 복원 제한 검수

판정 **PARTIAL**. [수정 후 시험 #46368481624](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46368481624) 2/2 SUCCESS. 시험 commit ded26bc67ad777e60262d9ad0772842b64cce8e7. scope/plan 및 P02 종료 증거 pin 불변. MODEL-0010 기존 64개, 새 범위 0.

| 항목 | Producer | Consumer |
|---|---:|---:|
| Job ID | 141679601029 | 141680225413 |
| artifact ID | 15353900699 | 15353990717 |
| 실제 저장 단위 | 16 | 64 |
| 체크포인트 | 1 | 4 |
| 근거 | 6 | 9 |
| PASS / HOLD | 16 / 0 | 63 / 1 |
| 상태 | RUNNING | FINISHED |

- Producer에서 16개 commit 후 다음 transaction에서 실제 domain insert 직후 자식 process os._exit(73). 원래 논리 DB 일치, 미완료 SQL 0, orphan 1개 전달 제외. 정확 재입력 no-op, gap 거부.
- 독립 Consumer runner가 실제 ZIP 다운로드, producer output의 manifest SHA 및 물리 DB·논리·근거 검증, 16→64로 48개 새 저장. 기존 16개 결과·체크포인트 1개·근거 6개와 원래 연구 생성시각 그대로 유지. 중복 0. 14개 control(13개 거부 + exact replay no-op) 통과. 동일 길이 원본 해시 변경 충돌 시험 포함.
- 최초 [실패 #46367862397](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46367862397): Producer 성공, Consumer 독립 uninterrupted 비교 mismatch. 최초 table별 diff 보존 안 됨. 수정 후 실제 diff는 research_run.created_at 하나. 50/51 테이블 완전 일치, research_run의 나머지 모든 필드 및 schema/근거 manifest 일치. 복원 DB 시각 2026-11-30T06:45:44.611Z, 독립 새 DB 시각 2026-11-30T06:46:52.798Z. 두 DB의 시간 수정 없음. 비교용 DB는 CI 내 검증만.
- 수정 후 두 ZIP 직접 다운로드, CRC/ZIP/DB/manifest SHA256, 51테이블씩 논리 지문(102회), FK 0, integrity ok, 근거 15개 occurrence 검증. 5개 checkpoint occurrence의 payload 일치. 초기 16개는 P02 geometry artifact 15349516582의 결과 16개 및 도메인 행 1,214개와 정확 일치. prefix와 원래 research_run 전체 행 보존 확인.
- 실제 checkout에서 코드 및 입력 pin 재계산. 음성 시험은 변경 identity 값 주입 및 복사된 실제 backup/manifest/근거 바이트 변조·삭제. 별도 변조 checkout 재실행은 아님. 전체 runner 종료·실제 시간 제한·일시 오류 재시도·동시 writer 운영 검증 남음.
- P03-A~E 제한 PASS, F PARTIAL, G HOLD(권리 UNKNOWN/장기 보존 위치 미승인), H 미실행. artifact 30일 전송 전용. P01/P02/P04 사전검증 통과(3/6), P03 PARTIAL, P05/P06 미실행, 11-B BLOCKED. 원본·운영 DB·main 변경 없음.

[기계 판독 근거](PREFLIGHT_P03_CROSS_JOB_RESTORE_AUDIT.json).
