# VAN-001 P05-B — 독립 Job 환경 후보 재현 검사

**HOLD_ENVIRONMENT_DRIFT / P05 PARTIAL_READ_ONLY.** [Actions #46383264790](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46383264790) verify FAILURE(예상하지 않았던 실제 호스트 변화 차단). 시험 commit 48632d745ad3221ff987cdf106a27038cda42adb. 기존 후보/잠금 범위 불변. 신규 렌더 0.

| 항목 | 결과 |
|---|---|
| 기존 후보와 최초 실제 로그 | 18/18 최상위 항목 동일 |
| Python 실행 파일 설치 전 검사 | PASS |
| Pillow/PyPNG 실제 다운로드 휠 | 2/2 SHA256 일치, 설치 전 검사 |
| Blender 실행 파일 | 동일 |
| ldd 라이브러리 | 339/339 경로·해시 동일 |
| Blender 내장 Python 및 패키지 버전 | 동일 |
| Runner image | 20261122.23.1 동일 |
| GLX 식별 정보 | 6/6 동일 |
| 플랫폼 | HOLD — 실제 차이 |
| 후보 비교 항목(그룹 포함) | 19/20 일치 |
| 합성 변경 검출 | 12/12 |
| 실제 환경 변경 차단 | PASS |

## 발견한 차이

- 후보: `Linux-7.0.0-1020-azure-x86_64-with-glibc2.39`
- 실제: `Linux-7.0.0-1018-aws-x86_64-with-glibc2.39`

커널의 버전 및 클라우드 계열이 다르다. 사용자 공간 지문은 일치했지만 실제 렌더 결과에 영향을 주지 않는다는 증거는 아직 없다. 기존 후보를 덮어쓰거나 비교 조건을 완화하지 않았다. 엄격 검증기는 실제 차이에서 exit 1로 종료했다.

12개 음성 control은 메모리 내 비교 데이터 변경(바이너리/플랫폼/라이브러리/휠/그래픽/내장 Python)이다. 실제 휠 파일 변조 음성 시험은 아님. GLX는 실제 Blender 렌더 장치 증거가 아니며 전체 설치 파일/동적 라이브러리/호스트 환경 pin 및 이미지 재현성 검증도 남음.

다음: 호스트 차이를 별도로 기록하면서 환경 고정 전략을 검토하고, 게임 원본 없는 합성 렌더 재현 시험으로 영향 확인. P03-G 권리/장기 목적지 HOLD 및 P06 미실행 유지. 기존 DB/main/고정 원장 변경 없음. 11-A 필수 관문 3/6. 본 연구 차단.

[기계 판독 검수](PREFLIGHT_P05_ENV_VERIFY_AUDIT.json).
