# P02-B01 큐 교정 후 산출물 재검수 및 모델 선언 writer 보완

- 교정 전 #46280945741와 교정 후 [#46285736532](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46285736532)의 ZIP 두 개를 직접 다운로드하여 CRC, ZIP SHA256, DB/manifest SHA256, SQLite integrity/FK, 전체 51테이블 논리 지문, 33개 근거 해시·크기·UNKNOWN을 확인.
- 두 DB 모두 원본 10,308, 275배치의 단위목록 해시, 448결과(428 PASS/20 HOLD), 28개 연속 16단위 checkpoint, 13,612개 저장 근거의 중복 없음 및 원본 소유 연결 일치. 교정 후 부분 재입력 차단 4회 및 실제 큐 분리 1회 성공. 개별 근거의 최초 외부 원장 전체 비교는 기존 최초 감사 기록 유지.
- 교정 후 ZIP SHA256 cd7232144f5bb1ee28dd5f38b19a98cb9cb4d7d721d8899442b8d967d622ca83, DB SHA256 5a913366ece921ee175bed4f1ee498bbc0fc046d297c8361450cf12985a28bad, manifest 7d6d68ee39813930f34cdf27c6ef159ff1f79c3d0976e9853cdf1e2644ae6ee0, 논리 SHA256 9ca391f0f953c7e7ccd2b72bb9a66377abd356ca7fbe45b2e79f33f4d2d00942.
- P02 후속: 기존 고정 MODEL-0001 64개에 대해 모델 선언/요소/면/슬롯 및 원본 locator 연결을 동일 checkpoint transaction으로 저장하고 실제 원본을 별도로 읽어 SQL 값을 비교하는 시험 코드 추가. 원본 파일 자체 복제 없음. 파생 metadata는 UNKNOWN, object_evidence는 CALCULATED. 선언 외 raw_properties는 아직 저장하지 않으며 상속·변환·실제 UV binding은 승인하지 않는다. 코드 추가 이후 CI 결과는 별도 기록.
- 전체 P02 PARTIAL, P03 PARTIAL, P04 사전검증 PASS, 11-B BLOCKED. 실제 운영 DB 변경·main 병합 없음.
