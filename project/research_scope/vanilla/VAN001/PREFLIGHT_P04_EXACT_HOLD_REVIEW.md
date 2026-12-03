# VAN-001 P04 정확 판정 및 미지원 HOLD 후속 재심사 — 2026-11-29

시험 커밋 8a87589097c898f05d01b826880878d34c9b84cb. 기존 잠금 범위·계획 및 역사 보고서는 그대로 보존.

## 실행 결과
- [P04 독립 preflight #46264035280](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46264035280) SUCCESS. 9개 판정/중복 fixture 통과, 옵션 178·렌더 슬롯 350·표본 834의 원본 식별자/해시/HOLD 사유를 연결. 서로 다른 분모를 합친 1,362 기록은 완료율이 아니다.
- [D4B 공식 함수 #46264035184](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46264035184) SUCCESS. 10개 정확 판정 fixture 통과, 73,610면 중 명확한 방향 70,014 PASS, 근접 동률 3,436 및 퇴화 null 160 HOLD. 고유 HOLD 기하 1,020행에 3,596 적용 면 ID 연결. 공식 함수는 GeometryUtils.normal 및 finite 검사 뒤 enum 순서로 양의 내적 최대값을 엄격 비교한다. 독립 float 변환의 유일 방향 재현은 아직 미입증.
- [D4A 공식 셰이더 #46264035201](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46264035201) SUCCESS. 4,814,848채널 중 정수 half-up 참조 정확 일치 4,811,569, half-tie 3,279 HOLD, 기타 불일치 0. 2,946 UV 표본의 5 progress 검사 중 표본 단위 2,307 정확 일치, 639 HOLD. 모든 차이 채널의 texture/frame pair/progress/x/y/channel ID와 원본 blob·메타데이터 blob 및 실제/참조값 연결. 모든 차이는 정확 half-tie에서 기대보다 1 낮음. GL RGBA8 변환 및 float 반올림의 환경 독립적 정확 기준 미입증, 허용 오차 기준을 낮추지 않음.
- [TV-001 #46264035243](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46264035243) SUCCESS, 형상 25/25, 종료 회귀 14/14, 역사 전체 PARTIAL 유지. 동일 시험 커밋 관련 회귀 18/18 SUCCESS.

## 독립 근거 재대조
아티팩트 ZIP 3개(15310389509, 15311198241, 15310873347) 직접 다운로드 및 CRC, ZIP SHA256 GitHub metadata 일치, 4개 JSONL의 SHA256 로그 일치, 행수/고유 ID 대조 완료. half-tie 3279개 수식·실제값 및 표본 HOLD 639개의 채널 ID 참조 무결성 확인. 전체 원장 ZIP은 30일 전송물이며 Git에 영구 행 전체를 추가하지 않음; 시험 커밋 재현 및 P06 권리 승인 장기 저장 필요.

## 판정
P04 PARTIAL. 기존 제한 표본 219,996/220,830 및 HOLD 834 기록 보존하되 그 중 D4 제한 통과 2,946개에서 639개는 exact HOLD임을 별도 기록. 기존 제한 수치를 전체 exact PASS로 승격하지 않는다. 원래 범위와 분모, 정확 기준 불변. 실제 월드 Tint·퇴화·특수 렌더·atlas/culling 및 실제 writer 미검증. 11-B 착수 금지. 첫 시도 #46263814025는 함수 이름 충돌 TypeError로 실패, 동일 회귀 재실행에서 수정 확인. 다음은 남은 정확 기준 및 운영 검증기 통합 검토이며 P02/P03/P05/P06은 기존 판정 유지.

[기계 판독 근거](PREFLIGHT_P04_EXACT_HOLD_REVIEW.json).
