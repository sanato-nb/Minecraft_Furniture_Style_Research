# F01-R08 — 실제 정본 이관 완료

**PASS (명시 승인된 배치의 실제 이관 범위).** 사용자 승인 F01-R08-USER-APPROVAL-20261207 / 제안 F01-R08-DERIVED-01-r1 / 후보 blob f1c79c6ca902bd51007f5a56b7cd7f272d6f6090.

- 실행: d327673b9f8226e0e29529b4d0c5ac4eb14d1d74 / [Actions 47783258788](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47783258788) / job 146507108556 / success. 실제 게시 커밋 4c7e1be371800ce701e13dcd453982d934679fb2.
- 새 sealed revision F01-R08-DERIVED-01-1, parent E05-FURNITURE-01-DICTIONARY-1. 동일 SQLite 스키마 유지. 원격 DB blob c6d014bc13e50f9836f8910acb1eb3ca80095aad; SHA256 13afdf184d019706046321b645e68ada579ab3c6470582369fd10da09a80d97b.
- 후보 42/42 포함, 0 보류. 신규 종합 39개, 기존 두 종합 지식에 확장 후보 3개. 신규 근거 주장 84개(보고 근거 42, 제작 종합 42), 배치 권리 기록 1개. 124개 신규 레코드이며 순수 제작 지식 124개가 아님.
- 현재 개정 286레코드 / 3346슬롯 (KNOWN 2258 / UNKNOWN 1088) / 24페이지 / 94주장. 기존 162레코드, 역사 개정과 기존 15페이지 유지. 기존 UNKNOWN 594개는 역사 개정 보존; 일부 새 개정 확장 슬롯은 근거/조건이 추가됨. 별도 단계별 UNKNOWN 125개(키 문자열 124개)는 null 및 상태/재개 조건으로 보존. 새 개정의 1088 UNKNOWN 슬롯과 단계별 키는 다른 분모.
- 실제 49개 고정 참조 확인(실패 0); 원문 재측정이나 독립 품질 감사 아님. 실제 scratch 롤백, 멱등, 과거 개정 무변경, 무결성, FK 0, 백업·복구, 현재/과거 reader, 미확인 조건 보존 통과.
- 1차 SQL 컬럼명 오류 / 2차 B03 참조 누락은 attempt_01.json 및 attempt_02.json으로 보존. 최종 실행에서 기존 schema 수정 없이 해결. 두 실패는 정본 변경 없음.
- 열람: data/views/CURRENT.md, r08_index.md/json, r08_dictionary.md/json. 기존 dictionary.md/json은 E05 역사 열람본으로 유지. 현재 전체 24페이지는 기존 reader로 조회 가능. R07 별칭 색인 및 직접/보조 연결은 별도 파생 후보 문서이며 typed_link 88개는 기존대로. 신규 관계의 일부는 knowledge field refs 및 page mapping에 저장; 별칭 검색기의 정확도 개선을 주장하지 않음.
- 게시 변경 파일: project/encyclopedia/v2/data/encyclopedia.sqlite, project/encyclopedia/v2/data/views/CURRENT.md, project/encyclopedia/v2/data/views/r08_dictionary.json, project/encyclopedia/v2/data/views/r08_dictionary.md, project/encyclopedia/v2/data/views/r08_index.json, project/encyclopedia/v2/data/views/r08_index.md, project/encyclopedia/v2/results/F01/R08/execution.json, project/encyclopedia/v2/results/F01/R08/summary.md. 일회성 쓰기 workflow 제거(실행 커밋과 로그 이력 보존), scoped importer와 승인 및 영수증 유지.
- F01-R01~R08 보완 단계 작성/이관 범위 8/8. 공식 F01 PARTIAL 및 core 24/29 유지; 실제 C05 질문 재평가 및 F03/04 후속 필요. 전체 지식 확보율 UNKNOWN. 신규 모델·원본/비공개 자료·main 병합 없음.
