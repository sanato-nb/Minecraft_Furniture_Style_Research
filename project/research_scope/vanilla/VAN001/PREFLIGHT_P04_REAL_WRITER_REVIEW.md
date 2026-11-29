# VAN-001 P04 실제 근거 writer 및 별도 Job 복원 — 2026-11-29

시험 커밋 2958ee455363ac3843fbfe72d2ffba701a5e6839. 잠긴 범위와 실행계획, 역사 판정 보존.

## 실제 실행
[Actions #46274988923](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46274988923) 6/6 Job SUCCESS. 동일 실행에서 공식 정점, 공식 셰이더 및 미지원 원장을 재생성하여 고정 증거 hash와 원본을 대조했다. producer job 141384625993은 SQLite proposal 복제 DB에 256행 저장, 의도적 롤백, 재입력 무기록 및 gap 거부 검증. consumer job 141384715473은 독립 Job에서 transfer manifest·DB·증거 복원 후 256→5524행, 22 체크포인트, 중복 0, 재입력 무기록, 증거 변조/누락/입력 identity 변경 거부, integrity/FK 및 유형별 결과 대조. 동일 커밋 관련 P04/TV001/기존 합성 preflight 포함 20/20 workflow SUCCESS.

| 범주 | PASS | HOLD |
|---|---:|---:|
| 교정된 고유 기하 면 | 82 | 0 |
| 퇴화 면 | 0 | 160 |
| 기존 half-tie 채널 | 0 | 3279 |
| 기존 UV 표본 | 0 | 639 |
| 미지원 옵션 | 0 | 178 |
| 미지원 렌더 슬롯 | 0 | 350 |
| 미지원 텍셀 표본 | 0 | 834 |
| 고정 정점/방향 전체 진단 | 1 | 0 |
| 동일 환경 셰이더 전체 진단 | 1 | 0 |
| 총 기록(이질 분모) | 84 | 5440 |

FAIL 0, 전체 판정 PARTIAL. 82개는 126 적용 면에 대응; 전체 방향/색상 집계는 해당 제한 진단에만 PASS. 기존 정확성 및 렌더 지원 HOLD 임의 해제 없음. 환경이 다르고 잠금 근거가 동일하면 HOLD; 입력/원본/증거 hash 또는 잠금 결과가 달라지면 import 중단. 5524는 연구 완성률 분모가 아니다.

## 실제 원장 검수
transfer ZIP 15316085152, summary ZIP 15315374449 직접 다운로드·CRC·GitHub SHA256 일치. transfer manifest 0833863f6c56df0d02e52862a6ce40041afa487ccafe4415517c1649aa02ebe9, DB hash 및 증거 파일 4개 hash/크기, SQLite 직접 열기 integrity ok/FK 0, scope 5524/기록 256(PASS 82 HOLD 174)/cursor 256 확인. consumer 최종 summary 내부 SHA256 52c8cf17f3d9c350d624dfd1e36355c0c21ee8188e2458f675eabd9a8f400ce0, 로그 수치와 일치. 최종 DB 논리 digest 67dc3f126a488e92bb2254c232a434b6e3dba1c775cc6d3c7b09510f822ea290는 CI에서 산출, 최종 DB 실물 자체를 로컬 검사한 것은 아님. 30일 전송물, 권리 UNKNOWN.

## 관문
P02/P03 실제 P04 부분 writer 및 별도 Job 복원 근거 PASS_BOUNDED 추가, 전체 운영 승인과 275배치 범위 writer 검증 미완료로 PARTIAL 유지. P04 PARTIAL, P05/P06 미착수, 11-B BLOCKED. 운영 DB/엔진·main 변경 없음. 다음 P04 지원 범위와 종료 관문 재심사, 미지원/정확성 의무 정리 및 P02/P03/P05/P06 별도 검증.

[기계 판독 증거](PREFLIGHT_P04_REAL_WRITER_REVIEW.json).
