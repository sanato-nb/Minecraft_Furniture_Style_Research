# F01-R02 — 기존 연구에서 필요한 제작 지식 확보

**PASS (선별된 기존 자료 조사 범위)**. Work 61개 후보와 R01의 요구사항 30개를 재사용했다. 기존 자료에 답이 없는 것처럼 보였던 가전 분야를 먼저 찾고, 목재·직물·금속·형상/UV의 필요한 기존 원문을 직접 읽었다. 기존 지식 전체 재감사 및 승인 이관은 아니다. 10개 근거 묶음은 새로운 10개 고유 연구 지식 수를 의미하지 않는다. 사실과 제작 활용 제안을 분리했다.

## 주요 발견: 대표 비교에서 누락되었던 가전 사례

1-3-D의 전체 정규화 상태 원장 1,158행에서 명칭 검색으로 Handcrafted 오븐을 발견했다. 1-3-F의 텍스처 인계에는 오븐 6개 경로가 있고 1-3-E 대표 47상태에는 검색 일치가 없었다. 고정 HC 4.0.3/MC 1.21.1의 모델 2개와 블록상태 1개를 직접 읽어 앞면·윗면 상태별 텍스처 교체, 옆면·밑면 유지, 동일 부모 선언, 8 variant를 확인했다. 새 모드 연구나 렌더링을 시작하지 않고 기존 범위에 존재한 자료를 제작에 활용할 수 있게 찾은 것이다. 텍스처 실제 화소·재질·조명·부모 기하·게임 효과는 이번에 확인하지 않았다. 이름 검색은 세탁기/플라스틱 등의 전체 부재 증명이 아니다.

## 근거와 제작 활용

### R02-P01 가전의 부위별 표면 분리와 상태 표현
- 요구사항: R01-K10, R01-K13, R01-K19, R01-K22, R01-K24 / 기존 후보: LK-006, LK-024, LK-052
- 기존 자료에서 확인한 사실: 1-3 D 원장 1,158개 상태의 명칭 검색에서 HC oven 1개 일치. 1-3 F 인계 2,256개 텍스처/버전 조합에서 오븐 6개(1684~1689). 1-3 E 47개 대표 상태에는 명칭 일치 0. 실제 HC oven/oven_on 두 모델은 같은 orientable_with_bottom 부모, bottom/side 동일 경로, front/top만 별도 on 경로; facing 4 × lit 2의 8개 variant, 동/남/서 회전 90/180/270, 북은 회전 생략.
- 제작 활용 제안: 본체 표면을 부위별 슬롯으로 나누고 상태에 따라 바뀌는 표면만 교체하는 사례로 활용. 실제 돌출과 깊이가 필요한 부품은 별도 형상으로 비교한다.
- 제한: 직접 선언 확인. PNG 화소/실제 외장 재질/동일 부모의 실제 1.21.1 기하/게임 동작 미확인. 다른 기기의 존재 부정 아님. 외장 표면 표현에 관한 K13 충분 판정 불가.
- 출처: [S01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-3/D/D_BLOCKSTATES.csv), [S02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-3/F/1-3_TEXTURE_UV_HANDOFF.csv), [S03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-3/E/E_SAMPLE_SELECTION.csv), [S04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-3/B/SOURCE_REGISTRY.csv), [S15](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/oven/oven.json), [S16](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/oven/oven_on.json), [S17](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/blockstates/oven.json)

### R02-P02 금속 표면은 단일 팔레트가 아니다
- 요구사항: R01-K10, R01-K13, R01-K24 / 기존 후보: LK-023, LK-024
- 기존 자료에서 확인한 사실: 16×16 금속 PNG 16개: alpha255 3775, alpha0 321, 중간 alpha 0. iron_block 평균 Y 220.03, raw_iron_block 140.17, anvil 68.53. copper_grate 77/256 투명, cube_all; iron_trapdoor 3단위 판; anvil 4요소, 본체·상면 슬롯 분리.
- 제작 활용 제안: 금속의 색/명암과 부품 기능을 각각 결정하고 얕은 구멍·패턴 표현과 실제 깊이 필요성을 구분. 도장 외장을 무조건 철 블록 팔레트로 만들지 않음.
- 제한: 역사 1.21.11 비공식 미러 정적 소스 통계. 실제 도장/플라스틱/반사율, 충돌은 증명되지 않음.
- 출처: [S05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-03/TEX03-R001/REPORT.md)

### R02-P03 단색 표면과 장식 패턴 분리
- 요구사항: R01-K13, R01-K15 / 기존 후보: LK-024, LK-026, LK-028
- 기존 자료에서 확인한 사실: 염색 일반 테라코타 5종 내부 10쌍 위치별 명도 r=0.955880~0.992976, 일반 6종 대 유광 2종 12쌍 r=-0.062656~-0.009486. 콘크리트 7색 14개 순열 통계에서 보정 전후 유의 0.
- 제작 활용 제안: 낮은 대비의 표면 명암 패턴과 강한 장식 무늬를 구분하는 비교 대조군. 같은 표면의 색 변형은 패턴을 유지하는 대안을 검토.
- 제한: 도장 금속 또는 플라스틱 자체의 증거 아님. 음성 통계 결과는 무작위나 무봉합 증명 아님.
- 출처: [S06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-06/TEX06-R007/REPORT.md), [S07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-07/TEX07-R007/REPORT.md)

### R02-P04 목재 결의 방향과 공간 규모
- 요구사항: R01-K12, R01-K17 / 기존 후보: LK-020, LK-022
- 기존 자료에서 확인한 사실: 판자 12종 V/H d2=2.2076~3.1053, d4=0.7522~0.9331; d8 11/12가 1 미만. Macaw 오크 의자 S08/S09 범위 실측 59면은 바닐라 오크 원목/껍질 벗긴 오크 원목 참조.
- 제작 활용 제안: 길이 방향 결, 짧은 명암 변화, 넓은 판 간 색 덩어리를 독립 선택. 실제 면의 UV 방향과 패턴 규모를 따로 확인.
- 제한: 방향 대비 수치는 소스 RGB 통계이지 거친 목재의 합격 기준이 아님.
- 출처: [S08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R005/REPORT.md), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)

### R02-P05 목재 단면·측면 명암의 반례
- 요구사항: R01-K12, R01-K17 / 기존 후보: LK-021
- 기존 자료에서 확인한 사실: 4종 원목 단면−옆면 평균 Y: oak +36.7351, spruce +43.3348, birch -35.8294, stripped_oak -14.6445. 모델은 end/side 슬롯 구분.
- 제작 활용 제안: 다리나 판재의 길이 방향과 끝면을 먼저 구별한 다음, 재질과 표면에 맞는 각각의 명암/무늬를 선택.
- 제한: 실제 오래된 탁자 단면의 물성·색상 또는 일률적 밝기 차이로 일반화 금지.
- 출처: [S09](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R007/REPORT.md)

### R02-P06 UV 경계와 의도된 판재 이음
- 요구사항: R01-K09, R01-K12, R01-K16, R01-K17 / 기존 후보: LK-031, LK-015
- 기존 자료에서 확인한 사실: oak_planks 가상 좌우 경계 RGB차 12.5417, 상하 56.8333; 가상 180도 이웃 상하 10.8333. B02-K09 조각마다 결 재시작 보고.
- 제작 활용 제안: 연속된 목재 면에는 공통 패턴 원점 또는 위치별 오프셋, 독립 판재에는 의도된 이음을 선택. UV의 회전과 실제 방향을 분리.
- 제한: 가상 회전값을 실제 blockstate 또는 보편적 최적 회전으로 쓰지 않음. 제작 적용 절차는 종합 후보.
- 출처: [S10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R002/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json)

### R02-P07 천의 무늬와 방석의 외형 분리
- 요구사항: R01-K08, R01-K11, R01-K14 / 기존 후보: LK-016, LK-017, LK-025, LK-049
- 기존 자료에서 확인한 사실: 양털 9색의 밝기 순위 상관 0.999237~0.999991, V/H 1.7648~1.8116, green 39색. HC 쿠션 설정 전후 형상 지문 동일, 대상 6면 투명→가시, 나머지 실측 52면 불변. B02-K05 층별 쿠션과 계단형/분절의 역사 시도.
- 제작 활용 제안: 재질 교체와 실제 볼록함 조정을 별개로 설계하고 프레임·비대상 표면을 보호. 같은 면적에서 높이/모서리/윤곽과 명암을 비교.
- 제한: 양털이 실제 방석 직물 또는 목표 볼록량을 입증하지 않음. 층별 쿠션은 역사 시도이며 승인된 정답 아님.
- 출처: [S11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-04/TEX04-R001/REPORT.md), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json)

### R02-P08 형상과 표면의 선택 및 상대 두께
- 요구사항: R01-K04, R01-K06, R01-K09, R01-K10, R01-K19 / 기존 후보: LK-005, LK-006, LK-007, LK-014, LK-019
- 기존 자료에서 확인한 사실: 상판 3/16,4/16,5/16의 고정 대형 탁자 비교; Macaw 독립 서랍 5요소, 손잡이 로컬 0.1×1×4; AF 서랍 앞면만 변화, 밝기 표준편차 21.8728→39.9912; 바닐라/모드 책장 동일 PNG, 1 vs 10요소. HC 조리대 상판 6면 유지, 하부 6면 PNG 변경.
- 제작 활용 제안: 실루엣·실제 돌출·공간 깊이는 형상 후보, 얕은 상태 변화와 무늬는 표면 후보. 몸체·상판·덮개·테두리·조작판의 크기와 상대 비율을 따로 정한다.
- 제한: 수치를 세탁기 치수나 특정 실루엣의 규격으로 사용하지 않음. 손잡이 축은 로컬 단위.
- 출처: [S05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-03/TEX03-R001/REPORT.md), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md), [S13](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-5/C/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json)

### R02-P09 접합과 보호 범위
- 요구사항: R01-K02, R01-K09, R01-K11, R01-K30 / 기존 후보: LK-004, LK-015, LK-018, LK-045
- 기존 자료에서 확인한 사실: B02-K02 RW-389 역할 오판 사례 및 K06 접촉/정렬/의도적 틈 기록, K07 냉장고 선반 평면화 실패, K08 재질 보호 및 표면 표현 경험. 1-4의 상태쌍에서 특정 요소 외 나머지 면이 유지되는 사례.
- 제작 활용 제안: 가구별 부품-재질·역할·보호 범위를 고정하고 지지/접촉/끼움/틈을 기록. 비대상 형상과 표면을 유지하며 수정 전후 비교.
- 제한: B02는 역사 보고서 파생 근거; 실제 원본과 당시 사용자 승인 범위는 별도. 접촉 통과는 시각적 성공 아님.
- 출처: [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)

### R02-P10 텍셀 밀도와 영두께/투명 예외
- 요구사항: R01-K06, R01-K10, R01-K16, R01-K17, R01-K24 / 기존 후보: LK-029, LK-030, LK-033
- 기존 자료에서 확인한 사실: 모드 측정 1522면 중 1458면 축별 1px/model unit. AF 화단 상자 두 측면 부품의 위쪽 면 축별 밀도 1/6과 6. HC 0두께 요소 유효 UV의 전체 투명 사례. 표본 47상태 1610면 중 88 UV 면적0.
- 제작 활용 제안: 면의 두 축마다 실제 PNG 프레임과 UV 환산, 얇은 면이나 특수 면은 별도 조건. 영두께 기하/영면적 UV/투명 픽셀을 별도 분류.
- 제한: 모든 면에 1:1을 강제하지 않음. 실제 가림, game bake, mipmap 미확인.
- 출처: [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)

## 다음

목재·방석·부품 비율 및 조립은 먼저 기존 지식을 종합한다. 도장 금속·플라스틱·가죽의 검증된 실제 표현은 아직 미확인으로 두고, 필요한 경우 기존 연구에서 관련 사례를 더 선별한 후 제한 비교를 고려한다. 원본 대상의 비율/질감은 PZ 지식 영역으로 분리한다. 추가 원본 PZ 분석 및 신규 모드 생산은 이번 범위 밖이다. Work/Codex 원본 전체 재조사 및 새 검증 도구 불필요. 비공개 VAN 파생 5개는 기존 별도 자료로 유지하며 공개 자료에 추가하지 않았다.

다음 R03에서 실제 부족 원인과 충분성/우선순위를 분류한다. R01~R08 순서는 변경하지 않는다. 정본, 기존 공식 STATUS, main, 이전 판정 불변. F01 공식 PARTIAL 유지.
