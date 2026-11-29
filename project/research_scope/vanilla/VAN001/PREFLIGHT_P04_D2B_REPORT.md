# VAN-001 P04-D2B 공식 텍스처 슬롯 및 색상표 실제 함수 대조

[Actions #46251508421](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46251508421) SUCCESS, job 141310546357, commit e73ed50c7abeb05f6db865c6d6856a5816781a0a. 공식 client SHA256 1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd, 개별 검증 라이브러리 55. Gson 원본 face deserializer, texture slot data parser/Resolver/lookup 직접 호출, leaf-first 독립 후보와 비교. 게임 main/bootstrap 미실행.

- 고유 binding 19,943/19,943, 면 적용 73,610/73,610 일치 및 존재하는 원본 PNG 경로 확보.
- C1/D1 대비 변경 6건 모두 heavy_core의 literal all -> minecraft:block/heavy_core. 원본 6면 직접 확인. `#` 없는 면 문자열도 slot 이름으로 조회하는 공식 동작 확인. 원본 수정 없이 후보 해석 규칙 교정. 이전 C1/C2 역사 코드 보존, 현재 수정 규칙을 van001_texture_slots.py로 추출 및 D2 검증기 연결(추출 후 회귀 실행은 별도).
- 6면의 18개 UV/텍셀 표본은 이번 binding 시험으로 자동 PASS 처리하지 않음.
- grass/foliage/dry_foliage 실제 원본 256×256 색상표, 공식 Java helper와 독립 Pillow index 계산 36×3=108/108. 실제 바이옴 선택, block-specific tint index→provider, 합성/렌더는 미검증. 기존 tint 1,749 표본 HOLD.
- 기존 178 provider option HOLD 유지. P04 PARTIAL; 11-B 시작 금지. 원본/범위/계획/운영 DB 불변, main 미병합. Artifact metadata 및 실제 로그 확인, ZIP 직접 다운로드 없음.

[기계 근거](PREFLIGHT_P04_D2B_EVIDENCE.json). 다음 수정 규칙 회귀 및 heavy_core UV/픽셀, 특수 형식 명시 HOLD, 최종 방향/culling 검증.
