# P02 고정 렌더 슬롯 및 실제 PNG 결과 writer 제한 검수

시험 commit d1afab7870998e40490c14d6daa3f2729d6863cc, [렌더 Actions #46353544407](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46353544407) 1/1 SUCCESS, [기존 회귀 #46353544280](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46353544280) 5/5 SUCCESS. 고정 범위·실행계획 blob 불변.

| 항목 | 수량 |
|---|---:|
| RENDER-0083 고정 슬롯 | 128 |
| 실제 PNG 생성 | 2 |
| 미생성: 범위 외 | 117 |
| 미생성: 기존 면 없는 HOLD | 9 |
| 정확성 HOLD / PASS | 128 / 0 |
| checkpoint | 8 |
| DB 논리 테이블 / 근거 실물 | 51 / 15 |

- 실제 acacia_planks MODEL ISO_NE/ISO_SW 고정 case 두 개, 256x256 RGBA8. Blender 4.0.2 EEVEE, 1 sample, build_hash Unknown. 카메라 scale 약 1.837117, 거리 약 7.348469, MC 방향 각각 (1,1,-1),(-1,1,1), 중심 원점. 계획 수식과 대조. 두 PNG 각각 불투명 33,736/투명 31,800/반투명 0 픽셀. 생성 성공은 정확성 PASS 아님.
- render_case, render_output 및 원본·PNG 근거 연결. 128개 case만 scope 잠금 전 등록. analysis_task_id는 격리 render attempt에 대한 시험용 연결(실제 선행 분석 task 통합 아님), log_evidence_id는 checkpoint payload. 실제 Blender 전체 로그는 Actions에서 확인. DB schema 변경 없음.
- 잠금 case, 출력 row, PNG bytes 변조 거부 3/3 및 기존 rollback/replay/cap/gap/collision 성공. 원본 pin과 PNG RGBA 이중 디코딩 CI 확인.
- ZIP 15347491158 실제 다운로드 후 CRC, ZIP/DB/manifest SHA256, SQLite integrity ok/FK 0, 51개 논리 테이블 및 근거 15개 해시/크기/UNKNOWN 일치. 기존 계획 ZIP 15290849959의 RENDER-0083 후보 128개와 SQL identity 비교, 생성 PNG 2개 실제 Pillow 디코딩 및 RGBA SHA256/alpha 분포/경계 재계산. 독립 최종 silhouette/texel 정확성 검증 아님. 다른 5개 회귀 Job은 CI 성공 상태 확인.
- 고유 시험 범위 10배치·896단위(기존 9배치·768 + RENDER-0083 128). 실제 PNG 생성 2/15,284만 이 시험에서 수행. 128개 정확성 HOLD 유지. 권리 UNKNOWN, 임시 아티팩트 30일. apt Blender 전체 환경 pin 및 장치 검증 미완료, P05 승인 금지.

P02/P03 PARTIAL, P01/P04 PASS 사전검증, P05/P06 NOT_EXECUTED, 11-B BLOCKED. 원본/운영 DB/main/잠금 원장 변경 없음. 다음: 의미·디자인·제작 기법 writer 및 P02 통합 검수.

[기계 판독 근거](PREFLIGHT_P02_RENDER_WRITER_AUDIT.json).
