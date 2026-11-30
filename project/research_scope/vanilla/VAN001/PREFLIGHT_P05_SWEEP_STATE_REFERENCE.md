# VAN-001 P05-F — 공유 모서리 sweep 및 합성 상태 시험 사전 기준

**PARTIAL_READ_ONLY.** 시험 commit 598742eb6df54bfcdf8821997ccbe43f5646c8ec, [Actions #46399968869](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46399968869). 기록 당시 state completed/success, sweep in_progress/미확정. 실제 artifact 직접 검수 미수행. main/원본/운영 DB/잠금 범위 불변.

## 로컬 독립 수학 예상

NumPy 역회전 직육면체 slab 교차로 7개 위치의 128×128 픽셀 기대 RGBA 계산. 이전 기준점 expected hash 일치. 실제 렌더 출력과 구분. 수직 요소의 공유 모서리 투영 끝점 (44.03068739,40.19242515)–(67.20717048,29.473236), 픽셀 중심 (58.5,33.5), 수평 이동 예상 전환점 +0.0007071011033px.

| offset px | 예상 면 | 예상 U | 예상 V | 예상 RGB |
|---:|---|---:|---:|---|
| -0.02 | top | 0.999027168 | 0.623737988 | 222, 110, 131 |
| -0.002 | top | 0.999872819 | 0.624261832 | 222, 110, 131 |
| -0.0005 | top | 0.999943290 | 0.624305486 | 222, 110, 131 |
| 0 | top | 0.999966780 | 0.624320037 | 222, 110, 131 |
| 0.0005 | top | 0.999990270 | 0.624334588 | 222, 110, 131 |
| 0.002 | right | 0.624400705 | 0.999981077 | 135, 17, 131 |
| 0.02 | right | 0.625237285 | 0.999717630 | 164, 17, 212 |

7개 위치 CLIP/EXTEND/UV 출력, 기준 PNG 및 EXR 포함 합성 27개 렌더 계획. 독립 triangle ray 및 float buffer 검수. 원본 오류 허용/판정 변경 없음.

## 합성 상태 조합

기존 state cases/weights 및 state_matrix 호출, 고정 명시적 ticket, 64×64 판별 가능한 평면 렌더. variant 4방향, multipart 4개 assignment를 8개 ticket 포함 render case로 전개(6 weighted case 및 1 empty 포함), 합계 12 PNG/49,152 픽셀. 독립 truth table과 직사각형 기대 RGBA 비교. 예상 불투명: empty 0, base 192, left 192, right 128, base+left 304(겹침80), base+right 320(겹침0). 실제 registry/RNG/UV lock/x rotation 또는 Minecraft asset 승인 아님.

P05-F 제한 통과 4/6 유지. UV HOLD, state 시험 등록(실물 결과 확인 전 PASS 금지). 실제 Minecraft 신규 렌더 0 계획. P03-G 및 엄격 환경 HOLD, P06 미실행, 11-B BLOCKED. 다음: 두 Job 결과 및 실제 ZIP 직접 검수.

[기계 판독 사전 기준](PREFLIGHT_P05_SWEEP_STATE_REFERENCE.json).
