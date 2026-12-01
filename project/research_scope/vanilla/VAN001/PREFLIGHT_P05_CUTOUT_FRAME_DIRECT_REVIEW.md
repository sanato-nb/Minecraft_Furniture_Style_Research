# VAN-001 P05 공통 Cutout·첫 프레임 직접 검수

실행 head 05d7fafb6b9172ef00bde260c1dcd969cb5693fc. [신규 Actions #46586420007](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46586420007), job 142433318343 SUCCESS. [불투명 회귀 #46586420201](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46586420201), [입력 회귀 #46586420368](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46586420368) SUCCESS. 사전 잠금 범위 정상 4장 + 잘못된 frame 음성 1장, 재시험 불필요. 범위/계획 blob 불변.

## 실제 ZIP 및 독립 픽셀 검수
세 artifact 15457895428/15457685371/15456474027 직접 다운로드, GitHub ZIP SHA256 3/3, CRC 23/23. 신규 PNG 5장 및 frame texture 4개 Pillow/OpenCV 이중 디코딩 및 해시 일치. 기존 화면 affine oracle 대신 분석적 ISO camera basis, 3D ray-plane 교차와 Gram UV 투영, 독립 색상 공식으로 기대 RGBA 5/5 및 오류 위치를 재계산했다. 화면 유한 edge 거리 및 ray differential UV gradient로 경계 분모도 독립 재계산 일치. Blender는 로컬 재실행하지 않았다.

| 사례 | geometry 경계 | texel 경계 | 내부 | RGBA 차이 | 내부 차이 | alpha 차이 |
|---|---:|---:|---:|---:|---:|---:|
| animation_first | 680 | 2098 | 62758 | 2 | 0 | 2 |
| animation_wrong_frame | 680 | 2098 | 62758 | 6308 | 3872 | 2 |
| cutout_ne | 680 | 2098 | 62758 | 0 | 0 | 0 |
| cutout_over | 1348 | 4124 | 60064 | 2 | 0 | 2 |
| cutout_sw | 680 | 2098 | 62758 | 0 | 0 | 0 |

정상 262144 pixels 중 내부 248338, 경계 13806. RGBA 차이 4개는 모두 alpha 차이를 포함하는 경계 픽셀, 내부 RGBA/alpha 오류 0. 엄격 2/4 PASS, 기존 1px 경계 기준 4/4 PASS_BOUNDED. 잘못된 index0 음성은 전체 6308/내부 3872 차이 검출. 깊이 동률 0. 투명 구멍 뒤 불투명 면 표시와 first declared index1 (3 ticks) 제한 검증. 독립 재검수는 crop된 4개 texture와 선언 input record 및 fixture 색상 공식에 근거; 원래 8x16 sheet/.mcmeta는 별도 artifact에 없어 원본 바이트 재검수하지 않았다.

## 회귀 및 보류
이전 입력 artifact 15453533019와 신규 15456474027의 report/input_records 두 파일 byte identical. 이전 불투명 artifact 15454967861와 신규 15457685371의 PNG 7/7 byte identical 및 case records 동일. 신규 5 HOLD/기본 2 HOLD 대조 통과는 Actions 증거. 다층 반투명 정렬, 완전 투명만 있는 texture, interpolation, 기타 metadata 및 범용 frame 크기는 미지원. 8x8 합성 horizontal plane 첫 프레임 검증이지 Minecraft 게임의 실제 렌더 레이어나 playback 확인 아님.

P05-F 제한 지원 증거 추가, P05 PARTIAL_READ_ONLY / 11-A 3/6 / 11-B BLOCKED 유지. 실제 원본 신규 렌더 0, 환경/권리/보존 승인 미변경. 다음 작업은 이미 통과한 단일 반투명 증거를 재사용하여 공통 경로의 명시적 blend 적용 조건과 다층 정렬 HOLD를 검토하고, 범용 writer에 입력·PNG·판정·checkpoint를 연결하는 쪽을 우선한다. 새 시험 잠금 없이 실행하지 않음.

[기계 판독 근거](PREFLIGHT_P05_CUTOUT_FRAME_DIRECT_REVIEW.json)
