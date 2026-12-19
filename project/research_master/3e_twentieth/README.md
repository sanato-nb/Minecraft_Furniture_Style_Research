# 3-E 20차: 잔여 참조 후속 검토
- 기준: 19차 누적 SQLite SHA256 fa5d0f887172c4940818c45b80b0219d5af696bdf6f0bb6b92349f51aa3d7adc, 3-F 1차 커밋 b097cb81775781b89c14fcc56fe60769689f7cc2. 3-F DB는 수정하지 않았다.
- 고정 532개 분모 중 양성 436→437(81.9549%→82.1429%). 신규 등록 문서-원장 쌍 0; 기존 2002쌍/2250회 유지. 외부 참조 한 건이 기존 단순 미러 예시에서 문서 날짜의 역사적 공개 경로 근거로 해소되어 양성 분자에 추가됐다. 실제 당시 로컬 실행 세션 바이트 또는 공식 client.jar 인증을 주장하지 않는다.
- TEX09-R002, SID1022 line39: 2026-11-13 문서의 PrismLauncher/meta-upstream/mojang/version_manifest_v2.json 공개 기본 브랜치 경로 이력 조회. 마지막 변경 2026-11-10T16:04:32Z rev 9c8f7beb3443ade7f6e71df12cfb1271ce115d77; 해당 날짜 시작/끝 동일, 다음 변경 2026-11-17T16:02:54Z. 실제 blob ca1a480811400bd5b55ab0ffa6bcddfa7e25bc20, SHA256 9bd642b64589b82f4e42a03efbb3a901f6efdb589660ce6692ff0a9318d5f57e. 18차 예시 blob과 동일하나 이번 날짜 이력으로 당시 공개 소스의 신원이 확인됐다.
- 8개 negative evidence: 5개 고유 경로 고정 원본 HTTP404 재확인. 해당 부재 자체가 기존 연구 사실이므로 양성으로 승격하지 않는다.
- C_DATA SID136 line21 두 버전: 11/10, 11/17 미러 메타데이터 네 blob 전부 실제 재해시 및 C_AUDIT의 버전별 JAR SHA1/size/URL 일치. 각 버전 후보 JSON 자체는 서로 다르며 공식 manifest 패키지 raw SHA1과도 다름. 당시 실제 로컬 metadata JSON 원문을 식별하지 못했으므로 2개 HOLD 그대로. 공식 JAR/메타데이터 다운로드 또는 재연구 없음.
- 계획/출력 13개 재검토: 원본 후보 경로 history 없음, runtime Actions artifact 두 이름 현재 0건(만료/삭제 여부까지 단정하지 않음), 일반 확장자 문구, 이전 계획→실제 안내 2개 보존. 보관함 정확한 제목 검색 일치 없음; 보조 저장소 VAN-001 트리 403노드, 대상 이름 없음. 모든 미확보 자료가 세상에 없다는 주장은 아님.
- 이전 112개 테이블 양방향 내용 동일, 5개 추가, integrity_check ok, FK 위반 0, 3-D 보류 11 유지. 관리 72개는 이번 회차에서 상태 변경하지 않음.
- 3-F 1차 구조화 64.09%는 독립 저장물로 그대로 보존. main, 정본 DB, 3-I 변경 없음.
- 재현: python apply_twentieth.py PREVIOUS.sqlite OUTPUT.sqlite evidence; 이전 19차 누적 DB는 보관함 체크포인트 또는 현재 작업 결과 사용. 이번 ZIP에는 최신 누적 DB, 증거 및 재현 스크립트 포함.
