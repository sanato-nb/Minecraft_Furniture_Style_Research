# VAN-001 11-A 승인 반영 실행심사

2026-12-01 KST. 기준 a35e5db3169d56a26323416a1c694f6acdc3e599, 실행 f63fc01f50498bdd2fd8aaf5a8c8934a2d19dac4. 기존 범위와 계획 Git blob 및 과거 판정을 보존했다. **11-A 3/6, 11-B BLOCKED, 본 연구 0/275배치.**

## 승인과 실행 환경

A1–A4를 [승인 기록](APPROVALS_V1.json)에 모두 등록했다. A1은 기존 고정 OCI 사용자 공간을 실행 기준으로 채택하는 버전 결정이며, 이번 실제 렌더 Job에서 동일한 manifest·config·Docker archive·runtime lock을 검증했다. 기존 엄격 호스트 기준의 과거 판단과 Azure/AWS 차이를 유지한다. A2·A3에 따라 소유자 My Drive에 전용 폴더를 생성하고 허용 파일을 백업했다. A4로 공식 배포 원본의 읽기 전용 확인과 고정 대표 사전검증을 실행했다. 운영 writer와 11-B 실행 권한은 열지 않았다.

## Drive와 보존 실적

My Drive의 Minecraft Furniture Style Research/VAN-001에 4개, 750,219바이트 보존. 상위·프로젝트 폴더와 4개 파일의 표시 권한은 owner만 있었고 shared=false였다. 비로그인 원시 다운로드는 4/4 로그인 화면으로 전환되어 ZIP을 받지 못했다. 승인 계정 커넥터로 다시 받은 4/4 ZIP은 SHA-256·CRC 및 바이트가 일치했다. 공개 GitHub에 비공개 목적지 ID를 기록하지 않는다.

| 파일 | 바이트 | SHA-256 |
|---|---:|---|
| VAN-001-locked-metadata.zip | 17,389 | 08d34b08d4c09d6d6dece83f20e943341ef0fd2a8ddf5ad19b53253d538a6b92 |
| VAN-001-synthetic-checkpoint.zip | 70,130 | 2545e8cc57fb9938621fd84ce489ba0356513c3cc23c07d40629f1cc05f946c3 |
| VAN-001-synthetic-recovery-dependencies.zip | 47,432 | 2e65033c2e57c6d1423813a0c39fb60232674ea7d3658f2d1e7dd7c5734a2233 |
| VAN-001-source-applicability-metadata.zip | 615,268 | 832498dda7085813ee994dbbe892a8b370f087a590e1b82cc9220a41f13556a4 |

Drive에서 내려받은 파일만으로 다른 로컬 경로에서 ZIP·SQLite integrity/FK·51개 논리 테이블·evidence manifest를 확인하고 체크포인트 1→2를 재개했다. 중복 0, 오류 차단 7/7. 이 보존은 새 연구 메타데이터와 독자 생성 fixture/PNG 및 그 합성 DB에 한정한다. 기존 SQLite의 historical UNKNOWN 표기나 승인 지문은 수정하지 않았다. 독립 저장 위치 복제본, 외부 검수자 권한 시험, 전체 실제 원본 증거 이전·장기 복원은 미검증이다.

보존 정책은 승인된 checkpoint가 갱신될 때마다 기존 파일을 보존한 상태에서 새 버전 백업, SHA-256 중심 인벤토리 갱신 및 별도 복원 검사다. 읽기·쓰기 범위는 소유자 단독이며 별도 공유 등록이 필요할 때 다시 실제 ACL을 확인한다. 일반 Drive 휴지통의 30일 복원 창은 독립 백업으로 집계하지 않는다. 기존 원장 ZIP 두 개 만료 예정 12월 29일 11:17:57/11:31:51 KST. 이들 전체 ZIP, 기존 혼합 P03 증거, 원본·파생 PNG 및 Docker archive는 Drive에 복사하지 않았다. 공식 배포 출처 확인과 외부 이전 조건을 분리한다. 새 OCI 전체 보존에는 포함 패키지의 라이선스 확인 및 별도 바이트 복원 검증이 필요하다.

권리: ALLOWED는 위 자체 생성 합성 및 별도 데이터 없는 연구 메타데이터 범위다. RESTRICTED는 공식 원본을 외부에 공개 또는 이전하는 범위다. UNKNOWN은 Minecraft 기반 파생 렌더의 별도 공유·보존 및 OCI 전체의 묶음 배포 조건이다. PROHIBITED는 이 연구의 승인 범위를 벗어난 공개·외부 공유, 11-B 운영 전환이다. 이전 릴리스 출처 행/증거의 판정 변경은 없다.

[공식 EULA](https://www.minecraft.net/en-us/eula) · [공식 Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines) · [Google Drive 복구 정책](https://support.google.com/drive/answer/1716222)

## 실제 원본과 렌더

Mojang 공식 버전 메타데이터의 SHA-1 및 객체 크기를 대조하고 고정 JAR SHA-256을 사용했다. 원본 색인 10,308/10,308의 크기, SHA-256 및 Git blob 지문 일치. 참조 경로는 원본 JAR에서 별도로 읽어 상속·텍스처 선언·기하·P04 UV 참조·PNG 프레임·독립 화면을 계산했다. 고정 Blender Core에서 오프라인 연구 렌더를 실행했다. 허용 오차 변경 없이 7건을 고정하고 6건을 실제 렌더했다. 아카시아 판자 NE/SW, 횃불, 바다 랜턴과 오크 계단 옵션은 완전 일치. 오크 울타리 multipart는 내부 0 및 경계 알파 1로 제한 통과. 가문비 잎은 Tint HOLD, PNG 미생성. 총 393,216픽셀, 엄격 5/6, 경계 포함 기준 6/6, 내부 RGBA 0, 경계 RGBA 및 alpha 각각 1. GitHub 산출물은 해시와 수치 summary.json 1개다. PNG나 원본을 업로드하지 않았다.

전체 슬롯 15,284/15,284를 원본 기준으로 준비 검사했다. 입력 준비 12,850, 보류 2,434. 보류는 NO_PROVIDER 350, tint 466, 메타데이터 214, 부분 alpha 720, 보간 288, 퇴화 면 21, 좌표 75, 텍스처 슬롯 미선언 300이다. heavy_core 3개는 원본 face의 bare all을 선언 슬롯으로 해석하여 입력 준비가 됐다. 350개는 제공자 없음이 확인됐으며 자동 N/A 처리하지 않았다. 12,850개를 모두 실제 렌더 지원 확정으로 승격하지 않았다. 독립 원본 화면 사전검증 6건, 원본 실제 렌더 미검증 15,278건. 원장 ID 및 배치는 유지했다.

## 최종 관문과 재개

- P01 PASS, P02/P04 PASS_PREFLIGHT_ONLY, P03 PARTIAL, P05 PARTIAL_READ_ONLY, P06 HOLD.
- P03 G: 승인된 Drive의 합성 파일럿에서 실제 복원·재개 확인. 혼합 장기 증거의 승인 정책·별도 복제와 복구의 범위 미검증.
- P05 A/C/D/E 제한 통과, B 승인된 OCI 기준 완료, F 실제 6건 제한 검증 및 전 범위 미확정, G 합성 writer 복원 및 실제 writer 미결합, H 심사 완료 및 승인 보류. T1 4/4, T2 4/5 제한(T2-B 원본 입력 실행, T2-D 광범위 일반화 부분), T3 2/4, T4 4/4 메타데이터 및 전체 읽기 전용 준비가 확인됐다.
- 실제 원본의 렌더와 독립 결과는 고정 queue 슬롯 ID에 기록했으나, 새 실제 원본을 격리 DBD001 writer에 삽입하지 않았다. 실제 geometry/UV·texture frame·state normalized 객체 및 PNG 보관 경로를 함께 검증해야 한다. 합성 실행 제한은 유지했다.
- 11-B 0/41, 11-C 0/57, 11-D 0/19, 11-E 0/120, 11-F 0/38 배치. 11-G 검색 0/10, 11-H 미착수.

다음 작업은 현재 7건 사전검증의 대표 원본과 독립 기대값을 유지한 채, 격리 실제 DBD001 writer와 checkpoint를 연결하고 별도 저장 복구 및 담당자 검수 권한을 검증하는 것이다. 기존 A1–A4 결정은 완료 상태다. 11-A 6/6 및 별도 본 연구 실행 승인 뒤 SOURCE-0001로 진입한다.

[실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46646389802) · [직접 검사한 메타데이터 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46646389802/artifacts/15487104043) · [기계 판독 결과](PREFLIGHT_11A_APPROVED_EXECUTION_REVIEW.json)
