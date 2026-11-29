# VAN-001 P04-B3 요소 회전·rescale 공식 계산 및 실제 메시 대조

[공식 클래스 진단 #46227064954](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46227064954), [실행 #46227188684](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46227188684), job 141234803253, commit 370779794ef6e79cae31b8082ef97ddea1343bb7, SUCCESS. 1.21.11 공식 JAR SHA256 1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd, 55개 의존성 개별 검증. hqd Codec 탐색 실패는 클래스 생성자 진단으로 해결. hqd$b 회전 전략, hqd$a Euler 생성자, hqd 3인자 생성자가 rescale matrix 계산; 회전 열별 최대 절댓값 역수 스케일. Minecraft main/bootstrap 미실행. 이전 192 FACE/STATE 공식 로그 행 완전 동일.

| 항목 | 실측 결과 |
|---|---|
| 공식 요소 행렬 및 pivot 적용 | 30/30 조합, 최대 성분 오차 1.0000000005838672e-7 |
| 실제 원본 회전 선언 요소 | 267/267 |
| 실제 회전 형식 | 17/17 |
| rescale 선언 | 97/97 |
| Blender 면/루프 | 781 / 3124 |
| 최대 메시 성분 오차 | 6.705522537231445e-8 |
| rescale 제거 시 차이 | 736 루프 |

Blender 4.0.2, 고정 원본 Git blob/size 확인. 원본 직접 재읽기, 공식 출력 행렬 기반 독립 mesh loop 비교. [공식 계산 수치](PREFLIGHT_P04_B3_OFFICIAL.tsv) 및 [기계 근거](PREFLIGHT_P04_B3_EVIDENCE.json). [아티팩트](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46227188684/artifacts/15295749019) 30일, ZIP 직접 다운로드 없음.

P04 PARTIAL 유지. 실제 선언 요소 전수 단독 변환에 한정, 상속 후 모든 적용 면/결합된 요소·상태 회전 및 UV-lock, 최종 baked 순서·culling/atlas/texel, 실제 게임 registry/codec은 미검증. 본 연구 11-B 시작 금지. 이전 29그룹/216면/864루프 및 TV001 회귀 근거는 B2에 보존. 운영 DB/원본/범위/계획 불변, main 미병합.
