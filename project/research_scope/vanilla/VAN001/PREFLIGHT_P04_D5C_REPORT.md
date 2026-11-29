# VAN-001 P04-D5C Tint 실제 색상 곱셈 제한 검증

[Actions #46258620579](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46258620579) SUCCESS, job 141332918215, commit d12bb55584e1f2d0dd202c366dc8576e690e3deb. D5 원본 mesh sample SHA 재생성 일치, 1,749 고유 sample ID 원장 대조. 38 원본 texture-frame, Pillow/PyPNG 독립 decode. EGL llvmpipe (LLVM 20.1.2, 256 bits), RGBA8 nearest. 공식 terrain의 texture×vertexColor 식을 격리 구현(전체 공식 shader 실행 아님).

| 범위 | 표본 | 실제 draw | 판정 |
|---|---:|---:|---|
| 공식 no-world fallback | 1395 | 1395 | PASS_BOUNDED_COLOR_PRODUCT |
| 상태 의존 (stem age 192, redstone 54×16) | 246 | 1056 | product PASS / provider HOLD |
| default 등록 부재 identity 후보 | 108 | 108 | product PASS / provider HOLD |
| 합계 | 1749 | 2559 | 2559/2559 독립 색상값 일치 |

Tint 생략 대조 차이 1080+216=1296 draw. 독립 nearest UNORM 참조 exact. 출력 SHA b6106fa71d7d0c2bafde4757f4ea0f5dd8851450288b6694538452bfa2c24a65. 원본 terrain SHA 1d34a3b87bde0a730af9ba2a13fef0f216f53c02a305e8f465933635d376882b. 실제 world/biome/lighting/fog/cutout/blending/atlas 미승인. state 계산식 전사 및 identity 후보를 실제 provider 검증으로 승격 금지.

기존 218,601+1,395=219,996/220,830 제한 표본 PASS, HOLD 834(상태 246, 미등록 의미 108, 퇴화 480), provider option 178 HOLD 별도. P04 PARTIAL 유지. [증거 JSON](PREFLIGHT_P04_D5C_EVIDENCE.json), ID 원장 4개 보존. artifact ZIP 직접 다운로드 없음. 원본/범위/계획/운영 DB 불변, main 미병합. 다음 P04 독립 관문 심사 및 명시 HOLD 지원 정책. 11-B 시작 금지.
