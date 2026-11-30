# P02-B01 실제 모델 선언 writer 제한 시험 및 직접 산출물 감사

시험 커밋 9b9e48ee1241f8031b6103913d90118c36e23e27, [Actions #46334490033](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46334490033) 두 Job SUCCESS. 범위·계획 blob 일치 및 기존 역사 기록 보존.

| 격리 시험 | 단위 | PASS/HOLD | checkpoint | 모델/요소/면/슬롯 |
|---|---:|---:|---:|---:|
| baseline (4배치) | 448 | 428/20 | 28 | 64/0/0/103 |
| geometry (MODEL-0010) | 64 | 63/1 | 4 | 64/39/178/163 |

겹치지 않는 제한 probe 5배치·512단위, 128모델, 32개 체크포인트, 13,676개 개별 저장 근거. 전체 등록 275배치·32,750단위는 각 DB 동일하므로 합산 금지. 실제 본 연구 수행 아님.

- ZIP 15339975108 및 15339651714 직접 다운로드, CRC, GitHub ZIP SHA256, DB/manifest SHA256, 모든 51테이블 논리 지문, 근거 33/9개, 275배치 단위 목록 해시, 결과 및 typed record 식별자, source 연결, checkpoint 16단위 검증. SQLite integrity ok/FK 0. 권리 UNKNOWN.
- geometry DB 모델 19개 직접 요소 provider, 45개 UNKNOWN. 명시 UV 138면, 암시 UV 40면, 요소 회전 6개, 면 회전 선언 20개. 객체 근거 281/281 연결. 별도 원본 cube/cross/crop/cube_column_uv_locked_x를 고정 pin에서 조회하여 DB의 실제 좌표·선언된 UV·회전·면을 대조. 전체 64개 원본의 재대조는 CI 내 writer audit가 수행했다.
- 기존 rollback/idempotency/충돌/순서/cap/부분 재입력/격리 시험 통과; geometry 좌표와 UV 변조 검출 2/2 및 parent 변조 검출 1/1. 선언 geometry 저장 기능의 제한 검증이지 변환 결과의 정확성 승인이 아니다.

## 판정
P02 PARTIAL. raw_properties_json 미저장, 상속 geometry/face_binding/실제 변환 UV, TEXTURE·STATE 전용 도메인 저장, RENDER·SEMANTIC 및 실제 운영 연동 미완료. P03 실제 복원, P05/P06 미완료. P04 사전검증 PASS 및 TV001 역사 CLOSED_PARTIAL 유지. 11-B BLOCKED. 두 DB 별도 fixture, 원본·운영 DB·main 변경 없음. 권리 UNKNOWN, 임시 ZIP의 장기 보존이나 공개 승인은 하지 않음.

[기계 판독 증거](PREFLIGHT_P02_MODEL_DOMAIN_AUDIT.json).
