# P04-D1 특수 형식 및 보류 원본 조사

C1/C2 고정 옵션 7592, 면 73610, provider HOLD 178, missing 6, tint 583, metadata 1929, 퇴화 160의 정확한 원본 분류. 2390 모델 중 provider 없는 86도 별도 확인. blocks atlas JSON의 directory/single 선언만 해석(실제 packing/게임 texture manager 아님). 원본 PNG 1111 전수 RGBA 비교, 애니메이션 54종 source frame 전수 독립 crop 및 명시 frame/시간표 cycle 대조. runtime timing/interpolation, partial alpha/Tint 실제 계산, culling 및 no-center는 후속. HOLD의 원인 분류 자체를 렌더 PASS로 승격 금지. 원본/범위/계획/DB/main 불변. 경로·ID·해시·집계만 보존.
