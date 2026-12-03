# VAN-001 P02-B01 최초 고정 큐 writer 산출물 직접 검수

- 실행: [#46280945741](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46280945741), job 141402738436 SUCCESS, head e51976ace54b11b886e8fe5e8531158c6c7232de.
- 원본 writer ZIP #15317587884 및 잠금 계획/개별 oracle ZIP 5개 직접 다운로드. 총 6개 CRC·SHA256 일치.
- SQLite를 읽기 전용으로 열어 integrity_check=ok, foreign_key_check=0, manifest schema 108항목/51테이블 및 모든 테이블 논리 지문 일치, user_version=4 확인.
- 원본 원장 10,308행의 잠금 SHA256 재현. 기존 asset 10,028과 미등록 280으로 분리, 핵심 4,768. 원본 파일 전체의 새 바이트 검증이 아니라 원장과 DB의 신원 재대조.
- 잠금 배치 원장 275개 및 각 배치의 정확한 unit_ids_sha256, 32,750개 unit/ordinal/requirement/source 연결 대조. 실제 448개만 저장, 미선택 결과 0. 28개 checkpoint, 각각 16단위, 연속 cursor 및 결과 evidence 연결 일치.
- 별도로 받은 5개 P04 개별 원장 197,067건을 고정 단위에 매핑: 중복/미연결 0. 실제 저장된 13,612개 원장 payload 전부 원본 행과 일치. 단위 PASS 428/HOLD 20, 저장 근거 PASS 13,563/HOLD 49. 서로 다른 분모 혼합 금지.
- manifest의 실제 근거 파일 33개 전부 해시/크기/권리 UNKNOWN 및 DB 논리 지문 일치. ZIP은 권리 미승인 임시 자료이며 원본 또는 파생물의 장기 공개 승인 아님.

## 코드 교정
재입력의 end만 맞으면 부분 suffix를 동일 재입력으로 인정할 수 있던 조건을 정확한 시작/끝 구간 대조로 교정. next_batch에서 probe 완료를 실제 queue 완료로 해석하지 않도록 분리. 코드 identity의 실행 경로 의존 절대경로를 저장소 상대 경로로 정규화. 기존 시험에 부분 재입력 거부 및 probe 격리 검사 추가. 새 실행 증거는 별도 확인 후 기록한다.

## 판정
P02-B01 제한 큐 writer 최초 시험 및 산출물 직접 검수 PASS, P02 전체 PARTIAL. 14영역 스키마 연결은 확인됐지만 model_definition/model_element/model_face/face_binding/texture_definition/state_definition/render_case/render_output/claim/measurement/technique 등 실제 도메인 테이블이 비어 있음. RENDER·SEMANTIC 미시험, P03 실제 고정 큐 cross-job 복원 미시험, 35분 중단·재시도·단일 writer의 운영 검증 및 P06 권리 승인 미완료. P04 사전검증 PASS 보존, 11-B BLOCKED. main 및 기존 원본/운영 DB 변경 없음.

[기계 판독 증거](PREFLIGHT_P02_QUEUE_INITIAL_AUDIT.json).
