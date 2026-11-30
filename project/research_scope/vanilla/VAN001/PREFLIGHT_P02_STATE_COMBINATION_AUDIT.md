# P02 블록상태 전체 조합 및 참조 writer 제한 검수

시험 commit 5ceeecaefff73a4e15ca443d5d0121abf1001488, [Actions #46351950561](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46351950561) 5/5 SUCCESS. STATE-0001/0007/0014 192개 원본. 고유 시험 범위 9배치·768단위(기존 7배치·640단위 + 2배치·128단위). 고정 scope/plan blob 불변.

- variants 172, multipart 20, 규칙 1376, 옵션 1425, syntactic case 1834, 후보 application 4135. 다중 규칙 case 637, 다중 옵션 규칙 17. 상태 모델 참조 1425 및 parent edge 610. 모델 정의 952행(스냅샷별 반복), 객체 근거 7113행. provider HOLD 23 옵션/23 application. 모든 application UNRESOLVED.
- P04 상태 option/syntax/application 해시 7394개 CI 검증. 6개 변조 차단, 기존 rollback/replay/gap/collision/cap 3배치 통과. 166 PASS/26 HOLD 단위. 35493 typed records 중 기존 HOLD 113 보존.
- 신규 조합 ZIP 15346038845 직접 다운로드. CRC/SHA256, SQLite integrity, FK 0, 51 논리 테이블 지문, 근거 17개 실물 hash/size/권리 UNKNOWN 일치. SQL 조건에서 1834개 case 및 4135개 후보 집합·가중치 interval 재계산, case/application 5969개 hash 일치 및 옵션 1425개 oracle identity 대조. 로컬 원본 옵션 JSON 해시 독립 재계산 아님. 다른 4개 profile은 CI 성공 로그 확인.
- 비균등 가중치 원본 옵션 0, 빈 조합 0; 합성 3개 fixture(AND/OR 및 빈 조합, 비균등 weight, variant) 192회 반복. 576은 독립 fixture 수가 아님. 실제 registry/RNG/조립 렌더 미검증. 이전 별도 회전/UV 스냅샷 보존.

P02/P03 PARTIAL, P01/P04 PASS 사전검증, P05/P06 NOT_EXECUTED, 11-B BLOCKED. 본 연구 큐·운영 DB·main 불변. 권리 UNKNOWN, 임시 전달 30일. 다음: 렌더 결과 writer.

[기계 판독 근거](PREFLIGHT_P02_STATE_COMBINATION_AUDIT.json).
