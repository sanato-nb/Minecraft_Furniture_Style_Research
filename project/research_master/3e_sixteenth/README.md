# 3-E 16차 — 문서 근거 연결 종료 심사
- 이전 체크포인트 SHA256 77b956bbab3ef92d2f32b0deac8f04ad3baadce791cd34d9144a0b1eef2ce6f4, 고정 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4.
- 고정 research Git 트리 2,911개 파일과 source_snapshot 2,911개 경로·Git blob SHA 전수 일치. 419개 문서 전체 본문 SHA256, Git blob 및 줄수 일치. 기존 2,335개 직접/문서 간 인용 토큰과 발췌문 실제 줄 확인. 15차 4개 테이블 동일 재실행 검증, 원장 출처 기록 1,292행 일관성 검증.
- 기존 미연결 heavy-core bytecode 문서: 1.21.11/hqp.class, iog.class 원본 Git 트리 경로와 두 blob SHA 일치. 원본 클래스 본문 추출/분석하지 않음. 별도 원본 메타데이터 연결(기존 정형 원장 분모 무변경).
- 이전 미해결 참조에서 1-3-C 사용법 문서가 명시하는 B의 source_verification/B_SOURCE_REMOTE_READBACK.json 참조 1건 신규 연결. 해당 원본 15개 records의 path/git_blob_sha 필드 직접 확인. 전체 직접 관계 1,898쌍, 직접 인용 2,130회, 직접 연결 문서 354개(약칭·번호 포함). 별도 원본 클래스 연결은 이 직접 정형 기록 수에 포함하지 않았다.
- 기존 416/419에 원본 메타데이터 연결 1개 추가: 417/419=99.5227%, 연구 결과가 있는 문서 417개 중 417개 연결. campaigns 및 historical README 2개는 각각 자료 없는 계획·색인으로 최종 분류. 원래 419개 분모 유지. 419개 문서 최종 심사 완료이지 모든 주장 검증 완료는 아니다.
- 개별 참조의 이전 533개 잔여 중 1개 해소; 532개 보류(원장 경로 접미사 없음 529, 모호 2, 미래 계획 1). 이전 3-D 11개 보류 변경 없음. 3-E 전체/주소 수준 종료, 신규 연구, 3-I 실행, 정본 DB 이관은 주장하지 않음.
- 재현: research_tree.jsonl 및 class_tree_metadata.json은 고정 Git tree 메타데이터. document_cache/<SID>를 고정 source_snapshot 원본에서 복원; B_SOURCE_REMOTE_READBACK.json 제공. 15차 원본 자료로 link_fifteenth.py 재실행한 delta를 replay/에 저장한 뒤 audit_sixteenth.py BASE ROOT OUT, apply_sixteenth.py BASE DELTA NEW 실행. 원본 문서 전체는 기존 연구 저장소에 있으므로 별도 복제하지 않음.
