# VAN-001 P05-F — 합성 알파 실물 검수 및 UV 진단 착수

**PASS_BOUNDED_SYNTHETIC_ALPHA / P05 PARTIAL_READ_ONLY.** [Actions #46396402793](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46396402793) SUCCESS. 시험 commit c519eb57fa603b9036ec215db7f557fecb957584. 실제 ZIP 15367201313, SHA256 629df17558cb70b210ce32f15b38da1a140fa8c422c8e9a649e8ff619a66d338, CRC 및 10 member, 6 PNG/RGBA hash 일치. 실제 원본 4×4 RGBA PNG를 Pillow로 읽고 독립 색상 변환 및 합성 계산으로 대조.

| 모드 | PNG | 픽셀 | RGBA 불일치 |
|---|---:|---:|---:|
| blend | 2 | 32768 | 0 |
| binary | 2 | 32768 | 0 |
| over_opaque | 2 | 32768 | 0 |
| 합계 | 6 | 98304 | 0 |

보이는 픽셀 18432, 투명 79872. 모든 RGB/alpha 정확 일치, 최대 채널 오차 0, alpha=0 RGB도 0. 반복 raw PNG 및 RGBA 3/3. 사전 허용치 RGB 1을 사용할 필요 없었음. 단일 합성 평면, 명시적 threshold, 한 층 over opaque에 한정. 다층 반투명 정렬 및 Minecraft 셰이더 미검증.

## UV 경계 진단
[신규 Actions #46397651198](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46397651198), 시험 commit 9da7de5638cb3a22be954f75fa6ba9237793b8a6, 기록 당시 in_progress/미확정. 기존 4 PNG 재현 후 명시적 UV PNG 및 UV와 면 ID를 인코딩한 float32 EXR 생성, Blender decoder float buffer와 독립 triangle ray 비교. (58,33) 주변 5×5 기록. 별도 diagnostic shader 관측이며 원본 GPU texture instruction trace 아님. 진단 허용 기준은 원본 정확성 승인 기준 아님. 기존 RGB 1픽셀 HOLD 유지.

P05-F 제한 통과 4/6, UV HOLD, 상태 조합 미실행. 신규 Minecraft 렌더 0, 원본/main/DB/잠금 범위 변경 없음. P03-G 및 엄격 환경 HOLD, 11-B BLOCKED, 필수 관문 3/6.

[기계 판독 근거](PREFLIGHT_P05_ALPHA_AUDIT.json).
