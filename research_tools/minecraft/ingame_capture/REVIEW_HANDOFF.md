# GitHub 검수 인수인계

Codex는 Blockbench MCP로 제작한 모델 JSON과 PNG를 `fixtures/<가구 ID>/`에 반영한다. 수동 F2 워크플로는 실행 입력 커밋을 고정하고, 촬영한 모델·텍스처의 SHA-256과 F2 원본 해시를 기록한다.

1. 사용자가 수동 촬영을 시작하고 완료를 알린다. 워크플로 Summary의 **Instant에 붙여넣을 프롬프트**가 해당 촬영 실행에 고정된 프롬프트다.
2. Instant는 공개 증거 브랜치 `evidence/f2-<실행 ID>-<시도 번호>`의 `manifest.json`에서 커밋 고정 모델 JSON, PNG, 비교 이미지와 F2 원본을 직접 조회한다. 사용자 ZIP 다운로드는 백업 경로다.
3. Instant에 GitHub 쓰기 도구가 없다면 미리 채운 이슈 링크를 생성한다. 저장소 소유자가 링크를 열어 제출하면 등록 워크플로가 결과를 증거와 대조해 `reviews/f2-<실행 ID>-<시도 번호>-issue-<번호>`에 가구별 `.md`, `.json`을 저장한다. 이슈의 제목 규격은 `[Furniture F2] <실행 ID>/<시도 번호>`이고 본문은 프롬프트와 같은 JSON 형식이다.
4. Codex는 등록 이슈 번호나 제목으로 결과 브랜치를 찾는다. 가구 ID, 입력 커밋, 모델·텍스처 해시를 현재 제작본과 먼저 대조하고, 일치하는 `fix` 건의 명시된 부위를 MCP에서 수정한다. `hold`는 필요한 근거를 확인한 뒤 재판정한다. 다음 촬영은 새 커밋의 별도 검수 기록으로 연결한다.

대표 9종의 첫 인수인계는 [실행 52059894837](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/52059894837)과 [촬영 증거](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/tree/evidence/f2-52059894837-1)를 사용한다. 로컬 테스트는 현재 Instant 세션의 앱 권한을 대신 확인할 수 없다. 첫 검수 때 각 이미지가 실제로 열렸는지와 접수 이슈의 결과 브랜치가 생성됐는지를 기록한다.

Issue #158의 근접 재검수는 실행 입력에 `detail_review`를 지정한다. RW-070 싱크대는 북·서 높은 시점에서 배수구와 볼 내벽을, RW-335 램프는 동·서 낮은 시점에서 확산판과 중앙 소켓을 촬영한다. 두 모델당 F2 원본이 두 장씩 나온다.

## Instant에서 촬영 시작하기

저장소 소유자 계정으로 로그인한 Instant 채팅에서 GitHub 이슈를 한 번 생성한다. 제목은 `[Furniture Capture] RW-335 동·서 F2`처럼 시작하고, 본문에는 키 두 개만 포함한 JSON을 넣는다. `commit`에는 촬영 요청을 보내는 시점의 GitHub `main` 전체 커밋 SHA를 넣는다.

```json
{"fixture":"small_blue_lamp_detail","commit":"여기에 최신 main 전체 SHA"}
```

이슈 생성으로 기존 F2 워크플로가 시작된다. 소유자가 열고 지정한 형식에 맞는 새 이슈만 촬영을 시작하며, 검수 결과 제목인 `[Furniture F2]`는 결과 등록 워크플로에서 계속 별도로 처리한다. 같은 요청 이슈를 수정하거나 다시 여는 동작은 재촬영으로 처리하지 않는다. 실행이 끝나면 요청 이슈의 댓글에서 Actions 실행과 검수 프롬프트 링크를 열 수 있다. `small_blue_lamp_detail`은 램프 동·서 2장만 촬영한다.
