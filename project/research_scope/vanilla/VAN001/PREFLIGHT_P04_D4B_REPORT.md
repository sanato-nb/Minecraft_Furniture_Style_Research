# VAN-001 P04-D4B 공식 Tick·면 방향·정점 순서 직접 함수 검증

[Actions #46256199174](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46256199174) SUCCESS, job 141325243476, commit 6f441e302a4b64554230f60e68656cedc0212a6a. 공식 JAR 및 55 라이브러리 검증. 게임 main/bootstrap 없음. CPU-only AnimationState 생성, GPU resource null, 실제 tick() 직접 호출.

- 23 보간 텍스처, 7,634 cycle tick + 23 wrap = 7,657/7,657. 공식 render bytecode의 float32 진행률 양자화 식 전사와 독립 정수 기준 모두 일치. 실제 RenderPass 호출 아님.
- 고유 계산 기하 면 10,832, option face occurrence 73,610 전수 공식 calculateFacing 대조. 명확한 방향 70,014 일치, 근접 동률 3,436 후보 집합 일치(유일 방향 확정 아님), 퇴화 160 공식 null.
- 요소 회전 없는 비퇴화 68,577 면 occurrence 공식 recalculateWinding 호출 및 독립 canonical corner 순서/marker payload 대조; 26,171 재배열. 나머지 5,033은 해당 시험 대상 아님. 실제 atlas UV 또는 게임 완전 baked quad/neighbor culling 아님.
- D4A 고정 표본 218,425/220,830 제한 PASS, 2,405 HOLD (tint 1,749, 퇴화 480, no-center 176). 퇴화 null 확인을 자동 N/A로 승격하지 않음. 178 provider HOLD 별도. P04 PARTIAL, 11-B 금지.

공식 출력 SHA c45245f2e3bb16296cb6841469354a570a356833bdcf6620ad9df1f0c5104125. [근거 JSON](PREFLIGHT_P04_D4B_EVIDENCE.json), [D4A](PREFLIGHT_P04_D4A_REPORT.md). 아티팩트 ZIP 직접 다운로드 없음. 원본/범위/계획/운영 DB 불변, main 미병합. 다음 D5 block-specific tint 및 특수/퇴화/no-center/culling 명시 판정.
