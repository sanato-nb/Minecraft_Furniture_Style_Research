# VAN-001 11-A 실제 원본 writer 및 보존 재심사

**11-A 3/6(50%), P05 5/8(62.5%), 11-B BLOCKED.** 별도 승인 없는 본 연구 배치 실행 0/275. 기준 커밋 `0b84c41c464eafec05e70fc868d53b690cbf2d03`, 실제 렌더·writer 시험 커밋 `d5414c4622862ef20e2a644eb5471db203ad42f6`. A1–A4 승인 범위, SCOPE_LOCK, EXECUTION_PLAN 및 과거 근거를 유지했다.

## 원본과 SQLite 통합

고정 OCI에서 공식 원본 7건을 원장의 global ordinal 순서로 등록했다. 6개 PNG 생성, 7개 DB 결과 기록. 공식 JAR, 10,308개 원본 색인, 계획·원장 ZIP, 실제 렌더 환경, 독립 oracle, PNG 바이트와 RGBA 지문을 하나의 봉인된 시도에 연결했다. 모델 23, 요소 11, 면 61, 바인딩 61, 기하 인스턴스 11, 텍스처 프레임 7, 상태 정의 2, 상태 옵션·적용 3/3, asset 24 및 SHA-256·Git blob 행 48을 정규화했다. SQLite에 결합한 원본 선언과 변환값은 범위가 승인된 격리 사전검증에서만 사용한다.

| 사례 | 기존 배치와 슬롯 (0부터) | 생성·판정 |
|---|---|---|
| 오크 울타리 Multipart | RENDER-0045:0022 | GENERATED · PASS_BOUNDED (DB PARTIAL) |
| 오크 계단 Variant | RENDER-0045:0115 | GENERATED · PASS_EXACT |
| 아카시아 판자 NE | RENDER-0083:0052 | GENERATED · PASS_EXACT |
| 아카시아 판자 SW | RENDER-0083:0053 | GENERATED · PASS_EXACT |
| 바다 랜턴 | RENDER-0112:0002 | GENERATED · PASS_EXACT |
| 가문비나무 잎 | RENDER-0113:0050 | NOT_GENERATED · HOLD: TINT_UNSUPPORTED |
| 횃불 | RENDER-0117:0000 | GENERATED · PASS_EXACT |

Blender 4.0.2/Eevee, 256×256, llvmpipe, 고정 OCI manifest/config/archive/lock 4/4. 이전 AWS 실행과 이번 Azure AMD EPYC·커널 7.0.0-1020-azure 실행 사이 PNG 및 실제·기대 RGBA 지문 각각 6/6 동일. 393,216픽셀 중 독립 비경계 비교 영역 310,347픽셀, 내부 오차 0, 경계 RGBA/alpha 오차 1/1, 상이 색 깊이 충돌 0. 원본 우선 참조가 참조 경로, 텍스처 크기·첫 프레임, 회전과 UV, 좌표 배열 길이, 카메라 행렬·near/far를 대조했다. 배열·재질·clip 음성 대조 6/6 통과. 새 허용오차는 추가하지 않았다. 전 범위 형상, Tint, 다층 반투명 및 게임 런타임 일반화는 미검증이다.

동일 Job, 다른 작업 경로에서 실제 checkpoint ZIP을 SQLite 백업과 파일까지 복원하고 1→7을 재개했다. 51개 논리 테이블, SQLite integrity OK, 외래키 위반 0, 재실행 중복 0. 원본 SHA, 요소 좌표, UV, 텍스처 프레임, 상태 UV lock, 환경·승인·독립 근거, PNG 누락·변조, 건너뛰기, 롤백 및 운영 모드의 13/13 차단과 DB·근거 파일에 변화가 없음을 확인했다. 강제 종료 중 파일 고립 처리와 혼합 DB 바이트의 별도 Job·장기 위치 복원은 남았다. 두 Job에서의 원본 재생성 증거와 실제 DB ZIP 복원 범위를 구분한다. 혼합 DB의 근거는 ALLOWED 4, UNKNOWN 20, 릴리스 provenance RESTRICTED 1이며 ZIP과 DB는 Job 내부에만 존재했다.

[실제 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46674563823) · [직접 내려받아 SHA-256·CRC·JSON을 검사한 근거](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46674563823/artifacts/15502152808) (2026-12-31 15:07:01 UTC 만료) · [이전 AWS 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46646389802)

## 적용성 재검사

고정 순서의 15,284개 전체를 대조했다. 기존 12,850/15,284(84.08%)에서 정적 첫 프레임 후보 13,138/15,284(85.96%)로 288개 개선. 기존 준비 슬롯 회귀 0, 신규 차단 0. 최초 차단 집계와 복수 특성을 따로 기록했다. 후보 실행을 켤 경우에만 아래 288개가 입력 준비로 전환된다. 현재 기본 실행의 보류는 2,434개이고 후보 잔여는 2,146개다.

| 최초 차단 | 기존 | 후보 해결 | 후보 잔여 | 원본에서 확인한 사유 |
|---|---:|---:|---:|---|
| NO_PROVIDER | 350 | 0 | 350 | 모델 86개 상속 체인에 기하 선언 없음. 블록상태 참조 346개 슬롯, 자식이 있는 무기하 모델 4개. 특수 렌더와 일반 무기하의 런타임 구분 보류 |
| TEXTURE_SLOT_UNDECLARED | 300 | 0 | 300 | 자식 모델이 있는 부모 150개의 미결 슬롯. 텍스처를 추정하지 않음 |
| ELEMENT_COORDINATES | 75 | 0 | 75 | 3개 제공자의 뒤집힌 축 끝점. 블록 단위 밖 확장과 다른 조건 |
| DEGENERATE_FACE | 21 | 0 | 21 | 7개 원본의 얇은 요소에 함께 선언된 면적 0인 면 |
| METADATA_UNSUPPORTED | 214 | 0 | 214 | 34개 텍스처. texture 단독 208, animation+texture 6. mipmap_strategy 및 alpha_cutoff_bias 검증 필요 |
| INTERPOLATION_UNSUPPORTED | 288 | 288 | 0 | 23개 텍스처, 정적 첫 프레임 index 0, 5,888픽셀·기존 P04 프레임 전수 해시 23/23 대조. 기본 실행 차단 23/23, 비영 인덱스 차단 1/1 유지 |
| TINT_UNSUPPORTED | 466 | 0 | 466 | 89개 모델. tintindex 0이 394개, 1이 72개. 색상 입력 문맥 미해결 |
| PARTIAL_ALPHA_SORTING_UNSUPPORTED | 720 | 0 | 720 | 47개 텍스처. 모델별 단일/복수 부분 alpha 면 특성 380/580개(중복). 화면 합성을 별도 검증해야 함 |

정적 후보는 계획의 첫 선언 프레임에 한정하고 기본 렌더 경로와 분리했다. 이전 공식 보간 셰이더의 progress=0과 기존 독립 PNG 원장에 근거했다. 새로 준비 가능한 슬롯의 실제 프레임 정확성 또는 전체 애니메이션은 미검증이다. 재현 순서는 `van001_original_preflight.py --all --static-first-frame-candidate` 실행 후 `van001_original_applicability_audit.py`에 고정 JAR·scope·기존 Drive applicability ZIP과 새 `slots.jsonl` 전달이다. 별도 기존 합성 alpha workflow는 Ubuntu mirror HTTP 503으로 Blender 설치 전에 중단됐다. 이번의 고정 OCI 실행은 성공했다.

## 비공개 보존과 복구

기존 파일 4개를 그대로 확인했다. 신규 허용 메타데이터 두 ZIP을 비공개 승인 폴더에 추가했고, 두 ZIP을 다시 내려받아 바이트 및 SHA-256을 대조했다. 합계 6개, 4,292,869바이트. 폴더와 파일 API 권한은 소유자 단독, shared=false다. 기존 합성 복원·비로그인 접근 차단 증거를 보존한다.

| 신규 백업 | 바이트 | SHA-256 |
|---|---:|---|
| VAN-001-ledger-and-runtime-metadata-v2.zip | 3,532,855 | 41904d38d28ea985a479688d512beb33622218fd25d5e40edab976b952f94ab7 |
| VAN-001-original-writer-preflight-metadata.zip | 9,795 | edd8c6241dbbe27fca28ce65f555aab923dc5af14730e7c2fefa8471ff4ce52b |

첫 ZIP 내 23개 바이트·해시를 복원 검증했다. 원장 11/12를 개별 원본 바이트로 복구했다. 원본 선언 raw 필드를 포함한 core_references 및 두 전체 ZIP의 바이트 장기 복원은 보류다. 범위·계획 원장 ZIP은 각각 2026-12-29 02:17:57 / 02:31:51 UTC 만료. Docker archive 462,835,712바이트의 정확한 캐시 복원과 load는 이번 Actions에서 확인했다. 비공개 백업에는 430개 시스템 패키지·343개 .deb·2개 wheel의 잠금 증거, OCI manifest/config/runtime 지문을 포함했다. Blender GPL 및 각 패키지 라이선스가 다르며 묶음 전체의 라이선스·고지 파일 감사와 승인된 바이트 전달 경로가 미확보 상태다. GitHub 공개 아티팩트에서 이미지 본체를 제공하지 않는다. 장기 보존본에서 Docker load, 별도 장애 영역의 독립 복제·복구, 별도 검수자 권한 시험은 미실행이다.

[보존 인벤토리](PREFLIGHT_11A_RETENTION_INVENTORY.json) · [Blender 라이선스](https://www.blender.org/about/license/) · [GitHub Actions cache API](https://docs.github.com/en/rest/actions/cache)

## 종료 및 재개

| 관문 | 판정 | 남은 조건 |
|---|---|---|
| P01 | PASS | 고정 범위·실행계획 유지 |
| P02 | PASS_PREFLIGHT_ONLY | 격리 SQLite 통합 확인 |
| P03 | PARTIAL | 허용 원장 완전 바이트 보존·독립 위치에서 실제 복구 |
| P04 | PASS_PREFLIGHT_ONLY | 기존 독립 참조와 제한 범위 유지 |
| P05 | PARTIAL_READ_ONLY | 일반화 정확성 및 승인된 실제 출력의 2 Job 복원 |
| P06 | HOLD | 혼합 근거·Docker 묶음의 권리/완전 복원, 별도 목적지·검수 권한 검증 |

P05-A/C/D/E 제한 통과, B 고정 OCI 채택 완료(과거 동일 호스트 조건은 별도 HOLD), F 실제 7건 중 6개 프레임 및 새 정적 후보 범위 부분 완료, G 실제 writer·동일 Job 복원 완료 및 독립 Job·장기 복원 보류, H 종료 심사 완료·차단 유지. T1 4/4, T2 4/5, T3 3/4, T4 4/4 제한 완료(15/17). T3-C는 실제 사전검증 식별자·환경·독립 근거 결합으로 제한 완료. T3-B는 실제 본 연구에서 사용할 운영 큐까지는 미검증이다.

11-B 0/41, 11-C 0/57, 11-D 0/19, 11-E 0/120, 11-F 0/38 배치. 11-G 0/10, 11-H 종료 심사 미실행. 재개 위치는 P05-F의 정적 첫 프레임 후보 2건(ISO_NE `blast_furnace_on`, `magma_block`)에서 고정 OCI Blender RGBA와 원본 우선 독립 기대값을 대조하는 단계다. P03-G·P05-G·P06은 원본 및 파생이 섞인 체크포인트의 권리 근거와 실제 승인 목적지의 독립 복구를 확인한 뒤 재평가한다. 필수 6/6과 별도 본 연구 승인 뒤 11-B SOURCE-0001로 진입한다.

[기계 판독 근거](PREFLIGHT_11A_ORIGINAL_WRITER_REVIEW.json)
