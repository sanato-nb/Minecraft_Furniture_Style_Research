# MC-ENC-06B — 승인된 바닐라 핵심 연구 실제 이관 완료

2026-12-07. 배치 MC-ENC-06A-VANILLA-PRIMARY-r1, 개정판 MC-ENC-06B-VANILLA-PRIMARY-1. 사용자 승인 [approval.json](approval.json), 정확한 manifest/digest 재생성 성공. 정식 독립 DB의 실제 첫 sealed 배치.

| 종류 | 이관 행수 |
|---|---:|
| application | 19,440 |
| asset | 1,168 |
| exception | 86 |
| face | 23,090 |
| model | 2,390 |
| observation | 150 |
| runtime | 86 |
| state | 9,193 |
| texture | 1,111 |
| 합계 | 56,714 |

33개 원장, 정확 위치 56,027개, 근거 65,220건, 관계 92,989건, 검색 주제 연결 82,416건. 배치 제외/보류 0. 기존 null 70,130개 및 명시 상태 토큰 1,801개 보존. 값 변환은 정수 118,750, 불리언 79,770, 배열 74,898, 실수 2,227건; 임의 미확인 값 채움 없음. 기존 연구의 관측 및 계산 결과만 이관. 인게임/시각 연구 신규 수행 없음.

## 저장 및 검증

- 원본 SQLite 153,042,944 bytes; git 단일 파일 제한으로 무손실 XZ 보관: `data/minecraft_encyclopedia.sqlite.xz` (9,083,288 bytes). 압축 해제 시 실제 목적지 파일명 `minecraft_encyclopedia.sqlite`, 원본 SHA256 `cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db`. 압축 SHA256 `1623d2475fc90a34af7ad0be083cc8aef3fdfa8f176815d512f72c51422b4ab2`, 원격 blob `8b92737040b64893e512bddb2af49edac7ce0fd2`. 05의 빈 구조 DB는 `data/minecraft_encyclopedia.structure.sqlite`로 이름만 변경, blob 동일.
- 읽기 전용 복원·해시 동일·무결성 OK/FK0, 배치 봉인, draft 비표시, sealed 변경 거부, 정확 원장 연결, 재실행 중복 0. 실제 파일 조회: oak_slab.json 모델+블록상태, oak_planks.png 텍스처; 압축본 조회 결과 동일. E02 회귀 Actions 47829608383 success.
- 첫 실행 47828809141: 파일 크기 제한. 두 번째 47829084157: 물리 최적화 후 여전히 크기 제한. 세 번째 47829608365: 임시 SQLite 이관 성공, 파일명 조회의 결과 1건 고정 가정 오류로 발행 차단. 모델·블록상태 구분으로 수정. 최종 [47829862666](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47829862666) 성공, 실제 저장 커밋 a9f74720d811cdc9c831f3b3aa834905a09f9a32. 일회성 발행 workflow 제거.
- 기존 역사 DB blob c6d014bc13e50f9836f8910acb1eb3ca80095aad, 연구 원본/STATUS/main 불변. 원본 PNG/JSON/JAR, 비공개, PZ, 신규 생산 미포함.
- [실제 실행 영수증](execution.json). 자료형 변환 및 출처·관계 대조는 실제 수행. 모든 원 연구 측정의 새로운 독립 검증이나 전체 지식 확보율을 의미하지 않음.

## 읽기

```sh
python project/encyclopedia/v2/db/mc_encyclopedia.py index
python project/encyclopedia/v2/db/mc_encyclopedia.py lookup oak_slab.json
python project/encyclopedia/v2/db/mc_encyclopedia.py lookup oak_planks.png
```

기본 reader는 압축 정본을 자동 임시 복원 후 읽기 전용으로 조회. 직접 SQLite 사용 시 XZ를 해제한다.

## 다음

06B 승인 배치 완료, **06 전체 PARTIAL**. 다음 06C: 남은 1-1 최신 단계별 연구 측정 및 1-2 보조 요소·UV 화소·규칙 선언 상세 등 기존 원장, 정확한 중복·누락·권리 범위 대조 및 다음 배치 승인 준비. 이후 07 가구 모드 지식 이관, 08 종합 지식, 09 시각 자료. 신규 연구·생산 및 main 병합 금지.
