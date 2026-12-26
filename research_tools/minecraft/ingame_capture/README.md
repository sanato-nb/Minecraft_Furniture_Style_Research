# Codex 인게임 촬영 및 검수 인수인계

2026-12-27 기준. **기존 실제 촬영 코드 확인 / 공통 F2 수집기 구현·모의시험 완료 / 신규 모델용 클라이언트 구동 및 Actions 실제 촬영은 대기.**

## 기존 연구의 실제 촬영 방식

기존 연구는 Blockbench 렌더나 이미지 합성이 아니라 Minecraft Java 클라이언트를 Linux 가상 X11 화면에서 실행한 후, 게임 명령으로 준비한 별도 테스트 월드에서 상태 및 카메라를 제어하고 F2를 눌러 나온 원본 PNG를 수집했다. 원본 PNG SHA-256과 상태 로그를 별도 근거로 기록했다. 기존 촬영기는 지정된 연구 표본과 고정 버전에 맞춰져 있어 신규 제작물에 바로 적용할 수는 없다.

| 기존 코드 | 확인한 역할 |
|---|---|
| [런타임 진입점](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/80a91857cd2bd2447930a71e463691de7f184bcf/src/mcfr/runtime.py) | 별도 월드 복사, 클라이언트 환경 및 촬영 명령 분기, X11 준비 확인 |
| [의자 F2 촬영](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/f15e192cb5161036a071ccc0da23f5610c244964/src/mcfr/chair_runtime_capture.py) | 상태 확인, 카메라 이동, 1024×684 원본 PNG 및 SHA-256 |
| [1.21.11 바닐라 F2 촬영](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/80a91857cd2bd2447930a71e463691de7f184bcf/src/mcfr/int4_f11_vanilla_five_capture.py) | 고정 5개 상태의 실제 F2, 원본 해시 감사 |
| [테스트 월드 준비](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/80a91857cd2bd2447930a71e463691de7f184bcf/src/mcfr/chair_runtime_fixture.py) | 별도 창작 평지 월드 준비 및 데이터팩 |
| [1-3-D 보존 워크플로](../../../archive/legacy/project/cleanup/retired_workflows/1-3-d-runtime.yml) | Java 21·Ubuntu·Xvfb·Mesa 환경 참고 (엔진 상태 감사; 스크린샷 워크플로 자체는 아님) |

과거 정리에서 자동 연구 워크플로 9개를 비활성화했다. 일부는 main 직접 쓰기 권한이 있으므로 복원·실행하지 않는다. 과거 코드 재현은 고정 커밋 별도 worktree에서만 한다. 게임 실행은 해당 제품의 정식 사용 권한과 라이선스 조건을 준수한다.

## 신규 가구 제작 연결

1. Codex가 두 백과의 필요한 내용을 읽고 독자적인 모델 명세를 작성한다.
2. Blockbench MCP로 독자 모델과 텍스처를 제작한다.
3. Java 1.21.11용 사용자 제작 리소스팩 또는 모드로 내보낸다. 리소스팩만으로 가능한 시각 교체와 신규 블록/상호작용 구현을 구분한다.
4. 별도 테스트 월드 및 클라이언트에서 해당 제작물을 실제 적용한다. 모델/텍스처/팩 해시, 게임 버전, 모드 버전, 블록 상태와 위치를 기록한다.
5. 정해진 카메라 위치 및 동일 화면 설정에서 F2를 실행한다. 정면·측면·후면·사선 및 필요한 상태별 장면을 각각 확인한다.
6. 원본 F2 사진과 캡처 JSON을 검수한다. 실제 블록 상태 확인, 누락 텍스처, UV, 형상, 그림자, 배치, 충돌/상호작용 판정을 별도로 기록한다.

## 공통 F2 수집기

`capture_f2.py`는 독립적인 X11 테스트 클라이언트가 **이미 실행되고 상태·카메라 배치가 끝난 경우** 지정 창의 F2를 눌러 새 원본 PNG 1개를 얻고 해시를 검증한다. 원본을 수정하거나 오래된 스크린샷을 통과시키지 않으며 출력 충돌 시 중단한다. X11 창과 PID를 명시해야 한다. 자체적으로 게임 실행, 상태 배치 또는 품질 판정을 하지 않는다. 기존 게임 저장 파일을 사용하지 말고 별도 테스트 디렉터리에서만 실행한다.

필요 환경: Python 3.10 이상, Pillow, xdotool, 독립 X11/Xvfb, 사용 권한이 있는 활성 Minecraft 클라이언트. `--window`와 `--client-pid`는 실제 클라이언트를 확인해 정수로 입력한다.

```sh
python -m pip install Pillow==11.3.0
cd research_tools/minecraft/ingame_capture
python -m unittest -v
python capture_f2.py --help
# 창과 PID, gameDir를 확인한 다음 실행:
python capture_f2.py --game-dir "$TEST_GAME_DIR" --output "$OUTPUT_ROOT/chair_front" \
  --case chair_front --window "$MC_WINDOW_ID" --client-pid "$MC_CLIENT_PID"
```

기본 1024×684, 새 출력 디렉터리마다 한 장. `capture.json`의 `F2_PNG_COLLECTED`는 수집 검증만 의미한다. `world_state_verified`와 `visual_quality_approved`는 기본 false이며 독립 검수 없이는 바꾸지 않는다. 모의시험 3개는 실제 Minecraft 실행 증거가 아니다.

## 신규 GitHub Actions 연동 계획 (Codex 작업)

과거 자동 연구 하네스 재활성화 대신 **신규 촬영 전용 수동 workflow_dispatch**를 별도 PR에서 설계한다. 실행 전에 사용 가능한 정식 Minecraft 클라이언트 실행 방식, GitHub Actions 쓰기 권한, runner의 Java 21·Xvfb/xdotool/Mesa·네트워크·용량·비용 제한을 확인한다. GitHub-hosted Linux에서 정식 실행 환경을 확보할 수 없다면 사용자가 승인한 격리된 로컬 또는 self-hosted 환경을 사용한다. 인증 토큰·게임 계정·비공개 백과·타 게임 에셋을 GitHub에 게시하지 않는다.

- 트리거는 수동만 사용한다. push, schedule, 자동 연구 및 main 자동 커밋 금지.
- 최소 권한 contents: read, 별도 실행 시 Actions write 권한 필요. 개인 토큰을 코드/로그에 넣지 않는다.
- 입력은 승인된 독자 제작물의 고정 커밋, 테스트 case ID, 게임 버전 및 촬영 프로필로 제한한다. 작업은 임시 디렉터리에서 수행한다.
- 실행 단계: 체크아웃 → 런타임 전제 확인 → 테스트 팩 적용/해시 확인 → 별도 월드/카메라·상태 확인 → F2 수집기 → 증거와 실패 로그 artifact 보존.
- Codex에서 gh CLI를 사용할 경우 gh auth status 및 gh workflow list로 권한과 새 워크플로 등록을 확인한 뒤, 새 workflow가 실제로 등록된 경우에만 gh workflow run, gh run watch, gh run download로 호출 및 증거 조회한다. 워크플로 경로/입력은 실제 등록 문서와 일치해야 한다.
- 1차 게이트: 1개 독자 제작 가구, 4개 방향, 상태 로그 및 원본 F2 PNG 4개, 모두 파일 해시 일치, 오류 없음을 확인한다. 시각 및 실제 게임 판정은 별도.
- 현재 main에는 신규 활성 workflow를 등록하지 않았다. 문서·수집기 및 모의시험만 반영한다. 과거 연구 자동화는 계속 비활성 상태다.

## Codex에 추가 전달할 작업

이 가이드와 AGENTS.md를 읽고, 새 가구 제작 환경에 기존 실제 Minecraft F2 촬영 방식을 연결한다. 기존 런타임에서 재사용할 부분과 고정 연구 표본 전용 부분을 분리한다. 신규 수동 Actions 워크플로 및 실제 클라이언트 smoke test의 계획, 필요한 입력 및 권한을 제시하고 승인 이후 등록·실행한다. 현재 UX5 브라우저 검수 합격과 실제 게임 검증은 서로 다르다. 기존 연구 데이터나 백과사전을 변경하지 않는다.
