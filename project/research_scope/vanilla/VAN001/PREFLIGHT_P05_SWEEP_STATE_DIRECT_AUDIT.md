# VAN-001 P05-F 모서리 sweep 및 상태 조합 실물 감사

시험 commit 598742eb6df54bfcdf8821997ccbe43f5646c8ec, Actions #46399968869 두 Job 성공. 실제 ZIP 15369513479/15369243590 다운로드 및 ZIP SHA256·CRC·56개 구성 파일 확인. 기존 synthetic texture/PNG/EXR/float/plan 해시를 실제 바이트와 대조. 고정 범위·계획 blob 불변.

- state: Pillow/OpenCV 독립 디코딩, 별도 명시적 truth table과 직사각형 RGBA 계산. 12/12 PNG, 49,152/49,152픽셀, 4방향·4 multipart assignment·8 multipart ticket case·6 weighted case·1 empty. 불투명 면적 0/192/192/128/304/320 및 겹침 80/0 일치. PASS_BOUNDED_SYNTHETIC_STATE_RENDER. 실제 registry/RNG/x rotation/uvlock 승인 아님.
- sweep: 7개 위치의 NumPy inverse slab oracle 기대 RGBA 해시가 기존 사전 기준 7/7과 일치. 114,688/114,688 실루엣, 7 EXR/float buffer 458,752/458,752채널 일치. CLIP 불일치 5, EXTEND 4, 면 선택 4. (58,33)의 관측 면 전환 구간 (-.002,-.0005]px와 수학 +.0007071011033px 불일치. (59,78) base top→front, (87,73) 동일 면 U=1.0000001192092896 경계 초과 추가 발견. 정확성 HOLD, 실제 renderer 변경/허용 오차 완화 없음.
- 동일 head의 후속 실행 #46400565800 로그 두 결과 동일. 해당 새 ZIP은 직접 검수하지 않았음. #46400566023은 기존 stamp 미제어 경로의 raw PNG drift(픽셀 동일), #46400565772는 extension으로 색상 복구 실패. 역사 실패 기록 유지.
- F 제한 통과 5/6, UV HOLD. G 기존 합성 산출물 56개를 두 Job에서 manifest 및 파일 해시로 복원하는 별도 시험 코드 추가. 실행 결과 별도 확인. 신규 렌더 없음.
- P05 PARTIAL_READ_ONLY, P03 PARTIAL, P06 NOT_EXECUTED, 11-B BLOCKED. 실제 원본·운영 DB·main 변경 없음. 장기 보존 및 공개 승인 없음.

[기계 판독 결과](PREFLIGHT_P05_SWEEP_STATE_DIRECT_AUDIT.json).
