# P02-B01 PNG·애니메이션 프레임 및 선언 재생순서 writer 실제 검증

시험 커밋 0a71730fc4cc7738e93669e95f8c6ca7fb9a0ec8, [Actions #46350927596](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46350927596) baseline/geometry/state/texture 4/4 SUCCESS. 범위 및 계획 blob 불변. TEXTURE-0001/0009/0013 각 64단위, 192개 고정 probe. 앞의 5배치 512개와 중복을 제외한 현재 고유 시험 범위 7배치·640단위. 본 연구 큐는 전진하지 않음.

## 텍스처 제한 시험

| 항목 | 실제 저장 및 검증 |
|---|---:|
| PNG / sidecar | 178 / 14 |
| 정적 / 애니메이션 PNG | 172 / 6 |
| 애니메이션 없는 metadata | 8 |
| source frame / playback entry | 255 / 291 |
| 반복 항목 / 보간 선언 PNG | 36 / 1 |
| 전체 pixel | 79,872 |
| 불투명 / 완전 투명 / 부분 투명 pixel | 59,187 / 19,341 / 1,344 |
| measurement / measurement_evidence | 817 / 817 |
| research_object / object_evidence | 447 / 447 |
| reference_edge | 28 |
| checkpoint (최대16) | 12 |

- Pillow/PyPNG 전체 RGBA 동일 및 원본 프레임 crop/row slice 대조. PNG_DECODE/PNG_FRAME_CENSUS 356개 기존 P04 actual/expected SHA256 재현. 선택 애니메이션 6개에 대해 D1 원장 해시·재생 정보 실제 CI 대조, 다운로드 SQL에서 재구성한 frame/schedule digest를 GitHub D1 원장과 별도 재대조 6/6 일치.
- 기존 schema 51개를 재사용. 별도 playback 테이블 추가 없이 measurement.value_json에 frame ID/index·순서·duration·start/end tick을 저장. Sidecar는 별도 원본 단위와 PNG 참조만 저장하여 중복 frame 없음. Static schedule tick은 null(미정의).
- lava_still 20 frame / 38 entries / 76 ticks. prismarine 4 frame / 22 entries / 6600 ticks, interpolate 선언 true. kelp 20/20/40, kelp_plant 20/20/40, lantern 3/3/24, lava_flow 16/16/48. 선택 6개 전체 애니메이션 주기 합계 6828 ticks(서로 다른 파일의 합계이며 게임 소요시간 아님).
- 192 unit: PASS 177 / HOLD 15, P04 typed 3959 (PASS 3936 / HOLD 23). Sidecar 14개 원래 직접 원장 미존재 HOLD 및 prismarine SHADER_DRAW 23 HOLD 보존. 선언/원본 검증 결과를 실제 runtime 보간 정확성으로 승격하지 않음.
- width, frame RGBA hash, schedule, alpha, sidecar edge 변조 차단 5/5. 기존 cap/rollback/replay/gap/collision 3배치 각각 통과.
- ZIP 15346890043/15346381320/15345853971/15346725504 직접 다운로드 및 CRC, ZIP/DB/manifest SHA256, 각각 51테이블 논리 지문·schema 재구성, FK 0/integrity ok, 실물 근거 33+9+9+17=68, checkpoint 48개 payload 일대일 대조. 총 768개 결과는 서로 다른 DB의 중복 시험 포함. Texture SQL 178개 PNG, 255 프레임 및 291 재생 항목/시간 재계산; 14 sidecar 대응과 원본 locator 확인. 원본 PNG 이중 디코딩은 CI에서 수행, 로컬 readback 자체는 원본 픽셀 재디코딩 아님.
- 원본 .mcmeta acacia_leaves, kelp, lantern, lava_still, prismarine 5개를 고정 source Git에서 직접 읽어 SQL의 선언 값과 대조. 실제 개별 frame duration override는 선택 6개에서 0건; parser의 별도 override 실물 시험 미수행. 렌더/atlas/실제 게임 재생 및 디자인 의미 미승인.

P02/P03 PARTIAL, P01/P04 PASS(사전검증), P05/P06 NOT_EXECUTED, 11-B BLOCKED. 원본·운영 DB·main 불변, 권리 UNKNOWN, 30일 임시 artifact. 다음 작업: 블록상태 전체 조합·참조 관계 전용 writer.

[기계 판독 증거](PREFLIGHT_P02_TEXTURE_FRAME_AUDIT.json).
