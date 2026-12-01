# VAN-001 P05 공통 렌더 근거 writer 직접 검수

실행 head d09f8acb90fc48a621521c64b70e3f98f3f74a55, [Actions #46590506477](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46590506477). producer 142446904539 / consumer 142447708166 모두 SUCCESS. 재시험 없음. 사전 잠금 17 합성 기록, 새 렌더 0, 원본 Minecraft 렌더 0.

## 직접 검수

[Producer artifact 15459241908](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46590506477/artifacts/15459241908), [Consumer artifact 15458239278](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46590506477/artifacts/15458239278) 다운로드. 외부 ZIP 2/2 및 내부 ZIP 2/2 SHA256, CRC 외부 4/4·내부 53/53, DB/manifest SHA256 재계산 일치. SQLite read-only로 schema, 51/51 논리 테이블 해시(각 DB), 근거 파일 길이·hash 및 DB 연결, 연속 checkpoint, input identity, 결과 JSON·PNG·객체 evidence 연결, FK/integrity를 독립 재검산했다. PNG 12개 Pillow/OpenCV 이중 디코딩 및 기존 artifact 15454967861/15457895428와 byte 일치. producer 첫 8개 기록 및 checkpoint, 18개 근거 바이트 전부 final에서 보존.

| 항목 | Producer | Consumer |
|---|---:|---:|
| cursor / checkpoint | 8 / 8 | 17 / 17 |
| 근거 파일 | 18 | 31 |
| 생성 PNG | 8 | 12 |
| 미생성 HOLD | 0 | 5 |
| strict PASS / HOLD / FAIL | 2 / 5 / 1 | 4 / 11 / 2 |
| 논리 table hash | 51/51 | 51/51 |
| FK 오류 | 0 | 0 |

정상 10개 bounded PASS 중 strict PASS4/HOLD6. 의도적 오류 2개 FAIL, 미지원 5개 HOLD/NOT_GENERATED 및 PNG/snapshot/object 없음. 실제 지원 모델 실패로 간주하지 않는다. 12개 PNG rights UNKNOWN 유지. gap/changed_verdict/changed_png/changed_identity/rollback 5개 차단, replay 추가 쓰기 0은 성공 Actions 증거이며 로컬 재실행은 아님. 로컬 검수는 저장한 근거와 기존 판정 보존 확인이며 새 픽셀 정확성 oracle 재실행 아님.

## 현재 P05 종료 조건

A/C/D/E 제한 통과. B: 동일 고정 이미지 이기종 환경 재현 근거 있지만 기존 엄격 환경 기준 HOLD, 새 기준 채택 미승인. F: 불투명·복합 요소·Variant/Multipart·cutout·첫 선언 프레임 제한 통과, 다층 반투명·tint·범용 frame 크기 및 실제 원본 정확성 미승인. G: 공통 합성 archive writer 독립 Job 저장/복원 제한 통과; 입력 기하 및 재질 정보는 JSON 근거로 저장되며 전체 정규화 model/texture/state writer 통합 또는 실제 원본 운영 queue 검증은 아님. 장기 보존/권리 HOLD, final artifact 만료 2026-12-31T06:31:01Z. H: 차단 유지.

P05 PARTIAL_READ_ONLY, 11-A 3/6, 11-B BLOCKED. 범위/계획 원본 blob 불변. 더 많은 동일 합성 렌더 반복 대신, 다음 작업은 P05 전체 근거·지원 범위·실제 15284 슬롯 적용 조건을 검토해 필수 기술 보완과 사용자 승인(환경 기준, 권리, 보존)을 분리하는 종료 심사 및 실제 원본 연결 계획으로 제한할 것을 권고한다. 승인 없이 기존 기준 개정/원본 이전/운영 DB/main 병합 금지.

[기계 판독 직접 검수](PREFLIGHT_P05_COMMON_WRITER_DIRECT_REVIEW.json)
