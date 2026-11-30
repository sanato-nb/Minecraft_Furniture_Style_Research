# VAN-001 P05 — 기존 렌더 읽기 전용 기초 검수

**PARTIAL_READ_ONLY.** 권리·장기 저장 위치 미승인 상태에서 신규 렌더 0개. 기존 P02 artifact 15347491158의 PNG 두 개 및 고정 원본 JSON만 읽기 전용 검사.

## 환경 식별
기존 Actions #46353544407 로그와 workflow 직접 확인: Ubuntu 24.04 runner label, Python 3.12.16 설정, Pillow 11.3.0/pypng 0.20220715.0 설치, Blender 4.0.2 (apt 4.0.2+dfsg-1ubuntu8), EEVEE 1 sample. Blender build_hash Unknown, apt 버전 미고정, 실행 바이너리 및 패키지 해시/정확 runner 이미지·그래픽 드라이버·장치·내장 Python/휠 해시 미확인. 환경 완전 고정 아님.

## 독립 실루엣 검사
잠긴 원본 commit에서 acacia_planks → cube_all → cube의 선언 요소 1개 (0,0,0)~(16,16,16), 6면, 회전 없음 확인. 기존 DB case_id 재계산 및 PNG hash 일치. 기존 Blender 코드를 호출하지 않고 고정 MC→Blender 좌표와 각 카메라 방향으로 직교 투영 후 픽셀 중심 ray와 중심 단위 큐브 AABB 교차를 계산. 예상 scale 1.8371173070873839. 알파 0/255 비교.

| 시점 | 전체 픽셀 | 예상/실제 불투명 | 불일치 |
|---|---:|---:|---:|
| ISO_NE | 65,536 | 33,736 / 33,736 | 0 |
| ISO_SW | 65,536 | 33,736 / 33,736 | 0 |
| 합계 | 131,072 | 67,472 / 67,472 | 0 |

각 마스크 SHA256 16b3d652be2fdcd3d5cc64ad481c1944d5df9dbb50224b5cdc1d7239efe40bce. 대칭 큐브이므로 두 마스크 동일한 것은 정상이며 방향·텍스처 정확성까지 증명하지 않는다. RGB/UV·가림·셰이더·애니메이션·기타 형상/상태 및 2 Job 렌더 저장 검증 미실행. 기존 128 HOLD 유지. 환경 고정 및 승인 저장소 선행 조건 필요.

[기계 판독 근거](PREFLIGHT_P05_READ_ONLY_AUDIT.json).
