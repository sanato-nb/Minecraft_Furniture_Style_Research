# VAN-001 11-A 잔여 렌더와 복구 검수

2026-12-02 KST. 원본·범위·계획·배치 잠금을 유지했다. **11-A 3/6 · P05 5/8 · 11-B BLOCKED · 본 연구 0/275 배치.**

## 정적 첫 프레임 채택

`blast_furnace_on`과 `magma_block` ISO_NE를 변경 없이 유지했다. 두 공식 PNG와 sidecar를 검증해 첫 선언 index 0, progress 0, 원본 사각형 `[0,0,16,16]`을 선택했다. 독립 PyPNG 원본 참조, 기존 geometry·UV·카메라 및 256×256 렌더 비교를 적용했다. 실제 Blender 4.0.2를 승인 OCI에서 실행했다.

| 사례 | 슬롯 ID | 실제 PNG SHA-256 | AWS·Azure 독립 RGBA |
|---|---|---|---|
| blast_furnace_on | e83fe219dc5ad19f610c2861fdf80f0e925dae6430fb64b27a5e0f1b85e950ea | 0b904afcd01fdec062bb5e04bfad28cbc0691b46263e588914510306501ef471 | PASS_EXACT 65,536/65,536 |
| magma_block | d8d22d64ca1192a213d8a31fa0be0d88f20e31b151968d44135abc51e22b041e | 51c216ef4c5cbef6b0dd59d9c535637681152fe140d21813efe4e94b0d1f332b | PASS_EXACT 65,536/65,536 |

두 Job의 프레임별 PNG·RGBA·기대 RGBA 해시 2/2 동일. Job당 내부 93,048픽셀, 전체 131,072픽셀, 내부·경계·알파·깊이 충돌 각각 0. 고정 음성 6종 × 2 모델 × 2 Job = 24/24 차단. 이후 로컬에서 다른 원본 프레임의 실측 RGBA 해시를 이용한 음성 대조까지 두 사례에 적용했다. 기본 준비 경로는 index 0의 정적 첫 선언 프레임만 채택했고, 보간이 선언된 비영 index와 지원 밖 sidecar의 차단을 유지했다. 게임 런타임 보간 및 후보 288건 전수 렌더는 검증 범위 밖이다.

[첫 프레임 Actions](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46682849421) · [AWS 결과 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46682849421/artifacts/15508200409) · [Azure 결과 ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46682849421/artifacts/15507162166)

## 고정 15,284개 전수 비교

| 최초 차단 | 이전 기본 | 기본 해결 | 추가 후보 해결 | 후보 잔여 | 근거 및 판정 |
|---|---:|---:|---:|---:|---|
| INTERPOLATION_UNSUPPORTED | 288 | 288 | 0 | 0 | 이전 읽기 전용 후보의 준비 결과와 신규 기본 결과 15,284/15,284 일치 |
| DEGENERATE_FACE | 21 | 0 | 21 | 0 | 서로 다른 정점이 최대 두 개인 면만 480회 제외. 실제 면적을 가진 평면 유지. 읽기 전용 후보 |
| METADATA_UNSUPPORTED | 214 | 0 | 38 | 176 | `glass.png` 단일 mean sidecar. 원본 mip0 256/256픽셀 및 음성 6/6 검증. strict_cutout 161, dark_cutout 9, alpha_cutoff_bias 6 HOLD |
| ELEMENT_COORDINATES | 75 | 0 | 0 | 75 | 공식 BlockElement 파서는 [-16,32] 범위를 검사하며 from/to 순서를 유지. 3개의 뒤집힌 요소가 모두 명시 UV를 사용. 로컬 정점·UV 18/18 일치, 축 정렬 대조에서 면 법선 12/18 반전. 공식 bake winding 및 화면 비교 전 HOLD |
| TEXTURE_SLOT_UNDECLARED | 300 | 0 | 0 | 300 | 추상 부모 150개의 미결 슬롯. 구조·UV 카탈로그 범위 유지 |
| NO_PROVIDER | 350 | 0 | 0 | 350 | 무기하 86개. 기존 D5의 item special 및 런타임 미확정 구분은 블록 화면 증거로 쓰지 않음 |
| TINT_UNSUPPORTED | 466 | 0 | 0 | 466 | 기존 D5C의 제한 색상 곱셈과 실제 모델 전체 프레임·문맥 검증 구분 |
| PARTIAL_ALPHA_SORTING_UNSUPPORTED | 720 | 0 | 0 | 720 | 기존 합성 단층·over opaque 근거 유지. 실제 층 순서 및 다층 화면 미해결 |

기본 12,850→13,138(85.96%), 읽기 전용 두 후보를 함께 켜면 13,197(86.35%). default→후보 새 차단·회귀 0. 기본 잔여 2,146건, 두 후보 포함 잔여 2,087건. 공식 `MipmapGenerator`의 `STRICT_CUTOUT`과 `DARK_CUTOUT`은 mip 생성 전 원본 레벨에 각각 solidify 및 dark fill 호출이 있어 확대 적용을 보류했다. MEAN 후보는 원본 mip0 준비만 허용하며 sidecar 지문을 유지한다. 퇴화·MEAN 후보는 `--all` 읽기 전용 경로로 유지했다.

## Writer와 강제 종료

두 독립 Azure Job에서 임시 원장 ZIP 없이 공식 원본과 고정 OCI로 각 7/7건을 다시 기록했다. 각 결과는 PNG 생성 6건과 Tint HOLD 1건이다. 기존 6개 PNG와 독립 RGBA 해시 6/6, DB 결과 행 7/7, 공통 정규화 테이블 14개 지문이 일치했다. 공통 지문은 `08fbc223897002ab030cc0fc2f7c3d3b0d03e2ae4775c6f6bacead5053817d0d`다. 실제 환경·attempt 근거가 달라 전체 DB 논리 지문과 ZIP 지문은 Job별로 보존했다. 51개 테이블과 외래키 각각 검사, 중복 0, 변조 및 운영 활성화 차단 13/13 × 2, 각 Job 내부 체크포인트 1→7을 확인했다. Job 사이에는 실제 체크포인트 ZIP을 전달하지 않았고 공개 산출물은 해시와 수치뿐이다.

공식 큐의 공동 등록 코드에서 275배치, 32,750 단위와 RENDER 15,284의 잠긴 위치를 확인했다. 큐 순서 및 위치 변조 2/2를 차단했다. 7건은 실제 위치와 동일한 ID로 사전검증에서 실행됐다. 실제 의존 배치 운영은 승인 전 상태다.

[원장 아티팩트 없는 writer 실행](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46684570866) · [writer-a ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46684570866/artifacts/15508553365) · [writer-b ZIP](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46684570866/artifacts/15507577976)

합성 DBD001 SQLite에서 SIGKILL 7/7 지점을 검증했다. 커밋 전 고아 파일 1개를 해시 확인 후 보존 격리했고 기존 결과는 유지됐다. DB 커밋 직후 재실행의 중복 0. ZIP 작성 중과 봉인 직전, 복원 추출과 게시 직전에 중단했다. 잘린 ZIP과 중단으로 남은 빈 예약 목적지를 거부했다. 새 경로에서 손상되지 않은 ZIP을 사용해 1→2 재개와 51개 논리 테이블 일치를 확인했다. 실제 혼합 원본 체크포인트의 강제 종료 및 교차 Job 바이트 전달은 미검증이다.

## 보존과 원장 만료

공식 JAR SHA-256, 11개 소스 생성 의존 지문, 고정 계획 생성기와 두 요약을 검증했다. 전체 JSONL 12/12와 요약 2/2가 이전 아티팩트 내부와 바이트 일치한다. `core_references.jsonl` 18,211행의 SHA-256은 `bfc20656f5bcc54f8814debc545ceeff26ddc34438d9514d2b78faae0aabc900`이다. 이는 원본 표현이 섞인 개별 원장의 재생성 검증이다. 승인된 비공개 Drive에는 원래의 범위 ZIP 전체 1,731,472바이트를 추가하고 다시 다운로드하여 원본 SHA-256 `6dfdeffb90490f1a017d661574303c716f3a067730bb91d937d669e75a7725a1`로 검증했다. 기존 6개는 유지했다. 원래 계획 ZIP 전체의 보존은 범위 밖 raw 필드 때문에 보류했다. 임시 원장 만료는 범위 12월 29일 11:17:57 KST, 계획 같은 날 11:31:51 KST다.

실제 preflight Workflow가 이제 임시 범위·계획 ZIP 및 이전 요약 아티팩트를 다운로드하지 않고 GitHub의 잠금·코드와 공식 JAR로 시작한다. 승인 런타임 잠금은 기존 SHA-256 그대로 브랜치에 보존했다. 재생성 scope·plan 변조 2/2를 파싱 전에 차단했다. Docker 아카이브 462,835,712바이트는 기존 Actions 캐시에서 정확한 SHA와 config를 확인해 load했다. 장기 사본과 별도 복구 위치는 미확보다. 캐시 정식 REST API는 본체 전송을 지원하지 않고, Work 커넥터의 Drive 업로드 입력은 로컬 파일이며 이 파일은 Actions 캐시 내부에만 확인됐다. 이미지 빌드 명세에는 게임 원본이 없고 승인 workflow는 JAR을 별도 읽기 전용으로 마운트한다. 실제 이미지 전체 패키지 고지 및 비공개 전송 경로는 남아 있다. [Blender 라이선스](https://www.blender.org/about/license/) · [Mesa 라이선스](https://docs.mesa3d.org/license.html) · [Python 라이선스](https://docs.python.org/3/license.html)

검증 증거 ZIP `VAN-001-remaining-render-and-recovery-metadata.zip` 34,577바이트를 추가했다. SHA-256 `83afa09330ff974677d55343e64c8869f9fd9da17c5053c6bdc3479d13446bad`. 기존 6개와 신규 2개를 합하면 8개, 6,058,918바이트다. 소유자 단독 접근 및 신규 2개 재다운로드 해시 일치를 확인했다. 새 Actions 결과 4개는 2027-01-01 00:47:52~01:12:15 KST에 만료된다. Drive 검증 증거 ZIP에 네 메타데이터 아티팩트의 원래 바이트를 함께 보존했다.

실제 혼합 DB에는 원본 선언과 파생 PNG가 포함되어 별도 저장·복구 단계는 보류했다. 기존 계획은 두 독립 실행 Job과 검수 접근을 요구한다. 외부 사람 검수자 계정 추가는 명시된 필수 조건으로 확인되지 않았다. 승인된 별도 복구 목적지는 확인되지 않았다. [Minecraft EULA](https://www.minecraft.net/en-us/eula) · [GitHub 캐시 API](https://docs.github.com/en/rest/actions/cache) · [Drive 대용량 업로드](https://developers.google.com/workspace/drive/api/guides/manage-uploads)

## 최종 관문과 재개 위치

P01 PASS, P02 사전검증 PASS, P03 PARTIAL, P04 사전검증 PASS, P05 PARTIAL_READ_ONLY, P06 HOLD. P05-A/C/D/E는 제한 통과, B는 승인 OCI 채택, F는 실제 2개 추가 정확성 및 광범위 기능 부분 완료, G는 원본 독립 재생성 및 실제 혼합 바이트 복원 보류, H는 차단을 유지한 채 심사를 마쳤다. T1 4/4, T2 4/5, T3 3/4, T4 4/4(제한 검증 15/17). 운영 큐의 전체 의존 배치 실행은 미검증이다.

11-B 0/41, 11-C 0/57, 11-D 0/19, 11-E 0/120, 11-F 0/38, 11-G 0/10, 11-H 미착수. 재개 위치는 `pitcher_plant_bottom`과 `glass` MODEL ISO_NE에 대한 후보별 독립 화면 검증이다. 병행 재개는 승인된 독립 위치를 통한 실제 혼합 체크포인트 바이트 복원과 Docker 캐시 본체의 비공개 보존·독립 load다. A1–A4는 계속 유효하다. 11-B `SOURCE-0001`은 11-A 6/6 및 별도 본 연구 실행 승인 이후 진행한다.

[기계 판독 근거](PREFLIGHT_11A_REMAINING_RENDER_REVIEW.json)
