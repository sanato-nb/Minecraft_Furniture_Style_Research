# VAN-001 11-A 기술 검증 종료 심사

2026-12-01 KST. PR #139의 인수인계 head는 `a894423b6e077bc2239e2fddb224ddd1dfc6ae95`였다. 범위·계획과 원본 입력 11/11의 Git blob을 재확인했다. [시험 잠금](PREFLIGHT_11A_TECHNICAL_TEST_LOCK.md)의 CPU 후보 한 종과 합성 회귀에 한해 실행했다.

## P05-F · Blender와 CPU 후보

CPU 후보는 역변환한 상자에 광선을 교차시키고 텍셀을 직접 선택한다. 독립 oracle 기대값은 기존 삼각형 광선 계산에서 기록한 해시이며 CPU 후보와 교차 구현을 공유하지 않는다. Blender 비교는 SHA-256·CRC가 검증된 기존 좁은 깊이 범위 산출물을 사용했다. 이번에 카메라, 해상도, 깊이 범위, Blender 렌더 설정을 추가로 조정하지 않았다.

| 기존 고정 합성 장면 | CPU 후보 | Blender 4.0.2 좁은 깊이 범위 |
|---|---:|---:|
| 중심 114,688픽셀의 독립 RGBA 차이 | 0, 기대 해시 7/7 | 3 |
| 같은 중심의 독립 면 ID 차이 | 0 | 2 |
| 전체 1,032,192픽셀의 CPU와 Blender 차이 | 면 11, RGBA 14, 실루엣 2 | 같은 비교 |
| CPU 후보 반복 | 7/7 RGBA·면 ID 동일 | 기존 A–B–A 증거 |

기존 Blender의 원거리 깊이 범위는 뒷면 선택 오류를 유발했고 좁은 범위 제어로 해당 18건을 제거했다. 화면 격자 모서리 포함과 같은 면 내 nearest 텍셀 선택은 별개다. 기존 전체 좌표 (149,197)에서는 UV가 0.125 양쪽에 걸쳤고, 좁은 범위에서도 색상 차이가 남았다. CPU는 7프레임의 기존 중심 기준을 충족했으나 전 프레임 차이에는 독립 기대값이 없다. 전체 프레임의 CPU–Blender 차이를 한쪽의 정확성 실패로 자동 집계하지 않는다.

별도의 손계산 fixture에서 multipart 상태 4종과 회전 4방향, 알파 0/128/255 및 가림·혼합을 포함한 32픽셀을 모두 통과했다. CPU 혼합은 byte 색 공간 source-over이며 Minecraft의 sRGB/선형 합성과 동등성을 검증한 항목이 아니다. CPU는 직교 투영의 회전 상자·상자당 한 개의 전면·단일 이미지 텍스처로 제한된다. 일반 모델 mesh, 법선·조명·컬링·UV lock·복수 텍스처·실제 상태 데이터는 운영 검증 범위로 남는다.

CPU 첫 계산 시간은 세 환경에서 약 1.01–1.31초였다. 기존 Blender Actions 로그의 좁은 범위 PNG 7개 합계는 4.43초였다. 하드웨어와 측정 구간이 서로 다르고 CPU 값은 PNG 저장을 포함하지 않아 처리량 비교에 사용하지 않는다. 독립 중심 오류가 남은 Blender의 일반 정확성과 CPU의 운영 적용 모두 HOLD다. 기존 P05-F 5/6 제한 판정은 유지한다.

[기존 Blender 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46486722545) · [기존 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46486722545/artifacts/15410327277) · [독립 중심 경계 기록](PREFLIGHT_11A_CONTINUATION_REVIEW.md)

## P05-B · digest 고정과 엄격 환경

[Actions #46557526679](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46557526679)의 Ubuntu 24.04 호스트 Job과 독립 Docker Job 2/2 성공. linux/amd64 Python 이미지를 OCI manifest digest `sha256:5e965ab0300c6aed2ba5f7446df50334c6895177533418954f4ab5f72cefb9a7`로 pull하고 실제 RepoDigest를 다시 검증했다. NumPy 2.2.6 휠 하나를 SHA-256으로 고정했으며 휠 1바이트 변조는 설치 단계에서 거부됐다. ZIP 두 개의 digest, CRC, 항목 9개와 결과 파일을 직접 검사했다.

호스트와 컨테이너는 모두 AWS 1018 커널과 동일 CPU 모델을 보고했고 Python 바이너리·glibc는 각각 달랐다. 제3의 로컬 실행은 Linux 6.18.64와 Python 3.12.14였다. 세 환경의 RGBA·면 ID 프레임 해시 7/7이 일치했다. CPU 이미지에는 Blender/Mesa가 들어 있지 않다. 기존 Blender 4.0.2 엄격 실행의 ZIP에서 Python 및 wheel 2/2 설치 전 확인, 의존성 338/339, libsndfile과 호스트 차이, 종료 코드 1, 음성 대조 12/12를 다시 확인했다. 사용자 공간 이미지 고정으로 커널이나 물리 CPU를 고정할 수 없으며 Blender·Mesa 배포 이미지와 전용 러너는 실측 대기 상태다.

승인안은 Blender·Mesa/llvmpipe·OpenGL·Python/Pillow·전이 패키지를 해시가 기록된 오프라인 설치본과 이미지 digest에 묶고, 승인된 러너 두 곳에서 커널·CPU·이미지 지문이 모두 일치할 때만 기존 검사 뒤 렌더를 실행하는 것이다. 기존 엄격 기준을 적용할 수 없는 새 버전을 원하면 별도 후보와 승인 및 회귀가 필요하다.

[호스트 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46557526679/artifacts/15443228925) · [컨테이너 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46557526679/artifacts/15444261585) · [Blender 엄격 검사 근거](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46553557731/artifacts/15442231702)

## P03-G, P05-G, P06 · 복원 준비

기존 SQLite Backup API 기반 producer 및 consumer 사이에 로컬 보존 ZIP 도구를 연결했다. 독립 프로세스에서 51개 테이블 합성 체크포인트를 보관·복구했고 원본 논리 데이터·파일 해시를 검증한 뒤 cursor 3→6으로 재개했다. 최종 결과와 체크포인트는 각각 6개, 중복 0, 재생성 쓰기 0이었다. ZIP 자체의 누락·내용 변경·중복·탈출 경로·잘못된 해시·심볼릭 링크·기존 경로·덮어쓰기 대조 8/8 및 기존 재개 대조 7/7을 거부했다. 이 시험은 외부 저장소나 GitHub 독립 Job으로 집계하지 않는다. 기존 독립 Job 복원과 합성 56파일 복원 근거는 이전 보고서에 있다.

| 보존 분류 | 목적지 검증에 필요한 조건 |
|---|---|
| 자체 생성 합성 fixture | 합성임을 manifest에 표기하고 프로젝트가 승인한 위치에서 검증 |
| 원본 자산 | 원본·버전·권리 근거별 허용 범위를 명시하고 승인된 비공개 접근 범위를 적용 |
| 원본 포함 가능성이 있는 파생 PNG·DB | 공개 전에 포함 데이터와 공유 가능 여부를 검수 |
| 경로 식별자·해시·집계 | 포함된 원본 내용, 비공개 식별자 및 노출 범위를 검수한 뒤 정책에 맞게 보존 |

저장 위치는 원본·파생 근거와 검수용 메타데이터의 열람 권한을 구분하고 snapshot 단위로 불변 보관한다. 서명 또는 승인된 카탈로그에 독립 ZIP SHA-256, scope/plan/config/source/code 식별자, 권리 근거, 작업·시도·체크포인트, 백업 시각과 기한을 기록한다. 승인된 검수자는 별도 자격으로 읽기와 복원에 성공해야 한다. 비인가 계정의 읽기 및 읽기 전용 검수자의 쓰기가 거부되는지도 지정 권한으로 확인한다. 실제 복원은 새 격리 경로에서 도구로 ZIP·DB·manifest를 대조한 뒤 작업 재개와 중복 0을 기록한다.

고정 필수 선행 #15316433049의 만료는 **2026-12-30 00:14:46 KST**, 같은 계열의 추가 진단 #15316552869는 **00:14:39 KST**다. 먼저 선행 원장·진단의 provenance와 보존 범위, 다음으로 P03 복구 체크포인트, 그다음 P05 합성 복원 근거를 지정 위치 승인과 연결한다. 장기 시험은 P03-G·P05-G 모두 HOLD다. [기존 권리·보존 확인](PREFLIGHT_11A_RETENTION_RIGHTS_RECHECK.md)

## Actions 반복 원인과 개선 승인안

검수 시 PR 트리 비교 428경로, 조사한 PR Workflow 55개 중 53개가 기존 PR 전체 변경 기준에 해당했다. 동일 워크플로에 최근 커밋 변경만 대입하면 문서 사례 1개, 렌더 스크립트와 해당 YAML 사례 1개가 일치했다. 이전 보고 커밋에서 실제 53개가 실행돼 43개는 성공했고 P05 계열 10개는 실패했다. stage, strict verify, sweep의 실패 로그는 환경 불일치 차단을 보여준다. 나머지 실패의 원인을 이 표본과 동일하다고 판정하지 않았다. 수치는 경로 매칭 재현이며 필수 체크 승계나 전체 의존성 검증을 모사한 결과는 아니다.

승인안은 기존 경로 필터를 보존하고 synchronize일 때 확정할 수 있는 before..after delta와 워크플로별 실제 입력·의존성 digest로 고비용 Job 실행 여부만 판단하는 것이다. 재오픈·수동 실행·기본 브랜치 변화·누락 이력·공용 입력 변경·신뢰 가능한 검사 기록 부재에서는 기존 검증을 실행한다. 최종 합격 판정 전 전체 필수 검사를 최종 SHA로 연결하고 이전 로그와 캐시를 보존한다. 기존 필수 Workflow의 운영 필터는 변경하지 않았다.

## 종료 판정 및 재개 위치

| 관문 | 결과 |
|---|---|
| P01 | PASS · 원본 입력 pin 11/11 및 기존 12원장 근거 확인 |
| P02 | PASS_PREFLIGHT_ONLY · 기존 격리 스키마 근거와 합성 백업 재개 확인 |
| P03 | PARTIAL · 승인 저장소의 실제 재개 HOLD |
| P04 | PASS_PREFLIGHT_ONLY · 잠긴 원장·독립 UV 검증 근거 연결 |
| P05 | PARTIAL_READ_ONLY · CPU 합성 후보와 digest 실용성 확인, 강화 환경 및 운영 교정 HOLD |
| P06 | HOLD · 비공개 저장 위치·권리·검수자 권한 미확정 |

11-A **3/6**, 11-B **BLOCKED**, 11-C~11-H **선행 단계 미충족으로 미착수**, 완료 단계 **0/8**. 다음 작업은 전체 프레임의 CPU–Blender 차이 14픽셀에 대한 독립 기대값 검증 또는 승인된 환경에서 종전 Blender 이상 광선 좌표 (59,78), (58,33) 및 별도 텍셀 경계 (149,197) 확인이다. 운영 후보 또는 카메라 변경, 전용 러너 제공, 저장 위치·보존 범위·검수자 및 백업 정책, 기존 Actions 동작 변경은 별도 승인 조건이다.

[기계 판독 증거](PREFLIGHT_11A_TECHNICAL_REVIEW.json)
