# VAN-001 P05-F 카메라 클리핑 범위 제어 실험

합성 조립 장면의 카메라 이동량 7개와 384×384 프레임을 사용했다. 각 이동량에서 기본 범위 **0.1–1000 → 좁힌 범위 3–7 → 기본 범위 복귀** 순으로 RGBA 및 별도 면 ID·UV 진단 셰이더를 각각 렌더했다. 환경당 42개 합성 출력이다. 메시 정점의 카메라 깊이는 4.35985–5.87110으로 두 범위 안에 있었다. 카메라 자세와 직교 투영의 X/Y 행이 각 비교 안에서 동일하고 깊이 행만 바뀌었음을 검사했다.

## 로컬 실행 결과

Blender 4.3.2 EEVEE Next, Mesa llvmpipe, 1 sample. 비교의 분모는 7프레임 1,032,192픽셀이다.

| 비교 | 면 ID 차이 | RGBA 차이 | 실루엣 차이 |
|---|---:|---:|---:|
| 기존 Blender 4.0.2 stage ↔ 로컬 기본 범위 | 0 | 0 | 0 |
| 로컬 기본 범위 ↔ 좁힌 범위 | 6 | 6 | 0 |
| 로컬 기본 범위 ↔ 기본 범위 복귀 | 0 | 0 | 0 |
| 기존 CPU 격자 모델 ↔ 로컬 기본 범위 | 6 | 7 | 0 |
| 기존 CPU 격자 모델 ↔ 로컬 좁힌 범위 | 0 | 1 | 0 |

기본 범위의 여섯 뒷면 사례가 모두 좁힌 범위에서 CPU 모델의 앞면으로 바뀌었다. 이 여섯 픽셀 외의 RGBA와 면 ID는 같았다. 범위를 되돌린 뒤 PNG·EXR·float 버퍼가 각각 7/7 파일에서 바이트 단위로 재현됐다. OpenEXR로 다시 읽은 21개 EXR의 RGBA 배열은 Blender float 버퍼와 정확히 일치했다.

CPU 모델과 좁힌 범위의 유일한 RGBA 차이는 이전에 확인한 +0.0005px, (149, 197)의 텍셀 경계 사례였다. 두 면 ID는 14로 같았다. 이전 Blender 4.0.2 stage와 로컬 기본 범위의 면·색상은 모두 같았지만 별도 진단 float 채널은 179,418픽셀에서 차이가 있었다.

## Blender 4.0.2 Actions 교차 검증

[Actions #46486722545](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46486722545)의 Job #142088154987이 성공했다. 실행 로그에서 1 sample 렌더 42개를 확인했다. Blender 실행 파일 SHA-256 `aab13f2e20400a7bc161813151acfe4586889aa964624f7a0bcfdfc066f9749d`는 기존 stage와 같았다. Azure 커널 7.0.0-1020 및 Mesa llvmpipe가 관측됐다.

[산출물 ZIP #15410327277](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46486722545/artifacts/15410327277)의 SHA-256·CRC와 67개 구성원을 검사했다. ZIP에서 재계산한 비교 결과는 위 표와 같았다. 기존 4.0.2 stage의 기본 범위와 이번 4.0.2 기본 범위는 면 ID·RGBA·진단 float까지 같았다. 4.0.2의 EXR 21개도 OpenEXR 독립 디코딩 결과와 float 버퍼가 바이트 단위로 일치했다. 로컬 4.3.2와 4.0.2는 세 범위에서 모두 면 ID와 RGBA가 일치했다. 진단 float에는 비교당 179,418픽셀의 차이가 남았다.

## 판정

**카메라 깊이 범위 변경은 이 합성 장면의 뒷면 선택 6건에 대한 재현 가능한 교정 후보**다. 텍셀 경계 RGBA 차이 1건이 남았다. 실제 GPU 깊이 버퍼의 비트 형식·동률 규칙은 측정하지 않았고 Euler·quaternion 후보 14프레임과 기존 Minecraft 렌더 슬롯에는 이 범위를 적용하지 않았다.

P05는 **PARTIAL_READ_ONLY**, 11-A는 **3/6**, 11-B는 **BLOCKED**다. 이번 작업에서 합성 84개 출력을 생성했으며 Minecraft 렌더는 0건이다. 같은 입력의 감사 JSON은 바이트 단위로 재현됐고, X/Y 투영을 바꾼 음성 대조는 거부됐다.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 --python scripts/vanilla_presurvey/van001_p05_clip_range_render.py -- --out captures
python scripts/vanilla_presurvey/van001_p05_clip_range_audit.py captures result.json --reference-stage stage.zip
```

[기계 판독 결과](PREFLIGHT_P05_CLIP_RANGE_AUDIT.json)
