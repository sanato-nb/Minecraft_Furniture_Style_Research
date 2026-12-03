# VAN-001 11-A 전체 종료 심사

2026-12-01 KST. PR #139 검수 기준 `3e586685855ccbc20b88bb366f02bab46c5da941`. 고정 범위·계획에 따른 P01~P06를 모두 심사했다. **필수 관문 통과 3/6(50%), 11-A 미통과, 11-B BLOCKED.**

| 관문 | 상태 | 이번에 확인한 결과 |
|---|---|---|
| P01 | PASS | 원본 pin 11개와 원장 12개(범위 4, 계획 8)를 고정 요약과 대조했다. |
| P02 | PASS_PREFLIGHT_ONLY | 통합 writer ZIP의 격리 SQLite 51개 논리 테이블, 256개 결과(172 PASS/84 HOLD), 16개 체크포인트를 읽기 전용으로 재검증했다. |
| P03 | PARTIAL | 복원 관련 ZIP 4개와 17개 체크포인트를 대조했다. 별도 Job에서 복원한 DB에 최초 16개 결과·1개 체크포인트·6개 근거 파일이 보존됐다. 장기 보존은 HOLD. |
| P04 | PASS_PREFLIGHT_ONLY | 4개 원장 123,457건과 원본 4,772개를 재검수했다. 기존 Actions 요약 JSON이 바이트 단위로 재현됐고, Blender UV 원장 73,610건의 ID·원본·상태가 정점 원장과 일치했다. |
| P05 | PARTIAL_READ_ONLY | 임시 합성 근거 56개 복원과 합성 PNG 32쌍의 바이트·RGBA 일치를 재확인했다. 엄격 환경 고정 및 UV 모서리 정확성은 HOLD. |
| P06 | HOLD | 현재 세션의 산출물 접근과 보존 기한을 확인했다. 비공개 연구 저장 위치·보존 권리·검수자 지정에 대한 확인 자료가 없어 실제 접근 제어와 장기 저장소 복원 검증을 진행할 수 없었다. |

## P03 및 P06 보존·검수 심사

- [P03 독립 Job 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46368481624)의 성공 로그와 실제 ZIP을 확인했다. 16→64 결과 복원과 실행 식별자 보존을 대조했다. 실행 정책 DB의 결과 64개도 일치했고, 해당 시험의 체크포인트 입력 해시는 정책 실행용으로 기록돼 있었다. 로컬 합성 재현에서 7개 변경·누락 입력이 차단됐다. 로컬 실행은 별도 Actions Job 증거로 집계하지 않았다.
- P03의 4개 ZIP에서 권리 상태는 중복 포함 39건 모두 `UNKNOWN`, 릴리스 출처 승인 행은 0건이었다. 기존 보존 검증기의 음성 대조 17개를 통과했다. P03에 고정된 선행 아티팩트의 가장 이른 만료는 **2026-12-30 00:14:46 KST**다.
- 기존 GitHub 저장소의 공개 설정과 PR 검수 제출 0건을 확인했다. 프로젝트 이름으로 조회했을 때 Drive에서 VAN-001 전용 폴더는 확인되지 않았다. P06의 실제 검수자 읽기 권한, 비인가 계정 접근 차단, 보존 기간·백업·복원은 승인된 비공개 저장 위치와 권한 범위가 확정된 뒤 시험할 수 있다. 외부 공개·운영 전환 승인도 확인되지 않았다.

## P05 고정 환경 및 렌더 정확성 심사

- [엄격 환경 검증 Job](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46383264790/job/141727215443)의 실제 커널 차이 차단을 확인했다. 기존 stage·camera ZIP의 환경 캡처도 고정 후보와 재비교했다. Azure 7.0.0-1020 stage는 후보와 일치했고, AWS 7.0.0-1018 camera는 플랫폼 필드에서 달랐다. 두 캡처의 러너 이미지 버전은 같았다.
- [합성 PNG 재현 Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46386433252)의 4개 ZIP으로 32쌍을 재비교했다. 524,288 비교 픽셀에서 차이 0, PNG 바이트 32/32 일치였다. [합성 저장·복원 Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46437439633)의 두 ZIP도 재검사했다. 56개 파일과 manifest가 동일했다.
- [최근 전체 프레임 모서리 검수](PREFLIGHT_P05_COVERAGE_TRANSFER_AUDIT.md)의 JSON을 바이트 단위로 재현했다. 1/256픽셀 격자 모델의 중심 표본 면 차이는 0건, 전체 3,096,576픽셀의 면 차이는 18건이었다. UV 범위 초과 15건 중 14건이 재현됐다. P05-F 제한 통과 5/6과 기존 실제 Minecraft 렌더 128개 HOLD를 유지한다. 고정 러너·의존성의 실제 통제와 UV 모서리 조건은 추가 근거가 필요하다.

총 19개 기존 Actions ZIP의 SHA-256과 CRC를 확인했다. P01·P03·P04·P05의 기존 실행과 P02 통합 실행을 확인했고, 이 심사는 기존 산출물의 독립 재검수로 수행했다. 신규 렌더 및 Actions 실행은 0건이다. 원본 파일과 SQLite 산출물은 로컬 검수에만 사용했다.

[기계 판독 결과](PREFLIGHT_11A_FINAL_REVIEW.json) · [실행계획](EXECUTION_PLAN_V1.md) · [P03 이전 종료 심사](PREFLIGHT_P03_FINAL_REVIEW.md) · [P05 이전 종료 심사](PREFLIGHT_P05_FINAL_REVIEW.md)
