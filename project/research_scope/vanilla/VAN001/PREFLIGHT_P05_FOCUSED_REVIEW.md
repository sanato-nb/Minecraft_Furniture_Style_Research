# VAN-001 11-A P05 렌더 검증 재심사

2026-12-01 KST. PR #139의 인수인계 head `6d6f1c988fa4e669c1ce809814eb80e5dfcd7641`. P05는 **PARTIAL_READ_ONLY**, 11-A 필수 관문은 3/6이다. 기존 범위 잠금과 실행계획을 적용했다. P05-A~H 8/8을 재심사했으며, 명시된 합성 시험과 이전 읽기 전용 근거까지 판정한다. 신규 Minecraft 렌더 0건, 신규 Blender 렌더 0건이다. 기존 Blender PNG를 읽어 검증했고 CPU 후보는 다시 계산했다.

## F · 동일 7프레임의 정확성

기존 근접 깊이 범위의 Blender 4.0.2 실제 PNG와 CPU 상자 렌더링 결과를 각 384×384에서 대조했다. 독립 기대값은 월드 공간 삼각형 광선 교차와 면 보간으로 구했다. CPU 후보는 상자 역변환 및 slab 교차를 사용한다. 기존 독립 중심 RGBA/면 7/7 해시 및 두 후보가 달랐던 14좌표의 기존 스칼라 삼각형 광선을 별도로 확인했다. 입력 ZIP의 SHA-256과 CRC를 검증했다. 기존 깊이 범위 수정의 18건 해소는 이전 CPU 격자 모델 결과다. 아래 수치는 이상 광선 기대값으로 다시 계산했다.

| 독립 경계 분류 | 픽셀 | Blender RGBA 차이 | Blender 면 차이 | Blender 실루엣 차이 | CPU 차이 |
|---|---:|---:|---:|---:|---:|
| 기하 경계 | 20,996 | 12 | 11 | 2 | 0 |
| 텍셀 경계만 | 81,729 | 2 | 0 | 0 | 0 |
| 내부 | 929,467 | 0 | 0 | 0 | 0 |
| 합계 | 1,032,192 | 14 | 11 | 2 | 0 |

14건은 상호 배타적으로 실루엣 2건, 나머지 면 선택 9건, 동일 면의 CLIP UV 범위 이탈 관측 1건, 동일 면의 nearest 텍셀 2건이다. 좌표 (149,197)에서는 진단 셰이더의 UV로 계산한 샘플과 실제 Blender 컬러가 달라 정확한 GPU 샘플링 경로는 미확정이다. 진단 UV는 실제 텍스처 명령의 추적값과 별개다.

완전 일치 기준에서는 CPU 7/7, Blender 1/7이며 기존 P05-F 제한 영역 5/6 판정을 유지한다. 실행계획의 최대 1픽셀 경계 규칙과 기존 P04-C2/C3의 기하·텍셀 경계 처리에 따라, 독립 참조의 인접 4방향 면 또는 같은 면의 텍셀 식별자가 바뀌는 양쪽 픽셀만 경계로 분류했다. 두 종류 경계 총 102,725픽셀을 제외한 내부는 두 후보 모두 929,467/929,467 일치했다. 기하만 제외했을 때 Blender는 1,011,196픽셀 중 2건이 남는다. 이 판정은 기존 256×256 운영 카메라 승인과 별개이며 합성 장면의 비조명 nearest 비교에만 적용한다.

CPU는 제한 후보의 독립 정답 및 재현성이 확인됐다. Blender는 실제 모델 입력의 외형 검증 근거가 더 넓고, 이 장면에서 계획의 내부 픽셀 기준을 충족했다. 연구 운영 후보로는 잠긴 입력과 상태를 처리하는 기존 Blender 경로를 우선 검증할 수 있다. CPU 후보의 확대 채택은 기존 모델 입력 지원과 별도 승인에 달려 있다. 기존 시간 관측은 CPU 1.01–1.31초(계산만), Blender 좁은 범위 7 PNG 4.43초(이전 Actions 로그)로 측정 범위와 하드웨어가 달라 처리량 비교를 보류한다.

[새 독립 검증 Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46560772855) · [직접 검수한 결과 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46560772855/artifacts/15445158457) · [이전 실제 합성 PNG ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46486722545/artifacts/15410327277) · [기존 경계 기준 적용](PREFLIGHT_P04_C3_REPORT.md)

## 모델 유형별 근거

| 유형 | 기존 Blender 경로 | CPU 합성 후보 |
|---|---|---|
| 단일 직육면체, 부모 상속, 기본 UV | acacia_planks → cube_all → cube, 두 방향 실루엣·nearest RGB | 상자 지원. JSON 및 부모 해석 미지원 |
| 복수 요소, 회전, 가림 | P04-C3 레버 및 계단과 합성 회전·가림, 제한 검증 | 합성 회전 상자 및 가림 검증 |
| 여러 PNG, 명시 UV 및 UV 회전 | P04-C2/C3의 면별 재질 연결과 선언 UV·회전 근거. 임의 다중 PNG 모델 전수와 운영 writer 미검증 | 단일 이미지 전용. 일반 face UV 입력·회전 미지원 |
| UV lock | P04-C3 계단 정상 비교, lock 제거 시 내부 10,014/11,855픽셀 차이 검출 | 미지원 |
| 투명·반투명 | 기존 민들레 binary alpha. 합성 binary·blend·불투명 위 혼합 6/6 PNG, 98,304/98,304픽셀. 다층 반투명 정렬 미검증 | 손계산 32/32픽셀에 알파 0/128/255 포함. byte source-over 합성 |
| Variant, Multipart, 방향 변환 | 기존 합성 Blender 상태 12/12와 원본 계단의 지정 Variant. 실제 모든 상태 미승인 | 고정 상태 조립 4종과 4방향 회귀. 일반 블록상태 JSON 해석 미지원 |
| 계단·울타리·담장 | 고정 소스에서 oak_stairs Variant 40개, oak_fence Multipart 규칙 5개, cobblestone_wall Multipart 규칙 9개 확인. 세 유형 중 기존 개별 실제 PNG 증거는 계단만 확인 | 산출한 게임 원본 PNG 증거 없음 |

주변 배치를 Java가 상태로 바꾸는 로직, 다중 블록 연결, 실제 atlas/tint/특수 셰이더는 현 검증 범위 밖이다. 기존 P04-C3는 원본 4개 모델, 정상 5개 46,358 내부 RGBA 일치, 음성 1개 검출이다. 운영 writer의 기존 한 배치 SQLite는 별도로 출력 생성 2/128, 미생성 126/128, 정확성 HOLD 128/128임을 확인했다. 추가 원본 렌더 HOLD.

[기존 모델 비교](PREFLIGHT_P04_C3_REPORT.md) · [텍셀](PREFLIGHT_P05_PIXEL_AUDIT.md) · [알파](PREFLIGHT_P05_ALPHA_AUDIT.md) · [상태](PREFLIGHT_P05_SWEEP_STATE_DIRECT_AUDIT.md)

## B · 엄격 실행 환경

이전 CPU Actions의 호스트/OCI 2/2 성공과 세 환경의 RGBA·면 해시 7/7을 재사용한다. Python OCI 이미지 digest 및 NumPy 휠 해시를 검증했고 휠 변조는 차단됐다. 그 이미지는 Blender·Mesa를 포함하지 않는다. 기존 Blender 엄격 검증 ZIP을 직접 확인했다. 설치 전 Pillow/PyPNG 휠 2/2, Blender 실행 파일 후보와 Mesa llvmpipe GLX 관측이 기록됐다. 전이 라이브러리는 338/339 일치했다. 엄격 환경 검증은 `libsndfile.so.1.0.37` 및 호스트 커널 차이로 종료 코드 1, 검증 도구의 음성 대조 12/12 거부였다. GPU에서의 렌더 명령 및 정확한 Blender/Mesa/OS 전체 잠금은 별개다. GitHub Actions의 CPU 검증 실행은 확인했다. 승인된 고정 Blender/Mesa 이미지와 전용 러너 두 곳에서의 실제 재현성은 미검증이다. 사용자 공간 이미지 digest와 호스트 커널·CPU 지문을 각각 확인해야 한다. 기존 엄격 기준 유지.

[CPU Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46557526679) · [엄격 Blender 증거 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46553557731/artifacts/15442231702)

## G · 렌더 증거 복원

이전 독립 두 Job의 합성 56/56 파일 전송 및 해시 증거를 유지했다. 이번에는 합성 Blender 실제 PNG 3개와 새 독립 검증을 render case → output → PNG SHA-256 및 validation result → 검증 근거로 연결했다. 기존 DBD001 SQLite 51개 테이블과 Backup API, 보존 manifest, ZIP restore 도구를 사용했다. 격리된 로컬 경로에서 체크포인트 2로 복원 후 3으로 재개, 연결 3/3, replay 추가 쓰기 0, SQLite integrity/FK 통과였다. PNG 누락, 변경된 PNG(외부 ZIP 해시를 다시 계산), 다른 내용의 동일 시도 3/3을 거부했다. 엄격 렌더 정확성에 HOLD인 3개 PNG도 생성 상태와 정확성 상태가 별개로 보존됐다. 승인된 장기 목적지 접근과 실제 writer의 독립 Job 복원은 HOLD다.

[기존 독립 두 Job](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46437439633) · [기존 승인 요구](PREFLIGHT_P05_FINAL_REVIEW.md)

## H · 관문과 재개 위치

| 단계 | 재심사 | 확인한 범위 |
|---|---|---|
| A | PASS_BOUNDED | 기존 렌더 범위·잠금 및 128개 고정 슬롯 확인 |
| B | PARTIAL · 엄격 HOLD | CPU 독립 Jobs 2/2, Blender 지문 338/339, 환경 변경 차단 |
| C | PASS_BOUNDED | 기존 ID·카메라 제한 증거, 실제 PNG 2/2 연결 |
| D | PASS_BOUNDED | 실제 PNG 2/2의 실루엣 총 131,072/131,072 픽셀 |
| E | PASS_BOUNDED | 두 PNG의 불투명 nearest RGB 67,472/67,472, 기존 음성 8/8 |
| F | PARTIAL | 기존 엄격 제한 영역 5/6. 계획상 내부 929,467/929,467, Blender 14건은 경계 |
| G | PARTIAL · 장기 HOLD | 기존 독립 Jobs 56/56 파일, 이번 렌더 링크 3/3와 음성 3/3 |
| H | REVIEW_COMPLETED_WITH_BLOCKERS | P05 8/8 검토. P05 전체 통과 보류 |

재개 순서는 P05-B의 정확한 Blender/Mesa·의존 패키지 및 호스트 지문 고정, 승인된 격리 환경에서 동일 입력 재현 및 음성 대조, P05-F의 잠긴 출력 설정과 지정 실제 모델·상태 정확성, P05-G의 승인 목적지에서 실제 writer 독립 Job 복원이다. 기존 운용 후보/고정 설정 변경, 전용 러너 제공 또는 엄격 기준 변경, 원본·파생 증거 권리와 비공개 목적지·검수 권한·보존 정책은 별도 승인 항목이다. 11-B는 BLOCKED다.

[기계 판독 결과](PREFLIGHT_P05_FOCUSED_REVIEW.json)
