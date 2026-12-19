# F01-R04 — 재질·텍스처 및 UV 제작 지식 후보

**PASS (요구사항별 후보 작성 범위).** 사용자 지시대로 부족한 세부 정보는 빈칸(null/UNKNOWN)으로 남기고 다음 단계로 진행한다. 8개 요구사항 모두 후보 연결. 아래 13개 항목은 새로운 고유 연구 지식 수가 아니라 기존 연구의 제작용 종합 후보이다. 수치·기존 관찰과 제작 활용 제안을 분리했다. 실제 제작 검증, 원본 재분석, 정본 승인/이관은 수행하지 않았다.

## 제작 지식

### R04-M01 — 부품별 재질 지정과 수정 범위 보호

- 기존 근거: HC S06/S07에서는 쿠션 후보의 6면만 PNG·RGBA가 바뀌고 나머지 실측 52면은 유지. B02-K02는 목재 좌판을 패딩으로 오해했던 역사 보고 사례.
- 관련 요구: R01-K11, R01-K14 / Work: LK-004, LK-016, LK-025, LK-045, LK-061
- 제작 판단 절차:
  1. 대상 원본의 부품 이름·재질 관측·추론을 분리한다
  2. 부품별로 형상/UV/텍스처의 변경 허용 여부를 결정한다
  3. 수정 대상 외 면과 재질 슬롯을 유지한다
  4. 비교 시 실제 형상·UV·색상 변경을 각각 기록한다.
- 적용 예: 녹색 방석 의자는 목재 프레임과 방석을 별도 재질 그룹으로 설정. 직물만 바꾸는 시험에서는 프레임 형상·UV·텍스처를 고정하고, 볼록함을 바꿀 시험은 별도 수행.
- 한계: 부품의 실제 재질은 원본 근거에 따라 결정. 쿠션 후보의 재질 물성은 HC 모델만으로 확정할 수 없음.
- 미확인: 원본 부품의 실제 재질/보호 대상.
- 근거: [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json)
- 기존 정본 연결(중복 생성 금지): dict:method:swap, knowledge-hc

### R04-M02 — 목재의 결 방향과 무늬 규모

- 기존 근거: 판자 12종의 V/H RGB 차 비율은 2텍셀 거리 2.2076–3.1053, 4텍셀 거리 0.7522–0.9331. 한 거리의 방향성은 모든 거리로 일반화되지 않는다.
- 관련 요구: R01-K12, R01-K17 / Work: LK-020, LK-022
- 제작 판단 절차:
  1. 판재·다리의 길이 축을 먼저 지정한다
  2. 해당 면의 UV 기준축과 결 방향을 대응시킨다
  3. 짧은 색 변화와 큰 판재 색 덩어리를 별도 층으로 구성한다
  4. 결이 필요한 방향의 여러 거리 대비 및 실제 시안을 비교한다.
- 적용 예: 상판이 4개 판으로 보이는 탁자에서 각 판의 긴 방향에 결을 배치하고, 판별 명암 변화와 짧은 픽셀 변화를 따로 조정.
- 한계: 수치는 기존 16×16 표본 RGB 통계; 합격 임계값 아님. 원본 색·거칠기는 미확인.
- 미확인: 원본 목재의 목표 색상 팔레트; 원본 거칠기와 합격 수준.
- 근거: [S08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R005/REPORT.md), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)

### R04-M03 — 목재 단면과 측면의 별도 처리

- 기존 근거: 4수종의 단면−측면 평균 Y는 참나무 +36.7351, 가문비 +43.3348, 자작 −35.8294, 껍질 벗긴 참나무 −14.6445. 원목 모델은 end/side 슬롯을 구분한다.
- 관련 요구: R01-K12, R01-K17 / Work: LK-021
- 제작 판단 절차:
  1. 각 부품의 길이 방향을 정한다
  2. 끝면과 길이 면을 구별한다
  3. 표본 및 대상 근거에 맞춰 단면 무늬·색·명암을 각각 선택한다
  4. 모델 회전 후 해당 끝면의 방향을 확인한다.
- 적용 예: 나무 다리의 아래와 위 끝면에 측면 결을 그대로 늘이는 대신 독립 끝면 표현을 검토. 실제 잘린 판의 단면은 원목 나이테를 자동 적용하지 않는다.
- 한계: 모든 단면이 밝다는 규칙은 반례 2종 때문에 성립하지 않는다. 원본 물성/광원 미확인.
- 미확인: 해당 판재·다리의 실제 끝면 외형.
- 근거: [S09](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R007/REPORT.md)

### R04-M04 — 판재 이음과 거친 목재의 표현

- 기존 근거: Work LK-022의 로컬 수정 기록은 동일 기하·UV의 상판 네 판에서 판별 색·긴 결·어두운 이음 픽셀을 함께 바꿨으며, 판재 분리 인상이 개선됐다고 보고했다. B02-K08/K09에는 굵은 결·끝면 및 조각마다 결 재시작 문제 기록.
- 관련 요구: R01-K12, R01-K17 / Work: LK-022, LK-031
- 제작 판단 절차:
  1. 원본이 실제 개별 판재인지 관측한다
  2. 동일한 목재 계열의 팔레트 안에서 판별 편차를 준다
  3. 결 및 접합부 암부를 별개 변수로 다룬다
  4. 깊이 필요한 물리적 이음은 R05에 전달한다
  5. 동일 카메라·형상·UV로 변경 전후를 비교한다.
- 적용 예: 중형 탁자: 판마다 색조를 조금 구분하고 연결된 면은 결을 이어 주며 실제 이음 위치에만 어두운 픽셀을 배치하는 후보. 비교 시 한 번에 한 변수를 바꾸면 기여도 판별에 유리하다는 제안.
- 한계: 역사 시험은 복수 변수를 동시에 변경했으므로 개별 효과 미입증. 거칠기, 마모량, 픽셀 대비의 보편 수치 없음.
- 미확인: 원본 거칠기와 합격 수준; 마모·파손의 필요량; 결/팔레트/이음 변수별 실제 인상 효과.
- 근거: [S08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R005/REPORT.md), [S10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R002/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json)

### R04-M05 — 금속 표면의 명암과 부위별 구조

- 기존 근거: 금속 PNG 16개에서 철 블록 평균 Y 220.03, 원철 140.17, 모루 68.53; alpha255 3775/4096, alpha0 321/4096. 모루 4요소 및 본체/상면 슬롯 분리; 구리 격자는 큐브면 알파로 구멍 표현.
- 관련 요구: R01-K11, R01-K13, R01-K24 / Work: LK-023
- 제작 판단 절차:
  1. 대상 금속의 종류 및 표면 처리 근거를 별개로 확인한다
  2. 몸체·상면·가장자리·손잡이를 나눠 재질/무늬를 지정한다
  3. 필요한 실제 깊이와 알파 표현을 구분한다
  4. 관련 금속 표본의 명암 범위를 참고하되 원본에 맞춰 선택한다.
- 적용 예: 금속 가구 상판과 몸체를 구분하는 비교 출발점. 특정 철 블록 색을 모든 가공 금속에 고정하지 않는다.
- 한계: 기존 소스 코드값은 반사율/광택/도장 확인이 아님. 구리 격자의 알파는 물리 충돌 구멍을 입증하지 않는다.
- 미확인: 원본 금속 표면 처리 종류; 실제 반사율 또는 렌더 효과.
- 근거: [S05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-03/TEX03-R001/REPORT.md)

### R04-M06 — 가전 외장과 상태별 표면 슬롯

- 기존 근거: HC 오븐 4.0.3 모델 두 개의 부모 선언 동일, bottom/side 경로 유지, front/top만 on 상태별 교체. 8개 variant. 금속·콘크리트·테라코타는 명암 및 패턴 비교군.
- 관련 요구: R01-K11, R01-K13, R01-K24 / Work: LK-024, LK-006
- 제작 판단 절차:
  1. 몸체·뚜껑·조작부·손잡이·버튼을 구분한다
  2. 상태별로 변경할 텍스처 슬롯과 유지할 슬롯을 나눈다
  3. 돌출·실제 두께는 R05 형상 후보로 연결한다
  4. 각 재질의 팔레트·대비·광택 인상은 근거가 확보된 값만 사용한다.
- 적용 예: 세탁기 몸체 외장과 조작부를 분리하고, 실제 필요한 경우 표시등/조작부의 상태별 표면만 교체. 외장 도장 금속과 버튼 플라스틱의 레시피는 빈칸.
- 한계: 오븐 선언으로 도장·플라스틱의 실제 재질, 픽셀 표현이나 발광을 인증할 수 없다.
- 미확인: 도장 금속의 직접 입증된 가구용 표현 레시피; 플라스틱의 직접 입증된 가구용 표현 레시피; 원본 가전 외장과 버튼의 목표 색; 가전 상태의 실제 발광 여부.
- 근거: [S05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-03/TEX03-R001/REPORT.md), [S06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-06/TEX06-R007/REPORT.md), [S07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-07/TEX07-R007/REPORT.md), [S15](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/oven/oven.json), [S16](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/oven/oven_on.json), [S17](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/blockstates/oven.json)

### R04-M07 — 직물의 잔무늬와 색상 변형

- 기존 근거: 양털 9색의 위치별 밝기 순위 상관 0.999237–0.999991, 인접 V/H 1.7648–1.8116. 녹색 양털 16×16, 가시 RGB 39색, 평균 Y 98.3606, 표준편차 9.4571. HC 쿠션 후보의 기하 불변 표면 변경.
- 관련 요구: R01-K11, R01-K14 / Work: LK-025, LK-016, LK-061
- 제작 판단 절차:
  1. 목재와 직물의 재질 영역을 분리한다
  2. 직물의 반복 구조와 색상 팔레트를 독립 선택한다
  3. 같은 형상/UV에서 색과 무늬만 바꿔 비교한다
  4. 형상으로 필요한 볼록함이나 봉제 구조는 R05에 별도 전달한다.
- 적용 예: 녹색 방석의 잔무늬와 목재 프레임 결을 서로 다른 텍스처 영역으로 구성. 원본 녹색을 바닐라 green_wool의 평균값으로 강제하지 않는다.
- 한계: 양털은 직물 미세패턴 비교군이며 실제 직조, 가죽, 봉제선, 푹신함의 증명 아님.
- 미확인: 원본 천과 목재의 목표 색; 원본 봉제선과 직조 표현; 가죽의 직접 입증된 가구용 레시피.
- 근거: [S11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-04/TEX04-R001/REPORT.md), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)

### R04-M08 — 단색 표면·색상 변형·장식 패턴

- 기존 근거: 일반 염색 테라코타 5종의 동일 위치 명도 상관 r=0.955880–0.992976; 일반–유광 12쌍 r=-0.062656~-0.009486. 콘크리트 7색에서 14개 순열 통계의 유의 결과 0.
- 관련 요구: R01-K13, R01-K15 / Work: LK-026, LK-028
- 제작 판단 절차:
  1. 같은 표면의 색 변형일 경우 기본 명암 구조를 보존하는 후보를 먼저 검토한다
  2. 독립 장식 도안은 별도 무늬로 취급한다
  3. 큰 반복이나 이음이 눈에 띄는지 비교한다
  4. 색 대비 통계를 물리적 광택 또는 무작위성 증명으로 사용하지 않는다.
- 적용 예: 단색 세라믹 가구 여러 색 변형에서 명암 레이어를 공유하는 안과 독립 장식판 안을 분리.
- 한계: 실제 도장 금속/플라스틱과 동일 재질이라는 근거 없음; 통계 음성은 완전 무작위의 증명 아님.
- 미확인: 대상 세라믹 색상; 석재의 세부 유형별 제작 레시피; 실제 광택 표현의 근거.
- 근거: [S06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-06/TEX06-R007/REPORT.md), [S07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-07/TEX07-R007/REPORT.md)

### R04-M09 — 유리의 불투명·컷아웃·부분 알파 구분

- 기존 근거: 16×16 glass의 알파0=191, 255=65. 착색 유리 5종의 알파102=191, 155=5, 163=60이며 알파 패턴 동일. 정적 모델은 cube_all 상속으로 전체면에 해당 PNG를 사용.
- 관련 요구: R01-K15, R01-K24 / Work: LK-027
- 제작 판단 절차:
  1. 필요한 윤곽과 실제 두께를 구별한다
  2. 원본의 가시 색과 alpha0/부분/255 분포를 분리한다
  3. 이진 알파와 부분 알파를 별도 후보로 만든다
  4. 목표 게임/로더가 지원하는 렌더 방식과 중첩 결과는 별도 확인한다.
- 적용 예: 유리문에서 프레임의 실루엣·두께는 모델 요소, 유리의 투명도는 표면 후보로 검토. 투명 픽셀을 실제 통행/충돌 구멍으로 처리하지 않는다.
- 한계: 원본은 비공식 미러 기반 6개 PNG 및 정적 JSON, 실제 렌더 정렬 미확인. 틴티드 글라스의 Work 측정은 이번 직접 원문 확인 범위와 구분.
- 미확인: 대상 유리의 목표 알파; 목표 로더/게임 렌더 레이어; 실제 중첩 순서/블렌딩.
- 근거: [S18](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/vanilla_textures/by_stage/1-1-05/TEX05-R001/REPORT.md)

### R04-M10 — 실제 프레임 기준 면별 텍셀 밀도

- 기존 근거: 정본 UV-RULE은 축별 실제 프레임 환산을 정의. AF S01/S02 각각 46/46면, 1-4-D 1522면 중 1458면 양축 1px/unit. UV 명시 생략은 기본값 계산 대상; 90/270도 면 회전은 축 교환.
- 관련 요구: R01-K16, R01-K17 / Work: LK-029, LK-030, LK-034
- 제작 판단 절차:
  1. 부모 기하와 자식 슬롯을 먼저 해석한다
  2. 실제 프레임 가로·세로와 UV 좌표계 범위를 지정한다
  3. UV 폭/높이를 텍셀 수로 환산하고 회전 후 해당 로컬 면 길이로 나눈다
  4. U,V 축의 밀도를 각각 기록한다
  5. 얇은 면의 양자화·비균일 밀도를 의도된 예외로 구분한다.
- 적용 예: 예: UV 좌표계 폭 16, 실제 프레임 폭 32px, UV 폭 6이면 12px. 로컬 대응 길이 12단위면 1px/단위. UV 회전 90도이면 대응 축을 바꿔 계산. 계산 예시이지 강제 밀도 아님.
- 한계: 0 길이로 나누거나 UV 좌표를 실제 픽셀 좌표로 간주하지 않음. 실제 atlas/bake/filter는 별도.
- 미확인: 대상별 선택 밀도; 대상 얇은 면의 실제 양자화 선택.
- 근거: [S19](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-4/entry02/REPORT.md), [S21](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-5/B/CASES.csv), [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md)
- 기존 정본 연결(중복 생성 금지): dict:uv:frame, knowledge-uv

### R04-M11 — UV 패턴 위상과 의도적인 경계

- 기존 근거: 가상 참나무 판자 LR 12.5417, TB 56.8333, 이웃 180도 TB 10.8333. 과거 조각마다 결 재시작 문제. 실제 계단 표본 북/동향에서 디딤판 점유 축은 변경되고 월드 U=X,V=Z 증가를 유지.
- 관련 요구: R01-K12, R01-K16, R01-K17 / Work: LK-031, LK-032
- 제작 판단 절차:
  1. 표면을 연속 그룹과 독립 판재 그룹으로 나눈다
  2. 연속 면의 공통 원점을 정하고 부품 위치 차를 해당 표면의 UV 좌표계로 변환한다
  3. 방향·반전·면 회전과 블록상태 회전을 별도 기록한다
  4. 독립 판재의 의도된 이음은 유지한다
  5. 경계 픽셀 및 정면·사선의 실제 모습을 비교한다.
- 적용 예: 동일 평면, 같은 결 방향, 같은 1px/단위의 면 두 개가 X축으로 8단위 떨어져 있다면 공통 좌표계에서 두 번째 면의 U를 8px 이동하는 계산 예시. 회전/반전/다른 밀도는 대응축 변환 필요.
- 한계: 180도 가상 최적값을 게임 회전 규칙으로 사용하지 않음. 곡면·다른 UV 기준축에는 별도 계산. 실제 반복 타일링/uvlock은 목표 환경에 의존.
- 미확인: 시각 이음 합격 기준; 목표 상태의 실제 월드 UVlock.
- 근거: [S10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/vanilla_textures/by_stage/1-1-01/TEX01-R002/REPORT.md), [S14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/project/encyclopedia/v2/results/B02/experience_requirements.json), [S19](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-4/entry02/REPORT.md), [S20](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md)

### R04-M12 — 영두께 기하·영면적 UV·투명 영역 구분

- 기존 근거: 대표 1610면 중 UV 면적0 88건. HC 사이드 테이블 영두께 5요소 10면은 유효 UV이면서 완전 투명; 전체 비교의 11면과 다른 분모. AF 화단 상면 축별 밀도 1/6과 6 사례.
- 관련 요구: R01-K16, R01-K24 / Work: LK-033
- 제작 판단 절차:
  1. 요소 두께, 면의 실제 길이, UV 폭·높이, 프레임 크롭 alpha를 각각 기록한다
  2. UV 면적이 0이면 실측 픽셀/밀도 확정 불가로 분리한다
  3. 유효 UV의 투명 영역은 별개로 분류한다
  4. 영두께나 alpha0를 이유로 요소를 자동 삭제하지 않는다.
- 적용 예: 장식 오버레이는 실제 크기/면 UV/알파/가림 영향을 따로 확인하고, 가구 수정 시 의도된 표면을 보존.
- 한계: 실제 렌더 가림 및 중첩과 오류 여부는 소스 값만으로 확정할 수 없음.
- 미확인: 대상 오버레이 실제 렌더.
- 근거: [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md), [S19](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-4/entry02/REPORT.md)

### R04-M13 — 발광·애니메이션·Tint와 상태 변화

- 기존 근거: AF 램프의 4개 측면 UV 변화 및 실제 고정 배포 광량 0,5,10,15; 가마솥/싱크대 각각 수면 1면, 높이 15/16,14/16, tint index 0,-1, 32프레임. 고정 시야에서 수면 영역 1192/1308픽셀 변화, 빈 영역 0.
- 관련 요구: R01-K24 / Work: LK-011, LK-012, LK-032, LK-041
- 제작 판단 절차:
  1. 기능 요청이 있을 때만 상태별 표면·UV·프레임 선언을 기록한다
  2. 프레임 폭/높이와 시간·보간·tint·광량은 서로 다른 속성으로 다룬다
  3. 표면 밝은 픽셀과 실제 광원 동작을 구별한다
  4. 필요한 경우 기존 게임 관측을 목표 버전과 비교한다.
- 적용 예: 작동 중 표시등의 밝은 픽셀은 시각 표면 표현으로 만들 수 있으나 실제 빛 방출은 별도 기능 설정과 근거 필요. 물 표면은 기존 수면 사례의 추가 면·프레임 구성 참고.
- 한계: 실측은 고정 버전의 해당 표본에 한정. 새로운 가구의 광원/블렌딩/보간/Tint 지원을 자동 승인하지 않음.
- 미확인: 대상 발광 수준; 대상 애니메이션 시간/보간; 대상 Tint 제공자/조건.
- 근거: [S12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-4/entry03/REPORT.md), [S13](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/5391f6f0d9d1c52522cac678de807a6c31250255/research/furniture_mods/phase_1-5/C/REPORT.md), [S20](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/81e0a6cdffe56068059b536bc8c8775d8ceca1e1/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md)

## 빈칸 및 재개 조건

| 미확인 필드 | 값 | 필요할 때 확인 |
|---|---|---|
| 원본 부품의 실제 재질/보호 대상 | UNKNOWN | PZ 원본 정보 |
| 원본 목재의 목표 색상 팔레트 | UNKNOWN | PZ 원본 정보 |
| 원본 거칠기와 합격 수준 | UNKNOWN | PZ 원본/사용자 비교 |
| 해당 판재·다리의 실제 끝면 외형 | UNKNOWN | PZ 원본 정보 |
| 마모·파손의 필요량 | UNKNOWN | 원본 관측 |
| 결/팔레트/이음 변수별 실제 인상 효과 | UNKNOWN | 필요시 제한 비교 |
| 원본 금속 표면 처리 종류 | UNKNOWN | 원본 근거 |
| 실제 반사율 또는 렌더 효과 | UNKNOWN | 필요한 경우에만 확인 |
| 도장 금속의 직접 입증된 가구용 표현 레시피 | UNKNOWN | 관련 직접 사례 또는 제한 연구 |
| 플라스틱의 직접 입증된 가구용 표현 레시피 | UNKNOWN | 관련 직접 사례 또는 제한 연구 |
| 원본 가전 외장과 버튼의 목표 색 | UNKNOWN | PZ 원본 정보 |
| 가전 상태의 실제 발광 여부 | UNKNOWN | 게임 기능 요청 시 |
| 원본 천과 목재의 목표 색 | UNKNOWN | PZ 원본 정보 |
| 원본 봉제선과 직조 표현 | UNKNOWN | PZ 원본/필요시 비교 |
| 가죽의 직접 입증된 가구용 레시피 | UNKNOWN | 해당 가구 필요 시 |
| 대상 세라믹 색상 | UNKNOWN | PZ 원본 정보 |
| 석재의 세부 유형별 제작 레시피 | UNKNOWN | 기존 관련 자료를 실제 필요 시 조회 |
| 실제 광택 표현의 근거 | UNKNOWN | 필요시 제한 연구 |
| 대상 유리의 목표 알파 | UNKNOWN | 원본 및 목표 표현 |
| 목표 로더/게임 렌더 레이어 | UNKNOWN | 필요시 환경 확인 |
| 실제 중첩 순서/블렌딩 | UNKNOWN | 필요시 환경 확인 |
| 대상별 선택 밀도 | UNKNOWN | 제작 시 결정 |
| 대상 얇은 면의 실제 양자화 선택 | UNKNOWN | 제작 시 결정 |
| 시각 이음 합격 기준 | UNKNOWN | 사용자/대상 비교 |
| 목표 상태의 실제 월드 UVlock | UNKNOWN | 필요시 게임 확인 |
| 대상 오버레이 실제 렌더 | UNKNOWN | 필요시 게임 확인 |
| 대상 발광 수준 | UNKNOWN | 기능 요구 시 |
| 대상 애니메이션 시간/보간 | UNKNOWN | 기능 요구 시 |
| 대상 Tint 제공자/조건 | UNKNOWN | 기능 요구 시 |

## 요구사항별 후보 연결

| ID | 후보 |
|---|---|
| R01-K11 | R04-M01, R04-M05, R04-M06, R04-M07 |
| R01-K12 | R04-M02, R04-M03, R04-M04, R04-M11 |
| R01-K13 | R04-M05, R04-M06, R04-M08 |
| R01-K14 | R04-M01, R04-M07 |
| R01-K15 | R04-M08, R04-M09 |
| R01-K16 | R04-M10, R04-M11, R04-M12 |
| R01-K17 | R04-M02, R04-M03, R04-M04, R04-M10, R04-M11 |
| R01-K24 | R04-M05, R04-M06, R04-M09, R04-M12, R04-M13 |

도장 금속, 플라스틱, 가죽은 직접 레시피를 확인하지 못했으므로 빈칸. 기존 금속·세라믹·콘크리트 및 오븐 상태 구조를 비교 근거로만 사용한다. 실제 원본 색/비율/재질은 PZ 백과사전과 연계. 조건부 게임 기능은 해당 가구에서 필요할 때만 확인한다. 기존 swap 및 UV-RULE과 중복되는 부분은 확장 연결 후보로 보존한다. 다음 R05 형상·부품 비율. R01–R08 순서 유지. 공식 F01 PARTIAL, core 24/29, SQLite/main 불변.
