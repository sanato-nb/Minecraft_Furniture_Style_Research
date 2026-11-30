# VAN-001 P03-F — 실행 정책 제한 검수

판정: **PASS_BOUNDED / P03 전체 PARTIAL**. 시험 commit 1681e8e7216c3136bcff581cc55017bb4065db07, [Actions #46373083002](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46373083002) 1/1 SUCCESS. 잠금 scope/plan 및 P02/P03 이전 감사 pin 불변. MODEL-0010 기존 64개, 신규 고유 단위 0.

## 실제 시험

| 항목 | 결과 |
|---|---|
| SQLite BUSY 이후 저장 | 2회 재시도 후 3번째 시도에서 0~16 commit |
| BUSY 소진 | 3번 실패, 추가 재시도 차단, cursor 16 유지 |
| 결정적 원본 해시 불일치 | 1회 FAIL, 자동 재시도 0, cursor 16 유지 |
| Linux 배타 lease | 별도 프로세스 거부, 강제 종료 소유자 잠금 해제, 정상 종료 후 재획득 |
| monotonic 단축 경계 | elapsed 2098.000058 시작, 2099.310349 commit, 2101.185968 신규 쓰기 차단, cursor 32 |
| 정확 경계 fixture | 2099.999 허용, 2100 차단 |
| retry 경계 fixture | 실제 BUSY at 2099.9, injected clock 2100에서 재시도 차단 |
| 배치/체크포인트 상한 fixture | 4개 허용, 5번째 차단, 17단위 거부 |
| 새 invocation 재개 | 32→64, 최종 checkpoint 4개 |

10/10 control. 이벤트 39개, 합성 경계 fixture 포함. 실제 DB commit 4회, 일시 오류 retry 4회, retry 소진 HOLD 1, 결정적 FAIL 1. 기존 결과 63 PASS / 1 HOLD 보존.

## 실물 검수

ZIP 15355655813 다운로드, CRC/ZIP/DB/manifest SHA256, SQLite 무결성·51테이블 논리 지문, FK 0, 근거 9개, 체크포인트 4개 payload 일치. events.jsonl의 39개 행 및 SHA256을 manifest와 summary에 대조, 각 invocation 순서 및 SQLite 코드 5 확인. 이전 실제 복원 DB artifact 15353990717과 64개 result payload 및 10개 구조 테이블 6,500행 직접 비교 일치. 별도 스냅샷/attempt identity 및 시간 metadata 차이는 비교에서 제외했으며 원래 DB 지문을 조작하지 않음.

## 제한 및 후속

- 실제 35분/45분 전체 경과 아님. monotonic offset 단축 실제 SQLite 시험, 정확 경계 및 4배치/16단위 상한은 합성 fixture. 새 invocation에서 개별 카운터를 초기화하는 시험이며 실제 운영 Job 공유 예산 통합 미승인.
- Linux 로컬 협조적 flock, 실제 SQLite 두 연결 경쟁. 분산/비협조적 writer 및 네트워크 FS 보장 없음. SQLite BUSY만 재시도, 다른 오류는 fail-closed. FAIL 이벤트는 사전검증 원장, 본 연구 결과 아님.
- 기존 복원 회귀 #46373082703 상태: producer success, consumer success. 신규 회귀 실물 미검수.
- P03-A~F 제한 시험 통과, G HOLD(권리 UNKNOWN/장기 복구 위치 미승인), H 미실행. 임시 30일 artifact. P03 전체 PARTIAL, 필수 관문 3/6, 11-B BLOCKED. 기존 DB/main/원본 변경 없음.

[기계 판독 근거](PREFLIGHT_P03_EXECUTION_POLICY_AUDIT.json).
