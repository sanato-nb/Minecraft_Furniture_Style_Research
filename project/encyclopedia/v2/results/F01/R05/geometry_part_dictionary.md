# F01-R05 — 형상·부품 비율 및 조립 지식 후보

**PASS (11개 요구사항의 후보 작성 범위).** 기존 1-5-B/C 요소·상태 원장, 1-4-D, 1-3-D, 런타임 후속, B02 역사 경험과 Work 시안을 다시 읽어 13개 제작 지식 후보를 작성했다. 기존 연구 지식의 재사용이며 새로운 고유 지식 수 또는 새 제작 검증 수가 아니다. 기존 offset/swap/plate와 R04를 연결한다. 정확한 대상 정보는 46개 고유 키로 null/UNKNOWN 기록하고 후속을 차단하지 않는다. 정본 이관은 R08 승인 범위에서 별도 처리.

## R05-G01 — 부품 역할·보호 범위 및 의미 판정

- 기존 근거: AF S01 요소 0–3은 2×5×2, 요소 4는 12×2×12, 요소 7은 8×9×0, 요소 8–9는 2×9×2. 기존 정본은 다리/좌판/등받이 후보를 위치로 추론하며 5–6의 역할은 미확인. B02-K02는 RW-389 목재 좌판을 쿠션으로 오해한 뒤 정정한 역사 기록.
- 요구사항: R01-K02, R01-K06 / 기존 후보 참조: LK-002, LK-004, LK-016, LK-045
- 제작 판단 절차(종합 제안):
  1. 원본에서 전체 실루엣과 부품의 경계를 관찰한다
  2. 부품 ID마다 역할·재질·관측/추론·연결 대상·보호 여부를 구분한다
  3. 요소 번호가 바뀌어도 의미상 부품을 추적할 수 있게 요소 ID 목록을 연결한다
  4. 수정 범위를 형상/위치/재질/UV 단위로 독립 지정한다.
- 적용 예: 의자 좌판과 등받이를 서로 다른 부품으로 관리한다. 패딩으로 판단한 부분만 수정하고, 확인되지 않은 보조 요소 5–6은 임의로 제거하지 않는다.
- 한계: 기하만으로 부품의 물성이나 역할을 확정할 수 없다. 역사 오판 기록은 보고서 파생 근거이며 모든 의자에 적용하는 구조 규격이 아니다.
- 미확인: 대상별 부품 역할의 정확한 의미; 가려진 부분의 실제 기하; 대상별 보호 부품 범위.
- 관련 지식: R04-M01, knowledge-af, knowledge-hc
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json), [G11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/data/views/dictionary.md)

## R05-G02 — 전체 외형과 상대 비율·플레이어 스케일

- 기존 근거: 선택 AF 오크 의자 S01의 외형은 12×16×12 모델 단위, HC S06은 14×27.94672272×16.20876682, Macaw S08은 12.02×23.9×13. 동일 유형에서도 높이는 1, 약 1.747, 1.494블록으로 다르다. B02-K04의 좌판 8.6→6, 책상 13.5→12는 과거 시안값.
- 요구사항: R01-K03, R01-K05 / 기존 후보 참조: LK-001, LK-003, LK-035, LK-038
- 제작 판단 절차(종합 제안):
  1. 모델 단위와 블록 단위를 기록한다(선택 Java 모델 16단위=1블록)
  2. 회전 및 조립 이후 전체 bounds의 폭/높이/깊이를 구한다
  3. 동일 축척에서 주변 가구와 플레이어를 배치해 비교한다
  4. 좌판/상판의 높이 차와 점유 폭을 기록하고 실제 포즈와 별개로 평가한다.
- 적용 예: AF 의자 외형 높이 16과 HC 약 27.95를 참조 범위의 차이로 활용하되 신규 의자 높이를 두 값 사이로 강제하지 않는다. 좌판 높이/전체 높이 비율은 대상 관측 근거가 있는 경우에만 결정한다.
- 한계: 정적 bounds는 충돌/실제 착석 위치가 아니다. 원본 2D 스프라이트의 픽셀을 정확한 3D 치수로 환산할 수 없음.
- 미확인: 대상 실제 폭; 대상 실제 높이; 대상 실제 깊이; 대상 좌판 높이; 실제 착석 포즈와 anchor.
- 관련 지식: knowledge-style
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json), [G10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/WORK_REVALIDATION/F03/review.md)

## R05-G03 — 판재의 두께·설치 높이·지지 구조

- 기존 근거: V02 반블록 두께 8, S13 커피테이블 상판 두께 2, Y=14~16. S12 중앙 지지대 4×14×4, Y=0~14. 대형 테이블 S15/S17/S19의 판재는 각각 3/4/5단위, Y=13~16/12~16/11~16. HC S17은 별도의 Y=16.1 영두께 오버레이를 갖는다. S18 독립 Macaw 탁자의 판재는 2단위이며 3단위 보조 구조가 그 아래에 있다.
- 요구사항: R01-K04, R01-K06, R01-K09 / 기존 후보 참조: LK-005, LK-019, LK-060
- 제작 판단 절차(종합 제안):
  1. 판재의 폭·깊이·두께·시작 Y를 독립 변수로 결정한다
  2. 고정한 상단 높이에서 판재 하단을 계산한다
  3. 지지대 및 앞치마의 실제 접점을 판재 하단에 맞춘다
  4. 영두께 오버레이와 실제 판재를 구분한다
  5. 연결 상태별 부품 구성이 바뀌는 경우 각 상태를 따로 기록한다.
- 적용 예: 예: S12 상판 상단 16−두께 2=하단 14, 지지대 상단 14와 접한다. 대형 탁자의 3/4/5단위 두께는 서로 다른 상태의 참조 사례이고 보편 규격이 아니다.
- 한계: HC S17 외형 전체 높이 4.1과 판재 두께 4를 혼동하지 않는다. S18/S19의 두께 차이를 무시하고 모든 상태에서 상판이 동일하다고 일반화하지 않음.
- 미확인: 대상 판재 두께; 대상 판재 설치 높이; 대상 지지 구조 배치.
- 관련 지식: plate, knowledge-s12, knowledge-s13, R04-M04
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/C/REPORT.md), [G11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/data/views/dictionary.md)

## R05-G04 — 본체 대비 상단 띠·뚜껑·돌출부 비율

- 기존 근거: Work 세탁기 시안은 받침 Y=0~1, 본체 Y=1~12, 뚜껑 Y=12~13, 뒤 조작부 Y=12~15. 본체 높이 11 대비 뚜껑 두께 1/11≈9.09%, 전체 높이 15 대비 1/15≈6.67%. 이는 실제 작성된 시안 수치이며 원본 치수가 아니다. Macaw S23 손잡이는 X=16~16.1, Y=12~13, Z=6~10.
- 요구사항: R01-K04, R01-K10 / 기존 후보 참조: LK-014, LK-048, LK-060
- 제작 판단 절차(종합 제안):
  1. 원본의 본체/상단 띠/뚜껑/조작판/손잡이를 분리한다
  2. 본체 높이와 전체 높이를 서로 다른 기준으로 둔다
  3. 각 부품의 상대 두께와 돌출량을 계산한다
  4. 상단 띠의 인상을 조작판 높이로 대신하지 않는다
  5. 지지·겹침·기능 및 실루엣을 비교한 뒤 필요한 요소만 수정한다.
- 적용 예: 세탁기 뚜껑을 두껍게 하는 경우 본체, 받침, 뒤쪽 조작판의 높이는 보호할지 먼저 지정한다. 상단 테두리가 필요하다는 관측이 있어도 원본 실제 두께나 추가 띠의 수치는 빈칸으로 유지한다.
- 한계: 이 수치는 Work 시안(4요소)이며 로컬 Codex 최종 시안과 다른 모델이다. 사용자 지적의 대상 치수를 복원한 것이 아님. 정확한 원본 두께/각도 미확인.
- 미확인: 세탁기 상단 띠 두께; 세탁기 실제 뚜껑 두께; 세탁기 조작판 각도; 대상별 돌출 비율.
- 관련 지식: R04-M06, R05-G03
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-4/entry03/REPORT.md), [G09](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/WORK_REVALIDATION/F03/models/washing_machine.json), [G10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/WORK_REVALIDATION/F03/review.md)

## R05-G05 — 설치 원점·피벗·점유·외형 분리

- 기존 근거: AF S01/S02 bbox Z는 2~14와 −7~5, 동일 크기 12×16×12. 기존 offset은 −9 이동. Macaw 서랍의 런타임 렌더 폭 1.00625블록과 충돌 폭 0.875블록은 다르다. B02-K03에는 설치 요청을 외형 깊이 변경으로 오해한 사례.
- 요구사항: R01-K03, R01-K05, R01-K20 / 기존 후보 참조: LK-001, LK-035, LK-036, LK-038
- 제작 판단 절차(종합 제안):
  1. 로컬 좌표계·정면·설치 anchor·pivot·바닥 접촉면을 각각 기록한다
  2. 점유 블록과 시각 bounds/충돌을 독립 기록한다
  3. 위치 이동은 형상 재설계와 구분한다
  4. 조립 좌표로 변환 후 외형과 기준점 변화를 별개로 계산한다.
- 적용 예: S01에서 Z 양 끝에 −9를 더하면 S02의 Z 범위가 되며 두 상태의 Z 길이는 12로 같다. 새 가구의 원점 이동에는 대상 좌표를 사용하고 −9를 고정 적용하지 않는다.
- 한계: 실제 게임 설치·착석 및 충돌은 목표 버전/상태에 따라 확인. 원본 맵 배치와 MC anchor 대응은 대상별 미확인.
- 미확인: 실제 설치 기준점; 대상 회전 pivot; 대상 정면 벡터; 대상 점유 칸; 실제 충돌 범위.
- 관련 지식: offset, knowledge-af, knowledge-style
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md), [G07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-3/D/D_REPORT.md), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json), [G11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/data/views/dictionary.md)

## R05-G06 — 직육면체·얇은 판·영두께 표면 구성

- 기존 근거: AF S01 등받이 후보 요소 7은 8×9×0. HC S06은 13요소 중 영두께 5개. HC 사이드 테이블 영두께 5요소의 실측 10면은 완전 투명했다. 동일 책장 PNG를 사용한 바닐라/모드 사례는 요소 1 대 10. Macaw S28은 10요소 31면.
- 요구사항: R01-K06, R01-K10 / 기존 후보 참조: LK-007, LK-013, LK-033
- 제작 판단 절차(종합 제안):
  1. 실제 두께와 깊이를 요구하는 부품은 입체 요소 후보로 둔다
  2. 평면 장식 또는 얇은 표면은 형식에서 지원되는 평면/얇은 판을 후보로 비교한다
  3. 면의 UV/알파와 기하 두께를 분리한다
  4. 정면·측면에서 깊이와 가림이 보존되는지 판단한다.
- 적용 예: 책장 선반의 실제 빈 공간은 입체 구조로 고려하고, 책등 표면의 미세 무늬는 텍스처 후보로 둔다. 등받이 평면은 시각적으로 필요한 기능과 게임 표시 조건이 맞는 경우에만 채택.
- 한계: 영두께와 영면적 UV, 투명 영역은 같은 의미가 아니다. 텍스처가 같아도 두 모델의 형상/시각 결과가 같지 않음.
- 미확인: 대상 형식에서 영두께 표면 표시; 대상 최소 형상 디테일.
- 관련 지식: R04-M09, R04-M12
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/C/REPORT.md), [G04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-4/entry03/REPORT.md)

## R05-G07 — 경사·곡면·둥근 모서리 선택

- 기존 근거: B02-K05에는 계단형 원, 분절 rod, 회전 얇은 판, 층별 쿠션 시도 및 과도한 계단/과매끈 표현 거절 기록. HC S06 요소 9의 로컬 크기 3×14×3, 조립 bbox Y=13.73852972~27.94672272, Z=13.00000233~17.20876682로 로컬 치수와 조립 경계가 다르다.
- 요구사항: R01-K06, R01-K07 / 기존 후보 참조: LK-017, LK-018, LK-048, LK-049
- 제작 판단 절차(종합 제안):
  1. 원본 윤곽에서 경사 방향과 끝점·모서리의 중요도를 정한다
  2. 목표 형식에 맞춰 회전 판/분절 직육면체/계단형을 비교 후보로 선택한다
  3. 회전 원점·각도·접합점과 로컬/변환 후 bounds를 구분한다
  4. 작은 부품을 무조건 다단으로 나누지 않는다
  5. 같은 시점·축척에서 윤곽과 Minecraft 스타일을 비교한다.
- 적용 예: 가전 뒤쪽 경사 조작판은 목표 형식에서 허용되는 회전 판 또는 짧은 계단형 대안을 비교한다. 정확한 원본 각도와 요소 회전 한계가 확인되기 전 구체 각도는 정하지 않는다.
- 한계: 기존 역사적 시도는 보편적으로 승인된 기법이 아니다. 조립 bbox만으로 정확한 회전 각/원점을 역산하지 않음.
- 미확인: 목표 포맷/버전 회전 제약; 대상 곡면 분절 수; 대상 경사 각도; 대상 모서리 윤곽.
- 관련 지식: R05-G04
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json), [G10](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/WORK_REVALIDATION/F03/review.md)

## R05-G08 — 방석의 볼륨과 부드러운 윤곽

- 기존 근거: HC S06/S07 요소 6은 12×2×13, Y=7~9, 쿠션 후보 요소 12는 10×2×12, Y=9~11. 두 상태의 해당 요소 형상은 같으며 6면 PNG/가시성이 변경된다. B02-K05의 층별 쿠션은 과거 시도.
- 요구사항: R01-K04, R01-K07, R01-K08 / 기존 후보 참조: LK-016, LK-017, LK-025, LK-049
- 제작 판단 절차(종합 제안):
  1. 프레임과 좌판/방석 경계를 고정한다
  2. 방석의 폭/깊이/전체 두께와 중앙·가장자리 높이를 별도 변수로 지정한다
  3. 평평한 단일 판과 단계적으로 폭이 좁아지는 층별 형태를 비교 후보로 둔다
  4. 직물 명암은 R04-M07에 따라 따로 조정한다
  5. 실제 원본 윤곽과 부드러운 인상에 맞는 대안을 고른다.
- 적용 예: 예시 HC 좌판 상단 Y=9와 쿠션 밑면 Y=9 접점은 원장으로 확인. 층별 방석은 밑단 너비를 보존하고 상부 폭/깊이를 단계적으로 줄일 수 있으나 구체 높이·단 수는 미확인.
- 한계: 10×2×12는 특정 모델의 평평한 요소 사례이지 볼록함의 정답이 아니다. 실제 게임 가시성·목표 방석 색·형태는 별도.
- 미확인: 방석 목표 전체 두께; 방석 중심-가장자리 높이 차; 방석의 적절한 층 수; 방석 목표 모서리 윤곽.
- 관련 지식: swap, knowledge-hc, R04-M01, R04-M07
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-4/entry03/REPORT.md), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json)

## R05-G09 — 접촉·지지·정렬·끼움과 의도적 틈

- 기존 근거: AF S01 다리 Y=0~5와 좌판 Y=5~7, 좌판 Y=7과 기둥/등받이 후보 시작 Y=7. S12 중앙 지지대 Y=0~14와 상판 Y=14~16. B02-K06은 과거 SAT 검사 및 의도된 분리 기록, 역사 허용오차 0.025단위를 명시.
- 요구사항: R01-K02, R01-K09 / 기존 후보 참조: LK-005, LK-015, LK-019, LK-037, LK-060
- 제작 판단 절차(종합 제안):
  1. 연결할 두 부품 및 역할을 먼저 지정한다
  2. 맞닿는 면/축과 가로·세로 접촉 범위를 구한다
  3. 의도된 끼움·겹침·틈·분리 여부를 기록한다
  4. 회전부는 로컬 접촉이 아니라 변환 후 실제 면과 끝점을 비교한다
  5. 최종 접합의 시각적 정렬·지지 인상 및 원본에 없는 돌출을 별개로 확인한다.
- 적용 예: 축정렬된 두 판의 Y 접촉은 상부 지지 끝 Y=하부 판 시작 Y이고 X/Z 겹치는 영역이 양수일 때 면 접촉 후보이다. 예 S01 좌판과 다리 0은 X/Z 각각 2단위 겹쳐 4제곱 모델 단위의 면 접촉. 끝점만 같은 경우는 면 접촉과 구분.
- 한계: 계산 예시는 축정렬에 한정. SAT 통과, 좌표 일치, 물리적 안정성, 시각적 자연스러움은 서로 다른 판단. 과거 0.025를 공통 허용값으로 쓰지 않는다.
- 미확인: 의도된 틈/끼움의 대상별 값; 목표별 접촉 허용오차; 회전부 실제 접합 결과; 접합의 시각 수용 여부.
- 관련 지식: knowledge-af, plate, R04-M11
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json), [G11](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/data/views/dictionary.md)

## R05-G10 — 실제 형상과 표면 표현의 분담

- 기존 근거: AF S20/S21은 동일 1요소 경계/UV에서 앞면 PNG 변경, HC S22도 1요소. Macaw S23은 5요소와 손잡이 0.1×1×4. 책장은 동일 PNG에 요소 1/10. B02-K07은 용접선 표면 처리와 냉장고 내부 선반 평면화로 깊이감이 훼손된 사례.
- 요구사항: R01-K06, R01-K10 / 기존 후보 참조: LK-006, LK-007, LK-010, LK-014, LK-018, LK-061
- 제작 판단 절차(종합 제안):
  1. 원본의 실루엣·깊이·구멍·가림·돌출 및 기능 요구를 구분한다
  2. 실제 윤곽을 바꾸는 부품은 모델 요소를 우선 비교한다
  3. 미세 표면 변화나 얕은 이음은 텍스처 후보로 비교한다
  4. 표면만 변경하는 상태는 기하 유지가 적합한지 검토한다
  5. 실제 가구를 알아볼 수 없는 단순화는 반례로 남긴다.
- 적용 예: 서랍의 열림 표시를 앞면 텍스처로 바꾸는 방식과 실제 돌출 손잡이를 모델로 만드는 방식은 목적이 다르다. 앞면 상태 표시가 필요해도 실제 열린 공간의 깊이가 필요하다면 별도 기하가 필요할 수 있다.
- 한계: AF 서랍 상태 사례로 실제 물리적 서랍 열림 깊이/애니메이션을 확정하지 않음. 평면화 실패는 보고 파생 경험.
- 미확인: 표면으로 대체할 수 없는 깊이; 정체성이 보존되는 단순화 한계.
- 관련 지식: R04-M05, R04-M06
- 출처: [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/C/REPORT.md), [G04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-4/entry03/REPORT.md), [G08](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/project/encyclopedia/v2/results/B02/experience_requirements.json)

## R05-G11 — 상태별 부품 조립과 연결형 가구

- 기존 근거: AF 오크 탁자는 인접/대각선에 따라 1~5 multipart 모델, 벤치는 1~2 모델을 선택한다. HC 코너 소파 S33→S34 8→6 요소, Macaw S35→S36 11→7 요소, PNG 경로 집합 유지. AF 벤치 S30→S31 10→7 요소, 46→34면.
- 요구사항: R01-K06, R01-K09, R01-K20 / 기존 후보 참조: LK-005, LK-007, LK-008, LK-011, LK-037, LK-039
- 제작 판단 절차(종합 제안):
  1. 기본 모듈을 좌판/등받이/팔걸이/지지대로 나눈다
  2. 독립형/끝형/중간형/코너형에서 유지·제거·회전할 부품을 정의한다
  3. 이웃 위치·방향·연결 속성과 모델 선택을 연결한다
  4. 연결 모서리의 실제 지지와 틈을 비교한다
  5. 동일 텍스처를 써도 모델별 UV/배치는 별도 확인한다.
- 적용 예: 직선 소파와 코너형에서 불필요한 팔걸이를 제거하는 구성을 후보로 둔다. 특정 사례의 8→6 또는 11→7 요소 감소량을 다른 모드 규칙으로 강제하지 않는다.
- 한계: 사례의 요소 수는 선택 상태와 적용 인스턴스 수다. 동일 bbox가 동일 요소를 의미하지 않으며 중복 제거 전 가림·상태·UV를 확인해야 함.
- 미확인: 목표 가구 연결 상태 규칙; 목표 코너형 유지/제거 부품; 연결형의 실제 지지 구조.
- 관련 지식: R05-G09
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G02](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/ELEMENTS.csv), [G03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/C/REPORT.md), [G07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-3/D/D_REPORT.md)

## R05-G12 — 다중 블록 가구와 표시·충돌 분리

- 기존 근거: HC Fancy Bed 코드에서 FOOT facing 방향에 HEAD를 배치. 북향 S37/S38 조립에서 머리 모델 Z−16 이동 후 발치 요소 11과 머리 요소의 8꼭짓점 일치, 스프라이트는 다른 6quad. 기존 런타임에서 바닐라 침대 1×0.5625×2(전용 렌더 36quad), HC 1×1×2(78quad), HC 머리/발치 낙하 정지 높이는 9/16블록.
- 요구사항: R01-K03, R01-K05, R01-K20 / 기존 후보 참조: LK-009, LK-035, LK-036, LK-038, LK-039
- 제작 판단 절차(종합 제안):
  1. 가구 전체의 기준 블록과 점유 칸/부품을 분리한다
  2. 머리/발치 등 구성 칸의 변환 및 인접 조건을 기록한다
  3. 상태별 표시 모델·전용 렌더·중복 위치 면을 구분한다
  4. 조립 bounds와 실제 충돌/기능을 따로 비교한다.
- 적용 예: 2칸 침대의 배치 기준과 두 모델의 로컬 좌표를 먼저 대응시킨다. 일반 모델 요소 0이라는 바닐라 원장 기록을 빈 침대라고 해석하지 않는다.
- 한계: 관측은 고정 버전 북향 사례. 9/16은 선택 HC 실제 낙하 정지 높이이며 모든 침대의 충돌 높이가 아니다. PZ 다중 타일 대응은 별도.
- 미확인: 다중 블록 기준 칸; 다중 블록 실제 점유; 다중 블록 실제 작동; 배치/충돌 결과.
- 관련 지식: R05-G05, R05-G11
- 출처: [G05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md), [G06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/D/REPORT.md), [G07](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-3/D/D_REPORT.md)

## R05-G13 — 복잡도 절감과 가림·표시 보존

- 기존 근거: 책장 동일 PNG 1 vs 10요소, S33/S34의 일부 동일 bbox 요소, HC 의자/사이드 테이블/선반의 투명 오버레이 및 이웃 유무 실제 관측 보고. 1-5-D 선택 표본 322개 cullface 선언 면. 성능 측정값은 이 원장들에서 확인되지 않았다.
- 요구사항: R01-K06, R01-K27 / 기존 후보 참조: LK-044, LK-033
- 제작 판단 절차(종합 제안):
  1. 원본 정체성·부품·필요한 깊이와 상태별 표시를 보호한다
  2. 요소 수·면 수·텍스처 사용량을 비용의 관찰 가능한 지표로 기록한다
  3. 겹침/가림 후보가 있어도 역할·재질·UV·상태가 같은지 먼저 확인한다
  4. 단순화 전후의 실루엣과 인접 상태의 표시를 비교한다
  5. 실제 반복 배치 성능 문제가 생긴 경우에만 목표 환경에서 측정한다.
- 적용 예: 동일 위치에 있는 두 면이 다른 스프라이트로 연결되는 HC 침대 사례는 자동 중복 제거의 반례 후보이다. 실제로 제거했을 때 문제를 일으킨다는 새 시험은 수행하지 않았다.
- 한계: 요소/면 수는 FPS 또는 메모리 비용의 직접 실측치가 아니다. 보편적인 최대 요소 수와 성능 예산 미확인.
- 미확인: 요소/면의 실제 비용 예산; 반복 배치 실제 성능; 단순화 후 가림 효과.
- 관련 지식: R04-M12, R05-G12
- 출처: [G01](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/B/CASES.csv), [G03](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/C/REPORT.md), [G04](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-4/entry03/REPORT.md), [G05](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/runtime_followup/REPORT.md), [G06](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/7cbf836ce10b21c6cae0bd5ff6f8744dd638165e/research/furniture_mods/phase_1-5/D/REPORT.md)

## 요구사항 연결

| ID | 후보 |
|---|---|
| R01-K02 | R05-G01, R05-G09 |
| R01-K03 | R05-G02, R05-G05, R05-G12 |
| R01-K04 | R05-G03, R05-G04, R05-G08 |
| R01-K05 | R05-G02, R05-G05, R05-G12 |
| R01-K06 | R05-G01, R05-G03, R05-G06, R05-G07, R05-G10, R05-G11, R05-G13 |
| R01-K07 | R05-G07, R05-G08 |
| R01-K08 | R05-G08 |
| R01-K09 | R05-G03, R05-G09, R05-G11 |
| R01-K10 | R05-G04, R05-G06, R05-G10 |
| R01-K20 | R05-G05, R05-G11, R05-G12 |
| R01-K27 | R05-G13 |

## 미확인 필드

| 정보 | 값 | 확인 조건 |
|---|---|---|
| 대상별 부품 역할의 정확한 의미 | UNKNOWN | PZ 원본 정보 |
| 가려진 부분의 실제 기하 | UNKNOWN | 추가 원본 방향이 필요할 때 |
| 대상별 보호 부품 범위 | UNKNOWN | 제작 대상 선택 시 |
| 대상 실제 폭 | UNKNOWN | PZ 원본 또는 제작 선택 |
| 대상 실제 높이 | UNKNOWN | PZ 원본 또는 제작 선택 |
| 대상 실제 깊이 | UNKNOWN | PZ 원본 또는 제작 선택 |
| 대상 좌판 높이 | UNKNOWN | 원본/포즈 요구 시 |
| 실제 착석 포즈와 anchor | UNKNOWN | 착석 기능 필요 시 |
| 대상 판재 두께 | UNKNOWN | 원본과 제작 선택 |
| 대상 판재 설치 높이 | UNKNOWN | 원본과 제작 선택 |
| 대상 지지 구조 배치 | UNKNOWN | 원본과 제작 선택 |
| 세탁기 상단 띠 두께 | UNKNOWN | PZ 원본 관측 |
| 세탁기 실제 뚜껑 두께 | UNKNOWN | PZ 원본 관측 |
| 세탁기 조작판 각도 | UNKNOWN | PZ 원본 관측 |
| 대상별 돌출 비율 | UNKNOWN | 원본과 제작 선택 |
| 실제 설치 기준점 | UNKNOWN | 대상 배치 자료 |
| 대상 회전 pivot | UNKNOWN | 실제 형상 제작 시 |
| 대상 정면 벡터 | UNKNOWN | 대상 방향 자료 |
| 대상 점유 칸 | UNKNOWN | 대상 배치 자료 |
| 실제 충돌 범위 | UNKNOWN | 게임 기능 필요 시 |
| 대상 형식에서 영두께 표면 표시 | UNKNOWN | 해당 기법 필요 시 |
| 대상 최소 형상 디테일 | UNKNOWN | 실제 제작 비교 |
| 목표 포맷/버전 회전 제약 | UNKNOWN | 해당 회전 필요 시 |
| 대상 곡면 분절 수 | UNKNOWN | 실제 제작 비교 |
| 대상 경사 각도 | UNKNOWN | 원본과 제작 선택 |
| 대상 모서리 윤곽 | UNKNOWN | 원본과 제작 선택 |
| 방석 목표 전체 두께 | UNKNOWN | 원본과 제작 선택 |
| 방석 중심-가장자리 높이 차 | UNKNOWN | 원본과 제작 선택 |
| 방석의 적절한 층 수 | UNKNOWN | 실제 제작 비교 |
| 방석 목표 모서리 윤곽 | UNKNOWN | 원본과 제작 선택 |
| 의도된 틈/끼움의 대상별 값 | UNKNOWN | 제작 시 결정 |
| 목표별 접촉 허용오차 | UNKNOWN | 실제 필요 시 |
| 회전부 실제 접합 결과 | UNKNOWN | 회전 접합 필요 시 |
| 접합의 시각 수용 여부 | UNKNOWN | 실제 제작 비교 |
| 표면으로 대체할 수 없는 깊이 | UNKNOWN | 원본과 제작 선택 |
| 정체성이 보존되는 단순화 한계 | UNKNOWN | 실제 제작 비교 |
| 목표 가구 연결 상태 규칙 | UNKNOWN | 연결 기능 필요 시 |
| 목표 코너형 유지/제거 부품 | UNKNOWN | 연결형 제작 시 |
| 연결형의 실제 지지 구조 | UNKNOWN | 연결형 제작 시 |
| 다중 블록 기준 칸 | UNKNOWN | 다중 블록 제작 시 |
| 다중 블록 실제 점유 | UNKNOWN | 다중 블록 제작 시 |
| 다중 블록 실제 작동 | UNKNOWN | 실제 기능 필요 시 |
| 배치/충돌 결과 | UNKNOWN | 실제 게임 필요 시 |
| 요소/면의 실제 비용 예산 | UNKNOWN | 성능 목표 명시 시 |
| 반복 배치 실제 성능 | UNKNOWN | 성능 문제 발생 시 |
| 단순화 후 가림 효과 | UNKNOWN | 실제 단순화 필요 시 |

R04의 빈칸은 그대로 유지한다. 세탁기 시안의 덮개 두께 1단위는 Work 4요소 시안의 실제 좌표를 읽어 계산한 값이며 Codex 시안이나 원본 치수로 대체하지 않는다. 기존 좌표 비교를 제작 판단에 활용하되 정확한 원본 비율, 형식별 회전 한계, 곡면 분할 수, 접합 허용오차, 실제 반복 배치 성능을 확정하지 않는다. 별도 비공개 파생 자료를 공개하지 않으며 기존 후보 ID는 연결용이다. R06 다음. 공식 F01 PARTIAL/core 24/29, 정본/main 불변.
