# VAN-001 11-A P04 1차 독립 검증 결과

[Actions #46219498272](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46219498272) SUCCESS, Job 141210853141, commit f51a6f80cacb888eb56224324235bf0e1171aef0. 계획/범위 변경 없음. 원본 직접 재읽기와 별도 구현 비교, 실제 연구 결과 승인 아님.

| 구분 | 실제 대조 결과 |
|---|---|
| 모델 provider/수량 | 2,390/2,390 일치; provider 2,304, 없음 86 |
| 선언 요소/면 | 1,134 / 4,039 (UV 명시 3,508, 암시 531) |
| 상태 옵션 digest | 7,592/7,592 일치 |
| 문법 상태 | 9,193/9,193 일치 |
| 상태-옵션 적용 ID·모델 | 19,440/19,440 일치 |
| PNG 독립 디코더 | 1,111/1,111 RGBA 전체 바이트 일치, 471,808 픽셀 |
| 프레임 | 1,651 후보 slice 일치, 1,687 재생 항목; 54 애니메이션 |
| 합성 UV/회전 | 기본 UV 6면, corner permutation 4, 단일축 quarter turn 12, 음성 대조 4 |

## 실제 지원 범위 조사
- 상태 변환 29종, UV-lock 13종/2665옵션, 비항등 UV-lock 12종/2556옵션. TV001의 기존 (180,0) 제한 구현 해당 변환은 290 옵션이지만 face 제한도 있으므로 전체 지원 수로 볼 수 없다.
- 요소 회전 선언 267개, rescale 97개, axis/angle/rescale 17종. 실제 변환 정확성 미검증. face rotation 0/90/180/270 = 3,794/151/39/55.
- 상속 적용 후보 면 23,090개에서 direct path present 21,584, alias missing 1,500, direct path missing 6. tint 선언 적용 379면(중복 가능). 템플릿/atlas/런타임 의미 미해결이므로 실제 게임 결함으로 단정 금지.
- Pillow 11.3.0, PyPNG 0.20220715.0; RGBA 원장 SHA a780f5adc90bbffdffbe919f2bb836c1e08c803db354ebee8e6b87820662c100. 두 독립 디코더 전체 바이트 일치이며 게임 보간/atlas 및 실제 재생 정확성은 미검증.

## 관문 판정
P04 PARTIAL. P01 PASS, P02/P03 PARTIAL, P05/P06 미착수 유지. 실제 element rescale, 모든 실제 x/y 조합과 UV-lock, face 순서와 texel/mesh 독립 기준, TV001 재실행은 아직 미완료. 합성 식 검산은 게임 기준으로 검증한 결과가 아니다. 다음 P04-B에서 해당 범위를 진행한다. 본 연구 11-B 착수 금지.

[기계 판독 증거](PREFLIGHT_P04_A_EVIDENCE.json), [메타데이터 artifact](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46219498272/artifacts/15292139795) (30일, ZIP 직접 검수 없음). 실제 원본/이미지 재배포, 운영 DB 변경 및 main 병합 없음.
