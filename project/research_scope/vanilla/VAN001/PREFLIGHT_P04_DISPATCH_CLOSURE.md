# VAN-001 P04 사전검증 종료 심사 — 2026-11-30

검토 head 427fdebe7fadb1c38e4536cdb6d9f308756a526b. 이전 자동 심사 PARTIAL은 역사 기록으로 보존. 잠금 범위·실행계획 및 이전 판정 불변. 본 보고서의 P04 PASS는 **11-A 독립 oracle 사전검증 관문만** 뜻하며 본 연구/운영/전체 렌더 승인 아님.

## 실제 증거
- 시험 head cd2bc9509d688aff565e7a854200d5df8d6276f1 관련 21/21 workflow SUCCESS. [writer #46277275251](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46277275251) 6/6 Job, 256→5524행, 84 PASS/5440 HOLD, 중복 0. 기존 제한 writer 회귀이며 새 원장 전량 저장 아님.
- [독립 원장 감사 및 UV #46278662027](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46278662027) 2/2 Job SUCCESS. 원장 123457건, 연결 원본 4772개 실제 Git blob/작업 파일, code/config, 개별 ID 및 기존 HOLD 교차 대조. 기존 3279 channel·639 sample HOLD, 260 draw HOLD, 160 degenerate, 1362 unsupported 기록 연결. 2946 UV 표본의 면 ID 연결.
- 새 Blender 실제 mesh UV/좌표/순서/winding/선언 cullface 검증: 7592 option, 29 transform group, 928 unique mesh, 73610 적용 면(73450 PASS/160 HOLD), 최대 오차 6.705522537231445e-8, 실제 UV·winding·cullface 변조 음성 3/3. 기존 정점 원장과 73610 ID·source·status 전수 일치. 좌표/UV 오차 허용치 1e-6 유지, 방향 등 이산 값 별도 정확 비교. 실제 전체 bake/atlas/culling 아님.
- TV001 #46277274725 형상 25/25, 종료 회귀 14/14, 역사 CLOSED_PARTIAL 유지.
- ZIP 5개 직접 다운로드, CRC/전체 SHA256 대조 및 원장 내부 digest/식별자 확인. 총 197067 이질 검증 기록은 연구 완료율 분모 아님.

## P04 판정
기존 계획의 필수 조건: 원본 기반 독립 구조/UV/상태·PNG, 기본 UV 6면 및 실제 회전·uvlock 조합, 음성 fixture, TV001 회귀, 미지원 명시 HOLD. 해당 사전검증 지원 경로 실행 및 개별 근거 연결 확인. P04-B01/B02 제한 사전검증 종료, P04 PASS. 미지원 형식을 강제로 구현하거나 전체 게임 기동을 요구하지 않음. 기존 exact HOLD 및 특수/퇴화/world/atlas/render 한계 그대로 유지. 환경 불일치 거부는 fixture 시험이지 다른 GPU 실험 아님. 별도 외부 검수자 승인이 아니다.

| 관문 | 상태 |
|---|---|
| P01 | PASS |
| P02 | PARTIAL |
| P03 | PARTIAL |
| P04 | PASS (preflight only) |
| P05 | NOT_EXECUTED |
| P06 | NOT_EXECUTED |

**11-B BLOCKED.** 전체 큐의 운영 writer, 최대 16단위 원자 checkpoint, 실제 per-unit evidence 저장, Job 예산/복구, 고정 렌더 환경·출력 정확성, 권리 승인 장기 저장은 미완료. 현재 writer 256단위 및 5524행 시험으로 전체 운영 승인 금지. 원본·잠금·운영 DB·main 변경 없음. 다음 작업 P02-B01부터.

[기계 판독 증거](PREFLIGHT_P04_DISPATCH_CLOSURE.json).
