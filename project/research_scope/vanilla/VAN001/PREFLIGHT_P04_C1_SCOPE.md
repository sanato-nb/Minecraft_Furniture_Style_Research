# P04-C1 결합 변환 및 정적 texel 사전 검증

기존 7592 option/73610 face 후보 분모와 29 상태 조합 유지. 고정 공식 B1/B3 수치·원본 바이트로 독립 기대값 산출, provider×state 조합 실제 Blender mesh 중복 제거, 각 option occurrence별 결과 집계. 요소→상태 회전 및 UV-lock, 선언 cullface 방향 및 비퇴화 winding 비교. 순서 반전/lock 제거 대조. 직접 참조 정적 PNG에 대해 mesh UV의 삼각형 내부 3점과 독립 UV, 두 디코더 texel index/RGBA 비교. atlas·tint·메타데이터/애니메이션·경계·퇴화·미해결 명시 HOLD. 실제 render PNG 비교, 최종 게임 baked reorder 및 neighbor culling, 19440 상태 적용/assembly 전체는 별도 미검증. 샘플 원장은 임시 Job에만 두고 집계·해시만 저장. 원본/범위/계획/운영 DB 불변, 본 연구 착수 금지.
