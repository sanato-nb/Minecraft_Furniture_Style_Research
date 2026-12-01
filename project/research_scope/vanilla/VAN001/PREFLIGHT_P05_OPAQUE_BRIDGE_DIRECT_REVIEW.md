# VAN-001 P05 불투명 복합 렌더 직접 검수

2026-12-01 KST. 실행 head 7151df96d430f37bc10edf690530a12b0eeea432, [Actions #46581255474](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46581255474), job 142416095973 SUCCESS. 사전 잠금 시험 6 정상 + 재질 교환 음성 1, 재시험 없이 완료. 원본 Minecraft 렌더 0. scope/plan blob 불변.

## 직접 검수
입력 ZIP 15453533019 및 출력 ZIP 15454967861 다운로드, GitHub SHA256 2/2, CRC 11/11 검증. PNG 7장 크기/파일 SHA256 및 Pillow·OpenCV RGBA SHA256 확인. 기존 화면 affine oracle과 별도로 3D 광선-평면 교차, Gram 행렬 UV 보간, 독립 절차 텍스처 색상 공식으로 7장 기대 RGBA를 재계산했다. 기대 해시 7/7 및 전체 오류 수/정상 오류 좌표 일치. 별도 NumPy 화면 투영·유한 edge 거리·UV gradient 계산으로 경계 분모 및 내부 오류를 재계산하여 7/7 보고와 일치했다. Blender 재실행은 하지 않았다.

| 사례 | geometry 경계 | texel 경계(geometry 제외) | 내부 | 전체 RGBA 차이 | 내부 차이 |
|---|---:|---:|---:|---:|---:|
| model_ne | 2617 | 5689 | 57230 | 2 | 0 |
| model_sw | 2622 | 5144 | 57770 | 3 | 0 |
| multipart | 3083 | 5865 | 56588 | 2 | 0 |
| multipart_alt | 500 | 472 | 64564 | 0 | 0 |
| variant_0 | 2604 | 5196 | 57736 | 1 | 0 |
| variant_1 | 504 | 472 | 64560 | 0 | 0 |
| variant_0_negative | 2604 | 5196 | 57736 | 21274 | 14064 |

정상 393216 pixels = 내부 358448 + 경계 34768, 전체 RGBA 차이 8(실루엣 2 포함), 경계 밖 차이 0, strict 2/6 PASS, 기존 경계 기준 6/6 PASS_BOUNDED. 재질 교환 음성 21274 전체 / 14064 내부 차이 검출. 기존 기준 유지; 정확성 제외 폭 증가 없음. 보수적으로 가려진 면의 projected edge도 경계에 포함한다.

## 판정
부모 상속, 복수 요소·텍스처, 회전/rescale, UV rotation/lock, 선언 Variant 및 canonical Multipart 입력의 실제 Blender 출력까지 합성 불투명 범위 제한 통과. 공식 부분 reference로 확인된 공통 입력 자료에서 시작하는 픽셀 비교이므로 실제 Minecraft 원본 JSON 독립 재해석·게임 상태 결정 검증이 아니다. P05-B 환경 후보 승인 미완료, P05-F PARTIAL (불투명 bridge 제한 통과), P05-G PARTIAL (범용 writer·권리/장기 보존 보류), H 종료 승인 보류. 11-A 3/6, 11-B BLOCKED. 기존 공식 연구 분모 증가 없음.

다음: 기존 alpha 및 frame 관련 증거/코드를 재사용해 binary/partial alpha와 animation의 입력·렌더 지원을 분리 평가. 근거 없는 runtime atlas/tint 및 연결 상태 결정은 HOLD. 별도 시험 잠금 전 추가 렌더 실행 없음. 이후 범용 writer 연결. 승인 없는 원본 이전, 환경 기준 변경, main 병합 금지.

[기계 판독 검수](PREFLIGHT_P05_OPAQUE_BRIDGE_DIRECT_REVIEW.json)
