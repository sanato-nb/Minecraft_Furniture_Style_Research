# 3-B 대량 식별 보강 11차 — 부분 원격 백업 체크포인트

- 기준 GitHub: `d45f356cc0e21318d14df918f2b5244712c9edf3`
- 기준 SQLite SHA-256: `8cfc5b54581c32dea19fa6aa1c6e36cd9bb59bccdac0e0cc3ba7ed25038ffa15`
- 결과 SQLite SHA-256: `f3e8eb0a90dc54b7c23dbe06273e8d49e50b5b2343ef478534793c70a9ede2e9`
- 전체 3,815,547곳, 이전 3,201,142곳, 신규 25,864곳, 누적 3,227,006곳, 잔여 588,541곳.
- B 직접 JSON 증거 19,378곳은 고정 원본 경로/SHA 및 B 최종 캐시의 전체 기록 내용 일치로 식별했다. 이는 보존 연구 기록의 동일성 확인이지 새로운 원본 게임 파일 읽기 또는 독립 재측정이 아니다.
- G 면 텍스처 연결 6,486곳은 기존 B 유효 요소와 C 면 텍스처 경로 및 슬롯 연결 근거를 대조했다.
- 13개 원장 33,394곳 검토, 7,530곳 미식별 유지. 22개 근거 원장 Git blob 재해시. 주소 중복/기존 식별 주소 겹침 0건.
- 기존 스키마 227개 및 비스키마 페이지 762,191개 보존, 신규 3개 테이블 무결성과 외래 키 검사 정상. 전체 DB 무결성 검사 실행 제한으로 중단, 전체 기존 테이블 행 비교 및 전체 외래 키 검사는 미완료.
- 5개 분할 ZIP 재조립 및 압축 해제 스트림의 DB SHA-256 검증 완료. Drive 01·02·05번 해시 및 비공개 상태 확인. 03·04번은 두 비공개 폴더에서 업로드 거부되어 로컬에만 존재한다. 원격 백업은 불완전하며 재개 기준을 11차로 확정하기 전에 누락 파일을 확보해야 한다.
- 원본 연구값 신규 추출, 게임 실행, 공식 백과사전 수정, main 병합 없음.

## 재현
10차 DB를 복원하여 작업 폴더에 `baseline.sqlite`로 두고, Python 3.11 이상과 SQLite JSON/dbstat를 사용할 수 있는 환경에서 실행한다.

```
python organize_3b_bulk11.py /path/to/work
python verify_3b_bulk11.py /path/to/work addresses
python verify_preservation_pages.py /path/to/work
```

`manifest.json`과 5개 ZIP을 같은 폴더에 두고 `python restore.py /path/to/folder`로 복원한다(zstd 필요). DB 재조립 시 새 출력 파일이 존재하지 않아야 한다.

Drive (3개 분할 ZIP만 원격 확인): https://drive.google.com/drive/folders/11bXzS9we3nKqxVM8ShvQFiRRABeR_DPx
