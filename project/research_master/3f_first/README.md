# 3-F 1차 — 연구값·조건·출처 구조화
기준: 3-E 19차 cf08b63479638631495debe07ca4e27ee4e20dcc, 고정 연구 원본 176f7f34de2336eb7984c4734e97b6eb156c19f4.
- 3-D 15차 본체 SHA256 56e69513eb7d9d8cd4d05861789a6f0adaca8668ce500861179acd24e6c97ced. 16~32차 17개 delta의 SHA256, 전체 대기열 분할, 원문 해시, 적용 후 대표 주소를 검증 후 논리 복원. 32차 원래 바이트 SHA와 달라 바이트 동일 복원으로 주장하지 않음.
- 복원본: 3,651,774 주소, 2,366,881 대표 관계, 11개 기존 보류, 163,773 3-I 보류(분모 외). integrity_check ok, FK 0. 복원본 SHA256 932e3f6821984ba676c3f7d280fa0caf53033f3854e45ea023a0266e27475261.
- 별도 보관함 복원 본체 MC_3D_Restored_32_Logical.sqlite.zst, libfile_490a83c04984819195b744c6040cb3eb, 압축 SHA256 91d8158f907924bb112a0a1bb33068a07cdeb86b61ae7effb114192e668eb304.
- 3-F 별도 SQLite: root 전체 대표 관계, source 고정 경로/blob, payload 기존 3C/3D 조건·값 원문 JSON 및 증거, selected 대표 payload, research_value 열람 뷰, unstructured_root 미구조화 대기열, source_citation 3E 출처 수준 인용. 1,516,899/2,366,881 = 64.0885%; 주소 커버리지 2,780,466/3,651,774. 849,971 관계는 기존 복원본에 원문 payload가 없음, 11개는 기존 3D 보류. 출처 2,911개 sid/path/blob 일치. 3-E 기존 2,002쌍, 2,250회 인용 유지.
- payload 우선순위는 3D literal review > 3D residual > 3D component > 3C prior group. 기존 내용 자체는 모두 보존하며 동일 우선순위 다중 후보는 선택하지 않음. condition_json은 원본 검증 계약의 scope 튜플이며 모든 개별 조건 이름/단위의 추가 의미 해석을 완료한 것은 아님. 출처 수준 인용은 값 단위 직접 근거로 과장하지 않음.
- 3-F 다음 회차: 기존 연구 원본/중간 통합 DB의 보존된 값과 주소·해시 대조를 통해 849,971 관계의 원문 복구. 새 연구 추출, 이미지 재분석, 정본/main 변경, 3-I 실행 금지.
- 재현: restore.py BASE_INPUT_DIR RESTORED_SQLITE (15.sqlite 및 deltas/MC_3D_Residual_*_Checkpoint/ 구성). structure.py RESTORED_SQLITE 3E19_CUMULATIVE_SQLITE OUTPUT_SQLITE. 출력 파일은 zstd -d로 해제. 기존 증분 및 3E19 보관함 체크포인트는 재복제하지 않음.
