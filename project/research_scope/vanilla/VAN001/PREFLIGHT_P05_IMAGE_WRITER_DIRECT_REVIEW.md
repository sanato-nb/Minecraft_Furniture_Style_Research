# VAN-001 P05 고정 이미지·합성 writer 연결 검수

2026-12-01 KST. 기준 e3d13a6c3edccb40980976abf07e85ebc9a04f15, 실행 head b88232a17843d834c7a7281dcf55d3b09ded1ab6. 범위/계획 blob 불변. 기존 후보 이미지의 실제 캐시 및 runtime lock을 재사용하였다. 1차 [Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46568769652)는 NumPy 불필요 의존으로 렌더 전 중단했고, 허용된 수정 재시험 [Actions #46569641501](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46569641501)에서 producer 142377269577, consumer 142378025879 모두 성공했다. 추가 재시험 없음.

## 실행 결과

| 항목 | 결과 |
|---|---|
| 동일 OCI·아카이브·런타임 lock | 독립 Job 2/2 확인 |
| 실제 호스트 | Azure AMD EPYC 9V74 / 7.0.0-1020-azure, AWS Intel Xeon 6975P-C / 7.0.0-1018-aws |
| 256×256 ISO_NE/ISO_SW | 두 Job 각 2장, 총 4장 합성 렌더 |
| 독립 기대 RGBA | Job당 131,072/131,072, 경계 포함 오차 0 |
| 내부 | Job당 111,364/111,364 |
| 체크포인트 | 1→2, 기존 첫 연결 유지, replay 추가 쓰기 0 |
| 음성 대조 | 충돌 replay, 누락 PNG, 변경 PNG 3/3 거절 |
| 실제 원본 Minecraft 렌더 | 0 |

이전 이미지 실험에서 서로 다른 독립 빌드의 OCI digest 차이가 있었으나 이번에는 같은 기존 OCI/아카이브를 이기종 호스트에서 재사용했다. 두 Job의 identity 및 전체 render records가 일치했다. 과거 호스트까지 동일한 환경이라는 뜻은 아니며 독립 이미지 빌드의 재현성도 증명하지 않는다.

## 직접 산출물 검수

[Producer ZIP 15449413616](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46569641501/artifacts/15449413616)과 [Consumer ZIP 15449413886](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46569641501/artifacts/15449413886)을 로컬로 다운로드했다. 외부 ZIP 2/2, 내부 checkpoint/final ZIP 2/2 SHA-256 및 CRC, 외부 8항목·내부 14항목을 확인했다. 두 DB의 schema, 파일 hash, 51/51 테이블 논리 hash, 각각 4/6 evidence의 파일 길이/hash/DB 연결, cursor 1/2 및 연속 checkpoint 1/2, SQLite integrity 및 FK를 재계산했다. 첫 연결이 최종 DB에서 보존됐다. 결과 생성 및 정확성 상태는 2/2 GENERATED/PASS이며 권리는 UNKNOWN PNG 2건을 유지한다.

Actions의 slab 광선 계산과 별도로 6개 면의 평면 교차 및 면 변의 벡터 투영으로 기대 텍셀을 계산했다. 원본 합성 cube vertex/UV 순서와 고정 카메라의 분석적 기저를 사용하고 실제 PNG를 Pillow/OpenCV로 이중 디코딩했다. 두 방향 각각 65,536픽셀(불투명 33,736), RGBA/실루엣 차이 0. 최종 ZIP의 PNG 2장과 DB evidence PNG 2장 바이트 일치, 첫 producer checkpoint PNG와 final 첫 PNG 일치. producer의 두 번째 PNG는 별도 보관하지 않았으므로 Job 간 두 번째 PNG 비교는 producer/consumer의 manifest/기록 해시에 근거한다. 음성 대조와 replay는 성공한 Job의 실행 증거이며 로컬에서 재실행하지 않았다.

## 판정 및 다음 위치

P05-B: 동일 고정 이미지 이기종 호스트 재현 및 합성 adapter 연동 제한 통과. 과거 엄격 환경 HOLD, 새 기준 채택 미승인.
P05-F: 잠긴 256px 카메라 양방향의 단일 합성 직육면체 정확성 제한 통과. 실제 모델 및 복합 상태 미승인, 이전 엄격 5/6 유지.
P05-G: 독립 Job 합성 render/DB backup 복원 제한 통과. 실제 운영 queue writer 및 장기 승인 저장소 복원 HOLD.
P05-H: 심사 완료, 차단 유지. P05 A/C/D/E 제한 통과, B/F/G 부분 완료. 11-A 3/6, 11-B BLOCKED.

이번 시험은 기존 render_domain.validate_png/png_evidence와 DBD001 및 archive pack/restore 재사용의 합성 어댑터이며 실제 acacia 전용 generator/전체 queue writer는 실행하지 않았다. 기존 환경 후보의 승인 여부, 이미지와 연구 근거의 장기 비공개 보존 및 권리, 실제 원본 writer를 실행할 수 있는 격리 환경의 조건을 결정한 뒤 후속 검증을 진행한다. 기존 scope/plan 및 운영 코드·DB·main은 변경하지 않는다.

[기계 판독 근거](PREFLIGHT_P05_IMAGE_WRITER_DIRECT_REVIEW.json)
