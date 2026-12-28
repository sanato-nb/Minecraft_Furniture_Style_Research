# 백과사전 근거를 사용하는 가구 제작 지침

## 로컬 자료와 조회

프로젝트 작업 폴더의 `encyclopedia_data/`에 압축을 푼 백과 폴더를 그대로 둔다.

- `encyclopedia_data/PZ_Encyclopedia_V3_1_UX5/`의 `data/encyclopedia.sqlite`와 `assets/`
- `encyclopedia_data/Minecraft_Encyclopedia_R10_4J_5G_UX5/`의 R10·10D SQLite, `visual/`, `5g/`

SQLite와 이미지 디렉터리를 함께 보존한다. GitHub에는 조회 도구와 허용된 근거 식별자만 게시한다. 원본 DB·이미지 묶음과 개인 경로는 로컬에 보관한다.

`encyclopedia_lookup.py`는 Python 3.11 이상과 표준 라이브러리를 사용한다. DB는 읽기 전용으로 열고 5A–G 모듈의 SQLite는 메모리에서 조회한다. 먼저 `--mc`와 `--pz` 또는 환경 변수 `MC_FURNITURE_ENC_ROOT`와 `PZ_FURNITURE_ENC_ROOT`를 확인한다. 경로가 지정되지 않으면 작업 폴더의 `encyclopedia_data/`, 그다음 Downloads를 확인한다. `--workspace`는 작업 폴더와 RW 레지스트리의 기본 위치를 지정한다.

아래의 `LOOKUP`을 이 디렉터리의 `encyclopedia_lookup.py` 경로로 바꿔 실행한다. JSON을 저장할 때는 하위 명령 앞에 `--out <경로>`를 추가한다.

```text
python LOOKUP health
python LOOKUP knowledge
python LOOKUP knowledge geometry uv states chair-stool leg-joint
python LOOKUP --out <로컬-출력-경로> pz-batch RW-037 RW-157 RW-289
python LOOKUP pz-rw RW-144
python LOOKUP pz-entry tile furniture_seating_indoor_01/57
python LOOKUP mc-search chair
python LOOKUP mc-search 의자
python LOOKUP mc-resource minecraft:oak_stairs
python LOOKUP mc-case S01
python LOOKUP mc-record 07c:material:S01
python LOOKUP guide M01-01
python LOOKUP module 5B method_pattern --where method_id M01-01
python LOOKUP module 5C face_evidence --where element_id S01/0/0/0
python LOOKUP module 5D sample --where case_id S01
python LOOKUP module 5E sample_face --where case_id S01
python LOOKUP module 5F sample_application --where case_id S01
```

RW 목록은 검색의 출발점이다. `pz-batch`에서 가구·타일 키, 연결 유형, 사실 상태, 도감 이미지 위치를 한 번에 얻는다. 미해결 키는 빈 결과나 `unknown_rw_ids`로 표시된다. 필요한 레코드만 `pz-rw`나 `pz-entry`로 펼쳐 출처와 실제 그림을 확인한다. 로컬 절대 경로가 포함될 수 있는 조회 결과는 작업 폴더에 보관한다. 이미지가 연결되어 있다는 사실과 화소를 직접 확인했다는 사실을 구분한다.

## 제작 지식 캐시

[제작 지식 캐시](knowledge_cache.json)는 원본 SQLite와 별도로 관리한다. 공통 규칙은 한 번 정리하고 유형·재질·부품 항목은 새 요구가 생길 때 보완한다. 각 항목의 적용 방법과 한계, 원본 판본, 규칙·사례·바닐라 기록 ID를 함께 사용한다. `knowledge`는 DB를 열지 않고 선택한 항목과 연결된 근거만 출력한다.

설계에 판단 근거가 부족하거나 원본 버전이 바뀌면 관련 행만 다시 연다. 참고 분야는 바닐라·모드 모델 및 구조, 재질과 텍스처, 면 UV, 유형·부품별 제작 방법, 회전·블록 상태다. 5-G 방법에서 출발해 필요에 따라 5A의 유형, 5B의 부품 결합, 5C의 재질, 5D의 형상, 5E의 면 UV, 5F의 상태 적용을 자세히 확인한다. 적용 판단이 같으면 기존 캐시를 재사용한다.

## 제작 흐름

1. **좀보이드에서 표현할 특징 결정.** 대상 묶음의 가구·타일을 조회한다. 새 대상의 실루엣, 비율, 접합, 재질을 살피고 직접 연결, 그룹 후보, 불확실한 방향을 구분한다.
2. **마크에서 구현 방식 선택.** 공통·유형·재질·부품 캐시에서 필요한 항목을 고르고, 중요한 판단을 해결하지 못한 부분만 상세 조회한다. 바닐라의 판재 두께와 모드의 접합처럼 부위별 비교군을 고른다.
3. **독자적인 설계 초안.** 형상·부품·치수·재질·텍스처·면 UV와 방향·상태가 필요한 범위를 적는다. 새 유형은 기존 모델을 열기 전에 정면·옆면·사선의 볼륨을 함께 잡는다. 사용자 지시, 원본 관찰, 마크 참고, 설계 선택을 구분한다.
4. **기존 모델과 비교.** 초안과 대조해 유지·재사용·수정할 부분을 정한다. 같은 계열은 검증된 공통 구조를 재사용하며 개별 타일의 차이를 기록한다. 국소 수정은 기존 설계 기록을 연결하고 영향받는 결정만 다시 검토한다. 필수 근거가 부족하면 `blocked`로 기록한다.
5. **Blockbench MCP 제작.** `ready`인 명세로 편집본·Java JSON·PNG를 만든다. 기존 게임 모델이나 텍스처를 그대로 복제하지 않는다.
6. **정적 검수.** 정면·옆면·사선에서 설계와 비교하고 치수, 접합, 면별 UV, Java JSON의 텍스처 경로와 회전·상태를 확인한다.
7. **묶음 인게임 검수.** 합의한 묶음이 끝나면 고정 제작 커밋을 Instant에 넘긴다. Instant가 [촬영 도구](../ingame_capture/README.md)의 요청 이슈를 만들고, GitHub Actions의 F2 원본과 manifest로 `pass`, `fix`, `hold`를 등록한다. SHA, run ID, attempt 및 요청·결과 이슈를 연결한다. 기존 자동 연구 하네스는 그대로 둔다.
8. **수정과 지식 갱신.** 문제를 확인한 모델만 수정한다. 다른 가구에 재사용할 발견은 검증 범위와 근거를 붙이고 캐시 개정 번호를 올린다. 정적 검수, 인게임 시각 검수, 상호작용 검수를 구분한다. 단일 가구의 수정 내용은 설계 기록에 둔다.

## 기록 및 작업 시작 조건

가구마다 [설계 기록 양식](design_record.template.json)의 필요한 항목을 채운다. 공통 근거는 묶음의 캐시 항목 ID와 개정 번호로 연결하고, 가구에는 그 근거가 바꾼 설계 결정을 남긴다. 자세한 원본 조회는 실제로 필요했던 항목만 적는다. 과거 모델을 뒤늦게 조회한 근거는 당시 제작 근거와 분리한다.

`ready`는 필수 설계 결정에 출처가 연결됐을 때 사용한다. 적용 범위에 해당하는 캐시 근거로도 충족할 수 있다. 특정 방향·재질·부품이 핵심인데 이를 뒷받침할 자료가 없으면 `blocked`에 해결에 필요한 자료를 적는다.

사용자 평가와 검수 상태를 별도로 보존한다. RW-037·157의 플라스틱 의자 85점 버전은 계열의 시각 품질 기준이다. 이후 제작에서는 기준 버전과 개별 가구의 원본 특징을 함께 비교한다. 기존 27종은 개선할 항목이 확인될 때 수정 여부를 정한다.
