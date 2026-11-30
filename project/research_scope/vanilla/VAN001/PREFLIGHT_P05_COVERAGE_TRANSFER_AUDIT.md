# VAN-001 11-A P05-F 카메라 조건 및 전체 프레임 모서리 검수

기존 중심 표본에서 관측 면과 일치한 1/256픽셀 격자 모델을 매개변수 변경 없이 원래 카메라 7개 위치와 Euler·quaternion 후보 14개 위치에 적용했다. 이전 검수는 384×384 출력에서 128×128 중심 표본을 사용했다. 이번에는 같은 출력의 나머지 픽셀도 전수 검사했다. 동일한 합성 장면과 이동량을 사용하며, 추가 렌더는 0개다.

## 입력 검증

- 원래 카메라 [Actions #46452511727](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46452511727), stage Job 141966539641 성공, [ZIP #15393669556](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46452511727/artifacts/15393669556).
- Euler·quaternion 후보 [Actions #46454524243](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243), camera Job 141973730833 성공, [ZIP #15395842035](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243/artifacts/15395842035).

두 ZIP의 고정 SHA-256과 87개 항목의 CRC를 확인했다. 21개 사례의 PNG·EXR·float 버퍼 63개 파일을 캡처 원장의 SHA-256과 대조했고, Pillow로 읽은 PNG 21개의 중심 RGBA 해시를 재현했다. 면·UV 비교에는 기존 EXR과 별도로 검증된 float 버퍼를 사용했다. 이번 스크립트는 EXR을 다시 디코딩하지 않는다.

## 면 ID 불일치

| 카메라 | 검사 영역 | 표본 | 연속 좌표 | 1/256픽셀 격자 |
|---|---|---:|---:|---:|
| 원래 카메라 | 중심 표본 | 114,688 | 3 | 0 |
| 원래 카메라 | 프레임의 나머지 | 917,504 | 14 | 6 |
| Euler·quaternion | 중심 표본 | 229,376 | 4 | 0 |
| Euler·quaternion | 프레임의 나머지 | 1,835,008 | 29 | 12 |
| 전체 | 384×384 프레임 21개 | 3,096,576 | 50 | 18 |

격자 모델의 불일치 18건은 네 좌표에서 반복됐다. 세 카메라의 잔여 사례 패턴은 같았다. 실루엣 불일치는 연속 좌표 6건, 격자 모델 0건이었다.

| 전체 프레임 좌표 | 이동량 | 격자 모델의 면 | 관측 면 |
|---|---|---|---|
| (214, 164) | −0.002px | angled / top | angled / back |
| (194, 167) | −0.0005px, 0px | angled / top | angled / back |
| (174, 170) | 0px, +0.0005px | angled / top | angled / back |
| (99, 176) | +0.02px | upright / front | upright / left |

좌표는 전체 384×384 프레임의 좌상단 기준 0부터 센다. 캡처에서 UV가 [0, 1]을 벗어난 15건 중 격자 모델은 같은 면에서 14건의 범위 초과를 재현했다. 남은 1건은 기존 quaternion 대조 표본으로, 128×128 중심 좌표 (87, 73)에 해당한다. 면이 일치한 표본의 최대 절대 UV 차이는 약 2.08×10⁻⁶이었다.

## 판정 및 재현

1/256픽셀 모델은 원래 카메라의 중심 표본에서도 면 선택을 재현했다. 같은 장면의 전체 프레임에서 18건의 면 선택 차이와 1건의 UV 범위 판정 차이가 남으므로 렌더러 교정으로 채택할 근거가 부족하다. GPU의 내부 정점 정밀도와 포함 규칙은 직접 측정하지 않았다.

**P05-F 제한 통과 5/6 · UV 모서리 HOLD · P05 PARTIAL_READ_ONLY · 11-A 필수 관문 3/6 · 11-B BLOCKED.** 고정 환경 검증, P03-G 장기 보존 권리·목적지, P06 실행은 기존 판정을 따른다.

동일 ZIP으로 두 번 실행했을 때 JSON이 바이트 단위로 일치했다. 원래 카메라 ZIP의 1바이트를 바꾼 입력은 고정 SHA-256 검사에서 거부됐고 결과 파일이 생성되지 않았다.

```sh
python scripts/vanilla_presurvey/van001_p05_coverage_transfer.py stage.zip camera.zip result.json
```

[기계 판독 결과](PREFLIGHT_P05_COVERAGE_TRANSFER_AUDIT.json) · [검수 스크립트](../../../../scripts/vanilla_presurvey/van001_p05_coverage_transfer.py)
