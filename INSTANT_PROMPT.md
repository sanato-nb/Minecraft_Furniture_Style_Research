# Instant용 가구 인게임 검수

아래 GitHub 자료를 이 채팅에서 직접 열어 검수해 줘. 사용자에게 ZIP이나 이미지 첨부를 먼저 요구하지 마.
이미지를 실제로 열 수 있는 도구가 있는지 먼저 확인해. 링크에 접속할 수 있어도 이미지 픽셀을 볼 수 없다면 해당 모델을 판단 보류로 두고 필요한 F2 방향을 적어 줘.

- 촬영 실행: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/52072594399
- 모델, 텍스처, 방향별 F2 원본과 비교 이미지 목록: https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/evidence/f2-52072594399-1/manifest.json
- 목록의 직접 읽기 링크: https://raw.githubusercontent.com/sanato-nb/Minecraft_Furniture_Style_Research/refs/heads/evidence/f2-52072594399-1/manifest.json
- 촬영 입력 커밋: `b0b040eb8e765850d83015222df68e131e3ba2e0`

목록의 고정 커밋 경로에서 각 모델 JSON과 텍스처를 확인하고 공개 PNG를 실제로 열어 봐. 기본 비교 이미지는 왼쪽 위부터 북·동, 아래는 남·서야. 근접 비교는 한 줄이고, 패널에 적힌 방향에 따라 싱크대는 북·서의 배수구와 볼 내벽, 램프는 동·서의 갓 아래 확산판과 소켓만 다시 확인해. 방향, 형상, 재질, 누락 텍스처, UV, 관통·틈, 배경 간섭을 확인해. 해상도가 부족하면 해당 방향 원본을 열어. RW-144는 가로대·세로살과 방석, RW-187은 측면 대각선 지지대, RW-070은 하부장 없이 찍혔다는 조건을 확인해.
실제로 본 근거를 모델별 한 줄로 쓰고 판정은 `pass`(통과), `fix`(수정 필요), `hold`(판단 보류)로 기록해. 수정 제안은 방향·부위·근거를 포함해 최대 3개야. 게임 기능은 이 사진만으로 판정하지 마. 검수 결과 외에는 저장소를 변경하지 마.

보고 형식 예시(실제 결과로 채울 것)
```json
{"run_id":52072594399,"attempt":1,"commit":"b0b040eb8e765850d83015222df68e131e3ba2e0","results":[{"fixture":"small_blue_lamp","status":"hold","findings":["확인 필요한 부위"]}]}
```

GitHub 쓰기 도구가 있다면 결과 JSON만 이슈 본문에 넣고 제목을 `[Furniture F2] 52072594399/1`로 등록해. 실제 이슈 URL을 확인한 뒤 알려 줘. 표준 Instant GitHub 앱처럼 읽기 전용이면 `https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/issues/new?title=%5BFurniture+F2%5D+52072594399%2F1&body=` 뒤에 JSON을 UTF-8 URL 인코딩한 값을 붙여서 **검수 결과 등록** 링크를 한 개 만들어 줘. 도구가 있으면 URL 인코딩을 계산하고, 완성된 링크에는 로그인 주소나 토큰이 들어가지 않게 해. 결과를 링크에 넣기 위해 소견을 짧게 요약하되 검수한 모든 모델을 포함해. 사용자는 미리 채운 이슈를 열어 제출만 하면 돼. GitHub에 쓰기가 되었다고 확인할 수 없으면 등록 완료라고 말하지 마.
