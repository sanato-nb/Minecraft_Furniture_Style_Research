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

## 신규 가구 수동 촬영

워크플로를 기본 브랜치에 병합한 뒤 [신규 가구 인게임 F2 촬영](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/workflows/furniture-native-f2.yml)을 열고 **Run workflow**를 누른다. 첫 대상은 `green_dining_chair`다. `workflow_dispatch`와 `contents: read`로 실행하고, Java 21·Xvfb·Mesa가 있는 격리된 Ubuntu 러너에서 기존 고정 버전 런타임과 `capture_f2.py`를 사용한다.

`fixtures/<ID>/model.json`과 `texture.png`에 공개 가능한 독자 제작 모델과 단일 PNG 아틀라스를 둔다. 파일명과 ID를 고정하고 워크플로 실행 커밋을 기록한다. 새 모델은 임시 월드의 테스트 블록에 리소스팩으로 적용한다. 이 검수 범위는 게임의 형상·재질·UV와 4방향 렌더링이다. Fabric 등록, 충돌, 착석, 수납 같은 기능 검증은 별도의 실제 모드 시험에서 확인한다.

성공한 실행의 `furniture-native-f2-*` 아티팩트에서 다음 파일을 내려받는다.

- `native/north/north.png`, `native/east/east.png`, `native/south/south.png`, `native/west/west.png` 및 각각의 `capture.json`. Minecraft가 F2로 저장한 PNG의 바이트를 보존한다.
- `instant-comparison.png`. 북·동·남·서 순서로 F2 중앙 영역을 나란히 담은 2×2 이미지다. Instant에서는 이 한 장으로 누락 텍스처, UV, 실루엣, 회전과 그림자를 비교한다. 화면 가장자리나 전체 배경을 확인할 때는 F2 원본을 연다.
- `instant-review.md`. 비교 이미지를 첨부한 Instant 채팅에 붙여넣을 [검수 프롬프트](INSTANT_REVIEW.md)와 실행 링크다. 실행의 **Summary**에서도 아티팩트 다운로드로 이동할 수 있다.
- `report.json`, `client.log`. 게임 버전, 입력 해시, 서버가 확인한 블록 상태, 원본 사진 해시를 확인한다. 실패한 실행에서 남은 로그와 부분 결과도 아티팩트로 보존한다.

일반 ChatGPT의 GitHub 연결은 현재 저장소 자료를 읽는 데 사용한다. 새 촬영의 시작에는 GitHub에서 로그인한 뒤 **Run workflow**를 누르는 한 단계가 필요하다. 다운로드와 Instant 시각 검수는 Codex 없이 진행할 수 있다. 모델 수정이 필요한 경우 해당 방향과 부위, 관찰한 문제만 제작 채팅에 전달한다.

구형 연구 워크플로 대신 이 수동 워크플로만 선택한다. 작업용 백과사전, 개인 월드, 계정 정보는 촬영 입력에 포함하지 않는다.
