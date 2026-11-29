# VAN-001 P04-D3A 교정 규칙 회귀 및 heavy_core 렌더

[회귀 #46251704362](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46251704362) SUCCESS, job 141311170003, commit 3d5c584c30fa7a3bad68a438f240a3ed852e5a55; 고유 19,943 / 적용 73,610 / 공식 색상표 108, 공식 row SHA c133f03f59b27e507b6ec2c22ff03936a72c4a5eba5d30c0e5c5e2f2b23e4831 이전 동일. 추출 공용 슬롯 규칙 회귀 통과.

[렌더 #46253285125](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46253285125) SUCCESS, job 141316140332, commit 22897f545f7c20099ce7a99c0d549fcc0fa761fb. 공식 연결 6면, 실제 메시 UV 18/18 (원래 12, 중심 대체 6), 독립 원본 PNG 비교. 정상 ISO_NE 및 ISO_SW 각각 내부 3,822/3,822 RGBA, 투명 alpha 56,816/56,816, 경계 제외 4,898. 실제 UV 뒤집기 음성 3,523/3,822 차이. 원본/렌더 이미지 미보존, 로그·해시·메타데이터만, ZIP 직접 다운로드 없음.

기존 215,461 + 18 = 215,479/220,830 제한 표본 PASS; 5,351 HOLD(보간 2,946, tint 1,749, 퇴화 480, 중심 없음 176). 178 provider HOLD 별도 유지. runtime atlas/game bake/neighbor culling 미검증. P04 PARTIAL. 원본/연구 범위/계획/운영 DB 불변, main 미병합, 11-B 착수 금지. [근거 JSON](PREFLIGHT_P04_D3A_EVIDENCE.json). 후속 공식 generic ARGB 및 animation route 진단 실행 #46253396580, 별도 판정.
