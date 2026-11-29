# VAN-001 P04-C2 실제 렌더 RGBA 기준 시험

[Actions #46229515378](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46229515378) SUCCESS, job 141241961436, commit 3fc7170d1bfa0b1c7b1e862025a1852aaeb2432f. Blender 4.0.2, 128×128 정사영 scale 2, acacia_planks 원본 up face, unlit nearest, Standard sRGB. 원본 SHA256 3f84918024e190f2767e03631d8c35b31fa5cd9235d7b114738224297dca6797. 별도 PyPNG 독립 원본 decode 및 화면 좌표식, 렌더 결과를 기대값으로 재사용하지 않음.

| 항목 | 정상 | 실제 UV 뒤집기 음성 |
|---|---:|---:|
| 비교 내부 RGBA 픽셀 | 1,024 | 1,024 |
| 내부 불일치 | 0 | 832 |
| 외부 alpha 비교 | 12,028 | 12,028 |
| 외부 alpha 불일치 | 0 | 0 |
| 제외 픽셀 | 3,332 | 3,332 |

정상 PASS_BOUNDED_RENDER. 제외는 texel/기하 경계 1px 이내, 외부는 alpha만 검증. 1개 원본 불투명 면의 직접 참조 렌더 및 실제 음성 1개로 제한; 전체 모델/회전/ISO 카메라/atlas/tint/animation/occlusion 미검증. 원본/렌더 PNG 아티팩트 미포함, 해시와 [근거 JSON](PREFLIGHT_P04_C2_RENDER_EVIDENCE.json), 집계만 보존. ZIP 직접 다운로드 없음. 기존 C2 보고서의 진행 중 fixture 상태는 본 후속 기록으로 갱신, 역사 보고서 보존. P04 PARTIAL, P05 미완료, 11-B 시작 금지. 원본/범위/계획/운영 DB 불변, main 미병합.
