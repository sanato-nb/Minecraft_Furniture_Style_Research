# P05 공통 렌더 근거 writer 시험 잠금 및 반투명 지원 경계

기준 597a6ca9374330e1b541c7d30417f2b5ce076f83. 기존 P05_ALPHA_AUDIT.md 단일 평면 blend/binary/over opaque 6장 98,304픽셀 정확 일치. 그러나 이는 명시적 shader와 한 층/불투명 배경에 한정하며 공통 renderer의 반투명 지원으로 승격하지 않는다. 실제 Minecraft 렌더 레이어 지정 및 다층 정렬 근거 부재: PARTIAL_ALPHA_SORTING_UNSUPPORTED 유지. 별도 실제 레이어/정렬 기준 승인 전 새 blend 구현·임의 추론 금지. 이미 검증한 합성 렌더 반복 없음.

기존 세 ZIP 로컬 SHA256/CRC 재확인: 15453533019,15454967861,15457895428. 기존 CUTOUT_FRAME_DIRECT_REVIEW.json의 wrong_frame RGBA hash에 누락된 6 한 글자를 실제 texture 바이트 재디코딩 값으로 정정(b9affb8ca991ae53fc4c42e122e3ecbf44cf8a74c69e64fda90593da8d3cd21a). 과거 커밋·검증 판정 보존. 새 보고서는 기존 artifact file hashes 및 독립 audit 기록을 교차 검증, 새 픽셀 oracle 재실행 아님.

고정 분모 17 synthetic units: opaque 7 생성(정상6+음성1), cutout 5 생성(정상4+음성1), 미지원 HOLD control 5(실제 source slot 아닌 진단 기록). PNG 12개, strict PASS4/HOLD11(정상 경계6+미지원5)/FAIL2(의도 오류). 제한 정상 PASS10은 별도 bounded 필드. 음성 사례는 별도 writer case ID와 원래 source_case_id를 남겨 정상 ID 충돌 방지. HOLD는 NOT_GENERATED 및 PNG/snapshot 없음. 하나의 strict validation_result/단위, 기존 DBD001 51테이블·PNG 저장 함수 및 백업/복원 재사용. 원본 JSON/PNG 사용 안 함. 입력/출력/판정/기존 독립 검수 provenance/코드/환경 hash 연결. 기존 renderer/queue writer/운영 DB 미수정.

동일 고정 OCI와 runtime lock, sparse checkout, network none. 기존 3 artifact의 정확한 report/input/manifest/PNG/RGBA pins 필수, 누락 시 중단. 독립 producer 8단위 -> consumer 복원 8 -> 17, replay 0, gap/changed verdict/PNG/identity/transaction rollback 5개 차단, rollback orphan 격리. 최종 archive integrity/FK/hash 및 retention HOLD 확인. 신규 렌더 0, 공식 연구 진도 0 증가. 재시험 최대 1회 코드 결함 수정만 허용. 기존 환경 기준·권리·장기 보존 승인 없음. P05 PARTIAL_READ_ONLY/11-A 3/6 유지. 이 시험은 여러 렌더 사례를 저장하는 공통 근거 writer이지 운영 원본 queue 전체 승인 아님.
