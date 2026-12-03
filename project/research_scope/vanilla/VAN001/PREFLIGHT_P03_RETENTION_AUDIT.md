# VAN-001 P03-G — 복구 위치·장기 보존 정책 검수

판정 **HOLD_RIGHTS_AND_DESTINATION**, P03 전체 PARTIAL. 기존 GitHub 공개, Actions 30일 임시 전달, Drive 전용 위치 세 검색 결과 없음(다른 이름의 위치 배제 불가). 승인된 목적지·권리 미확인. 공유/권한 변경 및 외부 이전 없음.

## 실물 백업

| artifact | 결과 단위 | checkpoint | 근거 UNKNOWN | 테이블 |
|---|---:|---:|---:|---:|
| 15353900699 producer | 16 | 1 | 6 | 51 |
| 15353990717 consumer | 64 | 4 | 9 | 51 |
| 15355655813 policy | 64 | 4 | 9 | 51 |
| 15347491158 render | 128 | 8 | 15 | 51 |
| 합계(중복 포함) | 272 | 17 | 39 | 204 |

기존 ZIP 4개 임시 디렉터리 복구 검사: ZIP/API SHA256, CRC, 안전 member, DB SHA256, schema, 논리 테이블, FK 0, evidence DB/manifest/실물 해시·크기, checkpoint 연속 cursor/hash, 결과 수 및 policy events hash 일치. 권리 UNKNOWN 39 occurrence 및 release_provenance 0. 법적 권리 부재 확정 아님. 장기 저장소 복구 시험은 미수행.

## 선행 입력 만료

| artifact | UTC 만료 |
|---:|---|
| 15316433049 | 2026-12-29T15:14:46Z |
| 15317140097 | 2026-12-29T15:14:59Z |
| 15316357180 | 2026-12-29T15:15:38Z |
| 15317130461 | 2026-12-29T15:16:31Z |
| 15317088349 | 2026-12-29T15:30:31Z |

5개 선행 입력 API metadata만 확인. 가장 이른 만료 한국시간 2026-12-30 00:14:46. 현재 고정 artifact 다운로드 의존성 위험. 승인된 백업에는 선행 원장과 DB/근거/manifest 포함 필요.

## 검수기

`scripts/vanilla_presurvey/van001_retention_audit.py` Git blob 128b9db7e6089fd2551430341c609e4677304a38, 동일 코드 실제 로컬 시험 4/4 및 합성 control 17/17. 권리/출처 승인과 위치·접근·보존·복구 조건 누락 HOLD, 모두 충족 가상 경우에도 별도 심사 후보, 전송 승인 false. 실제 업로드/운영 runner 연결 없음. 신규 ZIP/DB/원본 공개 없음.

## 종료 판단

P03 A~F 제한 통과, G HOLD, H 미실행. 필수 관문 3/6, 11-B BLOCKED. 장기 보존 위치 지정과 권리 승인 근거, 실제 목적지 복구 검증 필요. P05/P06 별도 미실행. 고유 시험 범위 12배치·1024단위 불변.

[기계 판독 근거](PREFLIGHT_P03_RETENTION_AUDIT.json).
