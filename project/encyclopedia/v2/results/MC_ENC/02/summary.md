# MC-ENC-02 — Minecraft 백과사전 목차 및 분류 구조

2026-12-07 · 작업용 확정안 작성 완료 (논리 설계만). 기존 시험용 정본과 원본/연구 자료를 보존한다. 사용자 요청에 따른 Minecraft 독립 범위: 바닐라·가구 모드 연구 사실과 근거 있는 범용 제작 지식. 좀보이드 및 개별 재현 결과는 별도 제작 자료. 이관 실행 승인 아님.

## 전체 목차

| 번호 | 분야 | 하위 항목 | 기존 C03 |
|---|---|---|---|
| 01 | 기본 환경 | 게임·모드·로더 및 릴리스 · 좌표계·단위·방향 · 모델·리소스 형식 · 부모·자식 및 참조 해석 · 편집·출력 환경 · 출처·권리·버전 적용 범위 | 01 |
| 02 | 바닐라 도감 | 블록·등록 ID별 항목 · 모델 자산·부모 템플릿 · 블록 변형·상태와 모델 연결 · 재질/텍스처·UV 참조 · 아이템·특수 표시 자산 · 기본·판재·연결·얇은·생활·장식·기타 유형 색인 | 03 |
| 03 | 가구 모드 도감 | Another Furniture · Handcrafted · Macaw’s Furniture · 모드별 버전·로더·릴리스 · 가구/모델/상태/변형·기능 연결 · 신규 모드 및 미분류 자산 | 04 |
| 04 | 재질·텍스처 백과 | 목재·원목 및 목재 구조부품 · 석재·벽돌 · 금속·금속부품 · 직물·양털 · 유리 · 도기·유광도기 · 콘크리트·색면 · 복합·기능면 · 토양·지면 · 잎·식생 · 신규/미분류 재질 | 07(material/texture) |
| 05 | 형상·부품 구조 백과 | 기본 형상·좌표·두께 · 다리·기둥 · 좌판·상판 · 등받이·팔걸이 · 지지대·프레임 · 문짝·서랍·손잡이 · 방석·쿠션 · 장식·기능 부품 · 접합·조립·회전 관계 · 크기·상대 비율 및 신규 부품 | 06 |
| 06 | UV·텍스처 매핑 백과 | UV 좌표계·실제 프레임 환산 · 명시·기본 UV·부모 상속 · 면 방향·회전·반전 · 축별 텍셀 밀도·양자화 · 패턴 방향·위상·연속성 · 슬롯·atlas·missingno · 영두께·영면적·투명 영역 구분 · 애니메이션 프레임의 매핑 · uvlock 선언과 실제 결과 | 07(UV/texture-guide) |
| 07 | 가구 유형별 비교 백과 | 의자·스툴 · 소형 테이블 · 식탁·대형 테이블 · 수납장 · 책장·선반 · 소파·벤치 · 침대 · 주방 설비 · 조명·장식 · 신규/미분류 유형 | 05 |
| 08 | Minecraft 디자인·스타일 백과 | 바닐라 디자인 관측 · 모드별 디자인 관측 · 실루엣·비율 · 형상 단순화·디테일 · 기하와 텍스처의 역할 분담 · 픽셀·색상 규모 · 공통 특성과 모드별 차이 · 근거 있는 스타일 선택과 제한 | 02 |
| 09 | 제작 기법 백과 | 직육면체·판재·영두께 표현 · 회전·분절 형상 · 재질/텍스처 교체 · 형상 유지 위치 이동 · 조건부 조립·연결형 구조 · 표면/기하 역할 분담 · 특수 표현·렌더링 방식 · 신규 발견 기법 | 08 |
| 10 | 게임 적용 백과 | 블록상태·variants·multipart · 설치·방향·기준점·점유 · 시각 bounds·선택·충돌 · 착석·수납·개폐 등 기능 · 다중 블록·이웃 연결 · 광량·발광·틴트·가림 · 일반/특수 렌더·애니메이션 · 아이템·GUI·파티클 · 정적 선언·엔진·실월드 관측 구분 | 09 |
| 11 | 연구 비교·반례 및 한계 | 공통·모드별·제한 판정 · 특수 렌더·구조·UV 예외 · 실측과 추론 구분 · 정적 분석과 게임 관측 차이 · 검증 조건·시각 증거·성능 · 개정·근거 충돌·미확인 | 10+11 |
| 12 | 검색·연결 색인 | 블록·모델·상태 ID · 게임·모드·릴리스·버전 · 가구 유형·부품·재질 · UV·기법·기능 · 비교·반례·미확인 · 별칭·정확한 출처·시각 증거 | 12 |

표시 번호 변경은 stable ID 변경을 의미하지 않는다. 기존 C03와 R08을 그대로 보존하고 새 분류는 후속 개정에 적용한다. 하위 목차는 수용 공간으로서 실제 연구 완료 또는 신규 기법 검증을 의미하지 않는다.

## 5개 연구 단계와 대조

| 단계 | 주요 저장 분야 | 연관 분야 | 실제 연구 분모/범위 |
|---|---|---|---|
| 1-1 | 04 | 02, 06, 08, 11 | fixed_texture_samples 150 / material_research_groups 11 |
| 1-2 | 02 | 01, 04, 05, 06, 07, 08, 09, 10, 11 | model_assets 2,390 / blockstate_assets 1,168 / png_assets 1,111 / mcmeta_sidecar 99 / applied_faces 23,090 / static_states 9,193 / model_applications 19,440 / special_scope 86 |
| 1-3 | 03 | 01, 05, 07, 08, 09, 10, 11 | model_assets 16,572 / blockstate_assets 1,158 / source_elements 1,911 / source_faces 9,760 / applied_elements 105,383 / applied_faces 592,312 / missing_parent_paths 48 |
| 1-4 | 06 | 03, 04, 08, 09, 10, 11 | texture_id_release 2,256 / applied_faces 592,312 / pixel_evidence_faces 585,969 / unbound_faces 6,202 / missing_png_faces 139 / outside_uv_faces 2 |
| 1-5 | 07 | 02, 03, 04, 05, 06, 08, 09, 10, 11 | vanilla_comparisons 15 / mod_states 47 / total_configurations 62 / furniture_types 9 / findings 21 / vanilla_mod_common 6 / multi_mod_common 3 / mod_specific 5 / counterexample_or_unknown 7 / runtime_checks 10 / display_texture_cases 77 |

분모를 서로 합산하지 않는다. 예: 1-3과 1-4의 592,312면은 동일 모델 적용 면에 대한 구조 및 UV 근거이고, 2,390 모델은 2,390 등록 블록 또는 페이지가 아니다. 기존 연구 5개 단계가 수용되는 구조임을 보고서 수준에서 확인한 것일 뿐 전수 레코드 이관은 아니다.

## 분야별 소유권

- **01 기본 환경** — 환경과 자산 식별/참조 규칙. 개별 모델의 기하, 면, 상태는 도감에서 참조. Blockbench 자체 사용 지식은 근거 확보 범위만.
- **02 바닐라 도감** — 등록 블록과 원본 모델 자산, 변형/상태를 독립 식별. 전체 2,390 모델이 2,390 블록/페이지라는 뜻 아님. 미선택 템플릿, 특수 및 미분류 자산도 보존.
- **03 가구 모드 도감** — 모드→릴리스→등록 가구/블록, 개별 모델 자산 별도 ID. 동일 SHA는 재사용 증거이지 다른 버전/모드의 정체 병합 근거 아님. 아이템 및 코드/등록 증거 참조 보존.
- **04 재질·텍스처 백과** — 재질별 실측, PNG/frame, 팔레트·무늬·명암·alpha·애니메이션 원본 특성. 목재 두 연구 집단 18/31은 출처 구분 보존, 주제만 통합. UV 적용 계산은 06.
- **05 형상·부품 구조 백과** — 부품의 기하/역할/연결과 관측·추론 구분. 실제 요소 좌표는 모델 자산에 한 번 저장; 역할/접합 개념은 여기. 보편 치수는 근거 없으면 UNKNOWN.
- **06 UV·텍스처 매핑 백과** — 면에 적용된 텍스처/UV의 관계와 계산. 원본 PNG 속성은 04, 블록상태 회전·게임 관측은 10, 실제 face는 모델별 기록에 연결.
- **07 가구 유형별 비교 백과** — 기존 9유형에서 출발, 특정 유형의 비교·공통점·차이·반례. 새 분류는 발견 시 추가; 개별 가구 도감 데이터 복제 금지.
- **08 Minecraft 디자인·스타일 백과** — 관측된 Minecraft 디자인과 범용 해석; 미관/사용자 선호를 실측 사실로 취급 금지. 특정 타 게임 원본 재현/대상 요구 없음.
- **09 제작 기법 백과** — 기법별 원리, 절차, 실제 Minecraft 근거, 적용 조건, 반례 및 대안. 예시 항목은 수용 슬롯이며 모든 기법의 검증 완료를 뜻하지 않음.
- **10 게임 적용 백과** — 버전/로더/상태/문맥 고정한 실제 게임 결과 및 정적 선언. 선언을 동작 확정으로 바꾸지 않음.
- **11 연구 비교·반례 및 한계** — 기존 Minecraft 연구의 구체적 반례, 범위, 테스트 기록과 비교 색인. 성공/실패 사례와 품질 검증의 유효한 연구 근거는 보존. 감사 도구/로그 전체를 독립 제작 지식으로 취급하지 않음.
- **12 검색·연결 색인** — 정본에서 파생되는 읽기 경로; 실제 지식 소유하지 않음. 검색 실패/잘못된 locator는 05단계에서 수정. 기존 별칭은 Minecraft 연구 주제만 검토 재사용.

## 결정 및 변경점

- **범위** — Minecraft 바닐라 및 가구 모드의 연구 사실과 이 사실에서 도출된 일반 제작 지식만 본문. 다른 게임 원본·개별 재현 목표·시험 결과·사용자 제작 피드백은 외부 제작 자료에 보존. 현재 작업에서 PZ DB나 외부 저장소 변경하지 않음.
- **기존 목차** — 대분류 12개 유지하되 표준 도감 우선 순서. 기존 C03 번호와 새 표시 번호를 별도로 보존; stable page ID 및 원본 식별자는 번호 변경으로 재발행하지 않음. 이번에는 논리 설계만.
- **모델/등록 블록/상태** — 서로 다른 개체로 구분. 모델 자산마다 독립 검색 가능하고 도감 블록 페이지에서 재사용. 부모 템플릿/미등록·미선택·특수 모델 누락 금지. 페이지 수를 원본 파일 수로 가정하지 않음.
- **중복** — 04는 재질과 원본 텍스처, 06은 실제 면 매핑/UV. 05는 부품 구조, 07은 가구 유형 비교, 08은 스타일 관측/종합, 09는 재사용 기법, 10은 게임 작동. 관련 기록은 링크; 한 원본 사실 한 소유자.
- **사례/품질** — 기존 C03 10/11에 있던 Minecraft 실제 연구 관측/테스트/예외를 새 11 및 각 주제에 연결. 행정·검증 도구 기록과 PZ 제작 사례는 본문 아님. 기존 파일은 삭제하지 않음.
- **이미지** — 기존 연구의 실제 파일만 허용: 원본 텍스처, 모델 렌더/접촉시트, 인게임 이미지. 출처·릴리스·대상 ID/상태·이미지 유형·촬영/렌더 조건·권리·정확한 파일 locator. 권리 불명은 reference only/UNKNOWN, 원본 복제/외부 이미지 검색/임의 그림 금지. 도감/주제별 공유 참조.
- **확장** — 새 재질/부품/기법/가구 유형을 개방형 stable ID로 추가. 기존 11 재질 연구 그룹과 9 비교 유형은 출발점이지 고정된 최종 모집단 아님.
- **미확인** — UNKNOWN과 해당 없음 분리. 근거와 범위 기록. 미확인 자체를 신규 연구 착수 조건으로 강제하지 않음.
- **기존 연구와 제작** — 1-1~1-5 결과는 출처로 사용; 현재 정본/기존 F01~F04 및 R08은 역사 시험 자료로 보존. 기존 F01 locator/검색 결함은 후속 05단계로 이관. 공식 기존 상태 및 정본은 변경하지 않음.

## 실제 판독한 출처

- [S0: docs/PHASE_1_SUMMARY.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/docs/PHASE_1_SUMMARY.md) — 1-1~1-5 고정 연구 범위 및 최신 상위 판정; blob `d8fca1fcb4707c72f43fa7feac4ad6edf36bc38f`
- [S1: research/vanilla_textures/integrations/v42_INT-1-1-11steps_150_SOURCE_COMPLETE/REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/vanilla_textures/integrations/v42_INT-1-1-11steps_150_SOURCE_COMPLETE/REPORT.md) — 11개 재질, 150 고정 표본, 완료 범위와 보조 PNG/런타임 한계; blob `3666a289585755633ffac9732a1928ad3b216121`
- [S2: research/vanilla_models/phase_1-2-review/REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/vanilla_models/phase_1-2-review/REPORT.md) — 2,390 모델, 1,168 상태 파일, 1,111 PNG, 99 sidecar, 23,090면, 9,193 상태 및 특수 렌더; blob `b8baa21ebeb0471fef0b78ce94aa1727baa89642`
- [S3: research/furniture_mods/phase_1-3/G/1-3_FINAL_REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/furniture_mods/phase_1-3/G/1-3_FINAL_REPORT.md) — 16,572 모델, 1,158 상태 파일, 원형/적용 요소·면 및 예외, 아이템·코드·권리; blob `c196349e7fe8a264b96a630cabce501ce7000bbe`
- [S4: research/furniture_mods/phase_1-4/F/REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/furniture_mods/phase_1-4/F/REPORT.md) — 2,256 텍스처 ID·버전, 592,312면, 6,343 근거 미확인 및 사유, atlas/예외; blob `beb4a7f0954393666b7e32f9f353834cd0df6289`
- [S5: research/furniture_mods/phase_1-5/C/REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/furniture_mods/phase_1-5/C/REPORT.md) — 9 유형, 62 구성, 21 판정과 비교 조건; blob `70d8dc45834c8120079149b4e6ed90eb37913357`
- [S6: research/furniture_mods/phase_1-5/runtime_followup/REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md) — 버전별 런타임 관측, 실제 이미지 연결 예시, 전용 렌더, 광량·충돌·GUI/파티클; blob `e52be567bd08324e4d9e0dcf893e3e59a5b970af`
- [S7: project/encyclopedia/v2/results/C03/toc_links.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/project/encyclopedia/v2/results/C03/toc_links.json) — 기존 목차, 안정 ID, 레코드 소유권; blob `db2ba13ea0780809d50ecd55288aad04ab7420e1`
- [S8: project/encyclopedia/v2/results/F01/retest_r08/summary.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/b9a311649709291be6c80573051a5f5625e26921/project/encyclopedia/v2/results/F01/retest_r08/summary.md) — 시험용 정본에서 발견한 locator와 검색 오류; blob `f67491e9b95c61c44191e7077678785671ba152a`

다음 04 전수 대조용 원장/DB/이미지 후보 15개 경로를 Git tree에서 확인했다(본문 전수 판독 아님). 정확한 목록은 [taxonomy.json](taxonomy.json). 미확인 경로 0개. 전체 원장 수집/권리 분류/행별 연결은 아직 수행하지 않음.

## 다음 작업

**MC-ENC-03 — 분류별 지식 저장 양식 확정.** 이전 C01–C04 및 실제 연구 표본을 재사용하여 도감과 주제별 지식 양식을 분리하고 이미지 출처/권리·UNKNOWN·근거 연결을 포함한다. 이후 04 기존 연구 전수 대조, 05 SQLite 구조/locator/검색 정비, 06 바닐라, 07 모드, 08 종합 지식, 09 시각자료, 10 정식 백과사전 확인, 11 지속 확장. 기존 F 검증은 역사 상태 유지, 정식 통합 선행. 신규 검증 도구, 원본 재연구, 원본 자산 복사, main 병합, PZ 변경 없음.
