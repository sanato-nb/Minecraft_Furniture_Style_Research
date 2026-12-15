# 3-B 대량 식별 보강 10차

9차 DB를 기준으로 기존 연구 원장의 주소 45,527곳을 추가 식별했다. 집계 단위는 원장 내 필드 주소다.

| 항목 | 9차 | 10차 |
|---|---:|---:|
| 전체 주소 | 3,815,547 | 3,815,547 |
| 식별 완료 | 3,155,615 | 3,201,142 |
| 잔여 | 659,932 | 614,405 |
| 식별률 | 82.70% | 83.90% |

기준 커밋은 `abcd087dc056fcacd02fb3ef6c8da506a946f0dc`다. 9차 입력 SHA-256은 `8d646666a58d69eb11991f60ed6f30ba8e12b2ae6699949d3aa9d0905396650f`다. 10차 출력 SHA-256은 `8cfc5b54581c32dea19fa6aa1c6e36cd9bb59bccdac0e0cc3ba7ed25038ffa15`다.

## 근거와 재현

- B 기하 원장은 모델과 공급자 경로·SHA 및 부모 체인 전체를 대조했다.
- C 텍스처 슬롯은 해당 C 원장 blob을 명시한 D 링크와 모델·슬롯 단위로 대조했다. D의 수량은 해당 C 최종 범위 원장의 해당 모델 행과 확인했다.
- G 모델 수량은 B 기하·요소 원장과 C 범위 원장을 대조했다. G 상태 선택지는 D의 같은 블록 상태, 규칙, 대안, 적용 JSON과 명시 키 여부를 대조했다.
- 대조한 보존 원장 본문은 Git blob SHA-1을 다시 계산하고 SQLite의 기존 행과 비교했다. 근거가 일치하는 9차 잔여 주소만 `org3bp_tabular`에 추가했다. 기존 값, 기록 또는 식별 상태를 재작성하지 않았다.
- 이 감사 범위는 정적 연구 원장이다. 게임 실행과 렌더링 시험은 이번 작업 범위에서 제외했다.

Python 3.11 이상, SQLite의 JSON 및 dbstat, 백업 재현 시 zstd가 필요하다. 9차 백업을 먼저 복원한 뒤 아래 명령을 실행한다.

```sh
python organize_3b_bulk10.py /path/to/bulk9.sqlite /path/to/bulk10.sqlite
python verify_3b_bulk10.py /path/to/bulk9.sqlite /path/to/bulk10.sqlite /path/to/bulk9-remaining.csv
python backup_bulk10.py pack /path/to/bulk10.sqlite /path/to/private-backup
python backup_bulk10.py restore /path/to/private-backup /path/to/restored.sqlite
```

`organize_3b_bulk10_audit.json`에 출처 및 계약별 건수와 SHA를 기록했다. `verify_3b_bulk10_audit.json`에 주소 중복, 기존 SQLite 페이지와 스키마 보존, 전체 DB 무결성 및 외래 키 검사 결과를 기록했다. SQLite와 10차 잔여 원장 CSV는 비공개 Drive 백업에서 관리한다.
