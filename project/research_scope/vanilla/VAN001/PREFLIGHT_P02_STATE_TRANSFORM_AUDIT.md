# P02-B01 블록상태 선언 옵션 회전·UV-lock writer 실제 검증

시험 커밋 73e7403f4fbae77baa20472edbefc74c587d1292, [Actions #46338718458](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46338718458) baseline/geometry/state 3/3 Job SUCCESS. 범위·계획 Git blob 불변. STATE-0001은 기존 baseline의 64개 단위를 독립 DB로 재시험하므로 고유 시험 분모는 기존 5배치·512단위 유지.

## STATE-0001 제한 시험
- 64개 상태 원본, 선언 옵션 595개, 회전 옵션 425개, UV-lock 184개, 실제 조합 24종. provider RESOLVED 585/HOLD 10. 선언 옵션별 595개 snapshot과 595개 state_option, state_application UNRESOLVED(실제 선택 아님). 적용 요소 1,205개, 면 5,618개, 네 꼭짓점 22,472쌍, UV-lock에 의해 좌표가 실제 변경된 면 1,432개.
- P04 STATE_OPTION 원본 옵션 해시, MODEL_PROVIDER 제공자 해시, MESH_UV_CULLFACE 및 POSITION_DIRECTION 11,236개 ID/원본 연결/기존 판정 보존. 고정 B1/B3 공식 fixture의 별도 좌표·UV 기대값과 후보 비교, 최대 좌표 오차 3.942001436385567e-8 블록 단위, UV 5.000000014021566e-8, 기존 허용치 1e-6 이내. 새 후보가 역사 Blender 원장의 실제값 해시와 동일함을 주장하지 않는다.
- 전용 테이블 state_definition/rule/option/application, geometry_instance, face_binding 및 원본 근거 17,831행. snapshot별 반복 가능. 모든 face_binding UV PARTIAL 5,618, PASS 0. 실제 상태 조합 선택 미검증.
- 회전, UV-lock, UV 좌표, geometry transform 변조 거부 4/4. 롤백·중복·부분 재입력·충돌·순서·cap 기존 검증 유지.
- ZIP 15340864544(state), 15340139918(geometry), 15341248181(baseline) 직접 다운로드 및 CRC·ZIP/DB/manifest SHA256, 51테이블 논리 지문 각 일치, FK 0, integrity ok, 근거 9+9+33개 실물 해시/크기/권리 UNKNOWN 확인. STATE DB에서 595개 옵션과 11,236 면별 원장 ID/내용을 checkpoint payload와 직접 대조하고 저장된 reference와 UV/위치 오차 및 lock 변화 수 재계산. 새 외부 원본 oracle/검수자 승인 아님.
- STATE_SYNTAX 647 및 STATE_APPLICATION 906은 기존 typed 근거 저장만, 정규화된 모든 상태 조합·가중 선택·참조 관계 writer는 후속. 모델 로컬 미확정 면 220개, texture/frame, render, semantic writer 및 실제 Job 간 복원/권리 정책 미완료.

P02/P03 PARTIAL, P01/P04 PASS(사전검증), P05/P06 NOT_EXECUTED, 11-B BLOCKED. 권리 UNKNOWN 및 30일 임시 아티팩트, 원본/운영 DB/main 변경 없음.

[기계 판독 증거](PREFLIGHT_P02_STATE_TRANSFORM_AUDIT.json).
