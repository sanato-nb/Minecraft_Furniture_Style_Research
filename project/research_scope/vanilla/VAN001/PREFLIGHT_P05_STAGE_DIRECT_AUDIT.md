# VAN-001 P05-F 잔여 UV 오류 단계 분리 실물 감사

시험 커밋 cf9557dd1c128d8a19897c044be31cfcebbfd5b4, [Actions #46452511727](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46452511727), Job 141966539641 SUCCESS. 실제 합성 렌더 20개, Minecraft 0. scope/plan/시험 잠금 불변.

## 실물 검수
ZIP 15393669556 다운로드, 33개 구성 파일, CRC와 GitHub SHA256 일치. 21개 stage 파일 해시 일치, PNG Pillow/OpenCV 독립 디코딩, EXR 4,128,768채널과 Blender float buffer 정확 일치. 기존 7개 3배율 중심 RGBA 해시 및 기대 해시 재현. 별도 NumPy 화면 투영/삼각형 barycentric 깊이 계산으로 7개 위치 전체 114,688 중심 픽셀의 이상/CPU/실제 면·색상 집계 및 세 이상 좌표 readback을 대조.

| 대상 | 불일치 |
|---|---:|
| 알파 | 0 |
| 최종 RGBA | 3 |
| CPU world vs 이상 면/색상 | 1/1 |
| CPU matrix vs 이상 면/색상 | 1/1 |
| 실제 면 vs 이상 | 2 |
| 실제 면 vs CPU world | 3 |
| 관측 UV 범위 초과 | 3 |

(59,78) base/top→front, V=1.000023365020752; (87,73) 이상 top, CPU right, 실제 top, U=1.0000001192092896; (58,33) upright/top→right, V=1.000002145767212. 세 사례 모두 검정 RGBA. 별도 진단 shader의 관측이며 내부 GPU 원인 증명 아님.

## 추가 변수 분리 (기존 데이터만, 렌더 0)
5개 고정 입력 조합, 각각 114,688 중심 좌표 (573,440 비교). 이상 모델과 카메라를 기준으로 실제 CPU 카메라 전체/월드 정점/월드 행렬/카메라 위치/카메라 기저를 하나씩 교체. 정점, 행렬, 카메라 위치만 교체하면 면·RGBA 불일치 0. 카메라 전체 또는 방향 기저만 교체하면 각각 (87,73)에서 base/top→right 1건 및 RGBA 1건. 따라서 CPU 계산 차이는 카메라 기저 영향만으로 재현됨. 실제 GPU 입력을 교정한 실험은 아님.

## 판정
P05-F 5/6 제한 통과, UV HOLD. P05 PARTIAL_READ_ONLY, P03 PARTIAL, P06 NOT_EXECUTED, 11-B BLOCKED. 고정 진단 종료. clamp/해상도 증가를 채택하지 않음. 다음에는 기존 경계 오류를 승인 없이 운영에 적용하지 않는 방향의 제한된 진단 또는 환경·권리 관문 검토. 기존 256×256, 실제 렌더 128 HOLD, 역사 TV001, main/운영 DB 불변. 독립 검수자 승인 없음. 로컬 별도 검사 스크립트 SHA256은 JSON에 기록, Git에 스크립트 자체는 미반영.

[기계 판독 증거](PREFLIGHT_P05_STAGE_DIRECT_AUDIT.json).
