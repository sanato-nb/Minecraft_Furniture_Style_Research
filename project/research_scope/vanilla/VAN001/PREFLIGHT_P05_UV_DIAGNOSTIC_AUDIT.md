# VAN-001 P05-F — UV·면 ID float EXR 진단

**HOLD_EDGE_FACE_SELECTION_CAUSE_NARROWED / P05 PARTIAL_READ_ONLY.** [Actions #46397651198](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46397651198) SUCCESS (진단 실행 성공, 기존 정확성 HOLD 유지). 시험 commit 9da7de5638cb3a22be954f75fa6ba9237793b8a6. 합성 5 PNG(기존 4개 재현 및 explicit 1개), 1 float EXR, 게임 원본 렌더 0.

| 항목 | 결과 |
|---|---:|
| 기존 PNG raw hash | 4/4 |
| implicit ↔ explicit UV 입력 PNG | 바이트 동일 |
| alpha coverage | 16384/16384 |
| 면 ID | 2845/2846 |
| UV 진단 기준 .002 | 2845/2846 |
| 독립 OpenCV EXR ↔ Blender float buffer | 65536/65536 채널 동일 |
| 문제 픽셀 | (58,33) |

실물 ZIP 15368686054, SHA256 a8414d399ab0b693250c15b6cb25e8731260f25e1b49940e83c01722573cdaea, CRC, 11 member, EXR/float hash 직접 확인. EXR Linear Rec.709, PREMUL. OpenCV float32 BGRA→RGBA, Blender bottom-up→top-down으로 독립 디코딩 비교, 최대 오차 0. 불투명 2846, 배경 13538.

| 문제 픽셀 | 예상 | 실제 진단 |
|---|---|---|
| 요소/면 | upright/top | upright/right |
| U | 0.9999667799678619 | 0.6243081092834473 |
| V | 0.624320036838513 | 1.0000094175338745 |
| alpha | 1 | 1 |

정확한 수학 ray는 위 면을 선택하고 별도 UV/face 진단 shader는 오른쪽 면을 선택. 동일 원본 CLIP 및 explicit 모두 검정. 진단 V>1이고 U*8의 floor=4; EXTEND로 V를 1에 clamp하면 위쪽 기준 (4,0), 이전 실제 EXTEND 색과 일치. 독립 NumPy Rz*Ry 투영으로 두 면의 공유 모서리와 픽셀 중심 거리 약 0.000296826637 픽셀 확인. 극히 근접한 경계에서 면 선택이 달랐다는 관측이며 정확한 GPU raster subpixel 규칙은 미확정. 별도 shader 관측은 원래 texture instruction 내부 trace가 아님. 진단 허용값 .002는 정확성 승인 오차가 아니다.

P05-F 4/6 제한 통과, UV HOLD, 상태 조합 미실행. 다음: 사전 고정 subpixel offset 모서리 sweep 및 독립 상태 조합 합성 시험. 기존 CLIP/EXTEND 및 실제 128 HOLD 유지, 새 Minecraft 렌더 0. P03-G/엄격 환경 HOLD, P06 미실행, 11-B BLOCKED. 원본/main/DB/잠금 범위 불변.

[기계 판독 근거](PREFLIGHT_P05_UV_DIAGNOSTIC_AUDIT.json).
