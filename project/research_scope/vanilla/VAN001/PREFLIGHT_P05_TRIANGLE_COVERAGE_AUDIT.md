# VAN-001 11-A P05-F 삼각형 모서리 검수

P05 카메라 교정 시험 종료 후에도 남은 두 좌표를 다시 검수했다. 고정 합성 장면의 Euler·quaternion 후보 각각 7개 위치에서 384×384 출력의 기존 중심 표본만 비교했다. 새 렌더는 0개다.

[Actions #46454524243의 카메라 Job](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243/job/141973730833)에서 Blender 4.0.2 실행과 ZIP 업로드 SHA-256을 확인했다. [실제 ZIP #15395842035](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243/artifacts/15395842035)의 SHA-256, 54개 항목의 CRC, 후보 출력 42개 파일의 개별 SHA-256을 검증했다. Pillow로 PNG 14개를 읽어 중심 RGBA 해시를 확인했다. 로컬 Blender 4.3.2로 EXR 14개를 다시 디코딩해 기존 float 버퍼의 8,257,536채널과 바이트 단위로 일치함을 확인했다.

| CPU 투영 후 삼각형 포함 판정 | 관측 면 ID와 다른 표본 |
|---|---:|
| 연속 좌표, 정점 0–2 대각선 | 4 / 229,376 |
| 연속 좌표, 정점 1–3 대각선 | 4 / 229,376 |
| 투영 정점의 X·Y를 1/256픽셀 격자에 최근접 반올림 | 0 / 229,376 |

두 대각선의 판정은 모든 표본에서 같았다. 격자 모델은 반올림한 정점으로 포함 여부를 검사하고, 포함된 삼각형의 깊이와 UV는 원래 투영 평면에서 계산했다.

| 좌상단 0 기반 중심 좌표 | 연속 좌표의 선택 | 격자 모델과 관측의 선택 | 관측 V 범위 |
|---|---|---|---:|
| (59, 78), −0.02px | base / top | base / front | 1.0000234842 ~ 1.0000244379 |
| (58, 33), +0.0005px | upright / top | upright / right | 1.0000026226 ~ 1.0000029802 |

두 좌표에서 카메라 후보당 2건씩 총 4건의 면 선택 차이가 있었다. 격자 모델이 선택한 면의 원래 UV 평면은 네 표본 모두에서 V > 1을 재현했다. 관측 UV와의 최대 절대 차이는 약 5.17×10⁻⁷이었다. 실제 CLIP PNG는 네 표본 모두 불투명 검정이었다. 대조 좌표 (87, 73)에서는 세 방식 모두 관측 면과 일치했고 quaternion의 관측 U 초과는 격자 모델에서 재현되지 않았다.

1/256픽셀 격자는 이 장면의 면 선택을 설명하는 계산 모델이다. 입력은 CPU 캡처이며 면 ID·UV는 별도 진단 셰이더의 출력이다. 실제 GPU 내부의 정점 정밀도와 반올림 규칙은 검증 범위 밖이다. 모델 일치를 UV 정확성 승인으로 승격할 수 있는 근거가 없으므로 **P05-F 5/6 제한 통과, UV 모서리 HOLD, P05 PARTIAL_READ_ONLY, 11-A 필수 관문 3/6, 11-B BLOCKED** 판정을 유지한다.

[기계 판독 결과](PREFLIGHT_P05_TRIANGLE_COVERAGE_AUDIT.json)와 [검수 스크립트](../../../../scripts/vanilla_presurvey/van001_p05_triangle_coverage.py)를 함께 보존한다. 동일 ZIP에서 재실행한 JSON은 바이트까지 일치했고, ZIP의 1바이트를 변경한 대조 입력은 SHA-256 검사에서 거부됐다.

```sh
python scripts/vanilla_presurvey/van001_p05_triangle_coverage.py camera.zip result.json
```
