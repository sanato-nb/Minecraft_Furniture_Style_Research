# VAN-001 P05-B Blender 실행 환경 재심사

2026-12-01 KST. 11-A P05-B는 **PARTIAL / 과거 엄격 환경 HOLD**. 단일 Blender OCI 이미지의 합성 렌더는 독립 실행 2/2에서 바이트 단위로 재현됐다. 첫 독립 빌드와 제한 재시험을 구분한다. Blender 4.0.2, 기존 128×128 EEVEE stamp-control, 원본 모델·텍스처 입력 0건. 실행계획·범위 잠금 Git blob을 다시 확인했다.

| 작업 | 판정 | 근거 |
|---|---|---|
| A · 의존성 | 제한 완료 | OS/패키지/ELF/그래픽/호스트 지문 구분. 라이브러리 339개, dpkg 패키지 430개, 다운로드한 .deb 343개, 휠 2개. 기본 OS에 포함된 파일은 base digest로 묶었다. |
| B · 고정 환경 | 후보 구현 완료 | Ubuntu Noble amd64와 외부 Python OCI digest, 서명된 Ubuntu 스냅샷, Blender/Python 바이너리 SHA-256, wheel 두 개, Mesa·LLVM 패키지와 렌더 옵션을 고정했다. 빌드 후 실행은 네트워크를 끄고 합성 코드만 읽기 전용으로 연결했다. |
| C · 차이 해소 | 부분 완료 | libsndfile 기준 해시 복구. AWS/Azure의 출력 비교와 OCI 동일 이미지 시험을 각각 완료. libsndfile만 바꾼 인과 시험과 독립 빌드 OCI 바이트 일치는 미해결. |
| D · 독립 재현성 | 동종 호스트에서 완료 | 같은 OCI·아카이브·런타임 지문으로 독립 Job 2개 성공. 렌더 ID, PNG, RGBA 각각 4/4. 65,536픽셀 차이 0. |
| E · 불일치 차단 | 시험 범위 완료 | Job마다 10개 대조 입력을 검증기가 렌더 전에 거부. 별도 잘린 아카이브 대조 1/1씩. 이전 엄격 비교기의 12/12 거부 근거 유지. |
| F · 운용 | 부분 완료 | 한 Blender 프로세스에서 4출력. 이미지 구성 230초, 약 441 MiB. 실행 Job의 Blender 분기는 45분 이내. SQLite writer와 체크포인트는 기존 계약과 파일 단위 연결을 검토했고 이 이미지에서 재실행하지 않았다. |
| G · 종료 심사 | PARTIAL / 엄격 HOLD | 합성 격리 시험에는 재사용 가능. 호스트·과거 사용자 공간 완전 일치와 실제 writer·보존 승인은 별도. |

## 실제 손검수 근거

| 실험 | 호스트 | OCI | 렌더 |
|---|---|---|---|
| 1차 동시 독립 빌드 | AWS Intel Xeon 6975P-C / Azure AMD EPYC 7763 | digest 2종. OCI를 제외한 수집 지문 동일. 엄격 비교 Job은 차단 | PNG 4/4, RGBA 4/4, 렌더 ID 4/4. 픽셀 차이 0 |
| 동일 이미지 제한 재시험 | 두 독립 VM Job, AWS Intel Xeon 6975P-C, 커널 7.0.0-1018-aws | 두 Job 동일 manifest, config 및 Docker 아카이브 확인 | PNG 4/4, RGBA 4/4, 렌더 ID 4/4. 픽셀 차이 0 |

최종 OCI manifest는 `sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6`이다. Base는 Ubuntu 24.04 amd64, 스냅샷 `20261123T000000Z`, 외부 Python은 3.12.16, Pillow 11.3.0과 PyPNG 0.20220715.0이다. Blender 배포 패키지는 `4.0.2+dfsg-1ubuntu8`. 내장 Python은 Ubuntu의 Python 3.12 계열에 연결하며 정확한 빌드 문자열을 아티팩트에 담았다. 실제 Blender 디바이스는 Mesa 25.2.8-0ubuntu0.24.04.5, llvmpipe LLVM 20.1.2, OpenGL Core 4.5, SOFTWARE였다. GPU 소프트웨어 플래그와 스레드 2를 고정했고 물리 CPU 모델과 명령어 플래그를 별도로 기록했다. 외부 레지스트리로 push 없이 GitHub Actions 캐시에 같은 Docker 아카이브를 전달했다. 비교 Job이 각 결과 ZIP을 내려받아 기존 Pillow·PyPNG 이중 디코더로 실제 파일을 비교했다. GitHub에서 결과 ZIP 세 개를 별도로 요청하고 로그와 artifact digest를 대조했다. 별도 로컬 ZIP 재해시는 실행 환경 부재로 미실행이다.

Mesa·LLVM·llvmpipe·GL 및 그래픽 플래그는 픽셀 경로에 직접 연결된다. glibc와 Blender 내장 Python·libsndfile은 로더 및 실행 호환성에도 해당한다. 외부 Python·Pillow·PyPNG는 호스트에서 분리한 출력 검수 환경이다. Ubuntu base와 패키지 지문은 사용자 공간 식별자다. 호스트 커널, 실제 CPU 명령어 및 runner 이미지 식별은 별도 호스트 증거이며 OCI digest로 고정되지 않는다.

과거 기준 Job은 libsndfile `1.2.2-1ubuntu5.24.04.1`, 실패한 Job은 `.24.04.2`였다. 새 이미지에 .1을 설치해 기준 `libsndfile.so.1.0.37` SHA-256 `3b9c4be9dab1c1fa6c0d9b9936946f07f02525f93b43fb1ee2112dd3fe70858d`을 두 Job 모두 재현했다. .2의 단독 렌더 영향은 미확정이다. 새 이미지의 과거 라이브러리 해시 직접 일치는 314/339다. 이전 호스트 재검사 338/339와 다른 비교다.

## 운영 경계와 재개 위치

| 방식 | 판정 |
|---|---|
| GitHub-hosted + 동일 OCI | 합성 2 Job 실측. 캐시가 살아 있는 워크플로에서 같은 이미지 재사용 가능. 호스트 지문 가변. |
| GitHub-hosted + 고정 오프라인 패키지 | 확인한 .deb 집합을 Docker 빌드 중 오프라인 설치했다. 호스트에 직접 설치하는 별도 방식과 장기 패키지 보관은 미검증. |
| 고정 VM | guest 이미지와 커널을 고정할 수 있는 후보. hypervisor 및 CPU 기능 노출 설정이 추가로 필요하며 본 시험에서 구축하지 않았다. |
| Self-hosted runner | 커널과 CPU를 통제할 수 있는 후보. 사용자가 승인하는 인프라에서 실제 지문 대조 필요. |
| 독립 로컬 실행 | 같은 Docker 아카이브를 검증할 수 있는 경로. 이번에 실물 로컬 Job은 없었다. |

다음은 P05-B에서 **같은 OCI를 승인된 목표 커널·CPU에서 검증**하는 단계다. 현재의 엄격 기준으로 과거 환경 지문을 충족할 수 없으면 기준 이미지를 교체할지 사용자 승인받는다. 그다음 256×256 잠금 설정과 기존 writer를 승인된 격리 환경에 연결해 체크포인트 재개를 검증한다. 전용 러너·VM의 제공, 기준 변경, 장기 비공개 보존 위치와 권리, 실제 원본 투입은 승인 항목이다.

P05-A/C/D/E 제한 통과, B·F·G 부분 완료, H 심사 완료 및 차단 유지. 11-A 필수 관문 3/6, 11-B BLOCKED.

[첫 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46562995767) · [제한 재시험](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46564090521) · [비교 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46564090521/artifacts/15447935831) · [A PNG ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46564090521/artifacts/15447692713) · [B PNG ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46564090521/artifacts/15446473791) · [기계 판독 근거](PREFLIGHT_P05_BLENDER_IMAGE_REVIEW.json)
