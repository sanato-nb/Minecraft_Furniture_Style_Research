# DBD-001 7-H D-R01~03 교정 및 최종 회귀 증거

검증 커밋 7b9ecdd08622dfec21d28c932c07857322ab7223. 고정 범위/계획 불변. 기존 자료와 운영 DB 미변경.

| 구분 | 실제 Actions | PASS | PARTIAL | HOLD | FAIL |
|---|---|---:|---:|---:|---:|
| 교정 전 음성 재현 | [#46209650730](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46209650730) | 7 | 6 | 0 | 3 |
| 교정 후 | [#46209735212](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46209735212) | 7 | 9 | 0 | 0 |

## 실제 확인
- D-R01: 잘못된 input SHA의 시도에 기존 latest/assessment/saved PASS 및 export 포함 재현. 교정 후 ValueError 차단 3경로 및 export 제외. 결과/체크포인트 함께 rollback, 별도 임시 복제 DB commit 후 재열기 검증 성공. 실제 운영 writer와 Job 간 재개는 미검증.
- D-R02: 실물 해시가 일치하는 비PNG/크기 불일치/잘린 PNG 및 잘못된 분석 snapshot 입력이 기존 PASS. 교정 후 4개 HOLD, 3개 잘못된 PNG의 확정 export 제외. 제한 RGBA8 fixture decoder의 적용이며 전 형식 및 독립 시각 정확성은 미검증.
- D-R03: 기존 로컬 export를 공개 경계로 사용하면 provenance 부재/실물 누락 허용 및 자유문 sentinel 출력. 기존 로컬 API가 공개 API였다는 의미는 아님. 별도 metadata-only public fixture projection은 명시 allowlist, provenance와 실물 검증, scope/관련 릴리스 권리 및 고정 출력 필드를 사용. 부재/UNKNOWN/실물 누락 0건, 정상 1건, sentinel 미노출. 실제 인증·라이선스 확인·공개 승인·전면 민감정보 검수는 미검증.
- 교정 후 고정 T01~T16 전부 실행, 독립 H audit PASS(실행), 19 입력·14 영역·역사 SQLite 9경로 재대조. 기존 8테이블/신규 43테이블/11인덱스/2뷰/39트리거 유지.

## 종료
기존 9 PARTIAL 유지, 전체 품질 PARTIAL, 설계 승인 WITHHELD, 8단계 미승인. 분리 보고서의 D-R01~03 명시 회귀 경계는 통과했으나 16/16 승인 기준을 완화하지 않는다. 설계 전용 승인 기준을 채택할지 사용자의 명시 결정이 필요. 기존 계약의 범위 밖 운영/본 연구 검증을 임의 착수하지 않는다. 기존 시험 실패 기록 및 이전 문서 모두 보존. 실제 로그 및 artifact 등록 확인, ZIP 내부 직접 재검사 없음.

[전후 기계 판독 증거](H_DR_CORRECTION_EVIDENCE.json).
