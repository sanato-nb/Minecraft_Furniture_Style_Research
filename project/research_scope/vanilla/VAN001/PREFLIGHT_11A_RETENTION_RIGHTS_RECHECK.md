# VAN-001 P06 보존·권리 조사와 P03-G/P05-G 재확인

2026-12-01 KST. 기존 11-A 실행계획의 보존·권리 조건을 적용했다. GitHub 저장소 공개 상태, PR #139의 검수 제출 0건, 연결된 Drive에서 프로젝트명으로 찾은 VAN-001 전용 폴더 0건을 확인했다. 이 폴더 조회는 이름에 따른 범위 조회이며 다른 이름의 저장 위치나 협업 관계를 배제하지 않는다.

| 근거 유형 | 확인 결과 |
|---|---|
| Minecraft 원본 파일·내장 자산 | 공식 EULA는 별도 허용을 전제로 원본의 배포를 제한한다. 본 작업에서 새로 확인한 원본·릴리스별 보존 및 공유 승인 근거는 없다. |
| Minecraft 원본을 사용한 오프라인 파생 산출물 | 공식 Usage Guidelines는 게임을 하거나 사용하는 모습을 촬영한 영상·스크린샷의 사용 조건을 명시한다. 해당 조항만으로 이 프로젝트의 Blender 파생 렌더와 원본 묶음의 장기 보존·공유 권리를 확인할 수 없었다. |
| 자체 합성 fixture·검증 수치 | 이번 실행의 합성 박스·텍스처는 절차적으로 생성됐다. 기술 실험 근거로 사용했다. P03/P05 장기 저장 검증에는 지정 목적지와 적용 권한이 별도로 필요하다. |
| 현재 Actions 전송본 | GitHub는 읽기 권한이 있는 로그인 사용자의 다운로드를 허용하고 보존 기간 경과 후 파일을 삭제한다. 현재 공개 저장소의 임시 아티팩트는 연구 전용 비공개 백업 목적지를 충족하지 않는다. |

[공식 EULA](https://www.minecraft.net/en-us/eula) · [공식 Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines) · [GitHub 아티팩트 접근 문서](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts) · [GitHub 보존 설정 문서](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)

기존 [11-A 종료 심사](PREFLIGHT_11A_FINAL_REVIEW.md)와 대조해 P03 산출물 4개와 P05 임시 합성 복원 산출물 2개의 digest·만료 여부를 다시 확인했다. 모두 조회 시점에 미만료였고 기록한 digest와 일치했다. 별도 P04 선행 산출물 #15316433049의 만료는 **2026-12-30 00:14:46 KST**였다. 기존 P03 파일에서 집계한 권리 미확인 39건(스냅샷 중복 포함), 릴리스 출처 승인 행 0건에 대한 새 승인 증거는 없었다.

**P06 HOLD. P03-G와 P05-G의 승인 목적지 저장·복원은 미실행(HOLD)이다.** 이전 P03 체크포인트 독립 Job 복원과 P05 합성 파일 56개 임시 복원 증거를 보존한다.

재개 전에 승인된 비공개 저장 위치, 원본·파생 근거 유형별 보존/이전 허용 범위와 출처, 검수 담당자 및 읽기·쓰기 권한, 보존 기간과 백업 정책이 필요하다. 확인 뒤 권한이 있는 검수자의 읽기 및 비인가 접근 차단, 백업의 SQLite 무결성·외래키·논리 테이블/파일 해시, 연속 체크포인트 복구와 중복 없는 재개를 시험한다. 이번 조사는 상기 확인을 위해 외부 이전·권한 변경이나 복원 실행을 수행하지 않았다.
