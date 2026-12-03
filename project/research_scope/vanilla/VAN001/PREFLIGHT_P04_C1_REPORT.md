# VAN-001 P04-C1 결합 변환 및 정적 텍셀 사전검증 결과

[Actions #46228088225](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46228088225) SUCCESS, Job 141237542339, 실행 commit a9e89913cbabbf6c52e5379833d562696fe8e014. 공식 B1/B3 참조와 계획 pin 확인, 원본 Git blob/size 검증. Blender 4.0.2, Pillow 11.3.0, PyPNG 0.20220715.0. 기존 원본/계획/범위/운영 DB 불변, main 미병합.

## 결합 기하
- 옵션 7,592 중 7,414 bounded geometry PASS, provider 미확인 178 HOLD. 실제 provider×state mesh 928개 재사용. 후보 면 73,610 / 294,440 루프, 최대 오차 6.705522537231445e-8.
- 회전 요소 적용 면 5,033, rescale 적용 면 1,346, 요소·비항등 상태 회전 동시 면 1,766 (224 옵션, 11 그룹). 실제 비항등 상태+요소 회전+UV-lock 동시 적용 면 0 (해당 후보 원본에서 없음, 검증 완료로 간주하지 않음).
- 비퇴화 winding 73,450, 퇴화 160 별도 보류; 선언 cullface 방향 39,254 비교. 최종 baked 순서/이웃 블록 가림 미검증.
- 잘못된 순서 4,340 루프, UV-lock 제거 72,968 루프 차이 (예상값 대조, 실제 오류 주입 렌더 아님).

## 정적 텍셀
3점×73,610=220,830 후보, 953개 참조 PNG의 실제 두 디코더. 147,827 정적 texel index/RGBA 일치, 73,003 HOLD: 경계 64,969, 메타/애니메이션 5,787, tint 1,749, 퇴화 480, 경로/atlas 18. 수직 뒤집기 시 색상 차이 109,779. 공유 texture binding의 독립 확인은 남음. 실제 화면 렌더 RGBA 및 전체 texel-center 전수 검증 아님.

기하 원장 SHA b4d23954a0a5d13062f9476be0c15db9b45e2eb99bf7f49f979e6e723e505da8, 샘플 원장 SHA 3200bb4bbca5c98533981bccc4fc94d74290040d7264a62efb11960d8c6f9273, texel 결과 SHA 3a15aaaeb3762603c2516430626f1f97ade393afd255948338f15f9132ea560e. 집계·해시만 [artifact](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46228088225/artifacts/15296576673) 및 [JSON 증거](PREFLIGHT_P04_C1_EVIDENCE.json)에 보존, ZIP 직접 다운로드 없음. P04 PARTIAL 유지. 다음 합성 결합 UV-lock, 경계 회피 표본 및 독립 texture binding, 실제 렌더 픽셀 참조. 본 연구 11-B 시작 금지.
