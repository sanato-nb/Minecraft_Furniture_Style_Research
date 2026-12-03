# VAN-001 P05-B/E — 환경 후보 및 기존 렌더 독립 텍셀 검수

**P05 PARTIAL_READ_ONLY.** [Actions #46382029163](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46382029163) 2/2 SUCCESS. 시험 commit b401fdf3c341d0aa1c1f555cd45c62eb20d2c3ac. 기존 P02 artifact 15347491158, 신규 렌더 0, 기존 HOLD 유지.

## E — UV·색상 제한 통과

원본 acacia_planks.png 16×16 RGBA(256 opaque, 7색), 고정 Git blob/SHA256 및 기존 DB pin 일치. 공식 FACE rotation=0 모서리 24/24 대조. 픽셀 중심 ray와 단위 큐브 AABB 교차, 가까운 면 기본 UV 및 원본 nearest texel. Blender/기존 candidate_face 미사용. CI Pillow/PyPNG 이중 디코딩, 별도 로컬 NumPy/Pillow 계산과 일치.

| 시점/면 | 일치/불투명 | 원본 텍셀 |
|---|---:|---:|
| ISO_NE / east | 11263/11263 | 256 |
| ISO_NE / north | 11263/11263 | 256 |
| ISO_NE / up | 11210/11210 | 256 |
| ISO_SW / south | 11263/11263 | 256 |
| ISO_SW / up | 11210/11210 | 256 |
| ISO_SW / west | 11263/11263 | 256 |
| 합계 | 67472/67472 | 1536 face-view occurrences |

배경 alpha 63600/63600, alpha mismatch 0, RGB 최대 오차 0. 텍셀 경계 근접 188 포함 전부 일치. 경계 제외 67284/67284. 서로 다른 면 5개, 위 두 번, 아래 미검증. 동일 7색 반복 텍스처에서 색 일치는 모든 동일색 텍셀 좌표의 고유 증명이 아님.

| 음성 예상값 | NE 불일치 | SW 불일치 |
|---|---:|---:|
| flip_u | 21898 | 21885 |
| flip_v | 27365 | 27371 |
| swap_uv | 27660 | 27660 |
| wrong_rgb | 33736 | 33736 |

원본/실제 PNG 수정 없이 예상값 변경 8/8 검출.

## B — 환경 후보 지문 확보

Blender 4.0.2, blender/blender-data apt 4.0.2+dfsg-1ubuntu8 명시 설치. 실행 파일 hash aab13f2e20400a7bc161813151acfe4586889aa964624f7a0bcfdfc066f9749d, ldd 라이브러리 339개, Python 3.12.16 실행 파일, Pillow 11.3.0/PyPNG 0.20220715.0 휠 2개 hash, 내장 Python, runner image 20261122.23.1, GLX Mesa llvmpipe 관측. 모든 지문은 [환경 후보 JSON](PREFLIGHT_P05_ENV_CANDIDATE.json). 실제 Blender 렌더 장치 검증 아님. 별도 Job에서 일치 확인 및 설치 전 휠 hash 검증 필요, 전체 환경 고정 아님. 과거 이미지 생성 환경과 동일하다는 증거 없음.

P05-E 제한 통과, B 부분 완료, F/G/H 남음. P03-G 권리/장기 저장 목적지 HOLD. 신규 렌더·외부 이전·운영 DB/main 변경 없음. 실제 연구 차단, 필수 관문 3/6.

[기계 판독 검수](PREFLIGHT_P05_PIXEL_AUDIT.json).
