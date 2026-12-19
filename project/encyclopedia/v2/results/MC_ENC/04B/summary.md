# MC-ENC-04B — 기존 연구 주요 원장·압축 DB 실제 열람

2026-12-07 · 04-A 목록화 계승. 04 단계의 주요 이관 출처/키 연결 기준 확정. 실제 새 정본 이관 0건. 전수 이관이나 전체 지식 완성으로 간주하지 않는다.

## 실제 읽기 실행

- [첫 시도](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47820360206) heredoc 들여쓰기 오류로 실패; 분석 전 중단. 수정 후 [성공 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47820481592), [추가 원장 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47820798341) 성공. 일회성 읽기 workflow 제거. 원본 연구 파일 및 정본 변경 없음. 별도 연구 하네스 개발 아님.
- 압축 SQLite 3개 실제 xz 해제·읽기 전용 열람, 3/3 integrity ok, FK 위반 0. 테이블/뷰별 행수, 실제 열, PK, 파일/해제 SHA256 저장. 새로운 게임 실행이나 원본 화소 측정 없음.

| 연구 | 실제 확인 |
|---|---|
| 1-1 | 150/150 표본의 기존 측정행 정확 연결. 원래 v4 mirror PNG 측정이며 최신 단계의 추가 근거나 공식 JAR 검증으로 승격 금지. |
| 1-2 | B 상태 2390/2390 경로, 일반 기하 원장 2360행, C 면 23090 고유 키, D 옵션 적용 19440 고유 키, F 모델 및 스타일 각각 2390/2390, 특수 E 원장·후속 86행씩. Heavy core 6면 정정 우선. |
| 1-3 | 모델 16579(고정 16572+보조 7), 기하 16572, 원형 요소 1911/면 9760, 적용면 view 592312, 상태 1158, 규칙/선택 각 78456, 텍스처 2256. 인계 2256/2256 정확 일치. |
| 1-4 | 실제 DB 2256 텍스처, 2171 UV 집계, 1610 비교면, 4113 선행 면, 217 atlas 관측. 별도 region/frame 29957/29957 고유 키, 미등록 texture ID 0; PNG 측정 원장 2001행, 예외 및 보완 각각 1306행. 역사 지원 면 585969/592312, 미지원 6343 유지; 이번에 면별 지원 수 재계산한 것은 아님. |
| 1-5 | 62 사례, 74 적용, 390 요소, 1844면, 109 프레임, 21 판정. 사례·판정 CSV 각각 62/62,21/21 연결. 이후 runtime 10개와 표시 77개는 별도 원장. |

## 시험용 백과사전과 비교

현재 R08에는 바닐라 1페이지, 가구 모드 4페이지. 기존 62 사례 가운데 개별 사례 ID 7개(V02,S01,S02,S06,S07,S12,S13) 존재; 나머지 55개는 개별 사례 미등록. 7/62는 사례 ID 표현 범위, 필드·종합 지식 전체 이관율 아님. 17 기존 자산 레코드 중 비교 DB의 경로+digest 정확 일치 17개, 미일치 은 경로/해시 종류·맥락 확인 후 처리. 1-3 DB에는 10 모델/제공자 자산 레코드 정확 일치. 전체 지식 확보율 UNKNOWN.

## 이관 대응

### 1-1
- 장: 04, 06, 08
- 연결 키: texture_id; family; sha256
- 정보: dimensions, alpha, RGB, luminance, saturation, direction, seam and entropy; historical mirror measurement, not official JAR or live game verification
- 확인 범위: 150/150 exact historical metric join

### 1-2
- 장: 02, 05, 06, 08, 10, 11
- 연결 키: B: full_source_path + original git_blob_sha; C: leaf_path + element_index + direction; D: block/source state identity + state_id + rule + choice; F: model_path/source_path
- 정보: source scope, geometry provider, local bounds, faces, declared/implicit UV, state options, style observations, exception/runtime evidence
- 확인 범위: all primary B/C/D/F ledgers opened; B geometry 2360 + E special scope; preserve overlapping exceptions, heavy_core erratum six rows overrides original C interpretation; no additional face credit

### 1-3
- 장: 03, 05, 07, 09, 10, 11
- 연결 키: source.id; model.model_key; element(provider_key,element_index); face(provider_key,element_index,direction); model_slot(model_key,slot); state.id; option(state_id,rule_index,option_index)
- 정보: identity/release, geometry/lineage, elements, face, slot/texture, state/rule/options, sample/part, exception; effective_face_texture is derived view; seven additional providers outside fixed model denominator
- 확인 범위: actual read-only DB open and row counts; texture handoff exact ID/resource/version join 2256/2256

### 1-4
- 장: 03, 04, 06, 07, 10, 11
- 연결 키: texture.id+resource_id+minecraft; UV region(texture_id,uv,frame); effective face(model_key,element_index,direction); comparison_face(case_id,rule_index,option_index,element_index,direction)
- 정보: actual region stats 29957 unique rows, prior face links, UV exceptions and supplemental source support, runtime sprite binding; pixel ledger 2001 rows incl 5 controls; preserve unsupported 6343 from historical exit
- 확인 범위: actual DB open and 2256/2256 texture join; regions opened all 11 parts. Historical 585969 support/592312 faces not newly recalculated; applied face→region row-by-row join remains for import

### 1-5
- 장: 07, 08, 09, 10, 11
- 연결 키: study_case.case_id; application(case_id,rule_index,option_index); element/face add element_index/direction; finding.finding_id; runtime_check.test_id
- 정보: comparison case geometry/face metrics, source roles, classifications, constraints, exceptions; runtime_followup separate later evidence, not DB's earlier unexecuted runtime status
- 확인 범위: actual DB 62/62 case IDs and 21/21 findings join; 10 historical runtime items and 77 display entries pinned separately

상세 실제 행수, 열, PK, 출처 blob, 150개 행 locator는 [readback.json](readback.json). 이관 후보 출처와 실제 이관 승인 구분. 과거 중간 보고서는 역사 보존; 동일 모집단 합산 금지. 비공개 자료·원본 PNG/JSON 본문 재배포 없음.

## 단계 판정

04-A 파일 목록 + 04-B 주요 최종 원장과 DB 연결 기준 완료(범위 한정). 모든 보조 원장 및 실제 전 필드 이관 완료는 아님. 기존 주 자료를 재사용해 05 구조 정비로 진행한다. 실제 06~08 이관에서 원본/등록 모델/상태 구분, 중복/권리/정확한 locator, 1-4 적용면→영역 연결 및 미확인 항목을 처리. 09 실제 이미지 확인. 기존 F단계 공식 상태/STATUS/정본/main 보존.
