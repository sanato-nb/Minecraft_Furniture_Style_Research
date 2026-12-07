# MC-ENC-06A — 바닐라 핵심 원장 이관 후보 실행

2026-12-07. 기존 1-1/1-2 공개 연구 33개 원장의 실제 데이터 행을 임시 SQLite 후보로 구성했다. **정식 DB 이관 0건, 사용자 명시 배치 승인 전.**

| 종류 | 후보 |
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
| 총 | 56,714 |

- 정확 원장 근거 65,220행, 후보 사이의 관계 92,989행, 선택적 연결 실패 0. 임시 DB integrity OK / FK 0.
- 2,360개 일반 모델 기하, 2,390개 F 관찰, 1,111개 PNG 감사, 99개 애니메이션 메타데이터 및 6면 heavy_core 정정은 해당 대상에 묶었으므로 개별 항목 수에 중복 가산하지 않음.
- 모델/상태/블록상태 원본 자산 구분. 9,193 상태는 정적 합성 상태이지 등록된 실제 게임 상태 검증 아님. 원본 JSON/PNG/JAR 바이트 및 비공개 자료 미복제. F 제작 전이 가설 필드 제외. 측정값은 원장 문자열 유지, 빈칸 null. 정확한 자료형 변환/필드 검증은 발행 이관 시 추가. 모든 행의 연구 사실 자체를 새로 검증한 것은 아님.
- 참나무 하단 반 블록 실제 원장 크기 16×8×16, 1요소 6면. 참나무 판자 PNG 16×16, v4 연구의 mean_luma 133.7241, luma_std 24.809, 방향비 3.7203. 원본 게임 실측을 이번에 수행한 것이 아님.
- 첫 [실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47824041542)에서 과거 PNG 원장 헤더 차이 때문에 실패. 열 이름 대응 수정 후 [실제 성공 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/47824191835). 후보 DB는 임시로만 존재했으며 전체 후보 본문을 Git에 업로드하지 않음. 일회성 workflow 제거.

## 이관 승인 범위

[manifest.json](manifest.json) blob `a45167a08f9b639a0844a37402763a40c3438ecb` (33개 파일의 경로·blob·범위 고정). 후보 정렬 digest SHA256 `1617aa8ab433a5c864a68c1b0d19b2ba3c162b221107b927ce0face48aae6198`. 목적지 `project/encyclopedia/v2/data/minecraft_encyclopedia.sqlite`. 기존 공개 보고서 파생 사실/구조값/역사 관측만, 신규 연구·원본 자산·비공개 자료·PZ·제작 시험 미포함. 기존 승인 R08은 이 신규 배치에 적용하지 않음. 명시 승인 후 동일 후보 재생성·digest 확인·정식 저장, 권리 불명 행 제외/보류, 자료형·출처·개정 제약 확인. 이 문서는 승인 자체가 아님.

## 남은 범위

06A는 기본 원장 후보 준비 완료. 06B 실제 이관 미실행. 이후 1-1 최신 단계별 측정, 1-2 보조 요소·UV 화소·규칙 상세 등 남은 원장, 설명·종합지식(08), 이미지(09)를 이어서 처리. 06 전체 완료가 아님. 실제 정식 SQLite와 기존 역사 SQLite bytes 모두 불변. 새 생산 및 main 병합 없음.
