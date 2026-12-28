# Instant 벤치 9종 촬영 및 시각 검수

`sanato-nb/Minecraft_Furniture_Style_Research`의 벤치 9종을 한 번의 촬영 요청으로 검수해 줘. 모델 수정이나 브랜치 작업은 하지 않아.

1. GitHub에서 현재 기본 브랜치 `main`의 전체 커밋 SHA를 확인해. `research_tools/minecraft/ingame_capture/select_furniture.py`에 프리셋 `rosewood_benches_09`가 있고 아래 9종인지 확인해. 저장소의 이슈 작성 권한을 사용할 수 있으면 제목이 `[Furniture Capture] Rosewood benches 9`인 이슈를 **한 개만** 만들어. 본문에는 코드 울타리 없이 두 필드만 넣어.

   ```json
   {"fixture":"rosewood_benches_09","commit":"확인한 main의 40자리 SHA"}
   ```

   이슈 URL을 확인해. 이슈가 Actions를 시작하므로 별도로 워크플로를 호출하지 마. 이미 이 작업의 요청 이슈를 만들었다면 그 이슈를 다시 조회해.
2. 같은 요청 이슈의 `github-actions[bot]` 댓글에서 실행 결과와 공개 manifest를 확인해. 도구가 허용하는 범위에서 완료까지 댓글을 재조회해. 중간에 세션에서 대기할 수 없다면 요청 이슈 URL과 다음 조회 지점만 알려줘. 새 이슈를 생성하지 마. 실패하거나 manifest에 9종이 없다면 누락된 가구를 적고 전체 검수 완료로 등록하지 마.
3. Manifest가 Minecraft Java 1.21.11, 요청 입력 SHA, 실행 ID와 attempt를 가리키는지 확인해. 9종의 모델 JSON, 텍스처, 비교 이미지 픽셀을 직접 열어 검수해. 비교 이미지의 북·동·남·서 패널에서 실루엣, 판재·프레임 접합, 텍스처 누락, 원목결·면 UV, 관통·들뜸·배경 간섭을 봐. 잘리거나 식별하기 어려운 방향은 manifest의 해당 F2 원본을 열어. 실제 픽셀을 볼 수 없는 가구는 `hold`로 표시하고 필요한 방향을 적어. 사용자에게 ZIP이나 이미지 재첨부부터 요청하지 마. 착석·충돌·멀티블록 배치 기능은 시각 판정 범위에서 제외해.

| Fixture | 확인 부위 |
| --- | --- |
| `rw_020` | 회갈색 목재 판재, 받침 3개와 발판 접합 |
| `rw_072` | 높은 연속 등받이, 끝판과 좌판 연결, 넓은 외곽의 잘림 |
| `rw_118` | 네모 다리, 열린 측면 장식, 목재 슬랫, 후면 중앙 보강대 |
| `rw_211` | 반통나무 외곽, 껍질·끝단 차이, 짧게 벌어진 다리 |
| `rw_221` | 낮은 어두운 판재 좌판, 양끝 다리와 가로대 |
| `rw_266` | RW-221과 같은 구조, 개별 적갈색 마감 |
| `rw_278` | 좌판 3줄, 등받이 2줄, 벌어진 받침과 후면 지지 |
| `rw_355` | 받침 3개, 황갈색 좌판과 회색 받침 구분 |
| `rw_364` | 낮은 목재 등받이, 얇은 갈색 방석, 상자형 하부 |

4. 모델별로 `pass`, `fix`, `hold` 중 하나와 실제로 본 근거를 기록해. `fix`나 `hold`는 방향과 부위를 적고, `findings`는 모델당 최대 3개로 해. 9종 모두 한 번씩 포함한 결과 이슈를 **한 개만** 만들어. 제목은 `[Furniture F2] RUN_ID/ATTEMPT`, 본문은 코드 울타리 없는 JSON뿐이야. `run_id`와 `attempt`는 숫자, `commit`은 manifest의 입력 SHA를 그대로 사용해.

   ```json
   {"run_id":12345,"attempt":1,"commit":"manifest의 입력 SHA","results":[{"fixture":"rw_020","status":"pass","findings":["실제로 확인한 소견"]}]}
   ```

   예시 한 행을 9종 실제 결과로 바꿔. 결과 이슈 URL을 확인하고, 등록 봇 댓글이나 등록 파일 링크가 열리면 함께 알려줘. 쓰기 권한이 없거나 이슈 작성 응답을 확인하지 못했다면 그 단계와 사유를 말하고 제출 완료라고 표시하지 마.

## RW-118·211 근접 재검수

`sanato-nb/Minecraft_Furniture_Style_Research`에서 [이슈 #171](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/issues/171)의 보류 2종만 동·서 근접 F2로 재검수해 줘.

1. 현재 `main`의 전체 SHA와 프리셋 `rosewood_bench_detail`을 확인해. 제목이 `[Furniture Capture] Rosewood benches detail`인 이슈를 하나 생성해. 본문은 코드 울타리 없이 `{"fixture":"rosewood_bench_detail","commit":"현재 main의 40자리 SHA"}`만 넣어. 이슈가 자동 실행한다. 이미 이 작업의 요청 이슈가 있다면 같은 이슈를 사용해.
2. 요청 이슈의 봇 댓글에서 Actions 결과와 manifest를 확인해. 도구가 허용하는 범위에서 같은 이슈를 재조회해. 대기가 끊기면 요청 이슈 URL을 알려줘. 새 요청이나 수동 실행은 하지 마. manifest에 `rw_118`과 `rw_211`만 있고, 각 모델의 `east`와 `west` 원본과 입력 SHA가 있는지 확인해. 실패나 누락은 그대로 보고해.
3. 네 F2 파일의 픽셀과 고정 입력 모델·텍스처를 열어. RW-118의 양쪽 팔걸이 스크롤 접합 및 작은 면 UV와 RW-211 반통나무 양끝의 나이테 UV, 껍질과 끝단 경계를 확인해. 가려졌거나 확대해도 확인하기 어려운 부위는 방향을 적어 `hold`로 둬. 다른 7종의 판정은 이슈 #171에 그대로 둬.
4. 두 모델이 모두 manifest에 있으면 결과 이슈를 한 개 등록해. 제목은 `[Furniture F2] RUN_ID/ATTEMPT`야. 본문은 JSON만 쓰고 새 manifest의 숫자 `run_id`·`attempt`와 `commit`을 넣어. `results`는 `rw_118`과 `rw_211` 각 한 행이며, 각 행의 키는 `fixture`, `status` (`pass`·`fix`·`hold`), `findings`(실제로 본 소견 최대 3개)야. 요청·결과 이슈 URL을 확인해 알려줘. GitHub 쓰기 권한이 없는 경우 실제 등록이 막힌 지점을 알려줘.

## RW-211 반통나무 단독 재검수

`rw_211_detail`은 새 RW-211의 동·서 단면을 정면에 가깝게 촬영한다. 촬영용 월드의 단면 조명과 관찰자의 야간 투시를 사용한다. 양쪽 F2 원본에서 나이테 방향, UV 늘어남이나 끊김, 껍질 경계를 확인한다. 결과 이슈의 `results`에는 `rw_211` 한 행을 등록한다. 기존 RW-118 통과 기록은 이슈 #174에 있다.
