# VAN-001 P04 지원 범위 및 종료 관문 재심사

검토 head 44bba671a957361ec1bb9f27f04f9af8da4d67e0. 기존 잠금·역사 자료 불변. 13개 근거 blob 및 시험 코드 identity 고정. [writer 실행 #46274988923](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46274988923) 6/6 Job, 동일 시험 head 관련 20/20 workflow SUCCESS 재조회; 실제 consumer 로그 5524행/84 PASS/5440 HOLD 및 논리 DB digest 일치. 외부 독립 검수자 승인은 아님.

## 지원 경계
| 항목 | 상태 | 확인 범위 |
|---|---|---|
| STRUCTURE | PASS_BOUNDED | 2390 models; 1134 elements; 4039 declared faces; 원본 선언/상속; 전체 bake 아님 |
| STATE | PASS_BOUNDED | 7592 options; 9193 states; 19440 applications; 문법 상태·가중치·변환; runtime registry 아님 |
| UV_TRANSFORM | PASS_BOUNDED | 96 face + 96 state + 96 uvlock; 29 groups; 73610 option faces; 실제 option mesh/표본; 최종 atlas 제외, 비항등 상태+요소+uvlock 실제 조합 0 |
| POSITION_DIRECTION | PASS_BOUNDED | 73610 faces; 883320 components; 73450 non-null; 160 null; 고정 float32 정점/방향; null 렌더 승인 아님 |
| PNG | PASS_BOUNDED | 1111 PNG; 1651 frames; 471808 pixels; 독립 디코딩과 선언 프레임; runtime atlas 아님 |
| SHADER | PASS_BOUNDED | 4814848 channels; 동일 Mesa/llvmpipe 환경 진단; 기존 exact HOLD 별도 |
| PIXEL_FIXTURES | PASS_BOUNDED | 5 positive C3 fixtures; 1 negative; 선택된 unlit nearest 사례, 15284 전체 슬롯 아님 |
| UNSUPPORTED | HOLD | 178 options; 350 slots; 834 samples; 160 faces; 이질 분모. 특수/no-provider, state/world tint, 퇴화, atlas/compositing 미확정 |
| EXACT_SAMPLE | HOLD | 3279 channels; 639 UV samples; 과거 exact 판정 유지; 환경 진단 자동 대체 금지 |
| ACTUAL_DISPATCH | PARTIAL | 5524 evidence records; 84 PASS; 5440 HOLD; 고정 원장/집계 가져오기만, 개별 연구 단위 oracle 호출 미연결 |

잠금 P04는 미지원 명시 HOLD 허용. 전체 게임 기동이나 모든 특수 모델 구현을 새 종료 조건으로 요구하지 않는다. 집계 PASS로 다른 단위 정확성/렌더 승인 금지. 219996/220830 제한 표본, 내부 exact 부분시험 2946의 639 HOLD 등 이질 분모 합산 금지.

## 종료 차단 항목
- **P04-B01** 개별 연구 단위의 독립 oracle 호출/지원 판정 경로 미연결. 완료 조건: 원본·단위 ID·oracle/config/environment·실제/기대값 결합, 누락/미지원 HOLD 및 불일치 FAIL 실증. 집계나 타 ID PASS 차용 금지.
- **P04-B02** 고정 셰이더 진단과 역사 exact 표본의 지원 정책 미연결. 완료 조건: 개별 단위에서 환경과 정확 비교 검증, 미지원/불명 HOLD. 기존 3279/639 HOLD 기록 유지.
- **P02-B01** 부분 writer BATCH=256, 잠금 최대 16단위 checkpoint 불충족; 275배치 큐 writer 아님. 완료 조건: 고정 lane/batch/ordinal, 최대16단위 원자 checkpoint·rollback·충돌·재시도 시험.
- **P03-B01** 부분 DB 별도 Job 복원 성공, 전체 큐/예산/장기 복구 미검증. 완료 조건: 고정 큐, Job 최대4배치·35/45분 제한·변경 입력 거부·권리 승인 위치 복구.
- **P05-B01** 고정 환경 render ID/카메라/출력/정확성 및 2 Job 저장 미검증. 완료 조건: 지원 fixture 생성/정확성 별도 판정, 미지원 HOLD, 환경/증거 연결 및 2 Job 저장.
- **P06-B01** 권리 UNKNOWN, 30일 임시 전송물, 검수자/장기 저장소 미승인. 완료 조건: 실제 승인 위치·권리·검수 접근·복원 검증. 공개·운영 별도 승인.

기존 writer 256단위는 제한 시험 설정이며 잠금 최대16 checkpoint 불충족. P02/P03 별도 교정. P04 일반 per-unit dispatcher 미연결. 고정 근거 없는 대상은 HOLD, 변조/실제 정확 불일치는 FAIL 또는 실행 차단.

## 판정
종료 심사 수행, P04 PARTIAL. P01 PASS, P02/P03 PARTIAL, P05/P06 NOT_EXECUTED. 11-B BLOCKED. 운영 DB·원본·main 불변. 다음 P04-B01/B02만 집중 실행한 후 P02/P03/P05/P06. [기계 판독 심사](PREFLIGHT_P04_FINAL_SUPPORT_REVIEW.json).
