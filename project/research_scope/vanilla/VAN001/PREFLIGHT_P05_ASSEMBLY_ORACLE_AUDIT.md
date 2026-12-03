# VAN-001 P05-F — 합성 회전 조립 모델 독립 정확성 검수

**실루엣 및 보이는 가림 영역 색상 제한 통과, RGB 1픽셀 HOLD. P05 PARTIAL_READ_ONLY.** 기존 [stamp 시험 #46386433252](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46386433252) 산출물 4 ZIP/8 조립 PNG 직접 검사. 새 게임 원본/합성 렌더 생성 0. 고정 fixture blob ed5996955a9fd71fe4c861cec08ae0927db96bad.

## 독립 수학 검수
로컬 NumPy의 역회전 직육면체 slab 교차와 월드 좌표 삼각형 선형식/barycentric UV 풀이를 별도로 구현. 두 예상 RGBA 이미지 정확히 일치, 최대 UV 차이 7.331e-15. 실제 동일 8개 PNG(한 형상/카메라 반복)와 비교.

| 항목 | 결과(한 이미지 기준) |
|---|---:|
| 전체 픽셀 / 알파 불일치 | 16384 / 0 |
| 불투명 / 배경 | 2846 / 13538 |
| RGB 일치 | 2845/2846 |
| 두 개 이상 요소 교차 | 1045 |
| 교차 영역 RGB 일치 | 1045/1045 |
| 두 독립 oracle 간 픽셀 차이 | 0 |
| 경계 진단(0.001 texel 미만) | 8/9 일치 |
| 경계 제외 진단 | 2837/2837 일치 |

| 요소 | 면 | RGB 일치 |
|---|---|---:|
| base | right | 202/202 |
| base | front | 519/519 |
| base | top | 334/334 |
| upright | right | 541/541 |
| upright | front | 222/222 |
| upright | top | 229/230 |
| angled | right | 84/84 |
| angled | front | 400/400 |
| angled | top | 314/314 |

음성 대조(실제 PNG 미변경): 회전 무시 2696, 가장 뒤 요소 선택 1028, U 반전 2846, UV 교환 2486 불일치. 모든 대조 검출. 실물 ZIP CRC 및 SHA256 4/4, 8 PNG RGBA 동일.

## 1픽셀 미해결
좌상단 0 기반 (58,33), upright/top, U×8=7.99973424, V×8=4.99456029, 경계 거리 약 0.00026576 texel. 예상 RGBA [222,110,131,255], 실제 [0,0,0,255], 해당 시선은 한 요소와만 교차. 합성 64색 원본에 실제 검정은 없음. CLIP/래스터 정밀도 관련 가설만 있고 원인 확정 아님. 경계 기준은 사후 진단이며 오차 허용으로 판정하지 않음. 원본 출력 수정 없음.

## 별도 CI
[독립 scalar triangle ray oracle #46388035412](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46388035412), 코드 commit 838a3154c34b8cf56b6024026ef28c61368c9840, 기록 당시 completed/failure. 실제 CI 성공 확인 전 완료 처리 금지. 로컬 두 수치 방식 검수와 별도. 새 렌더 없이 기존 artifact 읽기 전용.

P05-F PARTIAL_SYNTHETIC_ONLY. 투명/반투명/상태 조합 미시험. 다음: 동일 합성 모델 CLIP/EXTEND 경계 대조로 불일치 원인 분리 후 추가 fixture. P03-G 권리 및 장기 목적지 HOLD, P05-B strict HOLD, P06 미실행, 필수 관문 3/6, 11-B BLOCKED. main/기존 연구 DB/원본 및 잠금 범위 변경 없음.

[기계 판독 근거](PREFLIGHT_P05_ASSEMBLY_ORACLE_AUDIT.json).
