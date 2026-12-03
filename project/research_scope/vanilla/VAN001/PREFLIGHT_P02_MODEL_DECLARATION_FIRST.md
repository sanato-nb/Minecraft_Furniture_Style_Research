# P02-B01 모델 선언 최초 저장 시험 및 실제 geometry 후속

- 시험 commit 894a0337cb3a617ee41f98114595772a5211ac48, [Actions #46334057762](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46334057762) job 141570196432 SUCCESS.
- ZIP 15339201736 직접 다운로드, CRC·SHA256 8f082b82f9ebe2da0a66be876dfe9e95afbfb595a8163977b0772b9948c440a4 일치. DB SHA256 d4183f64cd680303e2b9b6a39856f5fd56586ea6b02317d3286b23e509d171b0, manifest SHA256 2a929bf03fff7d83e61b98084d07ed0292024eeac742b535180416f5d3a49358, 논리 SHA256 86442ef1d7479f24e2a44707aac43e65f02aaf54c402d419b76aa0fc4b22bcc6 확인.
- 기존 448개, 28 checkpoint, 13,612 typed 기록, 33 근거, 전체 51테이블 논리 지문, FK 및 무결성 유지. 64개 snapshot/model/object/evidence link, 슬롯 103개. 모델 원본 선언 64개 모두 직접 elements 부재이므로 UNKNOWN 해상, element/face 저장 0. parent 변조 거부 시험 1/1, 기존 rollback/idempotency 등 유지.
- 따라서 최초 시험으로 실제 좌표·면·UV 저장 경로를 검증했다고 간주하지 않는다.
- 기존 잠금 큐에서 cube.json이 포함된 MODEL-0010(64개) 별도 geometry probe 추가. 275배치·32,750 전체 단위 분모 불변. 기존 baseline과 별개 격리 DB/Job, 최대 16 checkpoint, 최대 4배치 조건 유지. 양성 geometry와 좌표/UV 변조 음성 검증 추가. CI 및 생성 DB 별도 확인 필요.
- P02/P03 PARTIAL, P04 사전검증 PASS, 11-B BLOCKED. 원본, 운영 DB, main 변경 없음.
