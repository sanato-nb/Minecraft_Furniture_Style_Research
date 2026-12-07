# F01-R06 — 디자인·정체성 제작 지식 후보

**PASS (후보 작성 범위)**. R03의 8개 요구사항에 대해 기존 1-5 유형 비교 및 런타임 보고, B02, 현재 정본 열람본, Work 결과, R04/R05 후보를 재사용했다. 원본 관측과 제작 판단을 분리한다. 13개 후보는 새 독립 연구 성과가 아니며, 43개 미확인 키는 null/UNKNOWN으로 남겼다. 모든 후보는 R08 이관 승인 대기.

## R06-D01 — 원본 식별과 방향·변형의 분리

**기존 근거:** 과거 앞뒤 혼동과 냉장고 후면 기능부를 문으로 판단한 사례가 보고됐다. Work의 두 가구는 원본 관찰과 별도 치수·방향 설계가 필요했다.

**제작 판단 절차**
1. 원본 버전·타일 ID·가구 그룹·변형·확인 방향을 각각 기록한다.
2. 확인된 앞/뒤/옆/상면 및 가림 영역을 명시하고 서로 같은 대상임을 근거로 연결한다.
3. 정면 벡터·설치 칸·외형 범위는 분리한다. 첫 이미지나 이름으로 정면을 확정하지 않는다.
4. 관측하지 못한 방향의 구조와 치수는 UNKNOWN으로 남긴다.

**적용 예:** 세탁기의 뒤쪽 조작부와 전면을 서로 다른 역할로 기록하고, 확인되지 않은 뒷면 장식을 원본 사실로 추가하지 않는다.

**한계:** B02는 역사 보고 파생 근거. 이번 작업은 PZ 스프라이트 자체를 새로 확인하지 않았다.

**미확인:** 원본 가구/타일 ID 확인; 원본 정면과 방향 확인; 미관측 부위; 원본 변형/조립.

**연결:** R05-G01, R05-G05 / R01-K01, R01-K18

**출처:** [D06: B02-K01/K03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/B02/experience_requirements.json); [D08: 제작 범위 및 원본 제한](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/WORK_REVALIDATION/final_report.md)

## R06-D02 — 원본 정체성과 Minecraft 스타일의 독립 판단

**기존 근거:** 정본은 원본 정체성과 Minecraft 스타일을 구분하며, Work에서는 실루엣·판재·UV 원리를 활용해도 정확한 원본 비율과 재질의 결정에 추가 관찰이 필요했다. B02에는 과도한 계단형/매끄러운 표현의 거절과 선반 평면화로 깊이감이 사라진 기록이 있다.

**제작 판단 절차**
1. 원본의 식별 특징을 실루엣, 주요 부품 배치, 상대 비율, 재질 경계, 특징적 무늬로 분류한다.
2. 대상별 보호 특징과 단순화 허용 특징을 지정한다. 미관측 부위에는 확정 규칙을 부여하지 않는다.
3. 같은 크기에서 직육면체·얇은 판·분절/회전·표면 표현 대안을 비교한다.
4. Minecraft 조화는 기존 바닐라/모드의 비율·픽셀 스케일·형상 언어를 비교군으로 삼되 동일한 수치를 강제하지 않는다.
5. 정체성, 스타일, 기능 및 사용자 수용을 독립 판정한다.

**적용 예:** 목재 탁자는 상판·하부 프레임·다리와 판재 표현을 보호 후보로 두고, 작은 얼룩의 정확한 의미가 없으면 임의 손상을 추가하지 않는다.

**한계:** 스타일 선택은 종합 제안이며 합격 임계값이나 보편적인 요소 수가 아님.

**미확인:** 대상 보호 특징 우선순위; 대상별 단순화 허용; 스타일 수용.

**연결:** R04-M02, R04-M04, R05-G07, R05-G10 / R01-K18, R01-K25

**출처:** [D07: knowledge-style](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/data/views/dictionary.md); [D08: F03 및 결론](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/WORK_REVALIDATION/final_report.md); [D06: B02-K02/K05/K07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/B02/experience_requirements.json)

## R06-D03 — 의자·스툴의 유형별 디자인

**기존 근거:** 바닐라 계단 및 AF 선택 의자는 높이 1블록, HC·Macaw 선택 의자는 1블록 초과. AF 상태 이동에서는 46면 PNG·UV·화소가 유지되고 HC는 쿠션 후보의 6면을 교체했다.

**제작 판단 절차**
1. 좌판·다리/받침·등받이·팔걸이·방석의 실제 존재와 역할을 먼저 구분한다.
2. 좌판 높이, 등받이 비율, 지지 구조, 플레이어 상대 크기를 독립적으로 선택한다.
3. 표면 교체와 구조 변경을 분리하며 원본에 없는 등받이 또는 쿠션을 일괄 추가하지 않는다.

**적용 예:** 녹색 방석 의자는 프레임을 보호하고 방석의 볼록함과 표면 무늬를 별도 결정한다.

**한계:** 표본 의자 높이는 착석 규격이 아니다. 방석의 목표 윤곽과 실제 착석 위치는 미확인.

**미확인:** 좌판 목표 높이; 방석 목표 윤곽; 착석 포즈.

**연결:** R04-M01, R04-M07, R05-G02, R05-G08 / R01-K19, R01-K18

**출처:** [D09: C01–C03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D04: G01/G02/G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json)

## R06-D04 — 소형·대형 탁자의 유형별 디자인

**기존 근거:** 같은 폭·깊이의 반블록과 Macaw 중앙형 판재 높이는 8/16와 2/16. 대형 식탁의 선택 지지 감소 상태는 3/16,4/16,5/16 두께 사례이며 AF 지지부는 상태별 조립 사례다.

**제작 판단 절차**
1. 상판의 폭·깊이·높이·두께를 각각 선택한다.
2. 다리, 중앙 지지대, 하부 프레임, 연결 상태를 구분한다.
3. 원본에 보이는 판재 이음과 실제 틈을 구분하고 지지 관계를 유지한다.
4. 인접 확장형 탁자는 연결 상태별 지지 요소가 어떻게 달라지는지 기록한다.

**적용 예:** 중형 탁자의 네 다리와 어두운 하부 프레임이 식별 특징이면 중앙 기둥으로 단순 대체하지 않는다.

**한계:** 수치는 특정 기존 표본이며 원본 탁자 규격 아님. 연결과 실제 물리적 지지는 별도.

**미확인:** 상판 목표 두께; 지지부 배치.

**연결:** R04-M04, R05-G03, R05-G09, R05-G11 / R01-K19, R01-K18

**출처:** [D09: C04–C07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D04: G03/G09/G11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json); [D07: plate](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/data/views/dictionary.md)

## R06-D05 — 수납장·책장·선반의 유형별 디자인

**기존 근거:** 바닐라 통/AF 서랍은 상태별 한 면 PNG 변경, Macaw 서랍은 5요소와 돌출 손잡이. 같은 bookshelf PNG를 쓰는 바닐라와 Macaw 모델은 1요소와 10요소. 실제 우클릭 GUI는 선택 바닐라 통과 AF 서랍에서 확인.

**제작 판단 절차**
1. 닫힘/열림 표현과 실제 내부 공간의 요구를 먼저 구분한다.
2. 실제 손잡이 돌출, 선반 깊이, 빈 공간이 식별 특징이면 형상으로 보존할 대안을 검토한다.
3. 표면만 바뀌는 상태는 기하를 고정할 수 있으나 실제 수납·문 동작을 자동 인증하지 않는다.
4. 기본 상태와 연결형, 선택/충돌/GUI를 따로 기록한다.

**적용 예:** 서랍 손잡이가 원본의 실루엣에서 보이면 별도 얇은 요소를 고려하고, 인쇄된 손잡이 표현과 비교한다.

**한계:** 실제 선반 구조 및 수납 용량·열림 애니메이션은 대상별. 동일 PNG는 동일 외형 증거가 아님.

**미확인:** 실제 내부 구조; 개폐 동작; 수납량.

**연결:** R05-G06, R05-G10, R05-G13 / R01-K19, R01-K23

**출처:** [D09: C08–C12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D10: 수납 상호작용 및 손잡이/충돌](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md); [D04: G10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json)

## R06-D06 — 소파·벤치 및 침대의 유형별 디자인

**기존 근거:** HC/Macaw 코너 소파는 PNG 집합 유지, 요소 8→6/11→7; AF 벤치 등받이 제외 시 3요소 감소. 북향 바닐라 침대 1×0.5625×2와 HC 1×1×2블록, HC 머리/발치 낙하 정지 높이 9/16.

**제작 판단 절차**
1. 좌석·등받이·팔걸이·쿠션·연결부의 역할을 분리한다.
2. 연결 방향별 불필요한 단부와 유지해야 할 면을 지정한다.
3. 침대는 머리/발치 및 두 칸의 배치 관계를 확인하고 렌더 높이와 충돌 높이를 따로 기록한다.
4. 모델에 보이는 형상, 실제 착석/수면 기능을 분리한다.

**적용 예:** 코너 소파는 동일 직물 팔레트를 유지해도 연결부의 요소·면 배치가 달라질 수 있다.

**한계:** 기존 표본의 요소 감소를 모든 코너에 적용하지 않는다. 대상 수면·착석·다칸 배치는 미확인.

**미확인:** 소파 연결; 침대 조립; 수면 기능.

**연결:** R05-G08, R05-G11, R05-G12 / R01-K19, R01-K23, R01-K22

**출처:** [D09: C13–C16](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D10: 흰색 침대 및 월드 확인](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md); [D04: G11/G12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json)

## R06-D07 — 주방 설비·가전의 유형별 디자인

**기존 근거:** 가마솥/싱크대는 마른 면 서명을 유지하고 수면 1면 추가. HC 조리대 하부 PNG 경로 6면 변경 중 RGBA 변화 5면. HC 오븐은 동일 부모에 앞/윗면 슬롯만 lit 상태에 따라 변경하고 옆/밑 유지.

**제작 판단 절차**
1. 본체·상판/뚜껑·상단 띠·테두리·조작부·손잡이·받침을 실제 역할에 따라 분리한다.
2. 상단 띠의 높이와 뒤쪽 조작부 높이를 독립적으로 선택한다.
3. 재질별 표면 및 상태 슬롯을 분리하며 실제 깊이/돌출과 개폐는 별도 판단한다.
4. 수면·조명·상호작용은 해당 대상에서 요청된 경우만 구현한다.

**적용 예:** 세탁기 상단 띠를 조작부와 혼동하지 않고, 띠/덮개의 상대 비율과 몸체 표면을 별도로 수정할 수 있게 구성한다.

**한계:** 오븐 사례로 세탁기의 재질, 뚜껑 두께나 동작을 확정하지 않는다.

**미확인:** 가전 상단 띠 비율; 조작판 각도; 가전 실제 표면 처리; 가전 동작.

**연결:** R04-M06, R04-M13, R05-G04, R05-G10 / R01-K19, R01-K18, R01-K22

**출처:** [D09: C17–C19](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D05: R02-P01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R02/source_findings.json); [D03: M06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json)

## R06-D08 — 조명·장식 및 기타 유형의 디자인

**기존 근거:** AF 램프는 같은 PNG의 4면 UV를 변경하고 실제 고정 배포에서 광량 0/5/10/15 확인. 바닐라 빈 화분, AF 화단, HC 화분은 크기와 조립 구조가 서로 다르다.

**제작 판단 절차**
1. 광원 본체·받침·갓·장식의 역할과 재질을 구분한다.
2. 빛처럼 보이는 색과 실제 게임 광량을 별도로 기록한다.
3. 화분 등 장식은 용기와 내용물, 점유와 실제 외형을 분리한다.
4. 새로운 유형에는 기존 기법을 조합하되 유사 사례가 없으면 미확인 필드를 유지한다.

**적용 예:** 램프의 점등 텍스처만 바꾸는 모델을 실제 조명 기능 구현으로 판정하지 않는다.

**한계:** 광량 관측은 AF 고정 런타임 배포만. 모든 가구 유형을 조사한 것이 아님.

**미확인:** 조명 목표 광량; 장식 내용물; 미조사 유형별 지식.

**연결:** R04-M13, R05-G06 / R01-K19, R01-K23, R01-K28

**출처:** [D09: C20–C21](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D10: 램프 및 파티클 관측](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md)

## R06-D09 — 목표 형식·참조·Blockbench 편집 가능성

**기존 근거:** Work는 모델·PNG 및 12방향 오프라인 렌더를 만들었으나 Blockbench WebGL 초기화에 실패했다. 기존 런타임은 바닐라 침대 일반 JSON 0요소와 전용 렌더러 36quad의 차이 및 아이템 전용 표시 경로를 확인했다.

**제작 판단 절차**
1. 목표 Minecraft 버전/로더/모델 형식과 Blockbench 프로젝트 형식을 명시한다.
2. 부모·텍스처 슬롯·면 UV·회전 및 모델 경로를 해석하고 지원하지 않는 특수 경로는 분리한다.
3. 편집용 모델과 게임 출력 파일을 별도로 보존한다.
4. 실제 앱에서 형상/텍스처 편집, 저장, 재열기, 재출력을 확인하고 JSON 검사 및 오프라인 렌더와 분리 판정한다.

**적용 예:** Java Block/Item으로 만들 수 있는 가구와 전용 렌더러가 필요한 가구를 분리하고, 실제 앱 미실행은 HOLD로 기록한다.

**한계:** Work의 실패는 모델 전체의 불편집성을 의미하지 않는다. 로컬 Codex 실제 편집 결과는 별도 사용자 자료로 관리하고 이번 공개 후보에는 원본 파일이나 로컬 경로를 옮기지 않는다.

**미확인:** 목표 모델 형식; 실제 편집 환경 호환; 특수 렌더러 필요 여부.

**연결:** R04-M10, R05-G06 / R01-K21, R01-K25

**출처:** [D08: Work F03 결과](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/WORK_REVALIDATION/final_report.md); [D10: 침대 렌더러 및 R10 실제 표시 경로](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md); [D03: M10/M12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R04/material_texture_knowledge.json)

## R06-D10 — 블록상태·회전·표시와 실제 배치

**기존 근거:** HC 오븐 facing 4×lit 2의 8 variant; AF 탁자 조건별 multipart 조립. 북/동향 참나무 계단은 디딤판 점유 축이 바뀌지만 U=월드 X,V=월드 Z 증가가 유지되는 고정 관측.

**제작 판단 절차**
1. 상태 속성, 유효 상태, 모델 선택/조립 조건과 회전/uvlock 선언을 표로 연결한다.
2. 요소 로컬 회전과 블록 전체 회전을 구분한다.
3. 방향별 정면, 설치 원점, 점유·외형 및 인접 연결을 확인한다.
4. 실제 월드에서 표시·UV·배치가 확인되기 전에는 선언/정적 계산의 증거 범위만 기록한다.

**적용 예:** 오븐의 lit 상태는 표면 교체, facing은 방향 회전으로 별개 관리한다.

**한계:** 기존 계단 월드 UV 관측을 새로운 모델의 모든 면에 적용하지 않는다. 상태별 게임 효과 미확인.

**미확인:** 대상 상태 규칙; 대상 회전 매핑; 월드 UV 결과; 실제 배치.

**연결:** R04-M11, R05-G05, R05-G11 / R01-K22, R01-K21

**출처:** [D09: C06–C07/C12–C14](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/C/REPORT.md); [D10: 월드 UV 비교 및 부모/상태 예외](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md); [D05: R02-P01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R02/source_findings.json)

## R06-D11 — 렌더 외형·선택·충돌·가구 기능

**기존 근거:** Macaw 선택 서랍 렌더 폭 1.00625블록, 충돌 폭 0.875블록. HC 북향 침대 렌더 높이 1블록 및 낙하 정지 높이 9/16블록. 바닐라 통/AF 서랍 GUI 실제 확인.

**제작 판단 절차**
1. 정적 모델의 bounds와 엔진 선택/충돌 상자를 별개 값으로 관리한다.
2. 사용자가 요구한 착석·수납·개폐·수면 등 기능을 선언한다.
3. 필요한 기능에만 상호작용·앵커·상태·충돌 시험을 연결한다.
4. 시각 전용 시험팩은 실제 기능 구현으로 계산하지 않는다.

**적용 예:** 의자의 좌판 높이를 시각 디자인으로 정해도 실제 앉는 위치와 포즈는 별도 확인한다.

**한계:** 선택 표본·고정 게임 버전 한정. 해당 PZ 가구의 실제 기능과 신규 MC 구현은 미확인.

**미확인:** 충돌 상자; 선택 상자; 실제 상호작용.

**연결:** R05-G02, R05-G05, R05-G12 / R01-K23, R01-K22

**출처:** [D10: 북향 침대/서랍 및 GUI](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md); [D04: G05/G12](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/F01/R05/geometry_part_knowledge.json)

## R06-D12 — 시각 품질 비교 및 수정 전후 판단

**기존 근거:** Work의 78/78 면 정적 검사 및 12/12 필수 렌더는 통과했지만 정체성·스타일·정확한 비율과 재질은 확정되지 않았다. B02는 접촉 검사와 시각적으로 자연스러운 접합을 구분한다.

**제작 판단 절차**
1. 동일 비교 대상과 원본에서 확인한 특징을 먼저 고정한다.
2. 제작물끼리는 같은 축척·카메라·조명·배경·방향으로 비교한다. 원본 스프라이트의 투영/조명이 다르면 비교 한계를 명시한다.
3. 실루엣·부품 비율·재질 경계·결/무늬·접합·MC 조화를 각각 판정하고 실패 이유를 남긴다.
4. 형상 수정과 텍스처 수정을 가능한 한 분리하고 비대상 특징을 보존한다.
5. 기술 검사, 앱 편집, 실제 게임, 사용자 승인 및 독립 검수는 각각 별도 상태로 유지한다.

**적용 예:** 탁자 표면의 매끄러움 문제는 기하를 유지한 재질 수정 전후로 비교할 수 있지만 최종 거칠기 판정은 사용자의 목표와 원본 관측에 따른다.

**한계:** 이번에는 새 렌더·블라인드 평가·사용자 승인 없음. 기존 Work 검사 수는 디자인 통과율이 아니다.

**미확인:** 시각적 품질 승인; 사용자 승인; 독립 검수.

**연결:** R04-M04, R05-G09, R05-G13 / R01-K25, R01-K18

**출처:** [D08: F03/최종 결론](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/WORK_REVALIDATION/final_report.md); [D06: B02-K05/K06/K11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/results/B02/experience_requirements.json); [D07: knowledge-style](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/project/encyclopedia/v2/data/views/dictionary.md)

## R06-D13 — 조건부 아이템·파티클·GUI 등 부가 기능

**기존 근거:** 고정 배포에서 아이템 선언 58/58은 기본 인벤토리 quad, 파티클 19/19는 블록 파괴 이벤트에서 실제 스프라이트 경로 확인. Macaw cabinet_door/drawer는 블록 아틀라스 조회 대체였지만 인벤토리에서 정상 표시.

**제작 판단 절차**
1. 가구마다 아이템 표시, 파티클, GUI, 레시피, 사운드의 필요성을 개별 판단한다.
2. 블록/아이템 모델과 파티클 경로를 분리한다. 특정 아틀라스에서 미해결이라는 이유로 실제 모든 표시 경로가 실패했다고 판정하지 않는다.
3. 기존에 관측된 경로는 버전 및 문맥과 함께 참고하고 새 기능은 필요할 때만 확인한다.
4. 요구되지 않은 기능은 미결정으로 두고 실제 해당 없음이 확인되면 N/A로 구분한다.

**적용 예:** 장식 전용 탁자의 시험팩이 item_display 시각 확인만 요구할 경우 별도 GUI/레시피 구현을 자동 추가하지 않는다.

**한계:** 58/58 및 19/19는 기존 고정 배포의 특정 조건. 신규 가구의 레시피/사운드/GUI 검증 아님.

**미확인:** 대상 아이템 표시; 대상 파티클; 대상 GUI; 대상 레시피; 대상 사운드.

**연결:** R04-M13 / R01-K28, R01-K21, R01-K23

**출처:** [D10: R10 및 월드 수납 상호작용](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/037b1b72ea7c1b59c35cf20842ce8698ed7714cc/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md)

## 유형별 연결

| 기존 연구 유형 | 제작 지식 | 비교 ID |
|---|---|---|
| 의자·스툴 | R06-D03 | C01–C03 |
| 소형 테이블 | R06-D04 | C04–C05 |
| 식탁·대형 테이블 | R06-D04 | C06–C07 |
| 수납장 | R06-D05 | C08–C09 |
| 책장·선반 | R06-D05 | C10–C12 |
| 소파·벤치 | R06-D06 | C13–C14 |
| 침대 | R06-D06 | C15–C16 |
| 주방 | R06-D07 | C17–C19 |
| 조명·장식 | R06-D08 | C20–C21 |

기존 비교 15 바닐라 구성 + 47 모드 상태 = 62 구성, 9 유형, 21 판정. 가전은 별도 R02 오븐 사례를 주방에 연결했다. 모든 유형이나 실제 게임 동작의 완전 확보를 의미하지 않는다.

## 요구사항 연결

- R01-K01: R06-D01
- R01-K18: R06-D01, R06-D02, R06-D03, R06-D04, R06-D07, R06-D12
- R01-K19: R06-D03, R06-D04, R06-D05, R06-D06, R06-D07, R06-D08
- R01-K21: R06-D09, R06-D10, R06-D13
- R01-K22: R06-D06, R06-D07, R06-D10, R06-D11
- R01-K23: R06-D05, R06-D06, R06-D08, R06-D11, R06-D13
- R01-K25: R06-D02, R06-D09, R06-D12
- R01-K28: R06-D08, R06-D13

## 미확인 및 후속

- target_pz_identity: 원본 가구/타일 ID 확인 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_front_vector: 원본 정면과 방향 확인 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_hidden_surfaces: 미관측 부위 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_variant_assembly: 원본 변형/조립 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_identity_priority: 대상 보호 특징 우선순위 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_allowed_simplification: 대상별 단순화 허용 — UNKNOWN; 대상 비교 및 승인 필요 시.
- target_style_acceptance: 스타일 수용 — UNKNOWN; 대상 비교 및 승인 필요 시.
- chair_target_seat_height: 좌판 목표 높이 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- chair_target_cushion_shape: 방석 목표 윤곽 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- chair_target_sit_pose: 착석 포즈 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- table_target_top_thickness: 상판 목표 두께 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- table_target_support_layout: 지지부 배치 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- storage_target_interior: 실제 내부 구조 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- storage_target_open_behavior: 개폐 동작 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- storage_target_capacity: 수납량 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- sofa_target_connection: 소파 연결 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- bed_target_assembly: 침대 조립 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- target_sleep_behavior: 수면 기능 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- appliance_target_top_band: 가전 상단 띠 비율 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- appliance_target_panel_angle: 조작판 각도 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- appliance_target_finish: 가전 실제 표면 처리 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- appliance_target_operation: 가전 동작 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- lamp_target_light: 조명 목표 광량 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- decor_target_contents: 장식 내용물 — UNKNOWN; PZ 원본/대상별 제작 근거 확보 시.
- unrepresented_type_guidance: 미조사 유형별 지식 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_model_format: 목표 모델 형식 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_editor_compatibility: 실제 편집 환경 호환 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_special_renderer: 특수 렌더러 필요 여부 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_blockstate_rules: 대상 상태 규칙 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_rotation_mapping: 대상 회전 매핑 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_world_uvlock: 월드 UV 결과 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_placement_result: 실제 배치 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_collision_shape: 충돌 상자 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_selection_shape: 선택 상자 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_function_behavior: 실제 상호작용 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_visual_acceptance: 시각적 품질 승인 — UNKNOWN; 대상 비교 및 승인 필요 시.
- target_user_approval: 사용자 승인 — UNKNOWN; 대상 비교 및 승인 필요 시.
- target_independent_review: 독립 검수 — UNKNOWN; 대상 비교 및 승인 필요 시.
- target_item_display: 대상 아이템 표시 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_particles: 대상 파티클 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_gui: 대상 GUI — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_recipe: 대상 레시피 — UNKNOWN; 목표 환경과 기능 요구 확정 시.
- target_sound: 대상 사운드 — UNKNOWN; 목표 환경과 기능 요구 확정 시.

다음 R07. R04/R05 기존 빈칸 유지. 공식 F01 PARTIAL/core 24/29, SQLite 정본/STATUS/main 및 기존 연구 결과 불변. 신규 모델, 게임, 검증 도구 제작 없음. 로컬 Codex 원본 및 비공개 파생 지식 공개 금지 유지.
