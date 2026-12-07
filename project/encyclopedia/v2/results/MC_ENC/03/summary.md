# MC-ENC-03 — 분류별 지식 저장 양식

2026-12-07 · 작업용 논리 양식 확정. 02의 12분류 유지. 기존 C04 36종 레코드 양식 재사용; 물리 DB 변경 없음.

## 분야별 양식

| 분야 | 양식 | 저장 내용 | 구분 원칙 |
|---|---|---|---|
| 01 기본 환경 | 환경 설명 | 게임/모드/로더·릴리스, 좌표 기준, 단위, 원본·부모·참조, 형식 및 지원 범위 | 원본 릴리스와 실행 릴리스 구분 |
| 02 바닐라 도감 | 바닐라 개별 도감 | 등록 ID·모델/부모·상태, 실제 구조·면·재질·시각자료, 기능/한계 | 모델 자산과 등록 블록 및 상태 별도 식별; 미선택 템플릿도 보존 |
| 03 가구 모드 도감 | 모드 개별 도감 | 모드·릴리스·등록 ID·변형, 부품별 기하·재질, UV·상태·기능·기법, 이미지 | 모드 소스와 실행 배포 버전 구분; 역할 추론 별도 |
| 04 재질·텍스처 백과 | 재질/텍스처 주제 및 개별 PNG | 재질 분류, PNG 크기·색상/명암/알파·패턴·방향·규모, 프레임/측정 조건, 비교·활용 | 원본 픽셀 측정과 권장 제작값 분리; 파일 경로와 시각 근거 권리 분리 |
| 05 형상·부품 구조 백과 | 형상/부품 주제 | 실제 부품 역할/요소, 좌표·치수·접합·틈·회전·비율, 근거/적용 조건 | 좌표는 요소 소유; 의미는 part; 0 두께와 UNKNOWN 구분 |
| 06 UV·텍스처 매핑 백과 | UV/면 매핑 주제 | 선언·해석 UV, 회전·반전, 실제 프레임 픽셀, 축별 밀도, 연속성 및 예외 | 같은 원본 면과 상태별 적용 면 구분; 미지원/누락/범위 외 분리 |
| 07 가구 유형별 비교 백과 | 유형별 비교 | 비교 대상/조건/실제 값, 공통점/모드별 차이, 판단과 반례, 선택 지식 | 단일 사례를 보편 규칙으로 확정하지 않음 |
| 08 Minecraft 디자인·스타일 백과 | 디자인/스타일 | 실루엣·비율·디테일·형상/표면 분담, 관측 비교 및 제한 | Minecraft 연구 대상만; 관측과 해석 분리 |
| 09 제작 기법 백과 | 제작 기법 | 원리·단계·파라미터·조건·제한·대안·실제 적용/검증 | 새 기법 개방형; 실제 적용값과 예시 설명 구분 |
| 10 게임 적용 백과 | 게임 적용 | 상태 조립, 설치·기준점·점유, 충돌·선택·착석 등, 실제 게임 측정 | 정적 선언/엔진 조회/월드 관측 및 실행 버전 분리 |
| 11 연구 비교·반례 및 한계 | 비교/반례/한계 | 비교 질문, 표본·조건, 결과·예외·근거, 실제 검증 범위, 미확인 | 행정·PZ 재현 시험은 외부 이력; 과거 테스트를 신규 실행으로 간주 금지 |
| 12 검색·연결 색인 | 파생 검색 | 별칭·대상 ID·범주·버전·주제, 정본 및 정확한 근거 참조 | 독립 지식 아님; 현재 정본에서 파생 |

## 공통 기록 및 열람

- 기본 ID/릴리스·범위·개정, 자체 설명, 실제 구조화 측정값, 제작 활용(근거 있는 경우), 시각 근거, 비교/반례, 정확한 근거 위치, 검증/미확인 상태. 모든 주제에 동일 상세 필드를 강제하지 않고 해당 template을 선택한다. 색인은 파생.
- 원본 asset, 등록 대상, 모델, 상태, 적용 인스턴스의 ID 구분. 동일 파일 hash라도 서로 다른 맥락 유지. 지식의 stable ID는 목차 번호와 분리.
- 실제 값과 의미 추론/권장 제작값 구분; UNKNOWN은 null+이유, N/A는 적용 불가 근거, 0/false는 실제 값. 원본 파일/정적 분석/게임 관측/검증 및 권리 분리.
- 출처는 repository/ref/path/blob + 정확한 행/레코드/구간 locator. 파일 단위 dedup으로 다른 행을 병합하지 않는다. 기존 R08 오류 수정은 05.
- 시각 자료는 실제 기존 PNG, 연구 렌더, 인게임, 접촉시트에 대상/릴리스/상태/방향·촬영 조건·정확 위치·hash·권리 연결. 공개 권리 불명은 참조/보류; 웹 임의 이미지/생성 그림 금지. 이미지 실물 조회/이관은 이번에 하지 않음.

## 실제 기존 자료를 이용한 양식 대조

### 참나무 하단 반 블록 V02

- 분야: 02
- 값: `{"minecraft":"1.21.11","block":"oak_slab","bounds_xyz":[0,0,0,16,8,16],"elements":1,"faces":6,"faces_at_density_1x1":6}`
- 해석 제한: 기존 실제 비교 구성. 1개 상태를 블록 전체에 일반화하지 않음.
- 출처: [CASES.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/research/furniture_mods/phase_1-5/B/CASES.csv) — CASES.csv: case=V02

### 아카시아 버튼 인벤토리 모델

- 분야: 02
- 값: `{"provider":"minecraft:block/button_inventory","leaf_elements":0,"effective_elements":1,"effective_faces":6,"raw_bbox_min":[5,6,6],"raw_bbox_max":[11,10,10],"runtime_verified":false}`
- 해석 제한: 자체 요소 0과 상속된 실제 요소 1을 별도 보존. 인벤토리 모델을 등록 블록으로 세지 않음.
- 출처: [MODEL_GEOMETRY_ALL_2360.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/research/vanilla_models/phase_1-2-B/entry10/MODEL_GEOMETRY_ALL_2360.csv) — MODEL_GEOMETRY_ALL_2360.csv: full_source_path=1.21.11/assets/minecraft/models/block/acacia_button_inventory.json

### Another Furniture S01

- 분야: 03
- 값: `{"bounds_min":[2,0,2],"bounds_max":[14,16,14],"elements":10,"faces":46,"element4_size":[12,2,12],"raw_pivot":null}`
- 해석 제한: 이전 승인 열람본의 구조 측정 예시. 원본 pivot은 UNKNOWN.
- 출처: [af-chair.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/project/encyclopedia/v2/data/views/af-chair.json) — af-chair.json: records.s01-b, records.s01-e4

### 참나무 판자 텍스처

- 분야: 04
- 값: `{"texture_id":"oak_planks","material_family":"목재·원목","revision":"TEX01-R008","actual_ingame_verified":false,"source_scope_complete":true}`
- 해석 제한: 이 원장 행은 표본 신원과 상태만 뒷받침. PNG 해상도·픽셀 통계는 원 측정 파일에서 추후 연결.
- 출처: [TEXTURE_150_SCOPE_LEDGER.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/research/vanilla_textures/integrations/v42_INT-1-1-11steps_150_SOURCE_COMPLETE/TEXTURE_150_SCOPE_LEDGER.csv) — TEXTURE_150_SCOPE_LEDGER.csv: item_id=1-1-01-001

### HC 쿠션 교체 사례 C03

- 분야: 07/09
- 값: `{"cases":["S06","S07"],"changed_resource_and_rgba_faces":6,"element_index":12,"changed_uv_faces":0}`
- 해석 제한: 동일 UV에서 요소 12의 6면 표면만 변경된 특정 사례; 모든 가구에 적용된다고 단정 금지.
- 출처: [CROSS_CATEGORY_FINDINGS.csv](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv) — CROSS_CATEGORY_FINDINGS.csv: finding_id=C03

### 흰색 침대 V11 및 S37/S38

- 분야: 10/11
- 값: `{"vanilla_render_height_blocks":0.5625,"hc_render_height_blocks":1,"hc_observed_collision_stop_above_floor":0.5625,"vanilla_special_quads":36,"hc_quads":78}`
- 해석 제한: 동일 북향 비교; 렌더와 충돌을 별도 측정. 실제 게임 관측과 정적 JSON 요소수 구분.
- 출처: [REPORT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/bfef3077c5d32b3885087f43272e6a691110d5fa/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md) — REPORT.md: 1-5-B · 흰색 침대


6개 사례의 논리 수용성 확인. 원본 재분석·실제 DB 저장·전체 자료 매핑·이미지 확인 시험 아님. 예시는 이관 승인이나 실제 정본 레코드 생성이 아님.

## 다음

MC-ENC-04 기존 연구 자료 전수 대조. 02의 원장 후보를 시작점으로 공개 연구 저장소 및 권한 있는 저장소의 실제 인벤토리·보고서·원장별 내용/분모/권리·이관 매핑 확인. 이관 누락/접근 제한은 별도 처분. 새 하네스 및 검증 프로그램 개발 없이 기존 자료 재사용. 기존 F 이력/정본/main 보존. 이후 05 구조 정비 및 승인된 배치만 실제 이관.
