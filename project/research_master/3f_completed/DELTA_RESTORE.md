# 용량 절약형 3-F 종료 체크포인트
보관함 저장 공간 제한 때문에 7차의 동일 데이터 본체를 다시 저장하지 않는다. 이 ZIP은 7차 기준 DB + 종료 뷰의 재현 가능한 증분으로, 종료 DB의 전체 데이터를 복원할 수 있다. 기존 데이터 물리 테이블은 전혀 수정되지 않았다.

필수 선행 파일:
- MC_3F_Seventh_Checkpoint.zip
- Library ID libfile_e88ac978ffe08191ae22ad82c1cd9fb9
- ZIP SHA256 c7f89fc0cdf85225c92e94464cb6e47edd707b0b95adee74ef537a4d63616c6f
- 내부 MC_3F_Structured_Seventh.sqlite의 SHA256 09803299db597a47c5f8b6d0d3bad0f550a05435ff6c9f6f1302cb49189b3184

복원 순서 (Python 3 및 zstd):
1. 7차 ZIP과 이 종료 증분 ZIP을 같은 작업폴더에 해제.
2. zstd -d MC_3F_Structured_Seventh.sqlite.zst
3. python build.py MC_3F_Structured_Seventh.sqlite MC_3F_Completed.sqlite
4. python verify.py MC_3F_Completed.sqlite MC_3F_Structured_Seventh.sqlite
5. python topic_seed.py MC_3F_Completed.sqlite

SHA256SUMS.txt는 원래 완성 DB/압축 DB와 나머지 산출물의 전체 기대 해시를 기록한다. 이 증분 ZIP에는 완성 sqlite/zst 파일 자체가 없으며, DELTA_SHA256SUMS.txt는 이 ZIP 내부의 파일만 검증한다. 다른 SQLite 버전에서 복원하면 물리 바이트가 달라질 수 있으므로 독립 검증 스크립트를 실행하고 기존 데이터/뷰가 같은지 확인한다. 원본 7차 패키지를 지우지 말 것.
