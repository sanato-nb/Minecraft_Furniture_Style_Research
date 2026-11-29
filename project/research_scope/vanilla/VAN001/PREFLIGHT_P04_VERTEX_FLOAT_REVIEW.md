# VAN-001 P04 독립 float32 정점 교정 — 2026-11-29

시험 커밋 bebde1580130b884b21c4aaeeebcd7a157fe4edb. 기존 범위/실행계획 및 이전 보고서 보존.

## 실제 실행
[D4 정점 교정 #46271743060](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46271743060), job 141373972204 SUCCESS. 원본 JSON에서 독립적으로 binary32 각도/행렬/rescale 및 개별 곱셈·덧셈을 계산한다. 공식 결과 행렬은 후보 입력이 아니라 비교 전용이다. 기존 double 후보도 동일 시험에 유지.
- 30/30 기존 공식 요소 행렬 fixture 정확 일치.
- 10,832 고유 기하, 73,610 적용 면, 294,440 정점 기록, 883,320 좌표 성분 숫자 정확 일치, 최대 성분 오차 0.0. 부호 있는 0의 bit 구분은 미검사.
- 명확 방향 70,014, 이전 동률 3,436, 퇴화 null 160 모두 일치. 이전 126 불일치 전부 회복, 신규 방향 오류 0. 퇴화 null은 방향 반환의 재현이지 유효 면 렌더 승인 아님.
- FMA 후보는 64 방향 및 324 적용 면 좌표 불일치로 구별된다. 실제 모든 하드웨어 FMA 동작을 입증한 것은 아님.
- 동일 시험 커밋 관련 P04/TV001 workflow 검토 시 18/18 SUCCESS.

## 원장
아티팩트 15314278029 직접 다운로드, CRC 및 ZIP SHA256 일치. 내부 6개 파일 SHA256 보존. 이전 82 고유 불일치/126 적용 면과 새 교정 원장의 ID, 적용 위치, 원본 blob, 이전 및 공식 방향 전부 대조, 새 정점과 공식 정점 정확 일치. 이전 두 HOLD/대조 원장 byte 동일. 30일 전송물, 권리 승인 장기 저장은 별도.

## 판정
고정 입력 및 환경의 정점/방향 후보 비교는 PASS_BOUNDED; P04 전체 PARTIAL. 이전 정수 색상 exact HOLD, UV 표본 HOLD, 퇴화 및 미지원 기록과 역사 판정 보존. 11-B BLOCKED. 전체 baked quad/UV/atlas/culling/world 및 운영 writer 미검증. 다음은 검증된 방향 및 셰이더 후보의 환경/원본/증거 고정과 fail-closed 실제 검증기 통합이다. 근거 없는 PASS 금지.

[기계 판독 근거](PREFLIGHT_P04_VERTEX_FLOAT_REVIEW.json).
