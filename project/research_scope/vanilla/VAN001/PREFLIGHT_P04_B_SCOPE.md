# P04-B 1차 공식 계산 기준 시험

범위/계획 불변. P04-A 실제 관측 29 상태 조합, 13 UV-lock 조합 및 17 요소 회전 형식 검증을 위한 공식 계산 참조 확보. 고정 JAR/metadata/필요 Java library SHA 검증 후 FaceBakery 기본 UV, 면 corner와 UV 순서, BlockModelRotation의 상태/UV-lock 행렬, element rotation codec/matrix 후보만 직접 호출. Minecraft main/bootstrap/클라이언트 실행 금지, 원본 JAR/library 재배포 금지. 결과 행만 저장. 16 x/y 조합은 관측 조합을 포함한 기술 fixture이며 연구 분모 추가 아님. 공식 호출 실패나 codec 미지원은 HOLD, 성공 자체도 Blender mesh 정확성 승인 아님. 다음 비교 시험에서 독립 분석기·mesh와 실제 비교.
