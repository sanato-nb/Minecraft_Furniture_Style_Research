# 3-B 대량 식별 보강 12차

기준 브랜치는 `work/enc-encyclopedia-20261206`, 기준 커밋은 `aa62e2b35b6f30020bdd4a3fdbc8d575b7f97614`이다. 10차 백업의 5개 분할 ZIP과 매니페스트 해시를 확인해 복원하고, 기준 커밋의 11차 코드로 DB를 재현했다. 11차 재현에는 SQLite **3.46.1**이 필요했다. 3.55.0에서 같은 코드로 생성한 파일은 크기와 신규 주소 수가 같았으나 SHA-256이 달랐다. 3.46.1의 출력은 11차 매니페스트와 일치했다.

12차는 보존 중인 원장의 경로·Git blob·버전 및 모델·상태·선택지·요소·면 식별자를 대조했다. 입력 형식은 JSON, JSONL, CSV, TSV, gzip/XZ 압축 원장 및 기존 연구 SQLite를 포함한다. 부분 원장과 전체 원장은 각각의 위치를 유지하며, 함께 보관된 근거로 그 위치의 정체만 연결한다. 정적 결과와 과거 엔진 실행 기록의 범위는 기존 연구 문서의 범위를 따른다. 새 게임 실행, 렌더링 및 원본 연구값 추가 추출은 포함하지 않았다.

## 재현과 검증

Python 3.11 이상, JSON 및 dbstat를 지원하는 SQLite, zstd CLI를 사용한다. 12차 파일 SHA-256의 바이트 단위 재현에 사용한 SQLite는 **3.55.0**이다.

```bash
python organize_3b_bulk12.py /private/bulk11.sqlite /private/bulk12-work /private/bulk12-output
python verify_3b_bulk12.py /private/bulk11.sqlite /private/bulk12-output
python backup_3b_bulk12.py pack /private/bulk12-output/minecraft_research_master.sqlite /private/bulk12-parts
```

11차 기준 SHA-256은 `f3e8eb0a90dc54b7c23dbe06273e8d49e50b5b2343ef478534793c70a9ede2e9`이다. 작업 폴더의 체크포인트는 원장 단위로 기록된다. 재현을 처음부터 검증할 때는 새 작업 폴더와 새 출력 폴더를 사용한다.

분할 파일과 `manifest.json`을 같은 폴더에 둔 뒤 복원한다.

```bash
cd /private/bulk12-parts
sha256sum -c SHA256SUMS.txt
python /path/to/backup_3b_bulk12.py restore . /private/bulk12-restored.sqlite
```

저장소에는 재현 도구와 감사 요약을 포함한다. 원장별 집계, 잔여 CSV, DB 및 백업 분할본은 비공개 저장본에 있다.
