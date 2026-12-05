# 자료 범위 계약 v1.0
SOURCE_LOCK.json의 기존 branch head 147개, main, PR139 고정. 고유 파일 수는 ENC-05에서 산출한다.
|ID|포함|제한|
|---|---|---|
|S01|기존 Minecraft Furniture Style Research의 모든 고정 ref 및 연구 관련 과거 PR/commit 참조: 1.21.11, research,data,docs,project,registry,handoff,inbox,harness,src,scripts,tests,.github, 최상위 파일; 1-1~5, INT,H,TV,VAN|전수 목록화, 내용 중복 제거; 기준 이후 새 ref 자동 편입 금지|
|S02|기존 하네스·Python·SQLite schema/writer·렌더러·Actions·tests|렌더러 전면 개발 금지|
|S03|기존 로그, 검증 원장, 렌더 PNG, run/job/artifact metadata|접근·만료·권리 확인; 생성 성공≠정확성|
|S04|사용자 제공 2026-12-06 Codex 보고서; 보고된 430 후보/506 연결 자산의 접근 가능한 기존 코드·모델·검수|보고서와 원본 검증 구분; 전면 재제작/재검수 금지; 로컬 원본·경로 공개 금지|
|S05|v0.6 계약, v0.2 명세, 13장 합의, VAN 실행계획, 인수인계, 현재 합의 및 접근 가능한 관련 채팅|채팅 전문 접근 미확인; 타 프로젝트 제외|
|S06|기존 고정 Minecraft Java 1.21.11, Another Furniture, Handcrafted, Macaw's Furniture, Adorn 및 기존 registry 연구 release|정확한 release/hash ENC-00/05 확인; 신규 release 연구 금지|
|S07|Blockbench/MCP, MC 모델 형식, Blender/기존 렌더러, SQLite 기술 근거|필요한 구현 근거만; 엔진 개발 금지|
|S08|PZ 가구 타일·TMX에서 방향/부품/점유/조립 관련 기존 근거|전체 타일 재분석·맵 변환 금지|
|S09|신규 바닐라/가구 모드|개편 이후 별도 scope, 이번 개편 제외|
ENC-00 기존 상태 고정. ENC-01/02 S04~08 필요한 부분만 참조. ENC-05 S01~06 목록화. ENC-06 승인 매핑만 ENC-07~09 사용. ENC-10 기존 하네스와 승인 DB 연동. ENC-11 고정 fixture 검증. ENC-12 기존 VAN 범위·승인 조건 보존.
ENC-05에서 고정 tree의 ref/path/blob/size 및 접근성, DB, 원장, 문서, 미디어, 관련 PR/run/artifact를 목록화. truncation/페이지·LFS·만료·권리 불명 기록. 역사 자료는 기존 원장·보고서·PR의 관련 고정 참조만(전체 Git 역사 무제한 탐색 제외). 동일 bytes는 1회 분석하고 모든 ref/path/release/문맥 보존. Git blob과 실제 파일 SHA256 구분. 유사≠동일. 최종 분모 ENC-05-K에서 고정; 참조 수와 고유 자료 수 분리. 필요한 누락 직접 참조는 개정 근거와 승인 후만 추가.
제외: 신규 모드 본격 연구, 최신 MC 전체 연구, 기존 506 자산 전면 재제작, PZ 전체 분석/맵 변환, 엔진 개발, 별도 기능 구현, 무조건 재검증, AI 학습/파인튜닝, 유료 AI API.
