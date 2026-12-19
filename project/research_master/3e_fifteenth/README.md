# 3-E 15차 — 미연결 문서 집중 검증
기준: 14차 누적 연결 SQLite, 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4.
419개 문서 분모 불변. 이전 연결 351개를 제외한 68개 원문 전체의 Git blob SHA 및 기존 문서 SHA256을 전수 확인했다.
- 신규 연결 65개, 누적 416/419 (99.2840%), 미연결 3개. 이전 연결 문서와 겹침 0.
- 직접 파일명 명시 기준 347→349 (83.2936%); 같은 릴리스의 고유 번호/약칭으로 명시된 자료를 포함하면 354/419 (84.4869%). 직접 인용 관계 28개 추가(기존 1,869쌍).
- 실제 수치, 원장 집계, 런타임 기록, 정확한 blob manifest 식별 비교 311건. 기존 원본의 증거를 연결한 작업이며 신규 이미지·모델 분석이나 전체 문서의 모든 문장 확인이 아니다. 두 개 텍스트 payload는 원본 blob 식별만 실시하고 디코딩하지 않았다.
- 보류 3개: heavy-core 클래스 bytecode 로그의 구조화된 동일 SHA 증거 미확보, 신규 연구 없는 campaigns README, 역사 연구 색인 계획 README.
- 선행 11개 closure_hold 유지, 이전 87개 테이블 양방향 동등성 확인, integrity_check=ok, foreign_key_check=0.
- 전체 정본 DB는 이 체크포인트에 포함되지 않는다. 누적 연결 SQLite 사본만 수정. main/정본/원본 연구 파일 변경 금지.
- 재현: 고정 source registry path/blob을 source_fifteenth.csv로 확보해 SID별 evidence_cache/<SID>에 저장한 다음 link_fifteenth.py 및 apply_fifteenth.py 실행. 원본 game 이미지/payload나 source cache는 체크포인트에 재배포하지 않으며 고정 경로/해시 참조만 제공한다.
