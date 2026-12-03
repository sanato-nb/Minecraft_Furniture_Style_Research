# VAN-001 P05-F 전체 프레임 RGBA 및 기존 렌더 슬롯 재검수

2026-12-01 KST. 이전 [11-A 종료 심사](PREFLIGHT_11A_FINAL_REVIEW.md)의 P05 보류 건을 이어서 검수했다. 기존 합성 stage·camera 두 ZIP의 PNG와 별도 면·UV 진단 버퍼, 기존 Minecraft writer ZIP을 사용했다. 세 ZIP의 고정 SHA-256과 CRC를 확인했다. 신규 렌더는 0건이다.

## 합성 21프레임 전체 색상 비교

384×384 프레임 21개의 모든 픽셀에서 기존 연속 좌표 모델 및 1/256픽셀 격자 모델의 면·UV로 합성 nearest CLIP 색상을 계산해 실제 RGBA PNG와 비교했다. 합성 8×8 원본 텍스처의 픽셀은 절차상 정의값과 일치했다.

| 표본 영역 | 픽셀 | 연속 좌표 RGBA 차이 | 1/256픽셀 격자 RGBA 차이 |
|---|---:|---:|---:|
| 3배율 중심 표본 | 344,064 | 7 | 0 |
| 그 외 전체 표본 | 2,752,512 | 44 | 19 |
| 합계 | 3,096,576 | 51 | 19 |

- 격자 모델에서 남은 면 선택 차이 18건은 모두 RGBA 차이를 동반했다. 면 ID가 같은 RGBA 차이 1건은 원래 카메라 +0.0005px, 전체 프레임 좌표 (149, 197)에서 발생했다. 모델 V는 0.125000114, 관측 V는 0.124999583으로 nearest 텍셀 경계 0.125의 양쪽에 놓였다.
- 캡처한 별도 진단 UV에서 역산한 RGBA는 3,096,575/3,096,576픽셀 일치했다. 나머지 1건은 quaternion −0.002px, 좌표 (262, 220)에서 진단 UV의 U가 1.000000119였고, 재계산은 검정, 실제 PNG는 RGBA (222, 79, 212, 255)였다. 별도 진단 UV는 실제 텍스처 명령의 직접 추적값이 아니다.
- 두 단일 사례는 서로 다른 좌표에서 발생했다. 면 선택, 같은 면 안의 nearest 텍셀 선택, 별도 셰이더의 UV readback 오차를 개별 수치로 유지한다. 좌표는 384×384 프레임 좌상단 0 기반이다. 이 검수로 GPU 내부 포함·반올림 규칙을 확정하지 않는다.

[stage Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46452511727) · [camera Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243)

## 기존 Minecraft 렌더 128슬롯 판정 대조

[기존 writer ZIP #15347491158](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46353544407/artifacts/15347491158)에서 케이스·출력·정확성 판정·PNG 근거를 원본 경로 66개, 슬롯 128개에 연결했다.

| 케이스 | 실제 PNG 있음 | 시험 범위 외 미생성 | 기존 미지원 미생성 |
|---|---:|---:|---:|
| 단일 모델 | 2 | 112 | 6 |
| 조립 | 0 | 5 | 3 |
| 합계 | 2 | 117 | 9 |

실제 PNG 두 장은 acacia_planks의 ISO_NE·ISO_SW이며 두 장 모두 불투명 픽셀 33,736개였다. [기존 P05-E 제한 검증](PREFLIGHT_P05_PIXEL_AUDIT.md)은 두 장의 실루엣과 nearest RGB까지 통과했다. 128개 정확성 HOLD는 범위 전체의 판정으로 유지된다. 이번 합성 색상 분석은 미생성 126개 슬롯의 정확성 증거를 추가하지 않는다.

## 판정

P05-F UV 모서리 **HOLD**, P05 **PARTIAL_READ_ONLY**. 고정 렌더 환경 관문은 독립 Job의 커널 차이로 보류 상태다. P03의 승인된 비공개 저장 위치와 P06 검수 권한도 미확인 상태로, 11-A 필수 관문 **3/6**, 11-B **BLOCKED**를 유지한다.

같은 입력으로 JSON을 두 번 재생성해 바이트 일치를 확인했다. ZIP 1바이트 변경 입력은 SHA-256 검사에서 거부됐다.

```sh
python scripts/vanilla_presurvey/van001_p05_full_frame_color.py stage.zip camera.zip minecraft.zip result.json
```

[결과 JSON](PREFLIGHT_P05_FULL_FRAME_COLOR_AUDIT.json) · [재현 스크립트](../../../../scripts/vanilla_presurvey/van001_p05_full_frame_color.py)
