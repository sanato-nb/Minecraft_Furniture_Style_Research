# VAN-001 P04-B1 공식 계산 참조 및 독립 대조

실제 [Actions #46220611916](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46220611916), Job 141214192889, commit 3e9b6e40c5c0255f2ab20fedfb6a63568c0d3170: success. 공식 client JAR SHA256 1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd, metadata SHA1 956b9b8bbce1d125e058b3f9a813f3fd448f1793; 55개 비네이티브 Java 라이브러리 검증 및 openjdk version "21.0.13.1" 2026-11-17 LTS. Minecraft main/bootstrap 실행하지 않음. 공식 JAR/라이브러리 불변·미배포.

- FaceBakery/face corner/default UV/면 회전: 6면×4회전×4 corner=96/96 일치.
- BlockModelRotation: 16 x/y 조합×6면=96/96 state matrix, 96/96 UV-lock inverse local matrix 일치. 최대 성분 오차 1.0000000005838672e-7, 허용 1e-6. 실제 관측 29 transform/13 lock 그룹을 포함하는 기술 참조. 중복 state matrix를 면별로 비교한 수치이며 독립 회전 종류 96개라는 뜻 아님.
- 공식 로그 수치와 독립 수학식을 별도로 계산하여 대조. 재현용 Python 검증기 추가; 새 코드 Actions 실행은 후속 검증 필요. element rotation hqd Codec 미검출 HOLD. 실제 모델별 mesh/texel, rescale, 최종 baked face 순서 및 TV001 회귀 미실행. P04 PARTIAL 유지.
- 초기 #46220412188 subprocess 실패, #46220478083 signed package 충돌, #46220550941 authlib linkage 오류. 시험 패키지 분리, 공식 비네이티브 라이브러리 해시 검증 추가 후 성공. 서명 검증 무력화나 원본 수정 없음.

[숫자 참조 TSV](PREFLIGHT_P04_B1_OFFICIAL.tsv) · [기계 판독 증거](PREFLIGHT_P04_B1_EVIDENCE.json). 다음 element rotation 공식 matrix 확보 및 실제 원본 mesh 대조. 11-B 착수 금지.
