# VAN-001 P05-B — stamp 제어 및 실제 교차 커널 합성 렌더 재현 검수

**합성 raw PNG·RGBA 교차 플랫폼 제한 PASS / P05 PARTIAL_READ_ONLY.** [Actions #46386433252](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46386433252) 5/5 SUCCESS. 시험 commit 81c5a62e6433b0a766fe03ec26723260741841e5. 기존 엄격 환경 후보 및 HOLD 기록 불변. Minecraft 신규 렌더 0.

## 원인 교정

기존 합성 renderer를 재사용하여 Blender의 writable stamp Boolean 16개 모두 False 설정, 렌더 후 재확인. Date/RenderTime 포함 tEXt/zTXt/iTXt 키 부재 및 PNG chunk CRC 검증. PNG 후처리 없음. 원래 실패 파일과 지문은 보존.

| Job | 커널 | artifact | PNG |
|---|---|---:|---:|
| render_a | aws | 15361226385 | 4 |
| render_b | azure | 15361181424 | 4 |
| render_c | aws | 15360363648 | 4 |
| render_d | aws | 15361605656 | 4 |
| 합계 | AWS 3 / Azure 1 | 4 | 16 |

실제 AWS 7.0.0-1018 및 Azure 7.0.0-1020. glibc2.39 x86_64. Blender OPENGL SOFTWARE llvmpipe (LLVM 20.1.2, 256 bits), Mesa 25.2.8. 기존 후보 비플랫폼 필드 일치 및 실제 GPU 식별값 일치. 실제 다운로드 휠 복사본 바이트 변조 4/4 거부.

| 검수 | 결과 |
|---|---:|
| Job 내부 비교 | 8/8 |
| Job 간 비교 | 24/24 |
| 그중 서로 다른 커널 비교 | 12/12 (3 Job 쌍) |
| raw PNG 및 RGBA 일치 | 32/32 |
| 픽셀 비교(중복 포함) | 524288, 불일치 0 |
| 평면 독립 oracle | 8/8, 불투명 32768, 배경 alpha 98304, 불일치 0 |
| 텍스트 metadata 부재 | 16/16 |

4 ZIP 직접 다운로드, API ZIP SHA256·CRC·정확 member 일치, PNG manifest 및 chunk CRC 검증, 독립 Pillow decode와 실제 합성 원본 nearest crop 재계산. 16 PNG raw 해시/픽셀 해시 재계산 및 32쌍 비교, 이전 2 ZIP도 재검사해 기존 RGBA 해시 보존 확인.

| 모델 | raw PNG SHA256 | RGBA SHA256 |
|---|---|---|
| plane | `0851cabca6855599ebd97fec78a959f90a4e03c96030d12afcab46b5474f151f` | `4573ecb757a7c090101406b2a211f73ff9df0b62a3594aeae03ab916ae85081f` |
| assembly | `08429c04e2bfadbdc81bfd6abc390c7a1ee0425429d51ec8eb33ef8da6cb8a1c` | `1f2d171f233279385eb285188cb4c9cecfefbede23d72187cc8951eaf50ff5da` |

## 판정

동일 사용자 공간 지문 및 렌더 장치에서 두 실제 커널 계열의 합성 모델 2종 byte 동등성 입증. 실제 전체 호스트 환경 고정이나 일반적인 Minecraft 렌더 동등성 아님. 조립 모델은 재현성만 검증, 독립 형상/가림 정확성 미검증. 기존 엄격 환경 후보를 자동 갱신하거나 완화하지 않는다. P05-B는 부분 완료(합성 교차 플랫폼 PASS, strict HOLD), G 임시 합성 artifact 전달 제한, F/H 미실행. P03-G 권리·장기 저장 HOLD, P06 미실행. 본 연구 차단, 필수 관문 3/6. main/운영 DB/원본/잠금 범위 불변.

다음: P05-F 독립 합성 조립 모델 ray/UV oracle, 추가 형상·투명 시험; P05-G 저장 복원 확인. 실제 Minecraft 신규 렌더는 승인 전 금지.

[기계 판독 근거](PREFLIGHT_P05_STAMP_REPRO_AUDIT.json).
