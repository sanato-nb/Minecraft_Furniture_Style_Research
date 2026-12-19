# 3-F 2차 — 기존 연구값 원문 복구
기준: 3-F 1차 SQLite SHA256 6e006d8282a40bf0498fad4f112c55f1a35603c6bec9432bd0209e23876b7a5b (MC_3F_First_Checkpoint.zip, libfile_17a81e1834fc8191a0983fa3916722bc). 고정 Git 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4. 3-D 복원본 SHA256 932e3f6821984ba676c3f7d280fa0caf53033f3854e45ea023a0266e27475261.
- 31개 기존 CSV/CSV.GZ/CSV.XZ 원장, Git blob SHA-1 및 SHA256 확인. 등록 행·열·필드와 일치하는 758,283개 미보존 원문 셀 복구. 249,227개 행 문맥 보존. 정확한 원문 문자열을 JSON 값으로 저장하므로 이전 정규화 값의 표현과는 구분한다. 모든 의미 조건·단위의 정규화가 완료된 것은 아니며 복구값의 조건은 주소별 원본 행 문맥이다. 기존 payload의 정규화 표현과 직접 대조한 109,652개 중 92,852개가 단순 비교 일치; 나머지 16,800개는 1-2 FACE_UV 원장의 정규화 표현(예: Python식 boolean, 숫자 배열, slot chain 등)으로, 각 신규 셀은 원본 행·열·필드와 직접 대조했다. 기존 값을 바꾸지 않았다.
- 대표 관계 2,275,182/2,366,881 (96.1257%); 원본 주소 3,551,420/3,651,774. 잔여 91,688개 원문 미보존과 기존 3-D 보류 11개. 3-I 163,773개는 분모 외 보류. 3-E 인용 32행 추가: 총 2,282행, 2,018쌍.
- 3-F 1차 root/selected/payload/source_citation 전체 보존, 신규/기존 대표 키 겹침 0, 원본 셀/필드 대조 불일치 0, 3-D 보류 겹침 0, integrity ok, FK 0.
- 재현: 압축 해제된 1차 DB를 입력으로 python recover.py FIRST.sqlite evidence SECOND.sqlite 3F_resume_citation_delta.csv. evidence/ 아래에 원본 31개의 고정 blob을 저장했다. cache.json의 과거 경로는 증거 디렉터리의 동일 SID 파일로 덮어쓴다. python verify.py SECOND.sqlite FIRST.sqlite RESTORED_3D.sqlite.
- 다음 단계: remaining_by_source.csv의 91,688개 원문 미보존 관계를 원본 파일과 대조. 새 연구 추출, 이미지 재분석, main/정본 변경 및 3-I 실행 금지. 근거 부족 보류.
