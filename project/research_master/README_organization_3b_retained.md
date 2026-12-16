# 3-B Bulk19 재현

Bulk18의 SQLite 3.55.0 기준 DB, 공통 인덱스, 주소별 잔여 CSV를 사용했다. 기준 DB의 SHA-256은 `945e9eae0bd8e1b76d8d5f13a9ec88041e5c836c2cb2ad3d7f450a45e6bb7d8d`다.

## 검증된 증분 적용과 검사

비공개 증분을 푼 뒤 SQLite 3.55.0을 사용하는 Python에서 실행한다. GitHub에 포함된 코드를 사용할 때는 해당 브랜치의 `project/research_master`에서 실행한다.

```sh
sha256sum -c SHA256SUMS.txt
python code/checkpoint_3b_retained.py apply /path/to/bulk18.sqlite . /path/to/bulk19.sqlite
python code/checkpoint_3b_retained.py verify /path/to/bulk18.sqlite . /path/to/bulk19.sqlite
```

`verify`에 `--work`로 검토 인덱스를 제공하면 완료 범주 CSV의 주소와 판정도 검사한다.

## 기존 공통 인덱스에서 근거 재생성

이전 Work의 전체 검토 인덱스가 있으면 작업용 복사본을 사용한다. 휴대용 공통 인덱스만 있으면 사본에 이전 잔여 CSV를 연결한다.

```sh
xz -dc MC_3B_Subject_Index.sqlite.xz > work.sqlite
python seed_3b_retained_review.py bulk18.sqlite work.sqlite bulk18_remaining_addresses.csv.gz
python resolve_3b_retained.py bulk18.sqlite work.sqlite
python checkpoint_3b_retained.py build bulk18.sqlite results bulk19.sqlite --work work.sqlite
python checkpoint_3b_retained.py verify bulk18.sqlite results bulk19.sqlite --work work.sqlite
python audit_3b_incomplete_values.py bulk18.sqlite work.sqlite results
python audit_3b_retained_conflicts.py bulk18.sqlite work.sqlite results
```

원장 단위로 체크포인트를 기록한다. 휴대용 그래프 재생성에는 Bulk18의 비공개 `remaining_addresses.csv.gz`가 필요하다. 개별 보류 주소와 연구값은 비공개 결과에 보존한다.
