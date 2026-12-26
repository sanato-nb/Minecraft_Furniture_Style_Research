# 과거 연구 및 복원 자료 보관소

`legacy/`는 PR #141 병합 후 2026-12-22 main의 전체 Git 트리 그대로이다. 하위 경로와 모든 파일·blob을 보존하고, 최상위의 검색·탐색용 진입점만 새로 구성했다.

- 정리 전 main: [c990020f](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/tree/c990020f77ee3ed62bfea19e70579cb851b2298a)
- 원본 tree: `16513f7dc8a89bd0a0413c381cbd28adcbc886dd`
- [최종 정리 및 복원 검수](legacy/project/cleanup/R-H_FINAL_REVIEW_20261222.md)
- [과거 연구 이력](legacy/project/HISTORY.md)
- [원래 README](legacy/README.md) (병합 전 시점의 문구가 남은 역사 문서)
- [기존 하네스](legacy/harness/) · [기존 워크플로 9개](legacy/project/cleanup/retired_workflows/)
- [원본 경로 대응표 및 하위 폴더 한글 색인](PATHS.md)
- [최종 저장소 정리 및 과거 PR·브랜치 보존 색인](REPOSITORY_INDEX.md)
- [최상위 1.21.11 업로드 원본](../1.21.11/) — 보존 트리의 동일 Git 객체를 다시 연결했다. 기존 파일 내용은 변경하지 않았다.

역사적 문서·코드·카탈로그·해시 목록은 당시의 원래 루트를 기준으로 작성됐다. 원본 검증에서 경로가 필요하면 `archive/legacy/`를 루트로 사용한다. Git 루트 탐지, 고정 커밋 조회, 과거 GitHub 링크 등의 호환성은 별도 worktree(당시 커밋)에서 확보한다. 최신 수동 연구 도구의 기본 소스 경로는 이미 이전 트리로 연결되어 있다.

예전 `src/`, `scripts/`, `data/`, `docs/` 등을 찾을 때는 [이전 폴더 대응표](PATHS.md)에서 새 위치를 확인한다.

이동된 과거 GitHub URL은 현재 main에 직접 존재하지 않을 수 있다. 고정 커밋 또는 새 대응 경로를 사용한다. 이전 브랜치·커밋·PR·비공개 복원 입력은 삭제하지 않았으며 Git 이력을 재작성하지 않았다. 자동 연구 워크플로는 활성화하지 않았다.
