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

RW 목록은 검색의 출발점이다. 좀보이드 가구 레코드와 타일 레코드의 결과, 연결 유형, 근거, 사실 상태를 대조한다. 이미지 레코드의 `local_asset`과 `x/y/width/height`는 로컬 도감 그림의 위치다. 마크 사례는 적용 모델, 부품별 좌표, 면 UV, 텍스처 연결, 연구 이미지 참조를 반환한다. 원본 이미지가 연결되어 있다는 사실과 실제 화소를 열어 확인했다는 사실을 구분한다. 5-G의 통합 규칙과 한계를 읽은 뒤 5A의 유형과 사례, 5B의 부품·조립, 5C의 재질·텍스처, 5D의 형상·치수, 5E의 UV, 5F의 상태·회전에서 관련 행을 조회한다.

## 가구별 필수 절차

1. **좀보이드 원본 대조.** 타일과 가구 양쪽에서 실제 레코드를 조회한다. 가구 키, 타일 키, 관측 방향, 출처 및 근거 ID를 기록한다. 직접 연결, 그룹 후보, 보류 및 충돌 상태를 구별한다. 방향이나 부품을 식별할 때는 실제 그림을 확인한다.
2. **마크 유사 사례 검색.** 바닐라와 가구 모드를 모두 검색한다. 각 사례의 리소스 ID, 연구 레코드 ID, 버전, 비교할 부분과 한계를 남긴다. 다른 버전의 사례는 설계 근거로 쓸 수 있으며 목표 버전에서의 동작 증거는 별도로 확보한다.
3. **제작 지식 검토.** 5-G 제작 방법 및 규칙 ID를 선택하고 관련 5A–F 표의 행이나 시각 도감 자료를 조회한다. 부품 연결, 재질, 치수, 텍스처 크기와 실제 픽셀 밀도, UV 방향, 상태 적용을 설계에 연결한다. 직접 일치하는 재질이나 구조가 없다면 대체 근거의 범위와 적합성을 기록한다.
4. **독자적 설계 명세.** 두 백과에서 확인한 공통점과 차이를 근거로 외곽 치수, 부품·방향·기준점, 재질별 픽셀 밀도, 면별 UV와 텍스처 계획을 적는다. 원본 게임 모델과 텍스처를 복제하지 않는다. 관찰·정적 계산·인게임 검증·추론을 구분한다.
5. **기존 모델 판단.** 기존 제작본의 경로 또는 버전과 비교해 유지할 부품과 바꿀 부품을 각각 기록한다. 변경 근거와 예상 결과를 각 결정에 연결한다. 이전 제작본이 없으면 해당 상태를 기록한다. 필수 근거에 접근할 수 없거나 적합한 근거가 부족하면 `blocked`로 기록하고 제작을 시작하지 않는다.
6. **MCP 제작 및 정적 검수.** `ready`인 명세에 따라 Blockbench MCP로 제작한다. 편집본, Java JSON, PNG, 비교 이미지와 입력 버전을 연결한다. Java JSON 파싱, 텍스처 키·경로·파일 연결을 확인한다. 제작 결과가 명세에서 달라지면 이유와 새 근거를 같은 기록에 남긴다.
7. **묶음 인게임 검수.** 합의한 모델 제작 묶음이 완료되면 GitHub의 제작 커밋을 고정한다. Instant가 [촬영 도구](../ingame_capture/README.md)의 촬영 요청 이슈를 생성한다. 해당 이슈로 가구 전용 GitHub Actions가 Minecraft Java 1.21.11에서 촬영한다. Instant가 결과 댓글과 manifest를 열어 F2 원본·비교 이미지로 검수하고 결과 이슈에 `pass`, `fix`, `hold`를 기록한다. Codex가 결과를 읽고 필요한 모델만 수정한다. SHA, run ID, attempt, 요청/결과 이슈를 가구 기록에 연결한다. 충돌·착석·조명 동작은 사진으로 확정하지 않는다. 기존 자동 연구 하네스는 재활성화하지 않는다.

## 기록 및 작업 시작 조건

가구마다 [설계 기록 양식](design_record.template.json)을 복사해 작업 기록에 보존한다. 조회 날짜와 버전, 실제 읽은 레코드·근거, 적용 규칙, 설계 반영과 유지·변경 결정을 채운다. 과거 모델을 뒤늦게 조회한 근거는 당시 제작 근거와 분리한다.

`ready`로 전환하기 전에 좀보이드의 두 레코드, 마크의 두 비교군, 적용 규칙과 사용한 연구 행, 두 백과를 반영한 결정이 기록되어 있는지 점검한다. 특정 방향·재질·부품이 핵심인데 이를 뒷받침할 자료가 없으면 `blocked`에 해결에 필요한 자료를 적는다. 정적 검수와 인게임 검수는 별도 상태로 기록한다.
