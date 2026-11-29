# VAN-001 P04 근거 재심사 — 제한 검증과 정확성 관문 분리

검토 head bf5b480fd4e8bc189b0ed59c049f8b3ab2a19b84, 범위 blob f062658c88c404393befbe3cb7a796f6fb94a0f0, 계획 blob 0a6fa978c55678680e84cceeb7fc70ba18a84521. 잠금 조건: 원본 독립 구조/UV/상태/PNG oracle, 기본 UV 6면 및 실제 회전·uvlock 조합, 음성 fixture와 TV001 재검증, 미지원 형식 명시 HOLD. 별도 근거 재대조이며 외부 독립 검수자 승인은 아님.

- 동일 시험 head d12bb55584e1f2d0dd202c366dc8576e690e3deb의 P04/TV001 workflow 18/18 SUCCESS. TV001 #46258620311 geometry 25/25 및 회귀 14/14, 전체 PARTIAL 유지.
- D5 잔여 원장 7개 2,405행, D5C Tint 원장 4개 1,749행, provider 원장 178행: 저장된 원장 12개를 실제 job 로그와 다시 읽어 바이트 수준 문자열 대조, 모두 일치. 기존 Tint HOLD ID 집합과 D5C ID 집합 동일.
- 219,996/220,830 제한 표본 PASS, 834 HOLD(상태 246, 미등록 의미 108, 퇴화 480); 별도 provider 옵션 178 HOLD. no-world 조건의 제한 PASS이지 전체 world 색상 승인 아님.
- 잠금 계획의 픽셀 채널 및 방향 정확 일치 기준과 D4 제한 결과를 구분: D4A exact half-tie 3,279 채널에서 1 LSB 차이; D4B 근접 방향 동률 3,436면은 후보 집합 일치만 확인. 기존 D4 bounded 시험 결과를 유지하되 exact PASS로 승격 금지. 정확 기준 재현 또는 명시 HOLD/실제 oracle fail-closed 판정 연결 필요. 전체 게임 부트스트랩이나 연구 범위 확대 요구 아님.

**판정 P04 PARTIAL 유지.** 18 workflow success나 제한 표본 비율을 관문 전체 PASS로 간주하지 않음. 본 연구 11-B 금지. 원본·잠금 계획·운영 DB·main 불변. artifact ZIP 직접 다운로드 없음. [기계 판독 근거](PREFLIGHT_P04_GATE_REVIEW.json).
