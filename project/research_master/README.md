# 연구 통합 DB — 1차 적재기

공식 백과사전과 독립된 단일 SQLite. 원본 2,911파일 인벤토리를 고정한다. 모드 우선 적재, 원본 바이트·행·조건 보존, 실패 위치 별도 기록. 정형 자료의 실제 값은 source_record에서 조회하고 source_body에서 원본 바이트를 복원한다. 이미지 원본은 경로/해시 참조만 유지한다. 문서는 본문 보존과 지식 추출을 구분한다. 기존 검증 산출물은 prior_evidence로 별도 보존하며 의미 통합·정본 조회/이관은 하지 않는다.

저장소 루트에서 Python 3.12:

```sh
python project/research_master/build.py --out /tmp/minecraft_research_master.sqlite --audit /tmp/research_master_audit.json
```

SQLite integrity 및 외래키 검사와 실제 파일별 적재 결과를 보고한다. 원본값 전수 재대조 및 의미 검증은 후속 단계. 공개 저장소에는 데이터베이스 원본 재배포 대신 적재 코드와 감사 결과만 게시한다. 기존 DB를 덮어쓰지 않는다.
