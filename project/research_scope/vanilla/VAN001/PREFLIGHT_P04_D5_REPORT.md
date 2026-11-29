# VAN-001 P04-D5A/B 잔여 표본과 공식 Tint 함수 검증

[잔여 감사 #46256808123](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46256808123) SUCCESS, job 141327155060, 공식 진단 141327155230, commit c2f0abe713bbb1a0d809f5bbf2ad92ab284c937b. [Tint #46257044437](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46257044437) SUCCESS, job 141327909322, commit df56308d983e76b1c75088d10df5572599fbde34. 원본 7,592 option / 73,610 face 재현. 잔여 2,405 sample ID 및 178 provider ID 전수 재생성, 개별 원장 보존.

- 좁은 UV: 176/176 모두 압력판 down 모델(heavy 60, light 60, 기타 56). 정확한 center가 없지만 UV rectangle과 texel interior 교점으로 대체 가능. 실제 Blender UV/독립 PNG index/RGBA 통과. 원래 경계의 정확한 결과 아님.
- Tint 583면/1,749 표본 raw PNG index/RGBA 비교 모두 일치(원래 1,438, 대체 311), 비교 전체 54 texture-frame. 실제 최종 색상 미승인.
- 퇴화 160면/480 표본 (mangrove propagule 432, pitcher plant 48), 기존 공식 null 근거와 일치, HOLD. 178 provider option 중 77 item special context, 101 no elements/runtime unknown. 아이템 special이 블록 렌더 근거 아님.
- 공식 JAR/mapping 검증, default 등록 28 blocks의 실제 bytecode bootstrap lambda 매핑. 11개 no-world lambda × 3 tint index=33/33 직접 호출/독립 참조. 1,395 표본에 해당하는 no-world fallback 확인, 246 state required(줄기/레드스톤), 108 default 등록 부재 정적 관찰. 실시간 registry/바이옴/실제 셰이더 미검증. 1,749 tint HOLD 유지.
- 이전 218,425+176=218,601/220,830 제한 표본 PASS, HOLD 2,229(1,749 tint +480 degenerate), 별도 provider option HOLD 178. P04 PARTIAL. 본 연구 11-B 착수 금지.

[근거 JSON](PREFLIGHT_P04_D5_EVIDENCE.json) 및 잔여 ID 원장 7개, provider 원장 1개. 원본/범위/계획/운영 DB 불변, main 미병합. 아티팩트 ZIP 직접 다운로드 없음, 실제 로그/메타데이터 검토. 다음 D5C 제한 Tint 적용·렌더/상태 색상 시험 및 지원하지 않는 형식의 명시 HOLD, P04 독립 심사.
