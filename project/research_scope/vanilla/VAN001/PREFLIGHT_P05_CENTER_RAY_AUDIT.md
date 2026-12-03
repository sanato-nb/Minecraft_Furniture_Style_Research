# VAN-001 P05-F 동일 중심 광선 정밀도 후속 진단 결과

시험 commit 2eb46c56b93a8cd6aef1f6acca67572afd5e468c, [Actions #46446901203](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46446901203) Job 141946628759 SUCCESS. 고정 시험 기준, scope 및 plan blob 유지. 판정 **HOLD_CENTER_RAY_MISMATCH**.

| 배율 | 해상도 | 중심 픽셀 | RGBA 불일치 | 완전 일치 위치 | 알파 불일치 |
|---|---|---:|---:|---:|---:|
| 1 | 128×128 | 114688 | 5 | 2/7 | 0 |
| 3 | 384×384 | 114688 | 3 | 4/7 | 0 |
| 9 | 1152×1152 | 114688 | 3 | 4/7 | 0 |

합성 렌더 25개(조립 21+기존 초기화 4), 실제 Minecraft 신규 렌더 0. ZIP 15391144621 직접 다운로드·CRC·GitHub SHA256 일치·30개 구성원 확인. 별도 NumPy 역회전 slab oracle과 Pillow/OpenCV 디코딩으로 21 PNG의 중심 RGBA·불일치 위치 및 기대/실제 값·해시 전부 CI 대조. 기존 7 PNG 및 기대 해시 7/7 대조. 3/9배 중심 해시 7/7 동일. 한 채널 해시 변화 및 중심 위치 이동 대조 확인(운영 오류 차단 승인 아님).

3/9배에서 offset -0.0005, 0의 (58,33) 해소. -0.02 (59,78), -0.002 (87,73), +0.0005 (58,33) 검정 RGBA 잔존. 3배 이상에서 추가 개선 미관측. 해상도 증가는 최종 교정으로 채택하지 않음. 이번 시험은 고해상도 면 ID·float UV 미출력이며 내부 원인 확정 아님. 고정 7×3 시험 종료, 무한 배율 확대 금지.

엄격 환경 재확인: 직전 종료 head의 Actions #46438118636 / job 141915508376은 339/339 라이브러리 해시 일치 및 20 필드 비교 중 플랫폼만 Azure 1020→AWS 1018 불일치로 HOLD. 기존 후보 변경 및 승격 없음.

P05-F 5/6 제한 통과 유지, P05 PARTIAL_READ_ONLY, P03 PARTIAL, P06 NOT_EXECUTED, 11-B BLOCKED. 기존 256×256 규격·원본·운영 DB·main 불변. 실제 Minecraft 128 HOLD 및 TV001 역사 판정 보존. 다음 후보: 잔여 3좌표 정점 float32 변환·면 선택·UV 보간 분리 진단. [기계 판독 증거](PREFLIGHT_P05_CENTER_RAY_AUDIT.json).
