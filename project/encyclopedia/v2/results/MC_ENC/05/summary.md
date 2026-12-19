# MC-ENC-05 — 독립 백과사전 구조 정비

2026-12-07. 구조 준비 완료, 지식 이관 0. 새 DB는 발행 전 준비본이며 기존 시험용 정본은 수정하지 않았다.

- 새 DB: data/minecraft_encyclopedia.sqlite, blob 473df36e82bbdb9e641494dc21d1397a338fd5c3, SHA256 785f046a18012e47314f8e18e5dfaf095bd6c295b73e965e3d85a4d630652b76.
- 역사 DB: data/encyclopedia.sqlite, blob c6d014bc13e50f9836f8910acb1eb3ca80095aad, SHA256 13afdf184d019706046321b645e68ada579ab3c6470582369fd10da09a80d97b (불변). 기존 승인 범위 및 STATUS 유지.
- 12장/95 하위 주제, 기존 36 템플릿, R07에서 선별한 탐색 주제 29/별칭 158. 새 정본 실제 지식 0, 발행 개정 0. 탐색 어휘는 지식 증거가 아니며 PZ 특정 대상 별칭과 혼합 후보 본문 미이관.
- E01 지식/발행 스키마 재사용. 대량 구조값 mc_item(종류+릴리스+정규화 키), 출처 파일 및 별도 locator, evidence, relation, topic, 승인 배치와 seal 제약. 실제 입력 양식/행별 대응·권리/배치 승인 및 기존 데이터 이관 검증은 06/07/08에서 수행. 승인 문자열만으로 실제 사용자 승인을 대신하지 않음. 05 구조 검사 외 전체 규모 성능/모든 import 경로 미검증.
- R08 승인 제안 42개×2 주장 84개에서 원래 주장/파일 pin 일치와 정확 후보 JSON locator 검증. 49개 주장에 84개 locator 발생 위치 차이를 확인하고 역사 조회의 교정된 출처 반환. 기존 sealed DB 직접 수정 없음. 보고서 내부 설명형 locator 및 외부 원문을 이번에 새로 인증한 것은 아님.
- R07 별칭 실제 역사 검색 경로: 거친 판재 direct 4/support 4, 무광 도장 외장 2/3, 녹색 방석 3/4. 역사 전용이고 정식 MC 책에는 대상 종속 정보 미이관. 직접/보조는 관련성이지 해당 재질 제작법의 입증 아님.
- 첫 Actions 47822668645 및 E02 47822668380: E05 고정 시험이 R08 현재판을 잘못 비교하여 7 실패. E04↔E05 비교는 E05 명시, 현재판 hash/count는 R08 영수증 사용. 재실행 [47822922097](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47822922097), [47822922120](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47822922120) 성공, 기존 17 tests OK. 새 DB 무결성/FK 정상, 동일 파일 다른 행 분리, 미승인 행 차단, draft 비표시, sealed fixture 표시 시험 통과. 시험 행은 임시 복사본에만 생성. 실행 영수증 [execution.json](execution.json).

## 읽기

```sh
python project/encyclopedia/v2/db/mc_encyclopedia.py index
python project/encyclopedia/v2/db/mc_encyclopedia.py search '거친 판재'
python project/encyclopedia/v2/db/mc_encyclopedia.py history-search '녹색 방석'
python project/encyclopedia/v2/db/mc_encyclopedia.py history-claim claim-r04-m02-guidance
```

다음 MC-ENC-06: 기존 1-1/1-2 공개 연구의 정확 행/권리/목적지 승인 범위 고정 후 바닐라 실제 이관. 04B 150 측정 및 2390 모델/23090 면/19440 적용 원장 우선. 기존 역사판 유지. 별도 신규 연구·생산 없음.
