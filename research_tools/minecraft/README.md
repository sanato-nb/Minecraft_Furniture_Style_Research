# 수동 연구 및 검증 도구

기존 연구 자료에서 필요한 정보를 수동으로 조회·검증하는 읽기 전용 도구 모음이다. 기본 소스 루트는 `../../archive/legacy/`의 원본 Git 트리이며, 원본 모듈 7개 blob 해시를 검사하고 실행한다.

## 사용 (저장소 최상위에서 실행)

```sh
python -m pip install -r research_tools/minecraft/requirements.txt
python research_tools/minecraft/manual_research.py --help
python research_tools/minecraft/test_manual_research.py
```

- [실행 및 의존성 가이드](REUSE_GUIDE.md)
- [전체 도구 카탈로그 CSV](TOOL_CATALOG.csv): 904개 고유 코드·SQL 등 후보 경로 / 915개 버전.
- [462개 코드 의존성 기록](DEPENDENCY_AUDIT.csv)
- [원래 상세 도구 분류 문서](../../archive/legacy/research_tools/README.md)

카탈로그의 원본 경로·blob·고정 출처 커밋은 기존 값을 유지한다. 현재 보존 트리의 파일은 그 경로 앞에 `archive/legacy/`를 붙여 탐색한다. 과거 다른 tip에만 있는 파일은 카탈로그의 고정 커밋에서 조회한다. 904개 후보 모두가 독립 실행 가능한 도구라는 의미는 아니다.

2026-12-26 게임별 경로 분리 이후 원래 Python 7개·SQL 4개 파일을 원격에서 받아 Git blob 해시를 모두 검증했고, 인공 fixture 기반 기존 7개 기능 + 4개 보호 확인을 다시 통과했다. 기존 실제 게임·운영 DB 전체 재현은 이번 변경 범위 밖이다.

기존 자동 운영 하네스, 원본 연구 스크립트, 테스트 및 정책 파일은 [보존 트리](../../archive/legacy/)에서 확인할 수 있다.

## Codex 실제 게임 촬영

- [인게임 F2 촬영 및 검수 인수인계](ingame_capture/README.md): 기존 촬영 방식, 공통 수집 도구 및 신규 수동 Actions 연동 계획. 실제 신규 모델 촬영은 아직 검증하지 않았다.
