# F01-R07 — 검색 및 지식 연결

**PASS (후보 색인·절차 작성 범위)**. 기존 39개와 신규 절차 3개를 연결했다. 30개 요구사항에 후보가 연결되지만 지식 충분성/제작 성공/정본 검색 정확도와는 별개다. 새로운 검색 프로그램·DB 스키마·하네스 없음.

## 기존 reader

기존 E06 실행 기록의 명령(v2 디렉터리 기준, 이번 재실행 아님):

```sh
python db/read_encyclopedia.py index
python db/read_encyclopedia.py page pilot:mod:af-chair
python db/read_encyclopedia.py search 쿠션 --chapter 04
```

기존 정본 page ID와 아직 미이관된 후보 ID를 구분. F01-G05의 광범위 적중은 아직 남아 있다. 아래 직접/보조 색인은 정본 검색 변경이 아니다.

## 주제 색인

| 주제 | 별칭 | 직접 지식 | 보조 지식 | 기존 정본 페이지 |
|---|---|---|---|---|
| 목재 결·판재·거칠기 | 목재, 나뭇결, wood grain, 거친 판재, 목재 질감, rough wood, 판재 이음 | R04-M02, R04-M03, R04-M04, R04-M11 | R04-M10, R05-G03, R06-D04, R06-D12 | dict:material:surface, dict:uv:frame |
| 직물·방석·패딩 | 직물, 천, fabric, 녹색 방석, 쿠션, 패딩, upholstery | R04-M01, R04-M07, R05-G08 | R05-G01, R05-G07, R06-D03, R06-D06 | dict:material:surface, dict:method:swap, catalog:mod:hc-chair |
| 금속·도장·플라스틱 | 금속, metal, 도장 금속, 무광 도장 외장, enamel, painted metal, 플라스틱, plastic | R04-M05, R04-M06 | R04-M08, R06-D07, R05-G04 | dict:material:surface |
| 가죽 표현 | 가죽, leather | R04-M07 | R04-M01, R06-D03 | 직접 연결 없음 |
| 단색·색 변형·장식 | 팔레트, 색상, 단색 표면, 테라코타, 콘크리트, surface color | R04-M08 | R04-M01, R04-M05, R04-M07 | dict:material:surface |
| 유리와 투명도 | 유리, glass, 부분 알파, 투명도, alpha | R04-M09, R04-M12 | R05-G06, R05-G13 | dict:material:surface |
| UV·텍셀 밀도 | UV, 텍셀 밀도, texel density, UV 회전, 1:1 density | R04-M10, R04-M11, R04-M12 | R04-M02, R05-G06, R06-D09, R06-D10 | dict:uv:frame |
| 무늬 연속성·이음 | UV 연속성, seam, 결 연속성, 패턴 위상, 무늬 연결 | R04-M11, R04-M04 | R04-M02, R04-M10, R05-G09 | dict:uv:frame |
| 발광·수면·Tint | 발광, 램프, 수면, Tint, animation, 애니메이션 | R04-M13, R06-D08 | R06-D07, R06-D13 | 직접 연결 없음 |
| 부품 역할·보호 | 부품 보호, 목재 좌판, 패딩 등받이, protected parts, 재질 보호, 부품 역할 | R05-G01, R04-M01 | R06-D01, R06-D02, R06-D03, R06-D12 | dict:part:structure, dict:method:swap |
| 외형·상대 크기 | 크기, 플레이어 스케일, 비율, bounds, 외형 | R05-G02, R05-G05 | R05-G03, R05-G04, R06-D02 | dict:style:transfer |
| 판재 두께·상판·지지대 | 상판 두께, 판재 두께, plate, tabletop, 지지대 | R05-G03 | R05-G09, R04-M04, R06-D04 | dict:method:plate, pilot:vanilla:v02, catalog:mod:s12, catalog:mod:s13 |
| 가전 부품 비율 | 세탁기 덮개, 상단 띠, 조작판, 뚜껑 두께, washing machine lid | R05-G04, R06-D07 | R04-M06, R04-M05, R05-G10 | 직접 연결 없음 |
| 설치 기준점·피벗 | anchor, 앵커, 설치 기준점, 피벗, pivot, 2칸 책상, 점유 | R05-G05, R05-G12 | R05-G02, R06-D01, R06-D10, R06-D11 | pilot:method:offset, dict:style:transfer |
| 형상·평면·분할 | 직육면체, 영두께, 얇은 판, 곡면, 경사, 둥근 모서리, 분절 | R05-G06, R05-G07 | R05-G08, R04-M12, R05-G10 | dict:part:structure |
| 접합·끼움·틈 | 접합, 끼움, 접촉, 의도적 틈, joint, support | R05-G09 | R05-G01, R05-G03, R05-G08, R06-D12 | dict:part:structure |
| 형상과 텍스처 역할 | 형상 텍스처 분담, 돌출 손잡이, 서랍 앞면, 선반 깊이, geometry vs texture | R05-G10 | R05-G06, R06-D05, R04-M06 | dict:part:structure |
| 다중 칸·연결 가구 | 다중 블록, 다칸, multipart, 코너 소파, 연결형, 침대 조립 | R05-G11, R05-G12 | R05-G05, R06-D06, R06-D10 | 직접 연결 없음 |
| 복잡도·가림 | 복잡도, 성능, cullface, 가림, 요소 수, FPS | R05-G13 | R05-G06, R04-M12, R06-D12 | dict:qa:failure |
| 원본 식별·스타일 | 원본 정체성, Minecraft 스타일, 정면, 타일 ID, 실루엣, identity | R06-D01, R06-D02 | R05-G01, R05-G02, R05-G05, R06-D12 | dict:style:transfer |
| 의자·스툴 | 의자, chair, stool, 스툴, Green Dinner Chair, 녹색 방석 의자 | R06-D03 | R05-G01, R05-G02, R05-G08, R05-G09, R04-M01, R04-M07, R04-M10, R04-M11 | dict:type:chairs, pilot:mod:af-chair, catalog:mod:hc-chair |
| 탁자·책상 | 탁자, 테이블, 책상, table, desk, Medium Table, 중형 목재 탁자 | R06-D04 | R05-G03, R05-G05, R05-G09, R04-M02, R04-M03, R04-M04, R04-M11 | dict:type:tables, catalog:mod:s12, catalog:mod:s13 |
| 수납장·책장·선반 | 수납장, 서랍, 책장, 선반, cabinet, drawer, bookshelf | R06-D05 | R05-G10, R05-G06, R05-G13, R06-D11 | 직접 연결 없음 |
| 소파·벤치·침대 | 소파, 벤치, 침대, sofa, bench, bed | R06-D06 | R05-G08, R05-G11, R05-G12, R06-D11 | 직접 연결 없음 |
| 주방·가전 | 가전, 세탁기, Washing Machine, 오븐, oven, 싱크대, 주방 설비 | R06-D07 | R05-G04, R05-G10, R04-M05, R04-M06, R04-M08, R04-M13 | 직접 연결 없음 |
| 조명·장식 | 조명, 장식, 화분, lamp, decoration | R06-D08 | R04-M09, R04-M13, R05-G06 | 직접 연결 없음 |
| 형식·편집·출력 | Blockbench, bbmodel, Java Block/Item, 모델 형식, 내보내기, 편집 | R06-D09 | R04-M10, R04-M12, R05-G06, R06-D13 | 직접 연결 없음 |
| 블록상태·회전 | blockstate, 블록상태, facing, uvlock, 회전, 배치 | R06-D10 | R05-G05, R05-G11, R04-M11, R06-D11 | pilot:method:offset |
| 충돌·실제 기능 | collision, 충돌, 선택 상자, 착석, 수납 기능, 게임 기능 | R06-D11 | R05-G05, R05-G12, R06-D05, R06-D06, R06-D13 | 직접 연결 없음 |
| 품질·실패·수정 | 품질, 시각 검수, 실패 사례, 수정 전후, quality, 비교 카메라 | R06-D12 | R06-D02, R05-G09, R05-G13, R04-M04 | dict:qa:failure |
| 아이템·부가 기능 | 아이템, 파티클, GUI, 레시피, 사운드, particle | R06-D13 | R06-D09, R06-D11, R04-M13 | 직접 연결 없음 |
| 개정·승인 | 개정, revision, 승인, 사용자 승인, 권리 | R07-L01 | R06-D12, R06-D09 | dict:qa:failure |
| 검색·출처·미확인 | 검색, 색인, 출처, UNKNOWN, 빈칸, search | R07-L02 | R07-L01 | 직접 연결 없음 |
| 제작 순서·보호 계획 | 제작 순서, 제작 계획, workflow, 보호 계획 | R07-L03 | R06-D01, R06-D02, R05-G01, R04-M01, R05-G09, R04-M10, R06-D12 | 직접 연결 없음 |

## 후보 실제 위치

| ID | 제목 | 파일 | 직접 주제 |
|---|---|---|---|
| R04-M01 | 부품별 재질 지정과 수정 범위 보호 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | fabric, parts |
| R04-M02 | 목재의 결 방향과 무늬 규모 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | wood |
| R04-M03 | 목재 단면과 측면의 별도 처리 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | wood |
| R04-M04 | 판재 이음과 거친 목재의 표현 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | wood, seam |
| R04-M05 | 금속 표면의 명암과 부위별 구조 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | metal |
| R04-M06 | 가전 외장과 상태별 표면 슬롯 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | metal |
| R04-M07 | 직물의 잔무늬와 색상 변형 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | fabric, leather |
| R04-M08 | 단색 표면·색상 변형·장식 패턴 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | color |
| R04-M09 | 유리의 불투명·컷아웃·부분 알파 구분 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | glass |
| R04-M10 | 실제 프레임 기준 면별 텍셀 밀도 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | uv |
| R04-M11 | UV 패턴 위상과 의도적인 경계 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | wood, uv, seam |
| R04-M12 | 영두께 기하·영면적 UV·투명 영역 구분 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | glass, uv |
| R04-M13 | 발광·애니메이션·Tint와 상태 변화 | [material_texture_knowledge.json](../R04/material_texture_knowledge.json) | light |
| R05-G01 | 부품 역할·보호 범위 및 의미 판정 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | parts |
| R05-G02 | 전체 외형과 상대 비율·플레이어 스케일 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | scale |
| R05-G03 | 판재의 두께·설치 높이·지지 구조 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | plate |
| R05-G04 | 본체 대비 상단 띠·뚜껑·돌출부 비율 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | appliance_parts |
| R05-G05 | 설치 원점·피벗·점유·외형 분리 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | scale, anchor |
| R05-G06 | 직육면체·얇은 판·영두께 표면 구성 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | shape |
| R05-G07 | 경사·곡면·둥근 모서리 선택 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | shape |
| R05-G08 | 방석의 볼륨과 부드러운 윤곽 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | fabric |
| R05-G09 | 접촉·지지·정렬·끼움과 의도적 틈 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | joint |
| R05-G10 | 실제 형상과 표면 표현의 분담 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | geometry_texture |
| R05-G11 | 상태별 부품 조립과 연결형 가구 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | assembly |
| R05-G12 | 다중 블록 가구와 표시·충돌 분리 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | anchor, assembly |
| R05-G13 | 복잡도 절감과 가림·표시 보존 | [geometry_part_knowledge.json](../R05/geometry_part_knowledge.json) | complexity |
| R06-D01 | 원본 식별과 방향·변형의 분리 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | identity |
| R06-D02 | 원본 정체성과 Minecraft 스타일의 독립 판단 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | identity |
| R06-D03 | 의자·스툴의 유형별 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | chair |
| R06-D04 | 소형·대형 탁자의 유형별 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | table |
| R06-D05 | 수납장·책장·선반의 유형별 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | storage |
| R06-D06 | 소파·벤치 및 침대의 유형별 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | sofa_bed |
| R06-D07 | 주방 설비·가전의 유형별 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | appliance_parts, appliance |
| R06-D08 | 조명·장식 및 기타 유형의 디자인 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | light, decor |
| R06-D09 | 목표 형식·참조·Blockbench 편집 가능성 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | format |
| R06-D10 | 블록상태·회전·표시와 실제 배치 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | state |
| R06-D11 | 렌더 외형·선택·충돌·가구 기능 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | function |
| R06-D12 | 시각 품질 비교 및 수정 전후 판단 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | quality |
| R06-D13 | 조건부 아이템·파티클·GUI 등 부가 기능 | [design_identity_knowledge.json](../R06/design_identity_knowledge.json) | extras |
| R07-L01 | 개정·승인·권리 범위 활용 | [knowledge_links.json](knowledge_links.json) | revision |
| R07-L02 | 직접 주제 우선 검색과 근거 역추적 | [knowledge_links.json](knowledge_links.json) | retrieval |
| R07-L03 | 제작 순서와 부품 보호 계획 | [knowledge_links.json](knowledge_links.json) | workflow |

## 추가 제작 절차

### R07-L01 개정·승인·권리 범위 활용

E06은 현재 E05 정본과 E04 보존판의 sealed lineage 조회를 지원한다. V2 계약은 승인된 이관 범위만 허용한다.

1. STATUS/HANDOFF로 기준 개정·작업 범위 확인
2. 변경 대상 ID, 유지 대상, 근거 pin, 권리 및 승인 기록
3. 같은 주제는 기존 ID와 연결; 새 주장에 근거·조건·반례·빈칸 부여
4. R08에서 권리·명시 승인 범위를 확인한 행만 실제 이관; 과거 개정·판정 보존

한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.

근거: [results/E06/execution.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/E06/execution.json), [db/read_encyclopedia.py](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/db/read_encyclopedia.py), [CONTRACT.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/CONTRACT.md), [results/F01/gaps.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/gaps.json)

빈칸: future_revision_id, approved_candidate_scope, candidate_rights_disposition

### R07-L02 직접 주제 우선 검색과 근거 역추적

F01/Work 의자 및 offset 검색 15/15; wood grain, texel density 등은 무적중. 기존 reader는 메타데이터와 KNOWN 필드 문자열 검색 및 matched_fields를 제공한다.

1. 질문에서 가구 유형·부품·재질·기법·실패 사례를 구분
2. 별칭 색인에서 직접 지식 우선, 보조 관련 지식은 필요한 경우만 조회
3. 정본은 기존 reader page ID로, 후보는 해당 JSON 레코드 ID로 조회
4. 원문 경로·ref·blob·locator는 후보의 source_ids/evidence 및 원장 pin을 따라 확인
5. UNKNOWN은 필드 상태로 조회; 문자열 적중을 실제 빈칸으로 해석하지 않음

한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.

근거: [results/F01/gaps.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/gaps.json), [results/WORK_REVALIDATION/F01/review.md](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/WORK_REVALIDATION/F01/review.md), [results/WORK_REVALIDATION/F01/observations.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/WORK_REVALIDATION/F01/observations.json), [db/read_encyclopedia.py](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/db/read_encyclopedia.py)

빈칸: post_import_search_precision, post_import_unknown_slot_query

### R07-L03 제작 순서와 부품 보호 계획

R04~R06 후보는 원본 식별, 부품 보호, 비율·접합, 기하/표면 분담, UV, 품질 비교를 제공한다.

1. D01/D02로 원본 ID·방향·보호 특징·미관측 부위 지정
2. G01/M01으로 부품 역할·재질 및 형상/UV/표면 변경 범위 구분
3. D03~D08 유형을 선택하고 G02~G08의 필요한 치수·형상 판단 활용
4. G10으로 기하/표면 분담, G09로 접합·틈·지지, 다칸은 G11/G12
5. 관련 재질 M02~M09 및 UV M10~M12; 필요한 경우 M13
6. D09/D10/D11/D13으로 출력 형식·상태·필요 기능 구분, D12 동일 조건 비교
7. L01로 변경·검증·승인·미확인 기록 보존

한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.

근거: [results/F01/R04/material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json), [results/F01/R05/geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json), [results/F01/R06/design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json), [results/F01/gaps.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/0551e7f8910fd0534636a3c29da94b4a31264c4e/project/encyclopedia/v2/results/F01/gaps.json)

빈칸: target_production_acceptance, target_workflow_effectiveness

## 실제 제작 질문별 탐색 경로

- **Medium Table** — 판재·거칠기·프레임 보호
  - 직접: R06-D01, R06-D04, R04-M02, R04-M03, R04-M04, R04-M11, R05-G03, R05-G09, R06-D12
  - 보조: R06-D02, R04-M10, R05-G10
  - 빈칸: 원본 거칠기·마모·정확한 치수 및 승인
- **Washing Machine** — 상단 띠·조작판·도장 표면
  - 직접: R06-D01, R06-D07, R05-G04, R04-M06, R04-M05, R05-G10, R06-D12
  - 보조: R04-M08, R05-G05, R04-M10, R06-D10
  - 빈칸: 도장/플라스틱 레시피, 띠 두께/패널 각도 및 승인
- **Green Dinner Chair** — 목재 프레임 보호·방석 볼륨·직물
  - 직접: R06-D01, R06-D03, R05-G01, R04-M01, R05-G08, R04-M07, R05-G09, R06-D12
  - 보조: R05-G02, R05-G07, R04-M10, R04-M11
  - 빈칸: 원본 방석 곡률·목재 색·착석 및 승인
- **C05 B03-Q01** — 목재 좌판/패딩 등받이 보호·재질·접합·UV
  - 직접: R05-G01, R04-M01, R05-G09, R04-M02, R04-M07, R04-M10, R04-M11, R06-D03, R06-D12
  - 보조: R05-G02, R05-G08
  - 빈칸: 실제 팔레트·UV·포즈·게임 승인
- **C05 B03-Q02** — 2칸 책상의 깊이·anchor 분리
  - 직접: R05-G05, R05-G02, R05-G03, R05-G12, R06-D01, R06-D10, R06-D12
  - 보조: R05-G09, R06-D04, R06-D11
  - 빈칸: 실제 목표 치수·anchor·게임 배치

## 정확 별칭 경로 자체 확인

NFKC/trim/소문자 변환 후 정확 일치로 실제 색인 예시 17개를 조회. 동일 작성자 선정 예시의 경로 확인이며 실제 reader, 자연어 검색, 독립 감사 또는 C05 재판정이 아니다.

| 질문 | 직접 주제 | 결과 |
|---|---|---|
| 거친 판재 | wood | PASS |
| 무광 도장 외장 | metal | PASS |
| 녹색 방석 | fabric | PASS |
| texel density | uv | PASS |
| 피벗 | anchor | PASS |
| collision | function | PASS |
| 목재 좌판 | parts | PASS |
| 의자 | chair | PASS |
| 세탁기 덮개 | appliance_parts | PASS |
| 돌출 손잡이 | geometry_texture | PASS |
| UV 연속성 | seam | PASS |
| 코너 소파 | assembly | PASS |
| 가죽 | leather | PASS |
| 개정 | revision | PASS |
| 제작 순서 | workflow | PASS |
| UNKNOWN | retrieval | PASS |
| zxq_nonexistent_furniture_827 | 없음 | PASS |

기존 R04~R06의 29/46/43개 미확인 키 보존(단계별 분모). R07 추가 7개 null/UNKNOWN 비차단. 가죽·도장·플라스틱 레시피 미확인. R08 승인 전 정본 이관 금지. F01 PARTIAL/core 24/29, SQLite/STATUS/main 불변.
