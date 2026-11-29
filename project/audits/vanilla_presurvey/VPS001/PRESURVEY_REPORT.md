# VPS-001 — 바닐라 원본 사전 조사 결과 (8단계)

실제 실행 [Actions #46212654265](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46212654265), Job 141189592792, commit 811261634db97113b96e59ec58b4df7d46e59e4c. [파일별 목록·직접 참조 원장·전체 요약](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46212654265/artifacts/15290635568). 원본 JAR 또는 원본 자산 신규 커밋 없음.

## 버전 및 원본 신원
- 기존 후보 1.21.11: 역사 Git commit b2960c684f8e48ef3b413d408853cfd8a96d7746, 승인 기준 455cfafcc398f0c4dafb6f0616433e439a9695eb. 실제 파일 바이트 Git SHA와 두 tree 일치. 공식 Mojang manifest의 버전 metadata SHA1, client JAR SHA1/size 검증. JAR SHA256 1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd.
- Git assets/ 및 공식 JAR assets/ 각각 10,308개, 경로·SHA256 동일 10,308, 변경/한쪽 누락 0. 기존 카탈로그 4,768/4,768 일치, 이전 block core에서 원장 누락/초과 0. 외부 asset-index 객체나 JAR data/ 및 class 전체를 인증했다는 뜻은 아니다.
- 최신 안정 후보 26.3: 실제 공식 manifest 조회에서 확인, metadata SHA1/클라이언트 다운로드 SHA1·size 확인. 이 후보 JAR를 다운로드하거나 전수 조사하지 않았다. 어느 버전도 새 연구 대상으로 잠그지 않는다.

## 원본 전수 목록 (1.21.11 client JAR assets/)
| 유형 | 파일 수 |
|---|---:|
| blockstate | 1,168 |
| item_definition | 1,505 |
| mcmeta_block | 99 |
| mcmeta_entity | 16 |
| mcmeta_gui | 42 |
| mcmeta_misc | 7 |
| mcmeta_particle | 1 |
| model_block | 2,390 |
| model_item | 1,283 |
| other_atlases | 15 |
| other_equipment | 44 |
| other_font | 7 |
| other_gpu_warnlist.json | 1 |
| other_lang | 2 |
| other_namespace_or_root | 1 |
| other_particles | 104 |
| other_post_effect | 6 |
| other_regional_compliancies.json | 1 |
| other_shaders | 93 |
| other_texts | 4 |
| other_waypoint_style | 2 |
| png_block | 1,111 |
| png_colormap | 3 |
| png_effect | 1 |
| png_entity | 615 |
| png_environment | 14 |
| png_font | 5 |
| png_gui | 523 |
| png_item | 792 |
| png_map | 37 |
| png_misc | 13 |
| png_mob_effect | 40 |
| png_painting | 52 |
| png_particle | 254 |
| png_trims | 57 |
| 합계 | 10,308 |

형식 읽기 결과: JSON 객체 6511, PNG 헤더 3517, 색인만 280, parse error 0. 모델 직접 elements 선언 328(블록 327/아이템 1), 나머지 3,345개는 직접 elements 선언 없음(상속/특수/기타로 추가 분류 필요). 블록상태 variants 1,072, multipart 96. 아이템 정의의 minecraft:special 노드 107개는 파일 개수가 아니며 실제 특수 렌더 구현 미검증. 애니메이션 metadata도 실제 재생 미검증.

## 직접 참조 사전 조사
| 상태 | 건수 |
|---|---:|
| ALIAS_CONTEXT_REQUIRED | 4,281 |
| UNRESOLVED | 327 |
| PRESENT | 18,660 |
| BUILTIN_CONTEXT_REQUIRED | 1 |
| 합계 | 23,269 |

단순 경로 해석의 미해결 327건(고유 relation/target 66쌍), alias 4,281건, builtin 1건은 실제 누락이나 최종 실패가 아니다. 직접 parent 그래프에서 순환 0. 전체 상속/atlas/UV/상태 선택/특수 렌더 정확성은 본 연구/기술 검증 대상. 참조별 원장은 아티팩트에 있으며 영구 보존 완료를 뜻하지 않는다.

## 근거 및 인계
- inventory SHA256 75ed0bb95a51127aabd22610eb70c09ceb7becd8d97d02385041d1781a6a39f5, references SHA256 bfabeac5851beab296a7d502b0c02c7fc4356509be20bd4f21dfb1298202c123. Git/공식 JAR 양쪽 원장 지문 동일. 실제 로그·artifact 등록 확인, ZIP 자체 직접 재검사 없음.
- 1.21.11 후보의 JAR assets/ 사전 조사 완료. 최신 후보는 metadata만 확인. 구체 연구 버전은 미확정이며 26.3을 연구할 경우 실제 원본 조사 선행 필요.
- 추천: 기존 연구와 연속성 및 검증 가능한 공식 원본을 우선한다면 1.21.11 후보로 상세 범위 확정을 진행. 최신 버전을 우선한다면 26.3 원본 전수 사전 조사 및 비교를 먼저 수행. 사용자 결정 전에 임의 고정하지 않는다.
- DBD001 승인 범위 준수: 운영 DB/연구 결과/기존 원본 변경 없음. 범위·계획 고정 및 본 연구 수행 없음. 신규 자료는 메타데이터·코드·로그만 저장.

[실제 실행 요약 JSON](PRESURVEY_EVIDENCE.json).
