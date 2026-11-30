# P02 의미·디자인·기법 후보 writer 제한 검수

시험 commit 1c77249f52e791aff1899467bfbd7782c19d5f15, [재시험 Actions #46358329694](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46358329694), 의미 Job SUCCESS. 고정 범위·실행계획 blob 불변. 기존 회귀 Job 기록: writer (semantic: success; writer (baseline: success; writer (state: success; writer (combinations: success; writer (texture: success; writer (geometry: success.

| 항목 | 수량 |
|---|---:|
| SEMANTIC-0001/0010 모델 | 128 |
| 형상 지표 계산 / HOLD | 124 / 4 |
| 요소 치수 / 텍스처 지표 | 262 / 116 |
| 픽셀 표본 합계(스냅샷별 중복 포함) | 35,072 |
| 측정 / 근거 | 506 / 506 |
| 의미 주장 UNKNOWN HOLD / ESTIMATED PARTIAL / CONFIRMED | 634 / 2 / 0 |
| 기법 후보 / 승인 / 단계 | 1 / 0 / 3 |
| 후보 하위 원본 / 템플릿 반례 | 2 / 1 |
| checkpoint | 8 |

- 첫 시험 #46357971607 의미 Job 실패(negative declared extent). cube_all_inner_faces 및 cube_bottom_top_inner_faces 실제 원본의 from [15.998,0.002,0.002], to [0.002,15.998,15.998] 확인. 원본 순서 유지, signed delta와 절대 치수 구분, 선언 경계 interval 재계산. 역방향 요소 2개/모델 2개, 회전 요소 포함 모델 20개는 선언상 대칭 UNKNOWN. 원본 모델 변경 없음.
- 128 모델 P04 provider proof 재사용, 모델 구조/면 UV는 이전 제한 판정 유지. 506 측정 중 502 PASS(측정 범위 한정)/4 HOLD. 텍스처 지표는 전체 source sheet 이중 디코딩 및 색상·alpha·RGB 정수 명암 proxy·인접 변화 계산, 재질/시각 스타일 판단 아님.
- acacia_slab/andesite_slab의 공통 slab provider와 서로 다른 PNG의 6면 연결 확인. template 단독 6면 미해결 반례, 후보 기법 및 단계 3개 저장. 서로 다른 원본이나 동일 형상 제공자, 독립 형상군 일반화 아님. 미확인 기능·부품·재질·스타일을 확정하지 않음. 승인 0. 권리 UNKNOWN.
- 변조 검출 6/6, 승인·권리 차단 2/2 및 2배치 rollback/retry/cap/gap/collision 통과. ZIP 15348779433 직접 다운로드, CRC·ZIP/DB/manifest SHA256, 51개 테이블 논리 지문·스키마·16개 실물 근거 해시, FK 0/integrity ok. SQL provider 해시 128, 모델/요소 치수 124+262, PNG 지표 내부 관계 116건 재검산, 후보 원본 pin/반례/3단계 확인. 로컬 독립 PNG 원본 재디코딩 아님(CI에서 수행). 다른 회귀 산출물 직접 재검수하지 않음.
- 고유 writer 시험 범위 12배치·1024단위(이전 10배치·896 + 의미 2배치·128). 의미 lane 자체 독립 oracle 0건이므로 unit HOLD 128/128. 11-B 본 연구 시작 금지, P02/P03 PARTIAL, P01/P04 PASS 사전검증, P05/P06 NOT_EXECUTED. 다음 P02 통합 및 종료 심사. 원본/운영 DB/main/고정 원장 변경 없음. 임시 증거 30일.

[기계 판독 근거](PREFLIGHT_P02_SEMANTIC_WRITER_AUDIT.json).
