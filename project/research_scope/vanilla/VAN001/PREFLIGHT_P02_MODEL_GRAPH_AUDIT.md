# P02-B01 모델 상속·로컬 형상·텍스처·UV writer 실제 시험

시험 커밋 36f8d27bb6cb1b46863a117aa9ae8218b755f81d, [Actions #46336169599](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46336169599) baseline/geometry 두 Job SUCCESS. 범위·계획 blob 일치. 기존 5배치 512단위를 재시험하며 본 연구 큐는 전진하지 않음.

| 격리 시험 | root 모델 | 상속 | 직접 provider | provider HOLD | 적용 요소 | 면 binding | UV PARTIAL/HOLD |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline MODEL-0001 | 64 | 61 | 0 | 3 | 113 | 540 | 540/0 |
| geometry MODEL-0010 | 64 | 44 | 19 | 1 | 149 | 630 | 410/220 |
| 합계 | 128 | 105 | 19 | 4 | 262 | 1170 | 950/220 |

- 318 model_definition, 265 model_element, 1188 model_face, 473 model_slot, 190 parent reference_edge, 135 texture_definition, 3466 object_evidence 행. 부모와 텍스처는 snapshot별 반복될 수 있어 고유 원본 수 아님.
- 1170 binding의 기본 UV 978 DECLARED / 192 DEFAULT, 저장된 순서와 회전된 정규화 좌표 SQL 재계산 일치. 모든 UV는 PARTIAL 또는 HOLD, PASS 0. root provider 경로·요소·면·명시 UV 수를 SQL에서 재구성하여 P04 actual/expected SHA256 128/128 일치, P04 PASS 124/HOLD 4 유지.
- CI에서 부모/텍스처 원본 바이트 hash 검증 및 Pillow 11.3.0/PyPNG 0.20220715.0 RGBA 이중 디코딩. 요소 회전·AABB는 기존 수식 활용 후보, 새 공식 AABB oracle 없음. 실제 상태 회전/UV-lock/frame/atlas/tint/render 미승인.
- 두 ZIP 15339942499/15340255716 직접 다운로드 후 CRC, ZIP/DB/manifest SHA256, 51테이블 논리 지문, 근거 33/9개, 객체 locator 3466개, 결과 ID 중복 없음, SQLite integrity ok/FK 0. 다운로드 DB의 UV 순열 검사는 기본 UV 행을 입력으로 하므로 별도 원본 전수 oracle 아님.
- 기존 rollback/재입력/충돌/순서/cap 통과, 부모 provider·면 UV·텍스처 연결 변조 검출 6/6 추가. 기존 선언과 좌표/UV 변조 시험 유지.
- provider HOLD: acacia_hanging_sign, acacia_sign, air, cyan_shulker_box. geometry 템플릿 등의 미해결 면 220개 UNKNOWN/HOLD. 상속 부모의 선언 슬롯은 UNKNOWN을 유지하며 root 컨텍스트의 슬롯만 해석. 원인 세분화 및 독립 texture binding 비교는 후속.
- P02/P03 PARTIAL, P04 사전검증 PASS, P05/P06 NOT_EXECUTED, 11-B BLOCKED. 본 연구 시작·main 병합·운영 DB 적용 없음. 권리 UNKNOWN, 30일 아티팩트의 장기 공개 승인 없음.

[기계 판독 증거](PREFLIGHT_P02_MODEL_GRAPH_AUDIT.json).
