# VAN-001 T1~T4 렌더링 통합 검수

2026-12-01 KST. 인수 head e71ae8aeacce9981720ffa779b564139178fb391, 구현·시험 head 81d88655aefc6981cfc74d5be69f991ceb0e0f3c. 잠긴 범위와 실행계획을 적용했다. 신규 원본 렌더는 0/15,284다.

| 단계 | 판정 | 검증 범위 |
|---|---|---|
| T1-A | 완료 | 너비·높이 기반 UV, nearest texel, 경계 거리 |
| T1-B | 완료 | 16×16, 32×32, 12×20 및 기존 8×8 |
| T1-C | 완료 | 24×20 sheet의 12×20 frame, 첫 선언 index 1, 5 ticks, 순서 1→0→1, 원본·sidecar·출력 RGBA 해시 |
| T1-D | 완료 | 신규 정상 4/4. 잘못된 PNG·schedule 2건·짧은 texel buffer 거부. 반전 UV 내부 2,056차이. 기존 PNG 12/12 바이트 일치 |
| T2-A | 완료 | Blender core의 일반 입력 처리와 fixture 개수·이름·재질 교환 wrapper 분리 |
| T2-B | 부분 | 상속·복수 요소/텍스처·회전/rescale·UV 회전/lock·Variant·Multipart 준비기 재사용. 실제 원본 미실행 |
| T2-C | 완료 | 기존 OCI와 런타임 잠금 확인. Blender 4.0.2, 256×256 RGBA8, ISO_NE/SW 직교, nearest, 무조명·투명 |
| T2-D | 부분 | 합성 4/4 프레임 독립 도형식 비교. 262,144픽셀, 경계·내부·alpha·RGBA 차이 모두 0. 실제 원본 oracle 미검증 |
| T2-E | 완료 · 지원 범위 검토 | 불투명·이진 Cutout·첫 선언 프레임 지원 시험. 다층 반투명·완전 투명·tint·특수 렌더·보간 HOLD |
| T3-A | 완료 | 기존 DBD001과 큐 batch/ordinal 및 case ID 계약을 적용 |
| T3-B | 부분 | 기존 SQLite의 모델·요소·면·텍스처·프레임 5개 정규화 객체 연결. 상태 선언·조립 조회 2/2 및 UV lock 불일치 1/1 로컬 확인. 실제 운영 큐 연결 보류 |
| T3-C | 부분 | 등록 case와 봉인된 입력·설정·코드·환경 지문, 생성과 판정 분리. 실제 연구 슬롯 저장 미실행 |
| T3-D | 완료 · 격리 | 독립 Job 1→2 복원, 추가 쓰기 0, 대조 6/6 차단. 51개 테이블, 최종 근거 6개, integrity/FK와 첫 출력 보존 직접 확인 |
| T4-A | 완료 | 고정 15,284개 ID 재계산 및 120 배치 digest 일치, 중복·누락 0 |
| T4-B | 완료 · 메타데이터 | 14,931 입력 후보, 350 무기하 후보, 3 텍스처 참조 검토. 실제 미지원 및 N/A 확정 0 |
| T4-C | 완료 · 메타데이터 | MODEL 4,780, STATE_OPTION 7,592, MULTIPART_ASSEMBLY 2,912. 중복 라벨 단일/복수 요소 6,293/8,641, 부모 제공자 13,484, 다중 선언 텍스처 참조 4,921, 애니메이션 선언 참조 537 |
| T4-D | 완료 · 승인 전 | 메타데이터 결과 CI·로컬 파일 바이트 일치. 실제 입력·렌더·oracle 판정은 0/15,284, 권리·실행 HOLD 15,284/15,284 |

T1 **4/4**, T2 **3/5** 완료, T3 **2/4** 완료, T4 **4/4** 메타데이터 단계 완료. 실제 적용성 미확정 **15,284/15,284**, 원장 미분류 **0/15,284**. heavy_core의 기존 텍스처 원장 참조는 원본 추가 검토 대상으로 표시했다. 원장에 없는 실제 frame alpha·tint·UV lock 집계는 미검증이다.

신규 ZIP 4개의 SHA-256과 CRC를 확인했다. 새 PNG 4개를 원본 합성 도형식으로 독립 재계산해 기대 해시를 4/4 확인했다. 이전 불투명·Cutout 회귀 출력의 새 ZIP과 이전 ZIP에서 PNG 12/12가 동일했다. SQLite producer의 내부 ZIP과 DB 해시, 51개 논리 테이블, 증거 파일 및 이전 출력의 복원 보존을 다시 확인했다. 최종 DB 출력은 생성/PASS 1건과 미생성/HOLD 1건이다.

P05 A/C/D/E 제한 통과, B/F/G 부분 완료, H 심사 완료 및 차단 유지. P01 PASS, P02 및 P04 PASS_PREFLIGHT_ONLY, P03 PARTIAL, P05 PARTIAL_READ_ONLY, P06 HOLD. **11-A 3/6, 11-B BLOCKED.**

재개 위치는 T2-B/T2-D와 T3-B/T3-C의 승인된 실제 원본·oracle·writer 연결이다. 이미지 운영 기준 채택, 자료별 권리와 장기 비공개 저장 위치, 검수자 접근·복구 정책, 실제 원본 연구 실행에 승인이 필요하다. 승인 전에는 고정 슬롯 목록과 합성 증거로 검증을 제한한다. 런타임 atlas/tint, 반투명 적층, 특수 모델과 인접 블록 상태 결정은 별도 범위다.

[통합 Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46609837240) · [신규 PNG](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46609837240/artifacts/15468305425) · [전체 원장 분류](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46609837240/artifacts/15468500585) · [SQLite 복원 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46609837240/artifacts/15467389540) · [기계 판독 근거](PREFLIGHT_T1_T4_RENDER_INTEGRATION.json)
