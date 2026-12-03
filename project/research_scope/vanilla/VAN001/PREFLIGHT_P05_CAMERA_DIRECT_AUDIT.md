# VAN-001 P05-F 카메라 교정 후보 실물 검수

[Actions #46454524243](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46454524243) / job 141973730833 SUCCESS, 시험 commit d6bae40b685e4df432631d373cc92a5b53858859. 정확성 판정 HOLD_CAMERA_INTERVENTION. 합성 34 렌더, 실제 Minecraft 0.

## 고정 시험 결과
| 항목 (각 114,688 중심 픽셀) | 기존 | 직접 Euler | 직접 quaternion |
|---|---:|---:|---:|
| 카메라 기저 최대 절대오차 | 1.340661662e-7 | 2.989089143e-8 | 4.924222841e-8 |
| CPU 면/색 불일치 | 1/1 | 0/0 | 0/0 |
| 실제 RGBA 불일치 | 3 | 2 | 2 |
| 관측 면 불일치 | 2 | 2 | 2 |
| 관측 UV 경계 초과 | 3 | 2 | 3 |
| 알파 불일치 | 0 | 0 | 0 |

(87,73) 양 후보 모두 최종 RGBA 회복. Euler는 별도 UV 관측도 범위 내; quaternion은 U=1.0000001192092896으로 UV 초과 잔존. (59,78) base top→front, (58,33) upright top→right 모두 검정 RGBA 오류 지속. **두 후보 모두 전체 정확성 미충족.**

## 독립 실물 감사
ZIP 15395842035, 54개 구성 파일, CRC 및 GitHub SHA256 확인. 42개 후보 출력 파일 해시 확인, 14 PNG 이중 디코딩, EXR 8,257,536채널 실제 float buffer 정확 일치, 14개 중심 RGBA 및 기대 해시와 집계 독립 재계산. 이전 stage ZIP과 geometry/UV 정확 일치, 14 위치·projection 동일, 8개 초기 파일 바이트 일치. CPU sensitivity 결과도 이전 저장 JSON과 바이트 일치. 검사 스크립트 및 결과 해시는 JSON에 기록(스크립트는 로컬 제공, Git에는 미반영).

기존 scope/plan 및 P05 판정 유지. Euler가 제한 시험에서 더 나은 후보이나 운영 채택 아님. 고정 후보 시험 종료, 추가 camera 각도 튜닝 금지. 실제 GPU 내부 면 선택 원인 확정 불가. P05-F 5/6 제한 통과, P05 PARTIAL_READ_ONLY, P03 PARTIAL, P06 NOT_EXECUTED, 11-B BLOCKED. 최초 식별자 충돌 commit 실행은 증거에서 제외. 기존 렌더러/원본/256×256/main/운영 DB 변경 없음. 다음 후보: 기존 두 면 선택 오류의 명시적 삼각형 coverage 비교 또는 환경·권리 관문 검토.

[기계 판독 증거](PREFLIGHT_P05_CAMERA_DIRECT_AUDIT.json).
