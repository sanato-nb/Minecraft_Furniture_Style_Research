# C05 최초 답변 고정

입력 HEAD 3e1817b9a29377d8865f0076f4d3e639f4904d26. 읽기 전용 SQLite와 정본 열람기만 사용했다. 질문과 사전 고정 기준은 열람했고 기존 F01/F03 상세 답변, 제작 수치, 모델, 원문은 열람하지 않았다. HANDOFF에서 요약 상태와 시험 대상 일부를 보았다. 외부 인간 검증이나 블라인드 시험은 아니다.

## B03-Q01 목재 좌판과 패딩 등받이 의자

목재 좌판과 하부 지지 프레임, 등받이의 윤곽 및 지지대를 보호한다. AF 표본의 좌판 후보는 12×2×12, 등받이 평면 후보는 8×9×0, 기둥 후보는 2×9×2다. 부품 역할은 형상에 기반한 추론이다. AF에 패딩을 부여할 근거가 없고, 의자 사례에서 패딩이 등받이에 있었다는 이력을 정본에서 확인하지 못했다. HC의 표면 교체 기록은 요소 12의 여섯 면에 한정된다.

제작 중 좌판 하단과 다리 상단, 등받이와 기둥의 접촉면을 좌표로 맞춘 뒤 동일 축척 시점에서 노출된 접합을 확인한다. 의도한 틈은 따로 표시하고 허용 오차를 일괄 적용하지 않는다. 목재 결을 부품 축과 평행하게, 패딩 표면은 결 대신 짧은 반복 직조로 구분하는 것은 내 설계 제안이다. 보호할 면을 지정한 뒤 UV 프레임 픽셀 수를 실제 면 길이로 나누고 회전 후 방향과 인접 면의 연속성을 비교한다. AF 46면에 대한 위치 이동 전후 UV 동일성은 확인되지만 그 기록만으로 46/46 밀도 1×1을 확정할 수 없다. 부품별 팔레트·면별 UV·자세와 게임/사용자 검증은 미확인이다.

- `pilot:mod:af-chair` · `s01-e4`, `s01-e7`, `s01-e8`의 `geometry.local_size` · AF-PARTS
- `dict:part:structure` · 조립 섹션 UNKNOWN · `knowledge-style` / STYLE-GUIDANCE
- `dict:material:surface` · `swap/method.steps`, `method.limitations` · HC-CUSHION
- `dict:uv:frame` · `knowledge-uv` / UV-RULE · `offset/method.steps` / AF-FACES

## B03-Q02 2칸 책상 깊이와 anchor

두 칸 점유로 책상의 실측 깊이를 계산할 수 없다. 좌표계에서 부품 경계의 최소·최대 Z 차이로 외형 깊이를 기록하고 설치 anchor, 회전 pivot, 정면, 모델→블록 변환, 실제 두 셀의 위치를 따로 둔다. V02는 16×8×16으로 깊이 한 블록·높이 반 블록의 부품 비교 사례다. S01→S02의 두 끝점은 Z −9, 깊이는 각각 12, 46면 UV 및 PNG는 동일하다. 실제 배치·충돌·anchor는 이 차이에서 도출할 수 없다.

같은 모델 단위·기준 격자·정면·직교 카메라 및 픽셀 배율에서 비교하고, 선택한 게임 버전에서 앞뒤 및 좌우 회전·두 셀 점유와 설치 기준점을 별도 확인한다. 대상 책상 치수·anchor·버전/형식·게임 배치는 UNKNOWN으로 유지한다. 카메라와 설치 시험 절차는 정본의 원칙을 구체화한 시험 제안이다.

- `pilot:vanilla:v02` · `v02-e0/geometry.local_size` · V02-S13
- `pilot:method:offset` · `offset/method.parameters`, `method.steps`, `method.limitations` · AF-DELTA, AF-FACES
- `pilot:mod:af-chair` · `s01-app`, `s02-app` · AF-STATE
- `dict:style:transfer` · `knowledge-style` / STYLE-GUIDANCE
