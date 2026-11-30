# VAN-001 P05-B — 원본 무사용 합성 렌더 반복 시험 및 PNG 차이 진단

**RGBA 재현성 제한 통과 / raw PNG 및 환경 HOLD / P05 PARTIAL_READ_ONLY.** 시험 commit b00993f4c8b4f49653274e08f3fe25ba3b1aef04, [진단 재시험 #46385136993](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46385136993) render A/B SUCCESS, compare FAILURE(HOLD_PNG_BYTE_DRIFT). 최초 [#46384645211](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46384645211) 두 렌더 Job은 평면 반복 해시 불일치로 실패, 비교 skipped. 실패 근거를 보존하고 진단을 보완했다. Minecraft 원본 렌더 0.

## 실제 출력과 비교

| 항목 | 결과 |
|---|---:|
| 합성 PNG | 8 |
| Job 내부 반복 비교 | 4쌍 |
| Job 간 비교 | 4쌍 |
| RGBA 완전 일치 | 8/8쌍 (131,072픽셀 비교, 0 불일치) |
| raw PNG 완전 일치 | 0/8쌍 |
| 평면 독립 oracle | 4/4 이미지, 65,536픽셀 검사(불투명 16,384), 불일치 0 |
| 평면 좌우 반전 음성 | 4/4, 각 4096 불일치 |
| 실제 복사 휠 바이트 변조 | 2/2 거부 |

합성 8×8 64색 텍스처와 평면/회전 직육면체 3개 조립 모델. 128×128 RGBA 출력, 평면당 opaque 4096 / transparent 12288, 조립당 opaque 2846 / transparent 13538. 조립은 재현성 시험일 뿐 독립 기하/가림 정확성 승인 아님.

## 실물 ZIP 및 차이 원인

- render_a: artifact 15360626001, ZIP SHA256 9fcc7a53841605d79fff4841bad04834e21226a2ed085e918379d7a9793298a4
- render_b: artifact 15359213992, ZIP SHA256 b30011c12eb7b27b6df13280274913668a38dcdaf322c3288a906d20d3f73f0d

직접 다운로드, API ZIP hash·CRC·정확 member 목록 2/2 일치. Pillow 독립 디코딩 및 실제 8×8 원본 nearest resize 64×64/중앙 배치로 평면 oracle 재계산. raw 출력은 모두 보존. PNG chunk를 직접 파싱한 결과 변동된 항목은 tEXt Date 및 RenderTime. 이 두 키의 chunk만 읽기 전용 진단에서 제외한 나머지 바이트는 8/8쌍 동일. 평면 진단 SHA256 461c8566ab06ba9d3ab99ebfb8e3c28a729cb9c785066af576e8919d7d5a9d79, 조립 ab2a6f7c0e59b09414ef1217e6163e36ef22d6c8d7b4cdd6dc02dc4f291241f7. 진단값은 raw PNG 원본의 hash를 대체하지 않는다. 비교 Job의 FAILURE 보존.

## 환경 확인과 보류

독립 두 Job 모두 Linux 7.0.0-1018-aws x86_64 glibc2.39. 사용자 공간 지문/339 library 동일, 원래 Azure 후보 대비 platform만 다름. 실제 Blender 렌더 후 gpu.platform: OPENGL, SOFTWARE, llvmpipe (LLVM 20.1.2, 256 bits), Mesa 25.2.8-0ubuntu0.24.04.5. 서로 다른 플랫폼 렌더 결과의 비교는 수행되지 않았으며 물리 호스트는 식별하지 않았다. 기존 엄격 환경 검증과 후보 변경 없음.

다음: 변동 metadata와 raw 출력의 분리 또는 stamp 비활성화 후 byte 재현성 시험, 실제 다른 플랫폼에서 동일 fixture 시험. P03-G 권리·장기 저장 HOLD, P06 미실행, 기존 128 HOLD 유지. P01/P02/P04 3/6, 11-B BLOCKED. 원본·운영 DB·main 불변.

[기계 판독 근거](PREFLIGHT_P05_SYNTHETIC_REPRO_AUDIT.json).
