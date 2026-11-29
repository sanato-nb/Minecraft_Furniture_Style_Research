# VAN-001 P04 float32 후속 진단 — 2026-11-29

시험 커밋 0596284f58b3a75c8cea9ccbdad86b5f16329a7e. 기존 범위/계획과 과거 판정 원장 불변.

## 실제 검증
- [D4A 공식 GLSL #46265810402](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46265810402): 23개 원본 애니메이션의 4,702 draw / 4,814,848 channel 전수 재검사. 기존 HOLD 3,279개에서 후보를 탐색한 후 전체 모집단을 다시 비교했다. float32 UNORM 입력(1/255 곱), progress k/1000, a+(b-a)*t, nearest-even RGBA8 후보가 4,814,848/4,814,848 일치. 별도 RGBA32F draw의 float bit도 전체 일치, 그 값을 동일 반올림한 RGBA8도 전체 일치. 정확 half-tie 전체 19,912채널, 기존 불일치 3,279 모두 재현; 이전 일치 채널에서 신규 불일치 0. 단순 정수 nearest-even만으로는 이전 불일치 3,231/3,279만 재현한다. llvmpipe LLVM 20.1.2, Mesa 25.2.8 환경 한정.
- [D4B 공식 함수 #46265810695](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46265810695): 공식 enum 순서 확인 및 독립 float32 법선/최대 양의 내적 선택, 동일 사전 계산 정점의 73,610/73,610 적용 면 일치(명확 70,014, 동률 3,436, null 160). 실제 공식 전체 정점 생성과 baked quad는 별도다.
- [P04 #46265810657](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46265810657) 미지원 HOLD 1,362 기록/해시 동일. [TV-001 #46265810553](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46265810553) 형상 25/25, 종료 회귀 14/14, 역사 PARTIAL 유지. 동일 시험 커밋 18/18 P04/TV001 workflow SUCCESS.

## 증거 및 판정
아티팩트 ZIP 15312665083, 15312331589 직접 다운로드, CRC, ZIP SHA256 metadata 및 내부 HOLD 원장 SHA256 재대조. 기존 색상/UV/방향 HOLD 원장 digest 불변. 본 진단은 후보가 고정 환경의 관측값을 정확히 재현함을 입증하나, 다른 GPU 또는 독립 공식 정점 생성에 대한 증명은 아니다. 별도 float framebuffer draw를 RGBA8 draw 내부 중간값이라고 단정하지 않는다. 기존 exact 정수 참조를 변경하지 않고 환경 한정 진단 PASS와 기존 잠금 exact HOLD를 병기한다. P04 전체 PARTIAL, 11-B 금지. P02/P03/P05/P06 기존 판정 유지. 운영 writer, world tint, 특수/퇴화 렌더, atlas/culling 미검증. 장기 권리 승인 보존 별도.

다음은 공식 정점 생성 함수 대조 및 고정 환경 oracle 인정 조건/실제 HOLD 전달을 검토한다. 새 범위 또는 분모 변경 금지.

[기계 판독 증거](PREFLIGHT_P04_FLOAT_DIAGNOSTIC_REVIEW.json).
