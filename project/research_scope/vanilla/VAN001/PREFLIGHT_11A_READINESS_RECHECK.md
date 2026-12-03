# VAN-001 11-A 잔여 관문 재심사

2026-12-01 KST, 구현 검증 커밋 2a70d0e934e67acc29870dd750bdf1d7ad381269. 범위와 실행계획 blob을 기존 잠금과 대조했다. **11-A 3/6, 11-B BLOCKED, 본 연구 배치 0/275.** 신규 합성 및 원본 렌더 0건.

## P05 환경과 원본-출력 연결

고정 OCI 캐시를 복원해 Docker archive·OCI manifest/config·runtime lock 4/4를 검증했다. 실제 Blender 4.0.2 빌드, Blender·Python 바이너리, Python 런타임과 wheel, 339개 라이브러리, Mesa llvmpipe와 GLX, Ubuntu 사용자 공간, 현재 AWS Intel 호스트 커널·CPU, 코드·설정 118개 파일 해시와 Actions 실행 식별자를 SQLite 근거에 연결했다. 동일 이미지의 이전 Azure AMD/AWS Intel 증거를 재사용했다. 과거 엄격 호스트 기준은 HOLD다. 동일 사용자 공간 고정은 호스트 커널과 CPU를 고정하지 않는다.

이전 합성 Cutout 사례의 렌더 생성 환경과 이번 재검수에서 관측한 환경을 별개로 기록했다. 합성 JSON과 PNG 2개의 고정 바이트를 인증하고 기존 준비 기하·UV를 읽지 않는 별도 평면 참조식으로 기존 PNG 65,536픽셀의 RGBA 해시를 계산했다. 기존·독립 해시 1/1 일치. camera/material/settings, 원본 지문, PNG/RGBA 및 등록 검증 근거를 같은 render case에 결합했다. 실측 범위는 ISO_NE 합성 평면 한 건이다. 승인된 실제 Minecraft 입력, 다양한 모델/상속/상태를 위한 독립 원본 oracle, 기하·UV와 정규화 바인딩의 운영 큐 결합은 남았다.

두 Job의 ZIP을 직접 내려받아 SHA-256과 CRC, 내부 checkpoint ZIP, SQLite 51개 논리 테이블, 외래키·무결성과 근거 7개, 첫 출력과 PNG 바이트 보존을 확인했다. 체크포인트 1→2, 중복 쓰기 0, 변조·누락 PNG/입력/설정/환경 변경/환경 근거 바이트 변경/롤백 7/7 차단. 최종 생성/PASS 1건, 미생성/HOLD 1건. 운영 활성화 플래그가 들어간 독립 로컬 음성 대조 1/1도 기존 합성 차단장치가 거부했다. 새 CI 경로 필터에 렌더/연구 writer·큐·복원·분석 모듈·DB 설계·잠금을 포함했다.

[환경 수집과 격리 복원](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46618375992) · [관측값 및 checkpoint ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46618375992/artifacts/15471403256) · [복원 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46618375992/artifacts/15471577646)

## P03·P06 장기 보존

이전 P03 ZIP 4/4와 SQLite를 직접 열어 SHA-256·CRC, 204/204 논리 테이블, 39개 파일 해시 및 DB 참조, 272개 결과·17개 체크포인트 집계를 재검사했다. 근거 rights UNKNOWN 39회(스냅샷 중복 포함), release_provenance 승인 행 0. P03 A~F 제한 통과, G HOLD, H 검토 완료 및 차단. 신규 P05 복원은 Actions 임시 전송을 이용했다.

Drive에서 VAN-001 및 Minecraft Furniture Style Research 이름으로 폴더를 읽기 전용 조회했다. 두 검색 모두 결과 0. 다른 이름의 저장 위치가 있을 수 있다. 승인된 목적지, 검수자와 권한, 비인가 접근 차단, 보존 및 복구 정책, 실제 장기 목적지 복원은 전부 HOLD. 보존 인벤토리의 기존 ZIP 19개는 API 표시 34,633,871바이트이며 현재 미만료다. 여기에는 혼합 근거가 있어 일괄 복제 권한으로 해석할 수 없다. OCI Docker archive 462,835,712바이트는 별도이며 Actions 캐시 소실에 대비한 장기 보존 권한은 미확정이다. 승인된 범위에서 OCI도 별도 포함하는 두 복제본 파일럿의 초기 용량은 약 1 GiB로 산정했다. 실제 라이브러리와 DB의 장기 증가량은 미측정이다.

공식 EULA의 배포 제한과 Usage Guidelines의 허용 범위를 확인했다. 새 원본·파생 보존 및 공유 허가는 미확정이다. 자체 합성/메타데이터만 허용된 소규모 전송으로 먼저 접근·복원 절차를 검증할 수 있다. 승인된 저장소 또는 비인가 접근 검증을 대신하는 것으로 판정하지 않는다.

[보존 인벤토리 및 만료·해시](PREFLIGHT_11A_RETENTION_INVENTORY.json) · [Minecraft EULA](https://www.minecraft.net/en-us/eula) · [Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines) · [GitHub 보존](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)

## 전체 슬롯과 공식 판정

T4 기존 원장 15,284개 기준 14,931 입력 후보, 350 무기하 후보, 3 추가 텍스처 참조 검토. 셋은 RENDER-0033:0045 및 RENDER-0098:0006, RENDER-0098:0007의 heavy_core 메타데이터다. 원본 처리·렌더 지원·독립 oracle·미지원·실제 신규 렌더의 확정 수는 모두 0. 실행 승인 HOLD와 실제 적용성 미확정은 각각 15,284개다. 350개를 N/A로 바꾸지 않았다.

| 단계 | 판정 |
|---|---|
| 11-A | PARTIAL · P01 PASS, P02 PASS_PREFLIGHT_ONLY, P03 PARTIAL, P04 PASS_PREFLIGHT_ONLY, P05 PARTIAL_READ_ONLY, P06 HOLD |
| 11-B | BLOCKED · 원본 0/41 배치 |
| 11-C | 미착수 · 모델·텍스처 0/57 배치 |
| 11-D | 미착수 · 상태 0/19 배치 |
| 11-E | 미착수 · 렌더 0/120 배치 |
| 11-F | 미착수 · 구조·기법 0/38 배치 |
| 11-G | 미착수 · 검색 회귀 0/10 |
| 11-H | 미착수 · 본 연구 종료 심사 미실행 |

P05-A/C/D/E 제한 통과. B 부분(실측 환경 연결, 채택 승인 대기). F 부분(합성 source-first 연결, 실제 독립 oracle 대기). G 부분(실측 근거와 격리 복원, 운영 큐·장기 저장소 미검증). H 재심 완료 및 승인 보류. 기술 소단계 T1 4/4, T2 3/5, T3 2/4, T4 4/4 메타데이터 범위, 전체 13/17. T2-B/D 및 T3-B/C 부분 완료 유지. 공식 통과율 계산과 별개다.

## 승인 및 다음 실행 위치

| 결정 | 권장 범위 | 승인 뒤 실행 및 대안 |
|---|---|---|
| 고정 OCI 채택 | 검증된 정확한 digest/lock 조합을 운영 후보 기준으로 채택. Azure/AWS 사용자 공간 재현과 호스트 차이 기록 | 승인 후 제한 원본 사전검증에 적용. 기존 기준 유지 시 승인된 고정 호스트에서 엄격 지문 재현 필요 |
| 보존·이전과 권리 | 목적지, 자료 유형·릴리스 출처, 권리 문서, 허용 범위를 지정. 별도 비공개 연구 위치에서 최소 합성/메타데이터 파일럿 우선 | 동의 뒤 권한 수립 및 읽기·검색·복구 시험. 원본·파생 권리 불명 시 이전 및 공유 HOLD |
| 담당자·접근·보존 | 검수 담당자, 읽기/쓰기 주체, 보존 기간 및 백업·복구 정책 지정 | 권한자/비인가자 실측과 독립 위치 복원 완료 후 P03-G·P06 재심 |
| 원본 실행/11-B | 권리·접근·실행 범위를 따로 확정 | P05-F/G 대표 사전검증 뒤 11-A 심사. 필수 6/6 및 별도 실행 승인 후 11-B SOURCE-0001의 첫 위치부터 등록 |

다음 기술 작업은 승인된 대표 원본에서 T2-B/D의 일반 원본 oracle과 T3-B/C의 운영 큐·선언 geometry/UV 바인딩을 직접 검증하는 것이다. 실제 보존·접근 증거는 장기 목적지에서 확보해야 한다. 11-B의 시작 위치는 SOURCE-0001이고 RENDER-0001은 11-E다.
