# VAN-001 P04-D1 특수 모델 및 보류 원본 감사

[Actions #46250692523](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46250692523) SUCCESS, job 141308019337, 실행 commit 37c1bf93d1f3a87b132856a745411269d1dcd152. 고정 원본 tree 10,308 및 C2 pin 확인. 7,592 옵션/73,610 면 후보 분모 재현.

## 모델/참조
- 178/178 provider HOLD 옵션의 원본 chain·terminal 확보. 84개 고유 모델, 86개 core model-only HOLD. 전부 elements가 없는 root에서 종료, parent cycle/누락 아님. 실제 게임 표시 또는 invisible N/A 승인 아님.
- missing texture 6건은 heavy_core의 여섯 면에서 모두 literal `all`. 모델은 textures.all=block/heavy_core 선언하지만 직접 리소스 및 blocks atlas 선언상 literal all 부재. 공식 parser 의미 확인까지 HOLD, `#all` 임의 교체 금지. 원본 blob d1f5161eb81f86cd901e1bfee8e07ca3924cb2bf.
- blocks atlas 원본 blob 541ce56ad0b09f258963dd2bf3e3cb6e786d2d79: 선언 sprite 1120, 직접 PNG 면 연결 73604 일치, 미해결 6건 그대로. runtime packing 아님.
- Tint 583 면(33 state 파일, 41 그룹): index 0=327, index 1=256. 퇴화 160 면 재현. PNG alpha: core opaque 652, binary 399, partial 60; face 적용은 opaque 55,169, binary 17,542, partial 893(미해결 6 제외).

## 메타데이터 및 애니메이션
- metadata HOLD 1,929 면(82 PNG): 정적 metadata 338, 애니메이션 보간 없음 609, 보간 선언 982. 각각 표본 1,014 / 1,827 / 2,946. 원래 5,787 보류 표본의 원인 세분화, PASS 승격 아님.
- core PNG 1,111 두 decoder 일치. animation 54개, source frame 594, playback entry 630, cycle tick 8,548, frame pixel 188,928, 보간 선언 23개, 명시 frame 순서 5개. Pillow crop vs PyPNG 원본 row slice 정확히 일치, metadata 기반 tick 확장/구간 검색 동일. 실제 게임 runtime 및 interpolation은 미검증.
- 애니메이션 PNG alpha class: opaque 28, binary 22, partial 4. 반투명 합성 별도 HOLD.

## 보존 및 판정
[증거 JSON](PREFLIGHT_P04_D1_EVIDENCE.json), [provider 옵션 원장](PREFLIGHT_P04_D1_PROVIDER_HOLDS.jsonl), [model 원장](PREFLIGHT_P04_D1_MODEL_HOLDS.jsonl), [tint 그룹](PREFLIGHT_P04_D1_TINT_GROUPS.jsonl), [metadata 그룹](PREFLIGHT_P04_D1_METADATA_GROUPS.jsonl), [animation 원장](PREFLIGHT_P04_D1_ANIMATION.jsonl). 실제 로그의 178/86/41/82/54개 행 보존. 나머지 세부 원장(퇴화 그룹 등)은 [artifact](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46250692523/artifacts/15305294594), ZIP 직접 다운로드 없음. 원본/PNG 재배포 없음. 집계와 해시는 Actions 기록 기반.

P04 전체 PARTIAL, 기존 8,210 표본 HOLD와 178 option HOLD 유지. D1 원인 감사만 PASS_BOUNDED. D2 정적 metadata/비보간 프레임 snapshot 실제 표본 재검증, heavy_core 공식 참조 해석, tint/특수 모델/culling 제한 검증. 원본/범위/계획/DB 불변, main 미병합, 11-B 착수 금지.
