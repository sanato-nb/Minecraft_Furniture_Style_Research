# 3-F 6차 — 바닐라 정적 투영 및 가구 모드 UV·픽셀 원장 정규화
기준 5차 ZIP libfile_09f7374acbe88191b8481601aeba1449, ZIP SHA256 5458234ada70d3ed2f4e7c1748ecbda37a37d76a0ec77c1a069183c884d3b562. 기준 DB SHA256 4748afccbd4262fd9839c3091b880f91c4a5ad4096bc76feca3af4a595617df8. 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4. 작업 시작 HEAD 1deadb24938ffefaa17772e02a71f3ac97563ec9.
- 13개 기존 원장의 원문 복구값 59,404개를 실제 SQLite에 추가 정규화. 신규 명명 조건 10,695행, 11개 정의 원본을 Git blob SHA1/SHA256 대조하여 등록. 바닐라 21,232개(정적 회전 투영 좌표/법선/cullface); 가구 모드 모델 21,127개(기하·면 방향·UV·화소 통계·모델 참조); 모드 텍스처/UV 17,045개(의자 UV·슬롯·축 반전, 전체 PNG 색/알파, 프레임별 UV 영역 픽셀 및 밝기).
- 좌표는 정확한 십진 문자열, UV 순서 유지, 픽셀 사각형은 반개구간 경계로 구분. PNG 전체 픽셀 수, 영역 면적, 알파 수의 정합성을 기존 기록으로 검사. 픽셀 사용 횟수와 고유 색상 수를 분리하고 방향은 정적 계산 또는 소스 선언으로 구분. 신규 PNG/모델 추출 및 신규 게임 런타임 검증 없음.
- 누적 834,531/849,971 (98.183467%), 잔여 15,440: 1-1 0, 1-2 4,138, 1-3 5,667, 1-4 5,635. 원문 복구율 2,366,870/2,366,881는 별도 분모; 3-F 1차 1,516,899개 제외.
- 12개 기존 테이블 전체 행 보존/변경 0, 추가값 원문 역대조 59,404, SQLite integrity ok/FK 0. 3-D 보류 11개 및 3-I 163,773개, 3-E 인용 2,282개 보존.
- 다음: 192/435 SQLite 원장의 테이블별 loc가 충돌하는 경우가 있으므로 sec까지 포함한 의미 조건 연결 설계 및 대조. JSON replay 3,574개 및 역사 원장/기타 3개 독립 심사; 출처 정의 부족은 보류. main/정본 DB 수정 금지.
- 복원 zstd -d MC_3F_Structured_Sixth.sqlite.zst; 재현 python normalize.py FIFTH.sqlite evidence SIXTH.sqlite; python verify.py SIXTH.sqlite FIFTH.sqlite. SHA256SUMS.txt 참조.
