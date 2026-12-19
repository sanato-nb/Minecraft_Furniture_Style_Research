# F01-R08 — 백과사전 통합 후보 검토 및 이관안

**PARTIAL — 이관 승인 대기.** R04–R07 42개 실제 후보와 기존 정본 열람본 162레코드/15페이지/7개 종합 지식을 대조했다. 42개 모두 이관 처분을 기록했다. 기존 페이지에 새 지식을 연결하거나 기존 지식을 확장하는 제안이다. 원문 사실의 독립 재감사는 하지 않았다. 승인 없는 데이터베이스 쓰기 없음.

## 이관 범위

| 처분 | 후보 수 | 의미 |
|---|---:|---|
| NEW_LINK | 39 | 신규 범위 제한 종합 지식으로 제안, 기존 사실/기법은 참조 |
| EXTEND | 3 | 기존 2개 종합 기록에 추가 제안, 기존 내용 보존 |

| 후보 | 처분 | 제안 지식 ID | 연결 페이지 | 중복/근거 처분 |
|---|---|---|---|---|
| R04-M01 부품별 재질 지정과 수정 범위 보호 | NEW_LINK | knowledge-r04-m01 | dict:material:surface | 부품별 보호 범위와 수정 허용표 신규; HC 표면 교체 사실은 기존 주장 참조. |
| R04-M02 목재의 결 방향과 무늬 규모 | NEW_LINK | knowledge-r04-m02 | dict:material:surface | 목재 다중 거리 결 방향 자료 추가. |
| R04-M03 목재 단면과 측면의 별도 처리 | NEW_LINK | knowledge-r04-m03 | dict:material:surface | 끝면·측면 명암 반례 추가. |
| R04-M04 판재 이음과 거친 목재의 표현 | NEW_LINK | knowledge-r04-m04 | dict:material:surface | 판재 이음 제작 판단 추가; 로컬 수정 결과의 성공 주장 보류, 공개 근거만 사용. |
| R04-M05 금속 표면의 명암과 부위별 구조 | NEW_LINK | knowledge-r04-m05 | dict:material:surface | 일반 금속의 실측 명암/구조 비교 추가. |
| R04-M06 가전 외장과 상태별 표면 슬롯 | NEW_LINK | knowledge-r04-m06 | dict:material:surface | 기존 오븐 상태 슬롯 근거 추가, 도장/플라스틱 레시피 미확인. |
| R04-M07 직물의 잔무늬와 색상 변형 | NEW_LINK | knowledge-r04-m07 | dict:material:surface | 양털 무늬 근거 추가, HC 교체 사례 재사용. |
| R04-M08 단색 표면·색상 변형·장식 패턴 | NEW_LINK | knowledge-r04-m08 | dict:material:surface | 테라코타/콘크리트 패턴 비교 추가. |
| R04-M09 유리의 불투명·컷아웃·부분 알파 구분 | NEW_LINK | knowledge-r04-m09 | dict:material:surface | 유리 알파 사례 추가, 게임 처리 별도. |
| R04-M10 실제 프레임 기준 면별 텍셀 밀도 | EXTEND | knowledge-uv | dict:uv:frame | 기존 UV 환산 규칙 재사용; AF 46/46 밀도 및 축별 예외 근거 확장. |
| R04-M11 UV 패턴 위상과 의도적인 경계 | NEW_LINK | knowledge-r04-m11 | dict:uv:frame | 부품 간 무늬 연속성과 이음 선택; 기존 밀도 계산 참조. |
| R04-M12 영두께 기하·영면적 UV·투명 영역 구분 | NEW_LINK | knowledge-r04-m12 | dict:uv:frame | 영두께/영면적 구분은 기존 원리; 투명 면 및 실제 표본 수치 추가. |
| R04-M13 발광·애니메이션·Tint와 상태 변화 | NEW_LINK | knowledge-r04-m13 | new:game:surface-state | 실측 런타임 상태 사례 추가; 새 기능 구현 인증 아님. |
| R05-G01 부품 역할·보호 범위 및 의미 판정 | NEW_LINK | knowledge-r05-g01 | dict:part:structure | 부품 의미와 보호 계획 추가; 기존 AF 치수 및 HC 부품 후보 재사용. |
| R05-G02 전체 외형과 상대 비율·플레이어 스케일 | NEW_LINK | knowledge-r05-g02 | dict:style:transfer | 복수 의자 외형 비교 추가; 플레이어 치수·포즈 보류. |
| R05-G03 판재의 두께·설치 높이·지지 구조 | NEW_LINK | knowledge-r05-g03 | dict:method:plate | 기존 V02/S12/S13과 추가 대형 탁자 사례 분리; 새 비교 지식으로 연결. |
| R05-G04 본체 대비 상단 띠·뚜껑·돌출부 비율 | NEW_LINK | knowledge-r05-g04 | new:type:appliances | 본체 대비 상단 띠·돌출 비율 판단 추가; Work 시안 수치와 원본 치수 구분. |
| R05-G05 설치 원점·피벗·점유·외형 분리 | EXTEND | knowledge-style | dict:style:transfer | 설치·점유·피벗·변환 절차를 기존 스타일 지식에 확장; −9 이동 사례 유지. |
| R05-G06 직육면체·얇은 판·영두께 표면 구성 | NEW_LINK | knowledge-r05-g06 | dict:part:structure | 형상별 선택 조건 및 반례 추가, 기하/UV 구분. |
| R05-G07 경사·곡면·둥근 모서리 선택 | NEW_LINK | knowledge-r05-g07 | dict:part:structure | 곡면 대안 및 한계; 역사 시도와 승인 분리. |
| R05-G08 방석의 볼륨과 부드러운 윤곽 | NEW_LINK | knowledge-r05-g08 | dict:type:chairs | 방석의 볼륨 결정 절차 추가; 기존 HC 형상 불변 표면 사례 유지. |
| R05-G09 접촉·지지·정렬·끼움과 의도적 틈 | NEW_LINK | knowledge-r05-g09 | dict:part:structure | 접합·틈·지지 판단 추가; 기존 접점 사례 그대로 참조. |
| R05-G10 실제 형상과 표면 표현의 분담 | NEW_LINK | knowledge-r05-g10 | dict:part:structure | 실제 돌출·깊이 대 표면 처리 선택과 반례 추가. |
| R05-G11 상태별 부품 조립과 연결형 가구 | NEW_LINK | knowledge-r05-g11 | new:type:connected | 상태별 지지/조립과 코너 소파 비교 추가. |
| R05-G12 다중 블록 가구와 표시·충돌 분리 | NEW_LINK | knowledge-r05-g12 | new:game:placement | 다칸 머리/발치와 렌더/충돌 분리 추가. |
| R05-G13 복잡도 절감과 가림·표시 보존 | NEW_LINK | knowledge-r05-g13 | dict:qa:failure | 가림·복잡도 절감의 위험 추가; 성능 수치는 미확인. |
| R06-D01 원본 식별과 방향·변형의 분리 | NEW_LINK | knowledge-r06-d01 | dict:style:transfer | 원본 방향·가려진 부분·변형 기록 절차 추가. |
| R06-D02 원본 정체성과 Minecraft 스타일의 독립 판단 | EXTEND | knowledge-style | dict:style:transfer | 보호 특징·단순화·독립 품질 판단 확장; 기존 원리 반복 저장하지 않음. |
| R06-D03 의자·스툴의 유형별 디자인 | NEW_LINK | knowledge-r06-d03 | dict:type:chairs | 의자 유형 비교·부품 선택 종합; 구체 제작 절차는 G01/G08/M01 링크. |
| R06-D04 소형·대형 탁자의 유형별 디자인 | NEW_LINK | knowledge-r06-d04 | dict:type:tables | 탁자 유형 선택 종합; G03/G09 등 상세 기법 참조. |
| R06-D05 수납장·책장·선반의 유형별 디자인 | NEW_LINK | knowledge-r06-d05 | new:type:storage | 수납장·책장·선반 유형 비교 추가. |
| R06-D06 소파·벤치 및 침대의 유형별 디자인 | NEW_LINK | knowledge-r06-d06 | new:type:connected | 소파·벤치·침대 유형 비교 추가, G11/G12 참조. |
| R06-D07 주방 설비·가전의 유형별 디자인 | NEW_LINK | knowledge-r06-d07 | new:type:appliances | 주방/가전 유형 지식 추가, G04/M06 상세 참조. |
| R06-D08 조명·장식 및 기타 유형의 디자인 | NEW_LINK | knowledge-r06-d08 | new:type:decor | 조명·장식 유형 추가, M13 상태/광량 참조. |
| R06-D09 목표 형식·참조·Blockbench 편집 가능성 | NEW_LINK | knowledge-r06-d09 | new:environment:format | 목표 형식/편집/출력 및 실패 환경 분리; 로컬 자료 미공개. |
| R06-D10 블록상태·회전·표시와 실제 배치 | NEW_LINK | knowledge-r06-d10 | new:game:placement | 블록상태·회전·월드 배치 구분 추가. |
| R06-D11 렌더 외형·선택·충돌·가구 기능 | NEW_LINK | knowledge-r06-d11 | new:game:placement | 선택/충돌/기능 사례 추가. |
| R06-D12 시각 품질 비교 및 수정 전후 판단 | NEW_LINK | knowledge-r06-d12 | dict:qa:failure | 시각 비교·기술/실제 기능/승인 분리, 과거 결과 참조. |
| R06-D13 조건부 아이템·파티클·GUI 등 부가 기능 | NEW_LINK | knowledge-r06-d13 | new:game:surface-state | 필요한 아이템/파티클/GUI 기능 판단 추가. |
| R07-L01 개정·승인·권리 범위 활용 | NEW_LINK | knowledge-r07-l01 | new:case:revision | 기존 개정·승인 기록 활용 절차; 새로운 승인 기록으로 취급 금지. |
| R07-L02 직접 주제 우선 검색과 근거 역추적 | NEW_LINK | knowledge-r07-l02 | new:style:workflow | 검색 및 근거 추적 절차는 지식 후보; 별칭 색인 자체는 파생 참조. |
| R07-L03 제작 순서와 부품 보호 계획 | NEW_LINK | knowledge-r07-l03 | new:style:workflow | 제작 순서 및 보호 계획, 개별 기법 복사 대신 참조. |

신규 페이지 제안 9개는 실제 페이지 생성이 아니다. 동일 주제의 비교/절차는 개별 사례의 수치/주장을 복제하지 않고 링크로 연결한다. R07 별칭 198개는 파생 색인, 독립 사실 아님.

## 열람용 통합 초안

### R04-M01 — 부품별 재질 지정과 수정 범위 보호

- 근거 범위: HC S06/S07에서는 쿠션 후보의 6면만 PNG·RGBA가 바뀌고 나머지 실측 52면은 유지. B02-K02는 목재 좌판을 패딩으로 오해했던 역사 보고 사례.
- 제작 활용: 대상 원본의 부품 이름·재질 관측·추론을 분리한다 / 부품별로 형상/UV/텍스처의 변경 허용 여부를 결정한다 / 수정 대상 외 면과 재질 슬롯을 유지한다 / 비교 시 실제 형상·UV·색상 변경을 각각 기록한다.
- 한계: 부품의 실제 재질은 원본 근거에 따라 결정. 쿠션 후보의 재질 물성은 HC 모델만으로 확정할 수 없음.
- 미확인: target_part_material
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M01]
- 기존 연결: knowledge-hc, swap

### R04-M02 — 목재의 결 방향과 무늬 규모

- 근거 범위: 판자 12종의 V/H RGB 차 비율은 2텍셀 거리 2.2076–3.1053, 4텍셀 거리 0.7522–0.9331. 한 거리의 방향성은 모든 거리로 일반화되지 않는다.
- 제작 활용: 판재·다리의 길이 축을 먼저 지정한다 / 해당 면의 UV 기준축과 결 방향을 대응시킨다 / 짧은 색 변화와 큰 판재 색 덩어리를 별도 층으로 구성한다 / 결이 필요한 방향의 여러 거리 대비 및 실제 시안을 비교한다.
- 한계: 수치는 기존 16×16 표본 RGB 통계; 합격 임계값 아님. 원본 색·거칠기는 미확인.
- 미확인: wood_target_palette, wood_roughness_target
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M02]
- 기존 연결: 신규 주제

### R04-M03 — 목재 단면과 측면의 별도 처리

- 근거 범위: 4수종의 단면−측면 평균 Y는 참나무 +36.7351, 가문비 +43.3348, 자작 −35.8294, 껍질 벗긴 참나무 −14.6445. 원목 모델은 end/side 슬롯을 구분한다.
- 제작 활용: 각 부품의 길이 방향을 정한다 / 끝면과 길이 면을 구별한다 / 표본 및 대상 근거에 맞춰 단면 무늬·색·명암을 각각 선택한다 / 모델 회전 후 해당 끝면의 방향을 확인한다.
- 한계: 모든 단면이 밝다는 규칙은 반례 2종 때문에 성립하지 않는다. 원본 물성/광원 미확인.
- 미확인: wood_end_target_appearance
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M03]
- 기존 연결: 신규 주제

### R04-M04 — 판재 이음과 거친 목재의 표현

- 근거 범위: 기존 TEX01-R005/R002 연구와 B02-K08/K09에는 결 방향, 판재 구분·가상 경계 및 조각마다 결 재시작 문제가 기록되어 있다. 로컬 수정 결과는 이관 근거에서 제외한다.
- 제작 활용: 원본이 실제 개별 판재인지 관측한다 / 동일한 목재 계열의 팔레트 안에서 판별 편차를 준다 / 결 및 접합부 암부를 별개 변수로 다룬다 / 깊이 필요한 물리적 이음은 R05에 전달한다 / 동일 카메라·형상·UV로 변경 전후를 비교한다.
- 한계: 역사 시험은 복수 변수를 동시에 변경했으므로 개별 효과 미입증. 거칠기, 마모량, 픽셀 대비의 보편 수치 없음.
- 미확인: wood_roughness_target, wood_wear_amount, wood_variable_effect
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M04]
- 기존 연결: 신규 주제

### R04-M05 — 금속 표면의 명암과 부위별 구조

- 근거 범위: 금속 PNG 16개에서 철 블록 평균 Y 220.03, 원철 140.17, 모루 68.53; alpha255 3775/4096, alpha0 321/4096. 모루 4요소 및 본체/상면 슬롯 분리; 구리 격자는 큐브면 알파로 구멍 표현.
- 제작 활용: 대상 금속의 종류 및 표면 처리 근거를 별개로 확인한다 / 몸체·상면·가장자리·손잡이를 나눠 재질/무늬를 지정한다 / 필요한 실제 깊이와 알파 표현을 구분한다 / 관련 금속 표본의 명암 범위를 참고하되 원본에 맞춰 선택한다.
- 한계: 기존 소스 코드값은 반사율/광택/도장 확인이 아님. 구리 격자의 알파는 물리 충돌 구멍을 입증하지 않는다.
- 미확인: metal_target_finish, metal_reflectance
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M05]
- 기존 연결: 신규 주제

### R04-M06 — 가전 외장과 상태별 표면 슬롯

- 근거 범위: HC 오븐 4.0.3 모델 두 개의 부모 선언 동일, bottom/side 경로 유지, front/top만 on 상태별 교체. 8개 variant. 금속·콘크리트·테라코타는 명암 및 패턴 비교군.
- 제작 활용: 몸체·뚜껑·조작부·손잡이·버튼을 구분한다 / 상태별로 변경할 텍스처 슬롯과 유지할 슬롯을 나눈다 / 돌출·실제 두께는 R05 형상 후보로 연결한다 / 각 재질의 팔레트·대비·광택 인상은 근거가 확보된 값만 사용한다.
- 한계: 오븐 선언으로 도장·플라스틱의 실제 재질, 픽셀 표현이나 발광을 인증할 수 없다.
- 미확인: painted_metal_recipe, plastic_recipe, appliance_target_palette, appliance_runtime_light
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M06]
- 기존 연결: 신규 주제

### R04-M07 — 직물의 잔무늬와 색상 변형

- 근거 범위: 양털 9색의 위치별 밝기 순위 상관 0.999237–0.999991, 인접 V/H 1.7648–1.8116. 녹색 양털 16×16, 가시 RGB 39색, 평균 Y 98.3606, 표준편차 9.4571. HC 쿠션 후보의 기하 불변 표면 변경.
- 제작 활용: 목재와 직물의 재질 영역을 분리한다 / 직물의 반복 구조와 색상 팔레트를 독립 선택한다 / 같은 형상/UV에서 색과 무늬만 바꿔 비교한다 / 형상으로 필요한 볼록함이나 봉제 구조는 R05에 별도 전달한다.
- 한계: 양털은 직물 미세패턴 비교군이며 실제 직조, 가죽, 봉제선, 푹신함의 증명 아님.
- 미확인: fabric_target_palette, fabric_seam_pattern, leather_recipe
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M07]
- 기존 연결: knowledge-hc

### R04-M08 — 단색 표면·색상 변형·장식 패턴

- 근거 범위: 일반 염색 테라코타 5종의 동일 위치 명도 상관 r=0.955880–0.992976; 일반–유광 12쌍 r=-0.062656~-0.009486. 콘크리트 7색에서 14개 순열 통계의 유의 결과 0.
- 제작 활용: 같은 표면의 색 변형일 경우 기본 명암 구조를 보존하는 후보를 먼저 검토한다 / 독립 장식 도안은 별도 무늬로 취급한다 / 큰 반복이나 이음이 눈에 띄는지 비교한다 / 색 대비 통계를 물리적 광택 또는 무작위성 증명으로 사용하지 않는다.
- 한계: 실제 도장 금속/플라스틱과 동일 재질이라는 근거 없음; 통계 음성은 완전 무작위의 증명 아님.
- 미확인: ceramic_target_palette, stone_recipe, surface_gloss_recipe
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M08]
- 기존 연결: 신규 주제

### R04-M09 — 유리의 불투명·컷아웃·부분 알파 구분

- 근거 범위: 16×16 glass의 알파0=191, 255=65. 착색 유리 5종의 알파102=191, 155=5, 163=60이며 알파 패턴 동일. 정적 모델은 cube_all 상속으로 전체면에 해당 PNG를 사용.
- 제작 활용: 필요한 윤곽과 실제 두께를 구별한다 / 원본의 가시 색과 alpha0/부분/255 분포를 분리한다 / 이진 알파와 부분 알파를 별도 후보로 만든다 / 목표 게임/로더가 지원하는 렌더 방식과 중첩 결과는 별도 확인한다.
- 한계: 원본은 비공식 미러 기반 6개 PNG 및 정적 JSON, 실제 렌더 정렬 미확인. 틴티드 글라스의 Work 측정은 이번 직접 원문 확인 범위와 구분.
- 미확인: glass_target_alpha, glass_render_layer, glass_blend_order
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M09]
- 기존 연결: 신규 주제

### R04-M10 — 실제 프레임 기준 면별 텍셀 밀도

- 근거 범위: 정본 UV-RULE은 축별 실제 프레임 환산을 정의. AF S01/S02 각각 46/46면, 1-4-D 1522면 중 1458면 양축 1px/unit. UV 명시 생략은 기본값 계산 대상; 90/270도 면 회전은 축 교환.
- 제작 활용: 부모 기하와 자식 슬롯을 먼저 해석한다 / 실제 프레임 가로·세로와 UV 좌표계 범위를 지정한다 / UV 폭/높이를 텍셀 수로 환산하고 회전 후 해당 로컬 면 길이로 나눈다 / U,V 축의 밀도를 각각 기록한다 / 얇은 면의 양자화·비균일 밀도를 의도된 예외로 구분한다.
- 한계: 0 길이로 나누거나 UV 좌표를 실제 픽셀 좌표로 간주하지 않음. 실제 atlas/bake/filter는 별도.
- 미확인: target_texel_density, thin_face_quantization_choice
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M10]
- 기존 연결: knowledge-uv

### R04-M11 — UV 패턴 위상과 의도적인 경계

- 근거 범위: 가상 참나무 판자 LR 12.5417, TB 56.8333, 이웃 180도 TB 10.8333. 과거 조각마다 결 재시작 문제. 실제 계단 표본 북/동향에서 디딤판 점유 축은 변경되고 월드 U=X,V=Z 증가를 유지.
- 제작 활용: 표면을 연속 그룹과 독립 판재 그룹으로 나눈다 / 연속 면의 공통 원점을 정하고 부품 위치 차를 해당 표면의 UV 좌표계로 변환한다 / 방향·반전·면 회전과 블록상태 회전을 별도 기록한다 / 독립 판재의 의도된 이음은 유지한다 / 경계 픽셀 및 정면·사선의 실제 모습을 비교한다.
- 한계: 180도 가상 최적값을 게임 회전 규칙으로 사용하지 않음. 곡면·다른 UV 기준축에는 별도 계산. 실제 반복 타일링/uvlock은 목표 환경에 의존.
- 미확인: target_seam_threshold, target_world_uvlock_result
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M11]
- 기존 연결: knowledge-uv

### R04-M12 — 영두께 기하·영면적 UV·투명 영역 구분

- 근거 범위: 대표 1610면 중 UV 면적0 88건. HC 사이드 테이블 영두께 5요소 10면은 유효 UV이면서 완전 투명; 전체 비교의 11면과 다른 분모. AF 화단 상면 축별 밀도 1/6과 6 사례.
- 제작 활용: 요소 두께, 면의 실제 길이, UV 폭·높이, 프레임 크롭 alpha를 각각 기록한다 / UV 면적이 0이면 실측 픽셀/밀도 확정 불가로 분리한다 / 유효 UV의 투명 영역은 별개로 분류한다 / 영두께나 alpha0를 이유로 요소를 자동 삭제하지 않는다.
- 한계: 실제 렌더 가림 및 중첩과 오류 여부는 소스 값만으로 확정할 수 없음.
- 미확인: target_overlay_render_result
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M12]
- 기존 연결: knowledge-uv

### R04-M13 — 발광·애니메이션·Tint와 상태 변화

- 근거 범위: AF 램프의 4개 측면 UV 변화 및 실제 고정 배포 광량 0,5,10,15; 가마솥/싱크대 각각 수면 1면, 높이 15/16,14/16, tint index 0,-1, 32프레임. 고정 시야에서 수면 영역 1192/1308픽셀 변화, 빈 영역 0.
- 제작 활용: 기능 요청이 있을 때만 상태별 표면·UV·프레임 선언을 기록한다 / 프레임 폭/높이와 시간·보간·tint·광량은 서로 다른 속성으로 다룬다 / 표면 밝은 픽셀과 실제 광원 동작을 구별한다 / 필요한 경우 기존 게임 관측을 목표 버전과 비교한다.
- 한계: 실측은 고정 버전의 해당 표본에 한정. 새로운 가구의 광원/블렌딩/보간/Tint 지원을 자동 승인하지 않음.
- 미확인: target_light_level, target_animation_timing, target_tint_provider
- 원본 후보: [material_texture_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json) / records[id=R04-M13]
- 기존 연결: 신규 주제

### R05-G01 — 부품 역할·보호 범위 및 의미 판정

- 근거 범위: AF S01 요소 0–3은 2×5×2, 요소 4는 12×2×12, 요소 7은 8×9×0, 요소 8–9는 2×9×2. 기존 정본은 다리/좌판/등받이 후보를 위치로 추론하며 5–6의 역할은 미확인. B02-K02는 RW-389 목재 좌판을 쿠션으로 오해한 뒤 정정한 역사 기록.
- 제작 활용: 원본에서 전체 실루엣과 부품의 경계를 관찰한다 / 부품 ID마다 역할·재질·관측/추론·연결 대상·보호 여부를 구분한다 / 요소 번호가 바뀌어도 의미상 부품을 추적할 수 있게 요소 ID 목록을 연결한다 / 수정 범위를 형상/위치/재질/UV 단위로 독립 지정한다.
- 한계: 기하만으로 부품의 물성이나 역할을 확정할 수 없다. 역사 오판 기록은 보고서 파생 근거이며 모든 의자에 적용하는 구조 규격이 아니다.
- 미확인: target_part_role, hidden_part_geometry, protected_part_set
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G01]
- 기존 연결: knowledge-af, knowledge-hc

### R05-G02 — 전체 외형과 상대 비율·플레이어 스케일

- 근거 범위: 선택 AF 오크 의자 S01의 외형은 12×16×12 모델 단위, HC S06은 14×27.94672272×16.20876682, Macaw S08은 12.02×23.9×13. 동일 유형에서도 높이는 1, 약 1.747, 1.494블록으로 다르다. B02-K04의 좌판 8.6→6, 책상 13.5→12는 과거 시안값.
- 제작 활용: 모델 단위와 블록 단위를 기록한다(선택 Java 모델 16단위=1블록) / 회전 및 조립 이후 전체 bounds의 폭/높이/깊이를 구한다 / 동일 축척에서 주변 가구와 플레이어를 배치해 비교한다 / 좌판/상판의 높이 차와 점유 폭을 기록하고 실제 포즈와 별개로 평가한다.
- 한계: 정적 bounds는 충돌/실제 착석 위치가 아니다. 원본 2D 스프라이트의 픽셀을 정확한 3D 치수로 환산할 수 없음.
- 미확인: target_width, target_height, target_depth, target_seat_height, target_player_pose_anchor
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G02]
- 기존 연결: knowledge-style, knowledge-af

### R05-G03 — 판재의 두께·설치 높이·지지 구조

- 근거 범위: V02 반블록 두께 8, S13 커피테이블 상판 두께 2, Y=14~16. S12 중앙 지지대 4×14×4, Y=0~14. 대형 테이블 S15/S17/S19의 판재는 각각 3/4/5단위, Y=13~16/12~16/11~16. HC S17은 별도의 Y=16.1 영두께 오버레이를 갖는다. S18 독립 Macaw 탁자의 판재는 2단위이며 3단위 보조 구조가 그 아래에 있다.
- 제작 활용: 판재의 폭·깊이·두께·시작 Y를 독립 변수로 결정한다 / 고정한 상단 높이에서 판재 하단을 계산한다 / 지지대 및 앞치마의 실제 접점을 판재 하단에 맞춘다 / 영두께 오버레이와 실제 판재를 구분한다 / 연결 상태별 부품 구성이 바뀌는 경우 각 상태를 따로 기록한다.
- 한계: HC S17 외형 전체 높이 4.1과 판재 두께 4를 혼동하지 않는다. S18/S19의 두께 차이를 무시하고 모든 상태에서 상판이 동일하다고 일반화하지 않음.
- 미확인: target_plate_thickness, target_plate_height, target_support_layout
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G03]
- 기존 연결: plate, knowledge-v02, knowledge-s12, knowledge-s13

### R05-G04 — 본체 대비 상단 띠·뚜껑·돌출부 비율

- 근거 범위: Work 세탁기 시안은 받침 Y=0~1, 본체 Y=1~12, 뚜껑 Y=12~13, 뒤 조작부 Y=12~15. 본체 높이 11 대비 뚜껑 두께 1/11≈9.09%, 전체 높이 15 대비 1/15≈6.67%. 이는 실제 작성된 시안 수치이며 원본 치수가 아니다. Macaw S23 손잡이는 X=16~16.1, Y=12~13, Z=6~10.
- 제작 활용: 원본의 본체/상단 띠/뚜껑/조작판/손잡이를 분리한다 / 본체 높이와 전체 높이를 서로 다른 기준으로 둔다 / 각 부품의 상대 두께와 돌출량을 계산한다 / 상단 띠의 인상을 조작판 높이로 대신하지 않는다 / 지지·겹침·기능 및 실루엣을 비교한 뒤 필요한 요소만 수정한다.
- 한계: 이 수치는 Work 시안(4요소)이며 로컬 Codex 최종 시안과 다른 모델이다. 사용자 지적의 대상 치수를 복원한 것이 아님. 정확한 원본 두께/각도 미확인.
- 미확인: washer_target_upper_band_thickness, washer_target_lid_thickness, washer_target_panel_angle, target_protrusion_ratio
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G04]
- 기존 연결: 신규 주제

### R05-G05 — 설치 원점·피벗·점유·외형 분리

- 근거 범위: AF S01/S02 bbox Z는 2~14와 −7~5, 동일 크기 12×16×12. 기존 offset은 −9 이동. Macaw 서랍의 런타임 렌더 폭 1.00625블록과 충돌 폭 0.875블록은 다르다. B02-K03에는 설치 요청을 외형 깊이 변경으로 오해한 사례.
- 제작 활용: 로컬 좌표계·정면·설치 anchor·pivot·바닥 접촉면을 각각 기록한다 / 점유 블록과 시각 bounds/충돌을 독립 기록한다 / 위치 이동은 형상 재설계와 구분한다 / 조립 좌표로 변환 후 외형과 기준점 변화를 별개로 계산한다.
- 한계: 실제 게임 설치·착석 및 충돌은 목표 버전/상태에 따라 확인. 원본 맵 배치와 MC anchor 대응은 대상별 미확인.
- 미확인: target_anchor, target_pivot, target_front_vector, target_occupancy, target_collision_bounds
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G05]
- 기존 연결: knowledge-style, knowledge-af, offset

### R05-G06 — 직육면체·얇은 판·영두께 표면 구성

- 근거 범위: AF S01 등받이 후보 요소 7은 8×9×0. HC S06은 13요소 중 영두께 5개. HC 사이드 테이블 영두께 5요소의 실측 10면은 완전 투명했다. 동일 책장 PNG를 사용한 바닐라/모드 사례는 요소 1 대 10. Macaw S28은 10요소 31면.
- 제작 활용: 실제 두께와 깊이를 요구하는 부품은 입체 요소 후보로 둔다 / 평면 장식 또는 얇은 표면은 형식에서 지원되는 평면/얇은 판을 후보로 비교한다 / 면의 UV/알파와 기하 두께를 분리한다 / 정면·측면에서 깊이와 가림이 보존되는지 판단한다.
- 한계: 영두께와 영면적 UV, 투명 영역은 같은 의미가 아니다. 텍스처가 같아도 두 모델의 형상/시각 결과가 같지 않음.
- 미확인: target_plane_render_support, target_min_geometry_detail
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G06]
- 기존 연결: knowledge-af, knowledge-uv

### R05-G07 — 경사·곡면·둥근 모서리 선택

- 근거 범위: B02-K05에는 계단형 원, 분절 rod, 회전 얇은 판, 층별 쿠션 시도 및 과도한 계단/과매끈 표현 거절 기록. HC S06 요소 9의 로컬 크기 3×14×3, 조립 bbox Y=13.73852972~27.94672272, Z=13.00000233~17.20876682로 로컬 치수와 조립 경계가 다르다.
- 제작 활용: 원본 윤곽에서 경사 방향과 끝점·모서리의 중요도를 정한다 / 목표 형식에 맞춰 회전 판/분절 직육면체/계단형을 비교 후보로 선택한다 / 회전 원점·각도·접합점과 로컬/변환 후 bounds를 구분한다 / 작은 부품을 무조건 다단으로 나누지 않는다 / 같은 시점·축척에서 윤곽과 Minecraft 스타일을 비교한다.
- 한계: 기존 역사적 시도는 보편적으로 승인된 기법이 아니다. 조립 bbox만으로 정확한 회전 각/원점을 역산하지 않음.
- 미확인: target_rotation_format_limit, target_curve_segments, target_slope_angle, target_corner_profile
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G07]
- 기존 연결: 신규 주제

### R05-G08 — 방석의 볼륨과 부드러운 윤곽

- 근거 범위: HC S06/S07 요소 6은 12×2×13, Y=7~9, 쿠션 후보 요소 12는 10×2×12, Y=9~11. 두 상태의 해당 요소 형상은 같으며 6면 PNG/가시성이 변경된다. B02-K05의 층별 쿠션은 과거 시도.
- 제작 활용: 프레임과 좌판/방석 경계를 고정한다 / 방석의 폭/깊이/전체 두께와 중앙·가장자리 높이를 별도 변수로 지정한다 / 평평한 단일 판과 단계적으로 폭이 좁아지는 층별 형태를 비교 후보로 둔다 / 직물 명암은 R04-M07에 따라 따로 조정한다 / 실제 원본 윤곽과 부드러운 인상에 맞는 대안을 고른다.
- 한계: 10×2×12는 특정 모델의 평평한 요소 사례이지 볼록함의 정답이 아니다. 실제 게임 가시성·목표 방석 색·형태는 별도.
- 미확인: cushion_target_total_height, cushion_target_center_edge_delta, cushion_target_layer_count, cushion_target_edge_profile
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G08]
- 기존 연결: knowledge-hc, swap

### R05-G09 — 접촉·지지·정렬·끼움과 의도적 틈

- 근거 범위: AF S01 다리 Y=0~5와 좌판 Y=5~7, 좌판 Y=7과 기둥/등받이 후보 시작 Y=7. S12 중앙 지지대 Y=0~14와 상판 Y=14~16. B02-K06은 과거 SAT 검사 및 의도된 분리 기록, 역사 허용오차 0.025단위를 명시.
- 제작 활용: 연결할 두 부품 및 역할을 먼저 지정한다 / 맞닿는 면/축과 가로·세로 접촉 범위를 구한다 / 의도된 끼움·겹침·틈·분리 여부를 기록한다 / 회전부는 로컬 접촉이 아니라 변환 후 실제 면과 끝점을 비교한다 / 최종 접합의 시각적 정렬·지지 인상 및 원본에 없는 돌출을 별개로 확인한다.
- 한계: 계산 예시는 축정렬에 한정. SAT 통과, 좌표 일치, 물리적 안정성, 시각적 자연스러움은 서로 다른 판단. 과거 0.025를 공통 허용값으로 쓰지 않는다.
- 미확인: target_joint_gap, target_joint_tolerance, target_rotated_contact, target_joint_visual_acceptance
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G09]
- 기존 연결: knowledge-af, knowledge-s12, plate

### R05-G10 — 실제 형상과 표면 표현의 분담

- 근거 범위: AF S20/S21은 동일 1요소 경계/UV에서 앞면 PNG 변경, HC S22도 1요소. Macaw S23은 5요소와 손잡이 0.1×1×4. 책장은 동일 PNG에 요소 1/10. B02-K07은 용접선 표면 처리와 냉장고 내부 선반 평면화로 깊이감이 훼손된 사례.
- 제작 활용: 원본의 실루엣·깊이·구멍·가림·돌출 및 기능 요구를 구분한다 / 실제 윤곽을 바꾸는 부품은 모델 요소를 우선 비교한다 / 미세 표면 변화나 얕은 이음은 텍스처 후보로 비교한다 / 표면만 변경하는 상태는 기하 유지가 적합한지 검토한다 / 실제 가구를 알아볼 수 없는 단순화는 반례로 남긴다.
- 한계: AF 서랍 상태 사례로 실제 물리적 서랍 열림 깊이/애니메이션을 확정하지 않음. 평면화 실패는 보고 파생 경험.
- 미확인: target_required_depth, target_simplification_limit
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G10]
- 기존 연결: 신규 주제

### R05-G11 — 상태별 부품 조립과 연결형 가구

- 근거 범위: AF 오크 탁자는 인접/대각선에 따라 1~5 multipart 모델, 벤치는 1~2 모델을 선택한다. HC 코너 소파 S33→S34 8→6 요소, Macaw S35→S36 11→7 요소, PNG 경로 집합 유지. AF 벤치 S30→S31 10→7 요소, 46→34면.
- 제작 활용: 기본 모듈을 좌판/등받이/팔걸이/지지대로 나눈다 / 독립형/끝형/중간형/코너형에서 유지·제거·회전할 부품을 정의한다 / 이웃 위치·방향·연결 속성과 모델 선택을 연결한다 / 연결 모서리의 실제 지지와 틈을 비교한다 / 동일 텍스처를 써도 모델별 UV/배치는 별도 확인한다.
- 한계: 사례의 요소 수는 선택 상태와 적용 인스턴스 수다. 동일 bbox가 동일 요소를 의미하지 않으며 중복 제거 전 가림·상태·UV를 확인해야 함.
- 미확인: target_neighbor_connection_rule, target_corner_parts, target_connected_support
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G11]
- 기존 연결: 신규 주제

### R05-G12 — 다중 블록 가구와 표시·충돌 분리

- 근거 범위: HC Fancy Bed 코드에서 FOOT facing 방향에 HEAD를 배치. 북향 S37/S38 조립에서 머리 모델 Z−16 이동 후 발치 요소 11과 머리 요소의 8꼭짓점 일치, 스프라이트는 다른 6quad. 기존 런타임에서 바닐라 침대 1×0.5625×2(전용 렌더 36quad), HC 1×1×2(78quad), HC 머리/발치 낙하 정지 높이는 9/16블록.
- 제작 활용: 가구 전체의 기준 블록과 점유 칸/부품을 분리한다 / 머리/발치 등 구성 칸의 변환 및 인접 조건을 기록한다 / 상태별 표시 모델·전용 렌더·중복 위치 면을 구분한다 / 조립 bounds와 실제 충돌/기능을 따로 비교한다.
- 한계: 관측은 고정 버전 북향 사례. 9/16은 선택 HC 실제 낙하 정지 높이이며 모든 침대의 충돌 높이가 아니다. PZ 다중 타일 대응은 별도.
- 미확인: target_multiblock_anchor, target_multiblock_occupancy, target_multiblock_runtime, target_placement_collision
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G12]
- 기존 연결: 신규 주제

### R05-G13 — 복잡도 절감과 가림·표시 보존

- 근거 범위: 책장 동일 PNG 1 vs 10요소, S33/S34의 일부 동일 bbox 요소, HC 의자/사이드 테이블/선반의 투명 오버레이 및 이웃 유무 실제 관측 보고. 1-5-D 선택 표본 322개 cullface 선언 면. 성능 측정값은 이 원장들에서 확인되지 않았다.
- 제작 활용: 원본 정체성·부품·필요한 깊이와 상태별 표시를 보호한다 / 요소 수·면 수·텍스처 사용량을 비용의 관찰 가능한 지표로 기록한다 / 겹침/가림 후보가 있어도 역할·재질·UV·상태가 같은지 먼저 확인한다 / 단순화 전후의 실루엣과 인접 상태의 표시를 비교한다 / 실제 반복 배치 성능 문제가 생긴 경우에만 목표 환경에서 측정한다.
- 한계: 요소/면 수는 FPS 또는 메모리 비용의 직접 실측치가 아니다. 보편적인 최대 요소 수와 성능 예산 미확인.
- 미확인: target_geometry_budget, target_repeat_placement_performance, target_occlusion_effect
- 원본 후보: [geometry_part_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json) / records[id=R05-G13]
- 기존 연결: 신규 주제

### R06-D01 — 원본 식별과 방향·변형의 분리

- 근거 범위: 과거 앞뒤 혼동과 냉장고 후면 기능부를 문으로 판단한 사례가 보고됐다. Work의 두 가구는 원본 관찰과 별도 치수·방향 설계가 필요했다.
- 제작 활용: 원본 버전·타일 ID·가구 그룹·변형·확인 방향을 각각 기록한다. / 확인된 앞/뒤/옆/상면 및 가림 영역을 명시하고 서로 같은 대상임을 근거로 연결한다. / 정면 벡터·설치 칸·외형 범위는 분리한다. 첫 이미지나 이름으로 정면을 확정하지 않는다. / 관측하지 못한 방향의 구조와 치수는 UNKNOWN으로 남긴다.
- 한계: B02는 역사 보고 파생 근거. 이번 작업은 PZ 스프라이트 자체를 새로 확인하지 않았다.
- 미확인: target_pz_identity, target_front_vector, target_hidden_surfaces, target_variant_assembly
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D01]
- 기존 연결: knowledge-style

### R06-D02 — 원본 정체성과 Minecraft 스타일의 독립 판단

- 근거 범위: 정본은 원본 정체성과 Minecraft 스타일을 구분하며, Work에서는 실루엣·판재·UV 원리를 활용해도 정확한 원본 비율과 재질의 결정에 추가 관찰이 필요했다. B02에는 과도한 계단형/매끄러운 표현의 거절과 선반 평면화로 깊이감이 사라진 기록이 있다.
- 제작 활용: 원본의 식별 특징을 실루엣, 주요 부품 배치, 상대 비율, 재질 경계, 특징적 무늬로 분류한다. / 대상별 보호 특징과 단순화 허용 특징을 지정한다. 미관측 부위에는 확정 규칙을 부여하지 않는다. / 같은 크기에서 직육면체·얇은 판·분절/회전·표면 표현 대안을 비교한다. / Minecraft 조화는 기존 바닐라/모드의 비율·픽셀 스케일·형상 언어를 비교군으로 삼되 동일한 수치를 강제하지 않는다. / 정체성, 스타일, 기능 및 사용자 수용을 독립 판정한다.
- 한계: 스타일 선택은 종합 제안이며 합격 임계값이나 보편적인 요소 수가 아님.
- 미확인: target_identity_priority, target_allowed_simplification, target_style_acceptance
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D02]
- 기존 연결: knowledge-style

### R06-D03 — 의자·스툴의 유형별 디자인

- 근거 범위: 바닐라 계단 및 AF 선택 의자는 높이 1블록, HC·Macaw 선택 의자는 1블록 초과. AF 상태 이동에서는 46면 PNG·UV·화소가 유지되고 HC는 쿠션 후보의 6면을 교체했다.
- 제작 활용: 좌판·다리/받침·등받이·팔걸이·방석의 실제 존재와 역할을 먼저 구분한다. / 좌판 높이, 등받이 비율, 지지 구조, 플레이어 상대 크기를 독립적으로 선택한다. / 표면 교체와 구조 변경을 분리하며 원본에 없는 등받이 또는 쿠션을 일괄 추가하지 않는다.
- 한계: 표본 의자 높이는 착석 규격이 아니다. 방석의 목표 윤곽과 실제 착석 위치는 미확인.
- 미확인: chair_target_seat_height, chair_target_cushion_shape, chair_target_sit_pose
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D03]
- 기존 연결: knowledge-af, knowledge-hc

### R06-D04 — 소형·대형 탁자의 유형별 디자인

- 근거 범위: 같은 폭·깊이의 반블록과 Macaw 중앙형 판재 높이는 8/16와 2/16. 대형 식탁의 선택 지지 감소 상태는 3/16,4/16,5/16 두께 사례이며 AF 지지부는 상태별 조립 사례다.
- 제작 활용: 상판의 폭·깊이·높이·두께를 각각 선택한다. / 다리, 중앙 지지대, 하부 프레임, 연결 상태를 구분한다. / 원본에 보이는 판재 이음과 실제 틈을 구분하고 지지 관계를 유지한다. / 인접 확장형 탁자는 연결 상태별 지지 요소가 어떻게 달라지는지 기록한다.
- 한계: 수치는 특정 기존 표본이며 원본 탁자 규격 아님. 연결과 실제 물리적 지지는 별도.
- 미확인: table_target_top_thickness, table_target_support_layout
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D04]
- 기존 연결: knowledge-v02, knowledge-s12, knowledge-s13, plate

### R06-D05 — 수납장·책장·선반의 유형별 디자인

- 근거 범위: 바닐라 통/AF 서랍은 상태별 한 면 PNG 변경, Macaw 서랍은 5요소와 돌출 손잡이. 같은 bookshelf PNG를 쓰는 바닐라와 Macaw 모델은 1요소와 10요소. 실제 우클릭 GUI는 선택 바닐라 통과 AF 서랍에서 확인.
- 제작 활용: 닫힘/열림 표현과 실제 내부 공간의 요구를 먼저 구분한다. / 실제 손잡이 돌출, 선반 깊이, 빈 공간이 식별 특징이면 형상으로 보존할 대안을 검토한다. / 표면만 바뀌는 상태는 기하를 고정할 수 있으나 실제 수납·문 동작을 자동 인증하지 않는다. / 기본 상태와 연결형, 선택/충돌/GUI를 따로 기록한다.
- 한계: 실제 선반 구조 및 수납 용량·열림 애니메이션은 대상별. 동일 PNG는 동일 외형 증거가 아님.
- 미확인: storage_target_interior, storage_target_open_behavior, storage_target_capacity
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D05]
- 기존 연결: 신규 주제

### R06-D06 — 소파·벤치 및 침대의 유형별 디자인

- 근거 범위: HC/Macaw 코너 소파는 PNG 집합 유지, 요소 8→6/11→7; AF 벤치 등받이 제외 시 3요소 감소. 북향 바닐라 침대 1×0.5625×2와 HC 1×1×2블록, HC 머리/발치 낙하 정지 높이 9/16.
- 제작 활용: 좌석·등받이·팔걸이·쿠션·연결부의 역할을 분리한다. / 연결 방향별 불필요한 단부와 유지해야 할 면을 지정한다. / 침대는 머리/발치 및 두 칸의 배치 관계를 확인하고 렌더 높이와 충돌 높이를 따로 기록한다. / 모델에 보이는 형상, 실제 착석/수면 기능을 분리한다.
- 한계: 기존 표본의 요소 감소를 모든 코너에 적용하지 않는다. 대상 수면·착석·다칸 배치는 미확인.
- 미확인: sofa_target_connection, bed_target_assembly, target_sleep_behavior
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D06]
- 기존 연결: 신규 주제

### R06-D07 — 주방 설비·가전의 유형별 디자인

- 근거 범위: 가마솥/싱크대는 마른 면 서명을 유지하고 수면 1면 추가. HC 조리대 하부 PNG 경로 6면 변경 중 RGBA 변화 5면. HC 오븐은 동일 부모에 앞/윗면 슬롯만 lit 상태에 따라 변경하고 옆/밑 유지.
- 제작 활용: 본체·상판/뚜껑·상단 띠·테두리·조작부·손잡이·받침을 실제 역할에 따라 분리한다. / 상단 띠의 높이와 뒤쪽 조작부 높이를 독립적으로 선택한다. / 재질별 표면 및 상태 슬롯을 분리하며 실제 깊이/돌출과 개폐는 별도 판단한다. / 수면·조명·상호작용은 해당 대상에서 요청된 경우만 구현한다.
- 한계: 오븐 사례로 세탁기의 재질, 뚜껑 두께나 동작을 확정하지 않는다.
- 미확인: appliance_target_top_band, appliance_target_panel_angle, appliance_target_finish, appliance_target_operation
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D07]
- 기존 연결: 신규 주제

### R06-D08 — 조명·장식 및 기타 유형의 디자인

- 근거 범위: AF 램프는 같은 PNG의 4면 UV를 변경하고 실제 고정 배포에서 광량 0/5/10/15 확인. 바닐라 빈 화분, AF 화단, HC 화분은 크기와 조립 구조가 서로 다르다.
- 제작 활용: 광원 본체·받침·갓·장식의 역할과 재질을 구분한다. / 빛처럼 보이는 색과 실제 게임 광량을 별도로 기록한다. / 화분 등 장식은 용기와 내용물, 점유와 실제 외형을 분리한다. / 새로운 유형에는 기존 기법을 조합하되 유사 사례가 없으면 미확인 필드를 유지한다.
- 한계: 광량 관측은 AF 고정 런타임 배포만. 모든 가구 유형을 조사한 것이 아님.
- 미확인: lamp_target_light, decor_target_contents, unrepresented_type_guidance
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D08]
- 기존 연결: 신규 주제

### R06-D09 — 목표 형식·참조·Blockbench 편집 가능성

- 근거 범위: Work는 모델·PNG 및 12방향 오프라인 렌더를 만들었으나 Blockbench WebGL 초기화에 실패했다. 기존 런타임은 바닐라 침대 일반 JSON 0요소와 전용 렌더러 36quad의 차이 및 아이템 전용 표시 경로를 확인했다.
- 제작 활용: 목표 Minecraft 버전/로더/모델 형식과 Blockbench 프로젝트 형식을 명시한다. / 부모·텍스처 슬롯·면 UV·회전 및 모델 경로를 해석하고 지원하지 않는 특수 경로는 분리한다. / 편집용 모델과 게임 출력 파일을 별도로 보존한다. / 실제 앱에서 형상/텍스처 편집, 저장, 재열기, 재출력을 확인하고 JSON 검사 및 오프라인 렌더와 분리 판정한다.
- 한계: Work의 실패는 모델 전체의 불편집성을 의미하지 않는다. 로컬 Codex 실제 편집 결과는 별도 사용자 자료로 관리하고 이번 공개 후보에는 원본 파일이나 로컬 경로를 옮기지 않는다.
- 미확인: target_model_format, target_editor_compatibility, target_special_renderer
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D09]
- 기존 연결: 신규 주제

### R06-D10 — 블록상태·회전·표시와 실제 배치

- 근거 범위: HC 오븐 facing 4×lit 2의 8 variant; AF 탁자 조건별 multipart 조립. 북/동향 참나무 계단은 디딤판 점유 축이 바뀌지만 U=월드 X,V=월드 Z 증가가 유지되는 고정 관측.
- 제작 활용: 상태 속성, 유효 상태, 모델 선택/조립 조건과 회전/uvlock 선언을 표로 연결한다. / 요소 로컬 회전과 블록 전체 회전을 구분한다. / 방향별 정면, 설치 원점, 점유·외형 및 인접 연결을 확인한다. / 실제 월드에서 표시·UV·배치가 확인되기 전에는 선언/정적 계산의 증거 범위만 기록한다.
- 한계: 기존 계단 월드 UV 관측을 새로운 모델의 모든 면에 적용하지 않는다. 상태별 게임 효과 미확인.
- 미확인: target_blockstate_rules, target_rotation_mapping, target_world_uvlock, target_placement_result
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D10]
- 기존 연결: offset

### R06-D11 — 렌더 외형·선택·충돌·가구 기능

- 근거 범위: Macaw 선택 서랍 렌더 폭 1.00625블록, 충돌 폭 0.875블록. HC 북향 침대 렌더 높이 1블록 및 낙하 정지 높이 9/16블록. 바닐라 통/AF 서랍 GUI 실제 확인.
- 제작 활용: 정적 모델의 bounds와 엔진 선택/충돌 상자를 별개 값으로 관리한다. / 사용자가 요구한 착석·수납·개폐·수면 등 기능을 선언한다. / 필요한 기능에만 상호작용·앵커·상태·충돌 시험을 연결한다. / 시각 전용 시험팩은 실제 기능 구현으로 계산하지 않는다.
- 한계: 선택 표본·고정 게임 버전 한정. 해당 PZ 가구의 실제 기능과 신규 MC 구현은 미확인.
- 미확인: target_collision_shape, target_selection_shape, target_function_behavior
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D11]
- 기존 연결: 신규 주제

### R06-D12 — 시각 품질 비교 및 수정 전후 판단

- 근거 범위: Work의 78/78 면 정적 검사 및 12/12 필수 렌더는 통과했지만 정체성·스타일·정확한 비율과 재질은 확정되지 않았다. B02는 접촉 검사와 시각적으로 자연스러운 접합을 구분한다.
- 제작 활용: 동일 비교 대상과 원본에서 확인한 특징을 먼저 고정한다. / 제작물끼리는 같은 축척·카메라·조명·배경·방향으로 비교한다. 원본 스프라이트의 투영/조명이 다르면 비교 한계를 명시한다. / 실루엣·부품 비율·재질 경계·결/무늬·접합·MC 조화를 각각 판정하고 실패 이유를 남긴다. / 형상 수정과 텍스처 수정을 가능한 한 분리하고 비대상 특징을 보존한다. / 기술 검사, 앱 편집, 실제 게임, 사용자 승인 및 독립 검수는 각각 별도 상태로 유지한다.
- 한계: 이번에는 새 렌더·블라인드 평가·사용자 승인 없음. 기존 Work 검사 수는 디자인 통과율이 아니다.
- 미확인: target_visual_acceptance, target_user_approval, target_independent_review
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D12]
- 기존 연결: knowledge-style

### R06-D13 — 조건부 아이템·파티클·GUI 등 부가 기능

- 근거 범위: 고정 배포에서 아이템 선언 58/58은 기본 인벤토리 quad, 파티클 19/19는 블록 파괴 이벤트에서 실제 스프라이트 경로 확인. Macaw cabinet_door/drawer는 블록 아틀라스 조회 대체였지만 인벤토리에서 정상 표시.
- 제작 활용: 가구마다 아이템 표시, 파티클, GUI, 레시피, 사운드의 필요성을 개별 판단한다. / 블록/아이템 모델과 파티클 경로를 분리한다. 특정 아틀라스에서 미해결이라는 이유로 실제 모든 표시 경로가 실패했다고 판정하지 않는다. / 기존에 관측된 경로는 버전 및 문맥과 함께 참고하고 새 기능은 필요할 때만 확인한다. / 요구되지 않은 기능은 미결정으로 두고 실제 해당 없음이 확인되면 N/A로 구분한다.
- 한계: 58/58 및 19/19는 기존 고정 배포의 특정 조건. 신규 가구의 레시피/사운드/GUI 검증 아님.
- 미확인: target_item_display, target_particles, target_gui, target_recipe, target_sound
- 원본 후보: [design_identity_knowledge.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R06/design_identity_knowledge.json) / records[id=R06-D13]
- 기존 연결: 신규 주제

### R07-L01 — 개정·승인·권리 범위 활용

- 근거 범위: E06은 현재 E05 정본과 E04 보존판의 sealed lineage 조회를 지원한다. V2 계약은 승인된 이관 범위만 허용한다.
- 제작 활용: STATUS/HANDOFF로 기준 개정·작업 범위 확인 / 변경 대상 ID, 유지 대상, 근거 pin, 권리 및 승인 기록 / 같은 주제는 기존 ID와 연결; 새 주장에 근거·조건·반례·빈칸 부여 / R08에서 권리·명시 승인 범위를 확인한 행만 실제 이관; 과거 개정·판정 보존
- 한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.
- 미확인: future_revision_id, approved_candidate_scope, candidate_rights_disposition
- 원본 후보: [knowledge_links.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R07/knowledge_links.json) / procedures[id=R07-L01]
- 기존 연결: 신규 주제

### R07-L02 — 직접 주제 우선 검색과 근거 역추적

- 근거 범위: F01/Work 의자 및 offset 검색 15/15; wood grain, texel density 등은 무적중. 기존 reader는 메타데이터와 KNOWN 필드 문자열 검색 및 matched_fields를 제공한다.
- 제작 활용: 질문에서 가구 유형·부품·재질·기법·실패 사례를 구분 / 별칭 색인에서 직접 지식 우선, 보조 관련 지식은 필요한 경우만 조회 / 정본은 기존 reader page ID로, 후보는 해당 JSON 레코드 ID로 조회 / 원문 경로·ref·blob·locator는 후보의 source_ids/evidence 및 원장 pin을 따라 확인 / UNKNOWN은 필드 상태로 조회; 문자열 적중을 실제 빈칸으로 해석하지 않음
- 한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.
- 미확인: post_import_search_precision, post_import_unknown_slot_query
- 원본 후보: [knowledge_links.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R07/knowledge_links.json) / procedures[id=R07-L02]
- 기존 연결: 신규 주제

### R07-L03 — 제작 순서와 부품 보호 계획

- 근거 범위: R04~R06 후보는 원본 식별, 부품 보호, 비율·접합, 기하/표면 분담, UV, 품질 비교를 제공한다.
- 제작 활용: D01/D02로 원본 ID·방향·보호 특징·미관측 부위 지정 / G01/M01으로 부품 역할·재질 및 형상/UV/표면 변경 범위 구분 / D03~D08 유형을 선택하고 G02~G08의 필요한 치수·형상 판단 활용 / G10으로 기하/표면 분담, G09로 접합·틈·지지, 다칸은 G11/G12 / 관련 재질 M02~M09 및 UV M10~M12; 필요한 경우 M13 / D09/D10/D11/D13으로 출력 형식·상태·필요 기능 구분, D12 동일 조건 비교 / L01로 변경·검증·승인·미확인 기록 보존
- 한계: 후보 종합 절차; 실제 정본 검색·이관·제작 성공 증거 아님. 승인·권리·환경 조건 유지.
- 미확인: target_production_acceptance, target_workflow_effectiveness
- 원본 후보: [knowledge_links.json](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/a0d2fb9528919efa92cc6f7a1154ad3650f8bc79/project/encyclopedia/v2/results/F01/R07/knowledge_links.json) / procedures[id=R07-L03]
- 기존 연결: 신규 주제

## 이관 전 조건

- 단계별 UNKNOWN 125개(서로 다른 키 문자열 124개); 기존 594개는 보존. 이름 중복은 문맥 확인 없이 병합하지 않는다.
- 기존 D05 승인 및 writer는 FURNITURE-01 고정 범위에 한정. 신규 배치 승인 없이 확대할 수 없다. 후보 원장과 필드 초안은 실제 DB 패키지나 실행 영수증이 아니다. 승인 후 기존 schema/validator에 맞춘 최소 이관 경로 및 실제 scratch/원자성 검증이 필요하다. 기존 정본에서 사용하는 필드 타입 및 승인 검사 우회 금지.
- 로컬 사용자 작업에서 도출된 개선 주장은 공개 직접 근거와 분리해 R04-M04의 제안 사실에서 제외했다. 그 밖의 원본 자산/제한 자료/개인 경로는 이관 대상 아님.
- 공식 F01 PARTIAL, core 24/29 및 기존 정본/STATUS/main 유지. 실제 이관 0개.
