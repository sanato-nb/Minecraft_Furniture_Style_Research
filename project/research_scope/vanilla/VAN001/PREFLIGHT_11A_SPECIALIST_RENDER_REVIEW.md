# VAN-001 전문 렌더러 전환 사전검증

2026-12-02 KST. 11-A 공식 **3/6**, v1 P05 **5/8**, 11-B **BLOCKED**, 운영 배치 **0/275**. v1.1은 사용자 승인 방향을 반영한 실행계획 후보이며 운영 적용 및 관문 완화는 포함하지 않는다.

## 백엔드 선정과 실제 실행

| 항목 | 고정 Blender 4.0.2 | block-model-renderer 3.3.0 | Blockbench 5.2.4 |
|---|---|---|---|
| 선정 역할 | 승인된 현행 및 재현 기준 | 제한 기능의 주 렌더러 후보 | 편집기·시각 대조 |
| 실제 실행 | 이전 고정 OCI, AWS·Azure | 공식 1.21.11 JAR, Chromium 147.0.7727.0·SwiftShader, Three.js 0.162.0 | 소스 v5.2.4 웹 빌드, Java codec·Preview 자동 호출 |
| 기존 8개 | 엄밀 7, 경계 제한 1 | 경계 제한 8, 엄밀 0 | 해당 배치 미검증 |
| 모델·블록상태 | 기존 검증 범위 유지 | 부모 상속, 단일 모델, 고정 Variant 및 Multipart가 실제 기준 8건에 포함 | 공식 `pitcher_plant_bottom` 자동 로드, 요소 2·텍스처 1·256×256 PNG 확인 |
| 무기하·특수 | 명시 HOLD | air 무기하, chest 번들 오버레이 시각 출력, 추상 부모 대체 이미지 위험 | 런타임 블록상태 조립 미검증 |
| Tint 및 부분 알파 | 검증 범위 밖 HOLD | 가문비 잎, 단일·다중 반투명 시각 출력 확인. 고정 독립 문맥과 레이어 합성 정확성 HOLD | 미검증 |
| 좌표·퇴화·메타데이터 | 이전 입력 준비 후보 유지 | 뒤집힌 좌표 시각 비교, 퇴화 면 형상 실패, MEAN 제한 화면 조회, 기타 메타데이터 시각 출력 | 편집기 캡처만 해당 |
| 자동화와 고정 | 기존 한 프로세스/배치, OCI | 한 브라우저/배치, npm 잠금·모듈·바이너리·번들 SHA-256 고정 | 웹 자동 호출 검증. 데스크톱·Electron·Xvfb·플러그인·MCP 렌더는 미실행 |
| 외부 패키지 | 기존 고정 이미지 | MPL-2.0 소스. 배포 소스 `40454d7`의 WebGL 번들 SHA-256과 npm 파일 일치, 조사 HEAD `9cd9dee` | GPL-3.0-or-later, 태그 커밋 `a9603c8` |

후보 라이브러리의 Java 1.21.11 버전을 명시하고 공식 JAR을 하나의 pack으로 전달했다. 상속·UV·모델 메시·WebGL 렌더는 기존 라이브러리를 사용한다. 고정 슬롯 Variant 옵션과 Multipart의 선언 순서는 기존 연구 계약을 적용한다. 게임 위치 기반 무작위 가중치·바이옴 기본값·특수 렌더 정확성은 승계하지 않는다. 모드 namespace 구조는 API에서 허용하고 실제 모드 팩은 이번 범위 밖이다. MineRender MIT npm 1.4.11 및 공개 HEAD `ae28ef6`는 보조 후보로만 기록했다. `minecraft-render-py`는 hexdoc-dev의 MIT 패키지 `minecraft-render` 2.0.0a6를 확인했다. 저장소 문서가 Xvfb를 요구하고 blockstate 및 회전 작업을 후속으로 남겨, 우선 후보 시험까지만 진행했다.

Blockbench의 일반 파일 인수, Java codec, 스크린샷 API는 소스로 확인했다. 이 실행은 사용자 GUI 수동 작업 없이 진행했다. 브라우저 상속 자동 파일 탐색은 데스크톱 조건이 붙어 있어, 이번 검증은 텍스처를 연결한 자립 모델 시각 검수로 제한했다. 페이지 오류 이벤트 1개가 관찰됐고 모델/PNG 검사는 통과했다. Blockbench MCP는 데스크톱 브리지와 별도 headless 편집 모드가 있는 보조 경로로 확인했으며 이번 배치에 연결하지 않았다.

[block-model-renderer 소스와 API](https://github.com/ewanhowell5195/block-model-renderer/tree/9cd9dee70c1f4ff8c079091dcb5998863f2c92ef) · [Blockbench v5.2.4](https://github.com/JannisX11/blockbench/tree/a9603c8f144de07ef2fad03102fe0ef648ff014e) · [별도 MCP 플러그인](https://github.com/jasonjgardner/blockbench-mcp-plugin) · [MineRender](https://github.com/InventivetalentDev/MineRender) · [minecraft-render-py](https://github.com/hexdoc-dev/minecraft-render-py)

## 정확성, 예외 및 전체 슬롯

기존 카메라, 256×256 RGBA8, 투명 배경, nearest, 조명 off, 정적 첫 프레임을 고정했다. 8건, 524,288픽셀에서 내부 오류 0. 경계 RGBA 차이 396, 그 중 알파·실루엣 차이 47. 형상 정점 집합·삼각형 수·카메라 8/8, 독립 기대 RGBA 지문은 이전 원본 우선 oracle과 8/8 일치했다. Blender 실제 RGBA 전체 지문과는 0/8 일치했다. 변경된 텍스처, UV, 상태 회전은 3/3 탐지했다. 외부 렌더러 자체 출력을 정답으로 사용하지 않았다. 로컬 추가 관측에서 WebGL 메시의 면별 정점과 기본 UV 짝 67/67면을 독립 원본 참조로 대조했다. 아틀라스나 숨은 텍셀의 모든 런타임 동작은 검증 범위 밖이다.

| 고정 예외 12 | 이번 판정 |
|---|---|
| pitcher_plant_bottom 퇴화 면 | 내부 및 전체 RGBA 차이 0. 기대 8 삼각형, 실제 24 삼각형과 초과 위치 8개로 형상 FAIL. |
| glass MEAN | 독립 화면 내부 차이 0, 경계 22 및 알파 19. 한 사례의 화면 결과이며 후보 HOLD 유지. |
| spawner·allium·azalea_leaves·kelp | 뒤집힌 좌표·STRICT·DARK·알파 bias 사례 각각 시각 출력 확인. 독립 공식 표현 정확성 HOLD. |
| spruce_leaves | Tint 문맥 미확정. 시각 출력의 색상을 원본 기준으로 채택하지 않음. |
| black_stained_glass_pane_noside·black_stained_glass | 단층·복수 알파 시각 출력. 렌더 레이어의 합성 기대값 미확정. |
| cube_all | 대체 이미지가 그려졌으나 원본 기준 미결 슬롯. 추상 부모 HOLD. |
| air | 모델/기하 없음. 원장 분모 유지. |
| chest | 번들 동적 모델을 시각 출력. 공식 런타임 형태 및 상태 정확성 HOLD. |

읽기 전용 원장 **15,284/15,284**. 순서·ID 동일. 공식 JAR 텍스처 참조까지 해석 가능한 선언 **14,589**, 추상/미결 **342**, 무기하 **350**, 미지원 참조 **3**. 기존 Blender의 입력 준비 **13,138**, 보류 **2,146**이며 이 2,146개 중 전문 도구의 선언 준비 **1,454**, 추상/미결 **342**, 무기하 **350**이다. 미지원 참조 3개는 Blender가 준비할 수 있던 `heavy_core` 계열의 bare-slot 문맥이다. 이들을 교체 후보에서 HOLD 처리한다. 준비 분류는 합성·Atlas·Tint·특수 검증이나 실제 PNG 정확성으로 승격하지 않는다.

| Blender의 최초 보류 | 기존 슬롯 | 전문 도구 선언 준비 | 별도 상태 | 실제 처리 |
|---|---:|---:|---|---|
| 퇴화 면 | 21 | 21 | 없음 | 대표 기하 FAIL. 기본 교체 없음 |
| 좌표 역순 | 75 | 75 | 없음 | 시각 결과만, 공식 화면 HOLD |
| sidecar 메타데이터 | 214 | 214 | 없음 | MEAN 대표 내부 0. 기존 38개 후보만 유지 |
| Tint | 466 | 424 | 추상/미결 42 | 문맥 및 참조 불확실성 HOLD |
| 부분 Alpha | 720 | 720 | 없음 | 단층·복수 화면 관찰. 합성 oracle HOLD |
| 부모 슬롯 미결 | 300 | 0 | 추상/미결 300 | 대체 이미지 금지 |
| 무기하 | 350 | 0 | 무기하 350 | 적용성 보존, 자동 N/A 제외 |

재생성한 scope/plan 디렉터리를 `evaluate.py --rebuilt <directory>`로 전달하는 경로도 실제 실행했다. 임시 ZIP 경로와 20개 사례의 RGBA 또는 무출력, writer 7개 행과 정규화 구조가 일치했다. 기존 `van001_rebuild_ledgers.py`가 생성한 원장 지문을 그대로 적용한다.

마지막 로컬 실측의 브라우저 시작은 113ms, 20건과 음성 대조 3건을 포함한 배치 창 실행은 2,463ms다. 원본 pack 준비를 포함하며 패키지 설치·독립 oracle·DB는 별도다. Node 최대 RSS 351,584 KiB. 기존 정상 8개 PNG 합계 106,681바이트. 이전 로컬 시험과 최종 UV 판정 적용 후 파일 바이트는 생성된 19/19 PNG 모두 같았다.

[Actions #46841153073](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46841153073/job/143321805740)의 compare Job이 성공했다. [메타데이터 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46841153073/artifacts/15586046490) 15,508바이트를 내려받아 SHA-256 `2e8c2ecb92c95410c433588e72b097b83f863689098aa975f487c108d51488e7` 및 요약 파일 CRC를 대조했다. 로컬과 CI의 PNG 파일 지문 19/19, RGBA 또는 무출력 20/20, 판정 20/20, writer 결과 7/7과 정규화 구조 지문이 일치했다. 브라우저·WebGL 번들·렌더러 모듈·Three.js 모듈 SHA-256 4/4도 일치했다. CI에서 창 시작 1,233ms와 배치 1,755ms를 기록했다. CI는 PR head `7794046`을 checkout했고, 이벤트 SHA는 PR 합성 커밋이다. 두 어댑터 파일의 보고 지문을 head의 실제 내용과 대조했다. 이후 추가한 면별 기본 UV 엄격 판정과 재생성 원장 입력 경로는 로컬에서 검증했고 같은 PNG 지문을 얻었다. 최초 두 Actions는 YAML 시작 오류였으며 수정 후 성공 Job만 재현 근거로 사용한다. 업로드는 요약만 포함하며 2027-01-01 17:49 KST 만료 예정이다.

## Writer, 복원 및 저장

전문 렌더러 전용 시도 `original-writer-bmr-webgl-v1`로 대표 7건을 기존 격리 `ORIGINAL_PREFLIGHT` writer에 연결했다. 생성 6건은 독립 기준의 경계 제한 결과로 `PARTIAL`, 고정 문맥 없는 가문비는 `HOLD`. 기존 렌더러의 엄밀 PNG 판정과 시도 ID는 보존한다. 51개 테이블, SQLite integrity·FK, 체크포인트 1→7, 중복 0 및 오류 대조 13/13을 확인했다. 공개로 이동한 파일은 결과 수치·지문이다. 실제 혼합 DB 바이트 전송·교차 Job 복원은 권리/비공개 전달 조건이 확인될 때까지 보류한다.

기존 8개 Drive 파일, 12/12 원장과 2/2 요약 재생성, Blender 역사적 OCI를 그대로 유지한다. 전문 렌더러 재사용으로 Blender 운영 의존성의 향후 축소를 검토할 수 있으나, A1 재현 및 역사 보존이 끝난 상태로 판정하지 않았다. 공개 저장소의 릴리스와 패키지는 비공개 보존 위치로 사용하지 않는다. 별도 저장소 생성·가시성 변경·새 권한 부여는 진행하지 않았다.

| 별도 보존 수단 | 필요한 승인 및 실제 검증 |
|---|---|
| 비공개 GitHub Releases | 소유자 단독 비공개 저장소와 허용 목록 승인 후, 캐시에서 되살린 462,835,712바이트 Docker tar를 producer Job에서 직접 업로드. Release의 파일당 2 GiB 미만 조건 충족. Consumer가 인증 다운로드 후 바이트 SHA/OCI config·manifest/런타임 lock 및 load 확인. |
| 비공개 GHCR | 이미지 구성과 소프트웨어 고지 권리를 확인하고 패키지 비공개 및 지정 Job 권한 설정. OCI manifest의 pull 검증에 사용. 기존 Docker tar 직렬화 그대로의 보존은 Release에서 따로 확인. |
| 혼합 SQLite checkpoint | 원본 표현·파생 PNG를 포함하는 구체 자료의 저장 및 전송 권리, 전용 비공개 목적지 확정 후 exact ZIP, CRC, 파일 해시, 51논리 테이블, FK, 체크포인트·재시도 확인. |
| 소유자 Drive | 공개 가능한 자료 및 기존 권리 승인 범위의 별도 백업. 실제 독립 장애 영역 검증에는 다른 승인 위치가 필요. |

비공개 Drive에 `VAN-001-specialist-render-metadata.zip` 641,724바이트를 추가했다. 소유자 단독, 전체 파일 9개, 6,700,642바이트. ZIP SHA-256 `18dcb8dc551c9a4b70d6398023f5a9b8a90c91b93460a1a271c87f767e44129f`, 내부 manifest와 4개 파일을 인증 재다운로드로 검증했다. 적용성 원장과 독립 수치·지문만 보존했다. 사전검증 ZIP은 별도 저장 영역에서의 장기 장애 복구로 집계하지 않는다.

필요 승인 항목은 별도 목적지 이름·소유자, 저장 허용 목록, producer 쓰기와 consumer 읽기 접근이다. 공개 연구 저장소의 기본 토큰으로 다른 비공개 저장소 쓰기를 가정하지 않는다. 현재 캐시를 읽을 수 있는 producer에서 승인된 목적지로만 보내도록 별도 최소 권한을 설정해야 한다. 두 저장 서비스의 계정 복구와 파일 해시 시험까지 마쳐야 독립 보존으로 기록한다.

[비공개 패키지 권한](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages) · [Minecraft EULA](https://www.minecraft.net/en-us/eula) · [릴리스 파일 제한](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

## 기존 연구 재사용 검수

과거 1단계 5/5와 1-2 G 6/6의 종료 근거를 RQ-001 품질 감사 및 새 고정 범위와 대조했다. 공식 JAR·범위 원장과 과거 원장에서 출처와 해시가 일치한 원본은 4,768/4,768개다. DBD001 임시 복제본에서 14/14 연구 영역의 대응 SQLite 엔터티를 확인했다. 과거 가구 모드 제작 기법 후보 14건과 제한·반례 7건은 11-F·11-G의 입력 후보로 연결했다. v1.1 개정안은 출처와 검증의 개별 승계를 요구하고 기존 PASS의 자동 승격을 금지한다. [영역별 재사용 및 신규 연구 검수](LEGACY_REUSE_REVIEW.md)

## 종료 심사와 다음 재개 위치

| 관문 | 현행 v1 | v1.1 후보 | 근거 |
|---|---|---|---|
| P01 | PASS | PASS | 고정 원장과 해시 |
| P02 | PASS_PREFLIGHT_ONLY | PASS_PREFLIGHT_ONLY | 51개 테이블·writer, 제한 사전검증 |
| P03 | PARTIAL | PARTIAL | 등록 원장 재생성 및 동일 Job 재개. 실제 혼합 DB의 별도 승인 경로 복원 대기 |
| P04 | PASS_PREFLIGHT_ONLY | PASS_PREFLIGHT_ONLY | 독립 기대값과 비교 |
| P05 | PARTIAL_READ_ONLY | PARTIAL_READ_ONLY | 전문 도구 제한 적합성, 운영 정합성 및 복원 보류 |
| P06 | HOLD | HOLD | 권리, 보존 목적지와 검수자 접근 미확정 |
| 11-A | **3/6 (50%)** | **3/6 (50%)** | 종료 심사 완료, 필수 관문 미통과 |

| P05 | 현행 종료 상태 | 전문 렌더러 추가 근거 |
|---|---|---|
| A | 제한 완료 | 정확한 버전·도구 선정 및 Blockbench 실제 확인 |
| B | 부분 완료 | 잠근 Chromium·SwiftShader 로컬 재현. 기존 Blender 엄격 호스트 조건 유지 |
| C | 제한 완료 | 고정 카메라·슬롯 ID 대조 |
| D | 제한 완료 | 대표 8/8 기하 적합. 퇴화 면 반례 유지 |
| E | 제한 완료 | 대표 8/8 내부 일치, 67/67 면별 기본 UV. RGBA 전체 일치 0/8 |
| F | 부분 완료 | 예외 12건의 실제 제한 결과. 특수·틴트·합성 미해결 |
| G | 부분 완료 | 백엔드 writer 7행과 동일 Job 복구. 독립 바이트 복원 보류 |
| H | 심사 완료·차단 | 운영 판정 보류. 공식 기술/심사 완료 5/8 (62.5%) |

T1 4/4, T2 4/5, T3 3/4, T4 4/4의 역사적 제한 검증은 유지한다. 11-B 0/41 배치, 11-C 0/57 배치, 11-D 0/19 배치, 11-E 0/120 배치, 11-F 0/38 배치, 11-G 0/10 검색 검수, 11-H 미착수다. 본 연구 합계 0/275 (0%).

다음 기술 재개는 BMR의 `pitcher_plant_bottom` 예외 처리 및 입증된 미결 슬롯 검출을 사용해 허용 목록을 좁히고, `heavy_core` bare-slot과 아틀라스 UV에 대한 최소 독립 대조를 수행하는 것이다. 기존 Blender 경로는 출처와 함께 선택한다. 새 보존 목적지는 소유자가 승인해야 하고, 혼합 데이터의 권리 확인 후 실제 ZIP 교차 Job 복원이 필요하다. A1–A4는 유지한다. 11-A 정식 6/6과 별도 본 연구 실행 승인 이후 11-B `SOURCE-0001`부터 재개한다.

[실행계획 v1.1](EXECUTION_PLAN_V1_1.json) · [변경·검증 승계](EXECUTION_PLAN_V1_1_CHANGELOG.md) · [고정 시험 분모](RENDER_BACKEND_EVALUATION_PLAN.json) · [기계 판독 검수](PREFLIGHT_11A_SPECIALIST_RENDER_REVIEW.json)
