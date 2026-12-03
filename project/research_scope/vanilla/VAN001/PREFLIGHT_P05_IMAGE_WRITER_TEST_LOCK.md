# P05 고정 OCI 256px 합성 writer 연결 제한 시험

기준 e3d13a6c3edccb40980976abf07e85ebc9a04f15. 이전 승인되지 않은 후보 OCI manifest 09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6 / config 8f441826c6dc85cc1d89810aa50909d353fd0359314b55c73fd73ad22138928d / Docker archive 2ed8f2b077fb4fbca6940ed613bd09d3bb5b1f96eca5c2d906aa130dd6d88024 / runtime lock fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592만 재사용한다. 이전 ZIP 두 개 SHA256 및 CRC 확인, runtime lock 동일. 캐시 누락/불일치시 중단, 새 이미지 자동 빌드 금지. 과거 엄격 환경 HOLD 유지, 호스트 지문 별도 기록.

잠긴 ISO_NE/ISO_SW 256×256 카메라와 단일 자체 생성 무조명 직육면체/8×8 RGBA 텍스처를 사용. 두 독립 Job에서 각 2장(총 4장), 독립 해석적 slab UV·픽셀 oracle 131072개/Job, 독립 예측 face/texel 인접 경계만 별도 집계, 내부 오차 0 요구, 엄격 전체 차이는 별도 HOLD. 동일 PNG 및 manifest identity 요구. 원본 Minecraft 자산 0, checkout에 원본 디렉터리 제외, 렌더/DB 실행 네트워크 none.

기존 원본 acacia 전용 generator와 실제 queue writer는 원본 권리·의존성 때문에 실행하지 않는다. 기존 render_domain.validate_png/png_evidence 및 DBD001 schema, checkpoint/links/snapshot, archive pack/restore 실제 재사용. 합성 어댑터 첫 view 기록→독립 Job ZIP 복원→두 번째 view 기록, 정확 replay 무쓰기, 충돌/누락/변조 거절, integrity/FK. 실제 운영 writer 승인 또는 장기 보존 승인 아님. 최대 1회 인프라/코드 결함 수정 재시험, 동일 후보 추가 반복 금지. main, 기존 코드, 원본, 운영 DB, scope/plan 변경 없음. P05 PARTIAL_READ_ONLY / 11-A 3/6 유지.

## 제한 재시험 기록

첫 [Actions #46568769652](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46568769652) producer #142374325620: 캐시 및 이전 OCI/아카이브/runtime lock 검증 성공, Python import 단계에서 기존 복원 probe의 CPU 감사 모듈이 NumPy를 요구해 실패. consumer 미실행, 산출물 0, 렌더 실행 전 실패. 기존 이미지에는 NumPy가 없으며 추가 설치하지 않는다. 기존 probe의 SID/TASK/AID 및 links/snapshot 함수 본문을 그대로 새 합성 어댑터로 옮겨 불필요한 import만 제거한다. 고정 입력·카메라·이미지·판정·Job 수 유지. 이 수정은 사전 허용된 코드 결함 재시험 1회이며 추가 자동 재시험은 하지 않는다.
