# 3-E 18차 — 외부·버전 차이 및 잔여 개별 참조 검증
- 17차 ZIP SHA256 7a93b4f88f30ebab6fc415807d1a575b652d80614f1458fd75d29a4f3458a9a3; 누적 SQLite SHA256 728c5402cf90a7a2cd282ffe6c11f975fbd90eee013c2f5f8e98a13911f8e99a; 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4. 압축 내부 SHA 전수 일치.
- 25개 우선 참조 전수 원문 대조. 18개 근거 연결, 1개 미러 사례(과거 정확한 스냅샷 미확정), 4개 부재 경로(긍정 연결 아님), 2개 보류(C_DATA의 당시 1.21.1/1.21.11 메타데이터 JSON 정확한 바이트 확인 불가).
- 신규 연구 인용 32개, 고유 문서-원장 관계 21쌍 (1,958→1,979), 누적 2,224회. 문서 연결률 417/419, 연구 문서 417/417 유지. 행 수준 313개 C 텍스처 슬롯 기존 원장 4개와 8필드 및 원본 blob 일치 (6/98/99/110), 신규 게임 분석 아님.
- AnotherFurniture 고정 커밋 57eb624cbb7f408d43398c7434b0d38d312cb55d의 unused 상태 Git blob 일치, 기존 D 예외 4방향 일치. 정상 위치 white_awning 및 대상 white_double 경로 고정 ref 응답 404; skull은 이전 보고서 404 및 고정 바닐라 tree 부재 확인, 다른 파일/런타임 부재 일반화 금지.
- 1.21.1 S22 HC 서랍: 기존 비교 SQLite의 provider role 및 기존 C 원장 SHA256 일치. JAR 신규 확보 아님. 석재 2종과 책장의 모델/상태 경로를 각 원장 근거로 함께 연결; 축약 명칭의 단일 파일이라고 추정하지 않음.
- PrismLauncher 및 InventivetalentDev 역사적 메타데이터 4 blob 독립 재해시. 버전 메타데이터 지문과 JAR 지문 구별; 공식 JAR 바이너리 인증 아님. v8 data 경로의 Git blob은 연구 등록 경로 SID2902와 동일하며 실제 SQLite 무결성 확인.
- 17차 99개 기존 테이블 양방향 동일, 3-D 보류 11 유지, integrity_check ok, FK 0. 신규 5개 오버레이 테이블만 추가. full 3-D base 미포함, main/정본/3-I 변경 금지.
- 재현: round17 체크포인트 복원 후, readback_eighteenth.csv의 SID와 고정 경로별 원본을 round18/cache/<SID>로 복원. v8 root SQLite는 cache/v8, AF fixed state는 cache/af, 외부 미러 4 blob은 external/ 아래 이름 및 receipt 참조. audit_eighteenth.py 후 apply_eighteenth.py BASE DELTA NEW. 외부 자산 원문은 패키지에 복제하지 않고 hash/경로/검증 내용을 보존.
