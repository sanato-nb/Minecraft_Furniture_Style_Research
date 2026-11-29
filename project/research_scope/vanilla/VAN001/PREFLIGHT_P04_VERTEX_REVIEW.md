# VAN-001 P04 공식 정점 생성 대조 — 2026-11-29

시험 커밋 befbc6c1508c78627a36636985cf55501063a50a. 범위와 실행계획 잠금 불변.

## 실행
- [D4 공식 정점/방향 #46269089278](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46269089278), job 141365687958 SUCCESS. Java는 원본 JSON의 상태 옵션과 부모 모델을 직접 읽고 공식 모서리 선택, 요소 행렬, pivot 및 상태 변환 helper를 호출한다. Python 독립 signed matrix 계산과 대조. 10,832 고유 기하 면에 73,610 적용 면, 294,440 정점 기록 대응. 고유 key의 대표 입력을 공식 Java에 전달하며, 모든 적용 면에서 별도 Java 호출했다는 뜻이 아님.
- 정점 좌표 73,610/73,610 허용 오차 1e-6 이내, 최대 성분 오차 약 1e-7. 요소 회전 면 5,033. 명확 방향 70,014/70,014, 이전 동률 3,310/3,436 일치, 126 불일치, 퇴화 null 160/160 일치. 공식 정점을 동일 방향 계산에 전달하면 73,610/73,610 일치. 좌표 오차 통과가 이산 방향 일치를 보장하지 않음을 실제 입증.
- [TV-001 #46269089282](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46269089282) 및 관련 P04/TV001 18/18 SUCCESS. TV001 기존 PARTIAL 유지.

## 원장 직접 검증
아티팩트 15313266653 ZIP 직접 다운로드, CRC 및 GitHub SHA256 일치. 4개 내부 파일 SHA256 보존. 기존 HOLD 원장과 새 원장의 1,020 고유 ID 및 3,596 적용 면 membership 전부 동일. 82 고유 기하 / 126 적용 면의 새 공식 방향 불일치는 기존 공식 방향이 달라진 집합과 정확히 같다. 불일치 9개 provider: big_dripleaf_full_tilt 4, brewing_stand_bottle2 2, brewing_stand_empty2 2, flowerbed_1 24, flowerbed_2 24, flowerbed_3 32, flowerbed_4 8, lever 4, tripwire_hook 26. 퇴화 null 160 별도. 원장 status HOLD는 미해결 기록이며 이산 방향 후보 비교 자체는 126건 FAIL로 해석한다. 좌표 오차를 이유로 완전 PASS 승격 금지.

## 판정 및 다음
P04 PARTIAL, 본 연구 11-B BLOCKED. 기존 exact HOLD 및 shader 환경 한정 진단을 보존. 실제 전체 baked quad/UV/atlas/culling/world 및 운영 writer 통합은 완료되지 않음. 다음 작업은 82 고유 불일치의 float32 공식 행렬 생성 및 연산 순서 조사, 전체 고정 분모 재시험, fail-closed 검증기 연결. 장기 권리 승인 보존은 P06 별도.

[기계 판독 증거](PREFLIGHT_P04_VERTEX_REVIEW.json).
