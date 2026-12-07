# MC-ENC-04A — 기존 연구 자료 인벤토리 및 전수 원본 대조

2026-12-07 · 파일 인벤토리 완료, 상세 원장 연결 PARTIAL. Git tree `6dcb863db616db05786122479224e8abc9f9d825` non-truncated, 32655 entries, 31653 blobs, research 2911 files. [연구 파일 원장](research_file_inventory.csv)에는 전 연구 경로/sha/크기/후보 장/파일 유형/본문 조회 여부를 기록했다. 이름 기반 분류는 후보이며 내용 검증이나 권리 판정이 아니다. 기타 root 자료 분모는 inventory.json에 별도. 원본 자산 28,163개 중 4,768개 고정 범위(4,669 + 99); 나머지 23,395개는 현재 1-2 고정 범위 밖으로 분리, 삭제/신규 연구 없음.

## 실제 확인 결과

- 1-2 최종 원본 CSV 4,669행/고유 경로 4,669개를 현재 Git tree path/blob/bytes와 대조: 불일치 0. 모델 2,390, 상태 1,168, PNG 1,111. 원본 bytes를 재해시한 것은 아님. 별도 .mcmeta 원장 99행 열람.
- 12개 주요 CSV 원문 전체의 키/행수/열수 확인 결과 모두 지정 분모와 일치. 같은 대상의 여러 원장 중복이 있으므로 합산을 지식 수로 쓰지 않음.

| 단계 | 원장 | 실제 행 | 키 | 장 |
|---|---|---:|---|---|
| 1-1 | [TEXTURE_150_SCOPE_LEDGER.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_textures/integrations/v42_INT-1-1-11steps_150_SOURCE_COMPLETE/TEXTURE_150_SCOPE_LEDGER.csv) | 150 | item_id | 04, 02, 06 |
| 1-2 | [G_FINAL_SOURCE_SHA_4669.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_models/phase_1-2-G/final/G_FINAL_SOURCE_SHA_4669.csv) | 4669 | path | 02, 04, 10 |
| 1-2 | [G_FINAL_MCMETA_99.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_models/phase_1-2-G/final/G_FINAL_MCMETA_99.csv) | 99 | mcmeta_path | 04, 06, 10 |
| 1-2 | [B_SCOPE_2390_STATUS.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_models/phase_1-2-B/entry10/B_SCOPE_2390_STATUS.csv) | 2390 | full_source_path | 02, 05, 11 |
| 1-2 | [D_FIXED_SCOPE_1168.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_models/phase_1-2-D/D_FIXED_SCOPE_1168.csv) | 1168 | source_path | 02, 10 |
| 1-2 | [E_FIXED_SCOPE_86.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/vanilla_models/phase_1-2-E/E_FIXED_SCOPE_86.csv) | 86 | model_path | 02, 10, 11 |
| 1-3 | [1-3_TEXTURE_UV_HANDOFF.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-3/F/1-3_TEXTURE_UV_HANDOFF.csv) | 2256 | texture_id | 03, 04, 06, 11 |
| 1-5 | [CASES.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-5/B/CASES.csv) | 62 | case | 02, 03, 05, 06, 07 |
| 1-5 | [CROSS_CATEGORY_FINDINGS.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv) | 21 | finding_id | 07, 08, 09, 11 |
| 1-5 | [PHASE2_HANDOFF.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-5/E/PHASE2_HANDOFF.csv) | 21 | finding_id | 07, 08, 09, 11 |
| 1-5 | [RUNTIME_VERIFICATION.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-5/runtime_followup/RUNTIME_VERIFICATION.csv) | 10 | test_id | 10, 11 |
| 1-5 | [R10_TEXTURE_DISPLAY.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/6dcb863db616db05786122479224e8abc9f9d825/research/furniture_mods/phase_1-5/runtime_followup/R10_TEXTURE_DISPLAY.csv) | 77 | texture_id | 04, 06, 10 |

추가 5개 원문: B 기하 2,360행, C UV 7,622행, F 마지막 Entry 모델/시각 각 378행, 1-4 인계 52행. 앞의 4개는 본문 줄수 기준이며 행 키 전수검증은 아님. C/F 마지막 Entry를 전체 범위로 착각 금지. 압축 DB 3개는 기존 schema 및 역사 audit를 읽었지만 이번에 DB 본체를 열지 않았다.

## 기존 연구 기준과 연결

| 단계 | 실제 기준 | 백과 장 |
|---|---|---|
| 1-1 | 150 표본 / 11 연구 그룹 | 04 중심, 02/06/08/11 |
| 1-2 | 2,390 모델 / 1,168 상태 파일 / 1,111 PNG / 99 sidecar, 23,090면 / 9,193 정적 상태 / 19,440 옵션 적용 | 02 중심, 01/04~11 |
| 1-3 | 16,572 고정 모델 (F DB model 전체 16,579, 추가 provider 포함) / 1,158 상태 파일 / 1,911 원형 요소 / 9,760 원형면 / 592,312 적용면 | 03 중심, 01/05/07~11 |
| 1-4 | 2,256 텍스처 ID/버전, 592,312면 중 585,969 자체 화소 근거, 6,343 미지원 | 06 중심, 03/04/08~11 |
| 1-5 | 62 구성, 74 적용, 390 요소, 1,844면, 21 판정, 10 런타임 검사, 77 표시 | 07 중심, 02~11 |

기존 연구의 PASS와 새 백과사전 이관 상태는 분리. 1-3과 1-4 면 수, 1-5 C/E 판정은 같은 모집단; 다시 세지 않는다. 원본 상태/엔진/월드, 역사 판정/후속 제한 보완 별도. 기존 파일/원본/정본/STATUS 변경 없음. 비공개 저장소는 별도 권리 경계에서 목록과 역사 보고를 검토했고 내용 및 상세 목록을 공개 저장소에 복제하지 않음. VAN 신규 생산 미승인. 실제 이미지 본체 미열람.

## 다음

04B는 위 원장에서 실제 이관에 필요한 나머지 주요 원장과 압축 DB의 키/필드 연결 및 현재 pilot 커버리지 확인에 집중한다. 모든 과거 중간 버전을 다시 읽거나 원본을 재연구할 필요 없다. 기존 증거를 재사용하고 접근·권리 제한은 분리한다. 05 구조 정비 이전에 이관 분모/출처를 결정한다. 전체 지식 통합률 아직 UNKNOWN. 이번 파일 목록 및 행 확인은 이관 승인이 아니다.
