# VAN-001 P04-C3 전체 모델 제한 렌더 검증

[Actions #46250039663](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46250039663) SUCCESS, job 141305988826, 실행 commit 39896160a9d7e2adcd4dde97c2906ce727d1aefc. 원본 고정 Git blob 및 공식 B1/B3 참조 기반, Blender 256×256 ISO_NE 후보 카메라, unlit nearest, RGBA8. 독립 화면 투영/깊이/원본 PyPNG 프레임 참조. 정상 5개 및 실제 UV-lock 제거 음성 1개.

| 사례 | 내부 RGBA | 외부/투명 alpha | 제외 | 내부 불일치 | 판정 |
|---|---:|---:|---:|---:|---|
| lever | 2203 | 60001 | 3332 | 0 | PASS_BOUNDED |
| stairs | 11855 | 38204 | 15477 | 0 | PASS_BOUNDED |
| flower | 1476 | 55156 | 8904 | 0 | PASS_BOUNDED |
| lantern_first | 15412 | 31112 | 19012 | 0 | PASS_BOUNDED |
| lantern_second | 15412 | 31112 | 19012 | 0 | PASS_BOUNDED |
| stairs_negative | 11855 | 38204 | 15477 | 10014 | NEGATIVE_DETECTED |

정상 총 46358 내부 RGBA, 215585 투명 alpha 일치, 65737 경계 제외, 깊이 동률 0. 민들레 면 내부 투명 10496 픽셀. 바다 랜턴 실제 프레임 0,1 해시 상이. 계단 음성 10014/11855 내부 차이. 투명 RGB는 비교하지 않음.

제한: 4개 원본 모델/5 정상/1 음성, ISO_NE 한 방향. 민들레 앞면 1개(다른 평면은 edge-on), binary alpha만. 프레임 스냅샷이지 실제 시간 재생·보간 아님. runtime atlas/tint/특수 모델, 최종 baked 순서/인접 culling 및 전체 15,284 슬롯 미검증. 기대값은 원본 별도 재읽기+공식 부분 행렬, 전체 게임 bake 아님. 원본/렌더 PNG 재배포 없음, 해시·집계 보존, artifact ZIP 직접 다운로드 없음. P04 PARTIAL 및 P05 미승인 유지, 11-B 착수 금지.

[기계 판독 근거](PREFLIGHT_P04_C3_EVIDENCE.json). 다음 미해결 원본/atlas/tint 및 특수 형식 분류·지원 검증.
