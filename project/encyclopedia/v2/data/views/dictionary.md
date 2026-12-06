# 가구 제작 지식 백과사전 — 공통 기법 및 비교 사전

정본 개정: E05-FURNITURE-01-DICTIONARY-1

첫 번째 승인 배치의 역사 연구에 한정한다. 아래 목차는 개방형이며 새로운 기법을 금지하거나 제작 방식 하나를 강제하지 않는다. 기존 5개 개별 도감은 E04 판본의 동일 값과 페이지 매핑을 유지한다.

## 목차
- 상태별 요소 이동 — offset
- 부품 재질 교체 — swap
- 판재 두께와 높이 분리 — plate
- 의자 — 구조와 표면 변형 비교
- 테이블과 판재 — 지지 구조 및 상태 비교
- 부품과 접합 — 다리·좌판·등받이·상판
- 재질 — 부품 표면과 텍스처 교체
- UV — 실제 프레임 텍셀과 로컬 면 크기
- 스타일 — 좀보이드 식별성과 마인크래프트 조화
- 실패·반례 및 검증 보류 사전

## 1. 공통 기법 정의 (단일 ID 재사용)

### 상태별 요소 이동 (offset)
동일 형상의 조립 좌표를 이동 [AF-DELTA, AF-FACES, AF-VERSION]
- 1. 부품과 기준 좌표 고정 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증 / 근거: AF-DELTA, AF-FACES, AF-VERSION
- 2. 각 요소의 시작점과 끝점 Z에서 9 빼기 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증 / 근거: AF-DELTA, AF-FACES, AF-VERSION
- 3. 로컬 UV·PNG와 배치 대조 / 조건: 두 북향 상태. 다른 variant 및 게임 배치는 미검증 / 근거: AF-DELTA, AF-FACES, AF-VERSION
- 선행 조건: 같은 가구·변형·방향의 상태 및 좌표계가 비교 가능할 때 [AF-DELTA, AF-FACES, AF-VERSION]
- 적용 조건: 위치만 변경하는 상태에서 크기 및 로컬 UV 유지; 다른 상태나 실제 충돌에는 일반화 금지 [AF-DELTA, AF-FACES, AF-VERSION]
- 한계: 두 북향 상태. 다른 variant 및 게임 배치는 미검증 [AF-DELTA, AF-FACES, AF-VERSION]
- 변수 delta_z: -9 model_unit (S01/S02 only)
- 명시적 반례: 미확인 — 적용 범위 밖에 일반화 금지
- 적용: [af-chair](af-chair.md) / back / offset-on-back / {"delta":[0,0,-9],"unit":"model_unit"} / 결과 참조 s01-e7, s02-e7
  - 크기 유지와 위치 이동; 실제 게임 배치·충돌 미검증
- 적용: [af-chair](af-chair.md) / legs / offset-on-legs / {"delta":[0,0,-9],"unit":"model_unit"} / 결과 참조 s01-e0, s02-e0, s01-e1, s02-e1, s01-e2, s02-e2, s01-e3, s02-e3
  - 크기 유지와 위치 이동; 실제 게임 배치·충돌 미검증
- 적용: [af-chair](af-chair.md) / seat / offset-on-seat / {"delta":[0,0,-9],"unit":"model_unit"} / 결과 참조 s01-e4, s02-e4
  - 크기 유지와 위치 이동; 실제 게임 배치·충돌 미검증
- 적용: [af-chair](af-chair.md) / uprights / offset-on-uprights / {"delta":[0,0,-9],"unit":"model_unit"} / 결과 참조 s01-e8, s02-e8, s01-e9, s02-e9
  - 크기 유지와 위치 이동; 실제 게임 배치·충돌 미검증

### 부품 재질 교체 (swap)
기하와 UV를 유지하며 지정 부품 면의 텍스처 변경 [HC-CUSHION]
- 1. 부품과 면 슬롯 고정 / 조건: 가림과 게임 표시 별도 / 근거: HC-CUSHION
- 2. 지정 면 텍스처 교체 / 조건: 가림과 게임 표시 별도 / 근거: HC-CUSHION
- 3. 6면 UV와 PNG 지문 대조 / 조건: 가림과 게임 표시 별도 / 근거: HC-CUSHION
- 선행 조건: 같은 기하·면 슬롯·UV를 비교할 수 있을 때 [HC-CUSHION]
- 적용 조건: 지정 부품의 표면만 바꾸는 변형; 실제 가림·재질 의미·게임 표현 별도 [HC-CUSHION]
- 한계: 가림과 게임 표시 별도 [HC-CUSHION]
- 변수 changed_faces: 6 count (S06/S07 element 12 only)
- 명시적 반례: 미확인 — 적용 범위 밖에 일반화 금지
- 적용: [hc-chair](hc-chair.md) / cushion / swap-on-cushion / {"changed_faces":6,"uv_changed":false} / 결과 참조 s06-e12, s07-e12, s06-e12-b, s07-e12-b
  - 13개 경계 유지, 12번 요소 6면의 PNG/RGBA 변경과 UV 유지라는 역사 사례; 원본 텍스처/가림 미확인

### 판재 두께와 높이 분리 (plate)
가로세로와 별도로 상판 두께·시작 Y를 결정 [V02-S13]
- 1. 폭과 깊이 고정 / 조건: 선택 반 블록과 커피 테이블 / 근거: V02-S13
- 2. 두께 및 시작 Y 입력 / 조건: 선택 반 블록과 커피 테이블 / 근거: V02-S13
- 3. 지지대 접합 확인 / 조건: 선택 반 블록과 커피 테이블 / 근거: V02-S13
- 선행 조건: 판재의 폭·깊이·높이·두께와 지지대 위치를 비교할 때 [V02-S13]
- 적용 조건: 같은 폭/깊이가 두께나 설치 높이까지 동일함을 보장하지 않음 [V02-S13]
- 한계: 선택 반 블록과 커피 테이블 [V02-S13]
- 명시적 반례: v02, s13
- 적용: [s13](s13.md) / s13-plate / plate-on-s13-plate / {"depth":16,"thickness":2,"unit":"model_unit","width":16,"y_start":14} / 결과 참조 s13-e0-b
- 적용: [v02](v02.md) / v02-plate / plate-on-v02-plate / {"depth":16,"thickness":8,"unit":"model_unit","width":16,"y_start":0} / 결과 참조 v02-e0-b

## 2. 분야별 통합 설명

### 부품 재질 교체
같은 형상·면 슬롯과 UV를 유지하면서 지정 부품 표면을 교체하는 방식이다. S06/S07의 13개 경계와 요소 12의 10×2×12 모델 단위 형상이 같고, 역사 보고서에서 해당 요소의 6면 PNG ID·RGBA 지문만 달라졌다. 실제 쿠션 재질 및 가림은 미확인이다. [HC-CUSHION]
비교 사례인 AF 상태 이동에서는 PNG/UV/RGBA 면 서명 자체가 유지됐다. 위치 변경과 재질 변경은 서로 다른 목적이다. [AF-FACES]

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-uv**
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
비교: AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: swap
개별 도감: [hc-chair](hc-chair.md)
해당 페이지에 연결된 미확인 필드: 79개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 판재의 폭·깊이·두께·높이 분리
V02는 16×8×16, Y=0~8인 반 블록이고 Macaw S13은 16×2×16, Y=14~16인 상판이다. 같은 폭·깊이에도 두께와 위치가 다르다. S12는 4×14×4 중앙 지지대를 추가한다. Y=14 접점을 비교하되 실제 연결·설치·충돌은 별도 검증한다. [V02-S13]

**knowledge-v02**
바닐라 하단 참나무 반 블록 V02는 16×8×16, Y=0~8, 단일 요소·6면의 판재 비교 사례다. [V02-S13]
책상이나 상판을 만들 때 폭·깊이와 두께·설치 높이를 별도로 결정한다. 반 블록의 두께를 모든 상판에 강제하지 않는다.
비교: Macaw S13은 같은 폭/깊이에 두께 2, Y=14~16. 기능과 설치 기준점은 별개.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s12**
Macaw 커피 테이블 with_leg 상태는 16×2×16 상판(Y=14~16)과 4×14×4 중앙 지지대로 구성된다. [V02-S13]
상판의 높이와 두께를 먼저 정하고 중앙 지지대 상단 Y=14와 상판 밑면 Y=14를 비교한다. 실제 설치 및 인접 상태는 별도 검증한다.
비교: S13 center 상태는 같은 상판에서 중앙 지지대가 없는 비교 사례.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s13**
Macaw 커피 테이블 center 상태는 Y=14~16의 16×2×16 단일 상판·6면이다. [V02-S13]
상판 형상을 유지하고 상태별 지지 구조를 분리해서 설계할 수 있다. 실제 지지·연결 조건은 소스 및 게임 검증 전 확정하지 않는다.
비교: V02 두께 8 및 S12 중앙 지지대와 대비.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: plate
개별 도감: [v02](v02.md), [s12](s12.md), [s13](s13.md)
S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.
해당 페이지에 연결된 미확인 필드: 111개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 의자 — 구조와 표면 변형 비교
AF 두 북향 variant 1 상태의 외형 범위는 12×16×12, 각각 10요소·46면이다. [AF-STATE]
다리·좌판·등받이 면·기둥은 위치에 근거한 부품 후보이며 요소 5–6은 의미 미확인이다. [AF-PARTS]
HC는 13요소 경계가 유지된 표면 변경 사례다. 두 모드의 구조를 동일 의자 규격으로 강제하지 않는다. [HC-CUSHION]
원본의 식별 가능한 부품과 재질 경계를 보호하고 대상별 비율·접합·착석은 별도로 검증한다. [STYLE-GUIDANCE]

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-uv**
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
비교: AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-style**
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
비교: 현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: offset, swap
개별 도감: [af-chair](af-chair.md), [hc-chair](hc-chair.md)
해당 페이지에 연결된 미확인 필드: 207개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 테이블과 판재 — 지지 구조 및 상태 비교
S12와 S13은 같은 커피 테이블의 상태 비교이며 두 별개 가구 종류가 아니다. 상판은 16×2×16, Y=14~16; S12에만 4×14×4 중앙 지지대가 추가된다. 바닐라 반 블록의 두께 8은 반례이며 테이블 규격으로 강제하지 않는다. [V02-S13]
점유·실제 외형·설치 기준점을 구분하고 기능과 인접 연결 조건은 별도 시험한다. [STYLE-GUIDANCE]

**knowledge-v02**
바닐라 하단 참나무 반 블록 V02는 16×8×16, Y=0~8, 단일 요소·6면의 판재 비교 사례다. [V02-S13]
책상이나 상판을 만들 때 폭·깊이와 두께·설치 높이를 별도로 결정한다. 반 블록의 두께를 모든 상판에 강제하지 않는다.
비교: Macaw S13은 같은 폭/깊이에 두께 2, Y=14~16. 기능과 설치 기준점은 별개.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s12**
Macaw 커피 테이블 with_leg 상태는 16×2×16 상판(Y=14~16)과 4×14×4 중앙 지지대로 구성된다. [V02-S13]
상판의 높이와 두께를 먼저 정하고 중앙 지지대 상단 Y=14와 상판 밑면 Y=14를 비교한다. 실제 설치 및 인접 상태는 별도 검증한다.
비교: S13 center 상태는 같은 상판에서 중앙 지지대가 없는 비교 사례.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s13**
Macaw 커피 테이블 center 상태는 Y=14~16의 16×2×16 단일 상판·6면이다. [V02-S13]
상판 형상을 유지하고 상태별 지지 구조를 분리해서 설계할 수 있다. 실제 지지·연결 조건은 소스 및 게임 검증 전 확정하지 않는다.
비교: V02 두께 8 및 S12 중앙 지지대와 대비.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-style**
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
비교: 현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: plate
개별 도감: [v02](v02.md), [s12](s12.md), [s13](s13.md)
S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.
해당 페이지에 연결된 미확인 필드: 103개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 부품과 접합 — 다리·좌판·등받이·상판
AF의 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 구조에 근거한 추론이다. 요소 5–6은 역할 미확인으로 유지한다. [AF-PARTS]
상태 이동 시 대응 요소의 크기와 면 수가 유지되며 Z축으로 −9 모델 단위 이동한다. 좌판 밑면과 다리 상단 Y=5 비교는 승인된 knowledge-af 설명에 근거한다. [AF-DELTA]
HC의 요소 12는 10×2×12인 쿠션 후보로, 표면 교체 대상이다. [HC-CUSHION]
S12 지지대 상단과 상판 밑면 Y=14 비교는 가능하지만 독립 부품·기법 적용 레코드는 미확인이다. [V02-S13]
접촉 좌표의 일치가 시각적 자연스러움 또는 게임 충돌의 통과를 뜻하지 않는다. [STYLE-GUIDANCE]

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-v02**
바닐라 하단 참나무 반 블록 V02는 16×8×16, Y=0~8, 단일 요소·6면의 판재 비교 사례다. [V02-S13]
책상이나 상판을 만들 때 폭·깊이와 두께·설치 높이를 별도로 결정한다. 반 블록의 두께를 모든 상판에 강제하지 않는다.
비교: Macaw S13은 같은 폭/깊이에 두께 2, Y=14~16. 기능과 설치 기준점은 별개.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s12**
Macaw 커피 테이블 with_leg 상태는 16×2×16 상판(Y=14~16)과 4×14×4 중앙 지지대로 구성된다. [V02-S13]
상판의 높이와 두께를 먼저 정하고 중앙 지지대 상단 Y=14와 상판 밑면 Y=14를 비교한다. 실제 설치 및 인접 상태는 별도 검증한다.
비교: S13 center 상태는 같은 상판에서 중앙 지지대가 없는 비교 사례.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s13**
Macaw 커피 테이블 center 상태는 Y=14~16의 16×2×16 단일 상판·6면이다. [V02-S13]
상판 형상을 유지하고 상태별 지지 구조를 분리해서 설계할 수 있다. 실제 지지·연결 조건은 소스 및 게임 검증 전 확정하지 않는다.
비교: V02 두께 8 및 S12 중앙 지지대와 대비.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-style**
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
비교: 현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: offset, swap, plate
개별 도감: [af-chair](af-chair.md), [hc-chair](hc-chair.md), [v02](v02.md), [s12](s12.md), [s13](s13.md)
S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.
해당 페이지에 연결된 미확인 필드: 394개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.
- assembly: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 재질 — 부품 표면과 텍스처 교체
쿠션 후보의 면 교체와 형상·UV 유지 여부를 분리 기록한다. 실제 재질 종류·색·패턴 및 원본 PNG는 확인되지 않았다. [HC-CUSHION]
AF의 상태 이동에서 면 서명이 변하지 않았다는 역사 기록은 재질 교체와 대비된다. 재질 개념별 확정 표준이나 목재·천 패턴은 이번 범위에 없다. [AF-FACES]

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-uv**
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
비교: AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: swap, offset
개별 도감: [hc-chair](hc-chair.md), [af-chair](af-chair.md)
해당 페이지에 연결된 미확인 필드: 187개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### UV — 실제 프레임 텍셀과 로컬 면 크기
UV가 덮는 실제 PNG 프레임 텍셀을 대응 로컬 면 길이로 나누고 90/270도 회전에서 축을 교환한다. 12단위 면에 12텍셀이 대응하면 1텍셀/모델 단위라는 산술 예시일 뿐 모든 모델의 표준은 아니다. 영두께 형상과 영면적 UV는 서로 다른 분류다. [UV-RULE]
면 서명 유지가 46면 모두의 1:1 밀도를 입증하지 않는다. [AF-FACES]
HC의 UV 유지와 PNG/RGBA 변경 역시 실제 개별 UV 좌표를 제공하지 않는다. [HC-CUSHION]

**knowledge-uv**
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
비교: AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: offset, swap
개별 도감: [af-chair](af-chair.md), [hc-chair](hc-chair.md)
해당 페이지에 연결된 미확인 필드: 179개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.
- values: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 스타일 — 좀보이드 식별성과 마인크래프트 조화
먼저 원본 가구를 정확히 매칭하고 실루엣·부품·재질 경계와 설치 원점을 구분한다. 동일 축척에서 정면·비율·접점을 비교하고 실제 게임 동작을 따로 검증한다. [STYLE-GUIDANCE]
같은 폭·깊이의 판재라도 두께와 높이가 다를 수 있으므로 바닐라 수치를 모든 가구에 강제하지 않는다. [V02-S13]
부품의 의미 추론을 직접 확인과 구분한다. 원본 PZ 대상과 사용자 승인 결과는 미확인이다. [AF-PARTS]

**knowledge-style**
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
비교: 현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-v02**
바닐라 하단 참나무 반 블록 V02는 16×8×16, Y=0~8, 단일 요소·6면의 판재 비교 사례다. [V02-S13]
책상이나 상판을 만들 때 폭·깊이와 두께·설치 높이를 별도로 결정한다. 반 블록의 두께를 모든 상판에 강제하지 않는다.
비교: Macaw S13은 같은 폭/깊이에 두께 2, Y=14~16. 기능과 설치 기준점은 별개.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s12**
Macaw 커피 테이블 with_leg 상태는 16×2×16 상판(Y=14~16)과 4×14×4 중앙 지지대로 구성된다. [V02-S13]
상판의 높이와 두께를 먼저 정하고 중앙 지지대 상단 Y=14와 상판 밑면 Y=14를 비교한다. 실제 설치 및 인접 상태는 별도 검증한다.
비교: S13 center 상태는 같은 상판에서 중앙 지지대가 없는 비교 사례.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s13**
Macaw 커피 테이블 center 상태는 Y=14~16의 16×2×16 단일 상판·6면이다. [V02-S13]
상판 형상을 유지하고 상태별 지지 구조를 분리해서 설계할 수 있다. 실제 지지·연결 조건은 소스 및 게임 검증 전 확정하지 않는다.
비교: V02 두께 8 및 S12 중앙 지지대와 대비.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: offset, swap, plate
개별 도감: [af-chair](af-chair.md), [hc-chair](hc-chair.md), [v02](v02.md), [s12](s12.md), [s13](s13.md)
S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.
해당 페이지에 연결된 미확인 필드: 240개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

### 실패·반례 및 검증 보류 사전
확인된 비교 반례: 같은 폭·깊이라고 같은 판재 두께·높이는 아니다. [V02-S13]
검증 주의: 영두께 형상과 영면적 UV는 구분한다. [UV-RULE]
역사 runtime의 버전은 source 버전과 다르므로 현재 작동 인증으로 사용하지 않는다. [AF-VERSION]
좌표·형상 일치와 디자인·게임·사용자 승인을 구분한다. 실제 실패 재현 및 교정 결과의 독립 레코드는 승인 배치에 없으므로 빈칸으로 남긴다. [STYLE-GUIDANCE]

**knowledge-style**
원본 PZ 정체성과 Minecraft 스타일 조화는 독립적 판단이다. 점유와 실제 외형·설치 기준점·부품 의미를 분리한다. [AF-PARTS, STYLE-GUIDANCE, V02-S13]
실제 PZ 대상 매칭 후 정면·다리 배치·좌판/등받이 비례·재질 경계를 먼저 확인한다. 동일 축척에서 비교하고 접점·실루엣과 실제 게임 동작을 따로 검증한다.
비교: 현재 PZ 대응 ID·치수·색·anchor 및 Blockbench/게임 시험은 미확인. 기존 비교값은 보편 제작 규격이 아니다.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-uv**
로컬 면 길이와 UV가 덮는 실제 프레임 텍셀 수를 축별로 비교한다. 영두께 요소와 영면적 UV는 서로 다른 분류다. [AF-FACES, HC-CUSHION, UV-RULE]
UV 좌표계를 실제 PNG 프레임 픽셀로 환산해 대응 면 길이로 나누고 90/270도 회전 축 교환을 반영한다. 12단위 면에 12텍셀이면 1텍셀/모델 단위라는 계산 예시일 뿐 보편 밀도 기준은 아니다.
비교: AF의 로컬 면 서명 불변, HC의 UV 불변 표면 교체는 서로 다른 기법이다. 개별 UV/PNG 미확인.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-af**
AF 참나무 의자는 북향 variant 1의 두 상태에서 12×16×12 모델 단위, 10요소·46면을 유지한다. 대응 요소의 Z 이동은 −9단위다. 다리 0–3, 좌판 4, 등받이 면 7, 기둥 8–9는 위치 기반 부품 후보이고 5–6의 의미는 미확인이다. [AF-DELTA, AF-FACES, AF-PARTS, AF-STATE, AF-VERSION]
다리 2×5×2와 좌판 12×2×12의 접합 Y=5, 등받이 면 8×9×0과 기둥 2×9×2를 비교한다. 상태 변경은 공통 이동량으로 검토하고 실제 설치·충돌·착석은 별도 검증한다.
비교: 두 상태의 면 서명 변화 0은 역사 보고서 결과이며 직접 PNG 재검증이 아니다. S01 Z=2~14, S02 Z=−7~5. 4.0.3 소스와 4.0.2 runtime 범위 구분.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-hc**
Handcrafted 참나무 의자 S06/S07은 13요소 경계가 같고 요소 12(10×2×12)의 6면 PNG ID와 RGBA 지문만 바뀌며 UV는 유지된다는 기존 비교 사례다. [HC-CUSHION]
재질 변형은 구조 및 면 UV를 고정하고 해당 부품 면 텍스처를 선택한다. 쿠션 부품의 실제 재질·가림·PNG 값과 게임 표현은 확인 전까지 확정하지 않는다.
비교: 기하/UV 불변과 표면 변경을 구분. 영면적 UV 사례가 있어 실제 표시 범위는 별도.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-v02**
바닐라 하단 참나무 반 블록 V02는 16×8×16, Y=0~8, 단일 요소·6면의 판재 비교 사례다. [V02-S13]
책상이나 상판을 만들 때 폭·깊이와 두께·설치 높이를 별도로 결정한다. 반 블록의 두께를 모든 상판에 강제하지 않는다.
비교: Macaw S13은 같은 폭/깊이에 두께 2, Y=14~16. 기능과 설치 기준점은 별개.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s12**
Macaw 커피 테이블 with_leg 상태는 16×2×16 상판(Y=14~16)과 4×14×4 중앙 지지대로 구성된다. [V02-S13]
상판의 높이와 두께를 먼저 정하고 중앙 지지대 상단 Y=14와 상판 밑면 Y=14를 비교한다. 실제 설치 및 인접 상태는 별도 검증한다.
비교: S13 center 상태는 같은 상판에서 중앙 지지대가 없는 비교 사례.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof

**knowledge-s13**
Macaw 커피 테이블 center 상태는 Y=14~16의 16×2×16 단일 상판·6면이다. [V02-S13]
상판 형상을 유지하고 상태별 지지 구조를 분리해서 설계할 수 있다. 실제 지지·연결 조건은 소스 및 게임 검증 전 확정하지 않는다.
비교: V02 두께 8 및 S12 중앙 지지대와 대비.
- 적용 조건: D03-FURNITURE-01 historical selected cases
- 한계: No original payload, exact PZ target, current editor/game/user proof
공통 기법 ID: offset, swap, plate
개별 도감: [af-chair](af-chair.md), [hc-chair](hc-chair.md), [v02](v02.md), [s12](s12.md), [s13](s13.md)
S12는 비교 근거만 확인; 독립적인 부품·기법 적용 행은 미확인.
해당 페이지에 연결된 미확인 필드: 124개 (중복 참조 포함).
- quality: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.
- execution: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.
- failure: 승인된 해당 항목 근거 미확인; 추가 연구 및 범위 승인 필요.

## 3. 근거와 근거 등급

**AF-DELTA — RECOMPUTED_FROM_REPORT_ROWS**
All 10 paired element min/max endpoints move by (0,0,-9); local sizes, face counts and dimensions match. There are 16 model units per block.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 57–76 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/B/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 공통 단위와 비교 예시 / blob 624bab732591721da098fef28966a148be34469c

**AF-FACES — HISTORICAL_STATIC**
The historical face-diff report records no PNG ID, UV or RGBA fingerprint change across the 46 faces. The UV handoff confirms counts only.
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C02 / line 3 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 2–3 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501
- research/furniture_mods/phase_1-5/F/REPORT.md @ 176f7f34de2336eb7984c4734e97b6eb156c19f4 / 9–14 / blob bfd62c668e1d4eac973071e1cec1185cac9ad958

**AF-PARTS — GEOMETRY_INFERENCE**
Indices 0–3 are leg candidates, 4 seat candidate, 7 back plane candidate, 8–9 uprights. Indices 5 and 6 share assembly bounds; their semantic roles and possible merge remain UNKNOWN.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 57–66 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- project/integration/INT5_B31_B32_B33_THREE_PARALLEL_ORIGINAL_RESEARCH_REPORT_V1.md @ 492a146bd2b70b9e6c0c7346088570f4a0378c29 / B32/B33 / blob ca2e0d75d1a3f3f9f54b289eee648bc4bd4e2ff9

**AF-STATE — HISTORICAL_STATIC**
S01 and S02 north/variant 1 select separate model/provider keys with a shared state-document digest. Each has 10 elements, 46 faces and spans 12×16×12 model units.
- research/furniture_mods/phase_1-5/B/CASES.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 17–18 / blob aebf449326b1e015c91b40417dde6e3e2dddd4f3
- research/furniture_mods/phase_1-5/B/APPLICATIONS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 24–25 / blob 56e6f4c21c50714b97079ec61f7219bea845f179
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 2–3 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501

**AF-VERSION — HISTORICAL_RUNTIME_BOUNDARY**
Source 4.0.3 versus runtime 4.0.2 structure comparison is reported; tuck trigger and present-game behavior remain unverified.
- research/furniture_mods/phase_1-5/runtime_followup/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 재현 자료 / blob e52be567bd08324e4d9e0dcf893e3e59a5b970af
- project/integration/INT5_B31_B32_B33_THREE_PARALLEL_ORIGINAL_RESEARCH_REPORT_V1.md @ 492a146bd2b70b9e6c0c7346088570f4a0378c29 / B32 / blob ca2e0d75d1a3f3f9f54b289eee648bc4bd4e2ff9

**HC-CUSHION — HISTORICAL_STATIC_AND_RECOMPUTED_BOUNDS**
S06/S07 match all 13 assembly boxes. Element 12 is 10×2×12. The comparison reports PNG IDs and RGBA changed on six faces of element 12 with unchanged UV.
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 102–127 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C03 / line 4 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0
- research/furniture_mods/phase_1-4/entry04/1-5_TEXTURE_UV_HANDOFF.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 7–8 / blob b80e2fc0bbae365a3cfe90e9acbdf23333b88501

**STYLE-GUIDANCE — DERIVED_PRACTICE**
Separate placement anchor from visual bounds. Preserve identifiable parts and validate silhouette, scale and contacts before treating a visual comparison as transfer guidance.
- project/encyclopedia/v2/results/B02/experience_requirements.json @ 677a327895ae2cc325b95e212a374dc24a89c561 / B02-K02/03/04/06/07/09/11 / blob 02440c961a1dc982db553291df40a27e8d2aa228
- project/integration/INT4_H03_H05_MODELING_SCOPED_EXIT_REPORT_V1.md @ 83e310f58f55eb8bae91c1820a83635c800a8177 / 12–28 / blob 46c12d6068f1e4e7b31e58957c39fca0ea84333b
- research/furniture_mods/phase_1-5/C/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 의자·스툴 및 반례 / blob 70d8dc45834c8120079149b4e6ed90eb37913357

**UV-RULE — HISTORICAL_METHOD_AND_DERIVATION**
Convert normalized UV into frame texels before division by local face edge length; account for UV rotation. Zero-thickness geometry and zero-UV-area are different classifications.
- research/furniture_mods/phase_1-5/B/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 공통 단위와 비교 예시 / blob 624bab732591721da098fef28966a148be34469c
- research/furniture_mods/phase_1-4/F/REPORT.md @ 176f7f34de2336eb7984c4734e97b6eb156c19f4 / 11–14 / blob beb4a7f0954393666b7e32f9f353834cd0df6289
- project/integration/INT2_1_4_FULL_LINKS_REPORT.md @ 98c29aa824d5192c786adc8255f9287958163db3 / 33–57 / blob f2f870144bb99625ff40cdc62b9641e8c3b13764
- project/audits/tv001/TV001_T4_T8_CLOSURE_2026-11-28.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / T4 / blob 4e503a8cad455f2775d7f2da140b4ca8812a1a68

**V02-S13 — HISTORICAL_STATIC**
V02 is one 16×8×16 element at Y=0–8. Macaw S13 is one 16×2×16 element at Y=14–16 while S12 adds a 4×14×4 support.
- research/furniture_mods/phase_1-5/B/CASES.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 3,28–29 / blob aebf449326b1e015c91b40417dde6e3e2dddd4f3
- research/furniture_mods/phase_1-5/B/ELEMENTS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 4,171–173 / blob d33bae64c9ea3d3e4a491b4e8f531af3a0d037d3
- research/furniture_mods/phase_1-5/C/CROSS_CATEGORY_FINDINGS.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / C04 / line 5 / blob 6c4964c64dc738fe89f859982c17308f2359e2b0

**VERSION-CONTEXT — HISTORICAL_REPORT_CONTEXT**
V02/S12/S13 MC 1.21.11; S01/S02/S06/S07 MC 1.21.1; AF source 4.0.3; historical runtime AF 4.0.2, HC 4.0.3, Macaw 3.4.2. HC/Macaw static exact releases unconfirmed.
- research/furniture_mods/phase_1-5/B/CASES.csv @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 3,17–18,22–23,28–29 / blob aebf449326b1e015c91b40417dde6e3e2dddd4f3
- research/furniture_mods/phase_1-5/runtime_followup/REPORT.md @ b1fdd65483eb23b2b881a800eb1466529d427c63 / 51–53 / blob e52be567bd08324e4d9e0dcf893e3e59a5b970af

## 4. 미확인 및 격리 원장
- 승인 162개 모두 유지; 현재 범위 내 이관 누락 0. 전역 연구 분모 미측정.
- 594개 UNKNOWN은 dictionary.json의 unknown_ledger에서 이유와 재개 조건을 조회한다.
- 실제 실패 재현, 명시적 반례의 누락, 재질 배정·개별 UV·PZ 치수·설치·게임 검증은 미확인.
- C05 질문 시험은 5 PASS / 5 PARTIAL 유지.
- 격리: RQ-CSV-2 / Two inherited format failures; skip automatic import; original intact.
- 보류: PZ exact source furniture identity and measurements
- 보류: Original model/PNG/archive payload and SQLite restoration
- 보류: Literal tuck trigger and source-only declarations
- 미조사: unselected direct reports
- 미조사: further rows in shared source files
- 미조사: other legacy topics and formats
- 후속 연구: B02 RW-389 concrete protected material case, contact/intentional gaps and historical tolerance, wood/fabric pattern/continuity — Existing source-derived evidence requires scoped D02-D05 mapping and explicit authorization for additions outside existing approved manifest before canonical import. Do not silently promote C05 sample.
- 후속 연구: AF 46/46 local 1:1 density (distinct from face signature invariance) — Reconcile historical report measurement and map as scoped candidate; current DB does not support this value.
- 후속 연구: Concrete pivot/front/transform and camera comparison procedure; target-specific dimensions/pose/runtime — Map existing supported historical procedures via authorized scope and keep target facts unknown until actual target evidence. F01/F03 re-test.
