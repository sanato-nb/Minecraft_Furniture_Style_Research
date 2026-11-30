# VAN-001 P05-F — 텍스처 경계 교정 실패 검수

**HOLD_EXTENSION_INTERVENTION / P05 PARTIAL_READ_ONLY.** 이전 [삼각형 oracle 재시험](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46388569339) SUCCESS: 기존 8 PNG, RGB 2845/2846, alpha 불일치 0, 가림 1045/1045 재확인.

[CLIP/EXTEND 실제 시험](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46395759677) FAILURE. 같은 합성 renderer, geometry/UV/카메라/Nearest 환경 고정, extension만 변경, 각 4 PNG. CLIP baseline raw 4/4 일치, plane 대조 2/2, 반복 4/4, alpha 0 mismatch. 독립 oracle 예상은 기존과 동일.

| (58,33) | RGBA | 원본 texel (좌상단 0 기반) |
|---|---|---|
| 예상 | 222,110,131,255 | (7,3) |
| CLIP | 0,0,0,255 | 없음 |
| EXTEND | 135,17,131,255 | (4,0) |

실물 artifact 15367840761 ZIP SHA256 fdf09771bc7e2f774e833047a942db2a708914e226a3d8fa35e6f9ad6d3a364f 및 CRC 직접 검수, 15 member, 8 PNG/RGBA hash 일치. 두 assembly 대조 각각 한 픽셀만 변경, 평면 0. 원본 8×8에서 EXTEND 색이 (4,0)에 유일하게 존재함을 직접 확인. 잘못된 색을 반환하므로 EXTEND 단독 교정 실패. 내부 원인(보간/래스터 coverage/정밀도/샘플링) 미확정. 실제 Minecraft renderer 변경 없음.

## 투명·반투명 합성 시험 추가
[신규 alpha 시험](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46396402793), commit c519eb57fa603b9036ec215db7f557fecb957584, 기록 시 in_progress/미확정. 원본 없는 4×4 RGBA, alpha 0/64/128/255, 128×128 평면. 투명 배경 blend, 명시적 >0.5 이진 threshold, 불투명 배경 위 선형 공간 합성 세 종류 각 2회. 사전 기준 alpha 정확 일치, 보이는 RGB 채널 오차 <=1(8bit 양자화), raw/rgba 반복 정확 일치. alpha=0 RGB 진단만. Minecraft 고유 alpha shader/복수 반투명 정렬 미시험. 결과 미확정이면 통과 금지.

기존 128 HOLD, 엄격 환경 HOLD, P03-G 권리/위치 HOLD 및 11-B BLOCKED. 신규 Minecraft 렌더 0. 기존 main/DB/잠금 범위 변경 없음. 필수 관문 3/6.

[기계 판독 근거](PREFLIGHT_P05_EDGE_INTERVENTION_AUDIT.json).
