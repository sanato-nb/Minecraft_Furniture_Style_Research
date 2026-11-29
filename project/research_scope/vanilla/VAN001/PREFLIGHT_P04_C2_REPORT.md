# VAN-001 P04-C2 독립 텍스처 참조 및 경계 표본 재시험

[Actions #46229378895](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46229378895) SUCCESS, job 141241558119, commit ef0c34b1e076ea449e0c7f32eeb8170aa3d4bf84. 실제 Blender 4.0.2. 원본 및 B1/B3/C1 pin 확인. 7,592 옵션, 73,610 face occurrence 재현. 고유 binding 19,943 / 적용 73,610 일치: 직접 73,604, 경로/atlas 미해결 6. 두 구현의 판정 일치이지 미해결 참조 승인 아님. C1의 provider HOLD 178 옵션 유지.

- 합성 12 lock×17 rotation×6 face×4 UV rotation=4,896 사례, 19,584 loops; 최대 오차 1.1920928955078125e-7, lock 미적용 대비 13,600 loops 차이. 공식 개별 행렬 합성 및 실제 mesh 대조, 게임 최종 bake 아님.
- 기존 내부 표본 147,827 동일 분모 재검증, 경계 64,969 중 중심 대체 64,793 일치, 176 HOLD. 전체 212,620/220,830, 잔여 HOLD 8,210 (메타/애니메이션 5,787, tint 1,749, 퇴화 480, 경로 18, 중심 없음 176). 같은 면에서 중심 대체이므로 원래 경계 자체의 정답은 아님. 대체 표본 중복 가능; 고유 texel 수 아님. 953 PNG. sample SHA 06f53e0be8271e839c11287c89c7dfe5564ea1f15ffdf99a8bd374dc93b917b3, result SHA bb12b64a4ee595c078d21e5cde9cf827450f9ee7e5de03edc3f5e4852eaa8708.
- 실제 렌더 PNG 비교는 별도 [fixture #46229515378](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46229515378) 진행 중(이 보고서 작성 시점), opaque acacia top face 및 vertical flip 실제 음성 렌더로 제한. P04 PARTIAL, 11-B 승인 없음.

집계 및 [근거 JSON](PREFLIGHT_P04_C2_EVIDENCE.json) 보존; 아티팩트 메타데이터 조회, ZIP 직접 다운로드 없음. 기존 원본, 범위, 계획, 운영 DB 불변, main 미병합.
