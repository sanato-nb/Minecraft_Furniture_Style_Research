"""Publish original F2 evidence and archive an owner-submitted visual review."""

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlencode
from urllib.request import urlopen
from zipfile import ZipFile

from select_furniture import DETAIL_SHOTS


REPO = "sanato-nb/Minecraft_Furniture_Style_Research"
TOOL_PATH = "research_tools/minecraft/ingame_capture"
FACINGS = ("north", "east", "south", "west")
IDS = dict(zip(
    ("green_dining_chair", "small_wooden_table", "large_oak_table", "oak_wardrobe",
     "large_metal_shelves", "red_comfy_couch", "large_oak_bed", "chrome_sink", "small_blue_lamp"),
    ("RW-144", "RW-346", "RW-191", "RW-265", "RW-187", "RW-304", "RW-190", "RW-070", "RW-335"),
))
STATES = {"pass": "통과", "fix": "수정 필요", "hold": "판단 보류"}
SHA = re.compile(r"[a-f0-9]{40}")
SHA256 = re.compile(r"[a-f0-9]{64}")
PNG = b"\x89PNG\r\n\x1a\n"


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def refs(run_id, attempt):
    ref = f"evidence/f2-{run_id}-{attempt}"
    return ref, f"https://raw.githubusercontent.com/{REPO}/refs/heads/{ref}", f"https://github.com/{REPO}/blob/{ref}"


def prompt(manifest, raw, github):
    run_id, attempt, commit = (manifest[key] for key in ("run_id", "attempt", "commit"))
    title = f"[Furniture F2] {run_id}/{attempt}"
    issue_url = f"https://github.com/{REPO}/issues/new?" + urlencode({"title": title})
    example = {"run_id": run_id, "attempt": attempt, "commit": commit,
               "results": [{"fixture": manifest["models"][0]["fixture"], "status": "hold", "findings": ["확인 필요한 부위"]}]}
    bench_detail = [
        model["fixture"] for model in manifest["models"]
        if model["capture_profile"] == "detail" and model["fixture"] in ("rw_118", "rw_211")
    ]
    focus = (
        "근접 비교는 한 줄이고 패널의 방향 라벨을 따른다. 싱크대는 배수구와 볼 내벽, 램프는 갓 아래 확산판과 소켓을 확인해. "
        "RW-144는 가로대·세로살과 방석, RW-187은 측면 대각선 지지대, RW-070은 하부장 없는 촬영 조건을 확인해."
    )
    if bench_detail:
        focus = (
            "동·서 근접 F2 원본을 열어 RW-118의 양쪽 팔걸이 스크롤 접합·세부 UV와 "
            "RW-211 반통나무 양끝의 나이테 UV·껍질 경계를 해당 모델별로 확인해. "
            "이전 벤치 9종 판정은 이슈 #171에 있어. 이번 manifest에 없는 모델의 판정은 갱신하지 마."
        )
    return f"""# Instant용 가구 인게임 검수

아래 GitHub 자료를 이 채팅에서 직접 열어 검수해 줘. 사용자에게 ZIP이나 이미지 첨부를 먼저 요구하지 마.
이미지를 실제로 열 수 있는 도구가 있는지 먼저 확인해. 링크에 접속할 수 있어도 이미지 픽셀을 볼 수 없다면 해당 모델을 판단 보류로 두고 필요한 F2 방향을 적어 줘.

- 촬영 실행: https://github.com/{REPO}/actions/runs/{run_id}
- 모델, 텍스처, 방향별 F2 원본과 비교 이미지 목록: {github}/manifest.json
- 목록의 직접 읽기 링크: {raw}/manifest.json
- 촬영 입력 커밋: `{commit}`

목록의 고정 커밋 경로에서 각 모델 JSON과 텍스처를 확인하고 공개 PNG를 실제로 열어 봐. 기본 비교 이미지는 왼쪽 위부터 북·동, 아래는 남·서야. 방향, 형상, 재질, 누락 텍스처, UV, 관통·틈, 배경 간섭을 확인해. 해상도가 부족하면 해당 방향 원본을 열어. {focus}
실제로 본 근거를 모델별 한 줄로 쓰고 판정은 `pass`(통과), `fix`(수정 필요), `hold`(판단 보류)로 기록해. 수정 제안은 방향·부위·근거를 포함해 최대 3개야. 게임 기능은 이 사진만으로 판정하지 마. 검수 결과 외에는 저장소를 변경하지 마.

보고 형식 예시(실제 결과로 채울 것)
```json
{json.dumps(example, ensure_ascii=False, separators=(",", ":"))}
```

GitHub 쓰기 도구가 있다면 결과 JSON만 이슈 본문에 넣고 제목을 `{title}`로 등록해. 실제 이슈 URL을 확인한 뒤 알려 줘. 표준 Instant GitHub 앱처럼 읽기 전용이면 `{issue_url}&body=` 뒤에 JSON을 UTF-8 URL 인코딩한 값을 붙여서 **검수 결과 등록** 링크를 한 개 만들어 줘. 도구가 있으면 URL 인코딩을 계산하고, 완성된 링크에는 로그인 주소나 토큰이 들어가지 않게 해. 결과를 링크에 넣기 위해 소견을 짧게 요약하되 검수한 모든 모델을 포함해. 사용자는 미리 채운 이슈를 열어 제출만 하면 돼. GitHub에 쓰기가 되었다고 확인할 수 없으면 등록 완료라고 말하지 마.
"""


def publish(source, out, run_id, attempt, commit):
    if not SHA.fullmatch(commit):
        raise ValueError("Invalid input commit")
    ref, raw, github = refs(run_id, attempt)
    out.mkdir(parents=True, exist_ok=True)
    archive = ZipFile(source) if source.is_file() else None
    try:
        names = archive.namelist() if archive else [
            p.relative_to(source).as_posix() for p in source.rglob("report.json")
        ]
        def read(path):
            return archive.read(path) if archive else (source / path).read_bytes()

        models = []
        observed = set()
        for name in sorted(path for path in names if PurePosixPath(path).name == "report.json"):
            prefix = PurePosixPath(name).parent.as_posix()
            if not re.fullmatch(rf"furniture-native-f2-{run_id}-[a-z][a-z0-9_]{{0,63}}", prefix):
                raise ValueError(f"Invalid artifact folder: {prefix}")
            report_bytes = read(name)
            report = json.loads(report_bytes)
            fixture = report["fixture"]
            if (fixture in observed or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", fixture)
                    or prefix != f"furniture-native-f2-{run_id}-{fixture}"
                    or report["input_commit"] != commit or report["minecraft_version"] != "1.21.11"
                    or any(not SHA256.fullmatch(report[key]) for key in ("model_sha256", "texture_sha256"))):
                raise ValueError(f"Invalid report for {fixture}")
            captures = report["captures"]
            profile = report.get("capture_profile", "standard")
            if profile == "standard" and report.get("four_facing_states_verified") is True:
                facings = FACINGS
            elif profile == "detail" and fixture in DETAIL_SHOTS and report.get("requested_facings_verified") is True:
                facings = DETAIL_SHOTS[fixture][1]
            else:
                raise ValueError(f"Invalid capture profile for {fixture}")
            if tuple(row["facing"] for row in captures) != facings:
                raise ValueError(f"Unexpected capture directions for {fixture}")
            observed.add(fixture)
            target = out / fixture
            target.mkdir()
            (target / "report.json").write_bytes(report_bytes)
            comparison = read(f"{prefix}/instant-comparison.png")
            if not comparison.startswith(PNG):
                raise ValueError("Expected a comparison PNG")
            (target / "comparison.png").write_bytes(comparison)
            images = {}
            for row in captures:
                facing, capture = row["facing"], row["capture"]
                file = f"{facing}.png"
                if capture["file"] != file or row["server_state_verified"] is not True:
                    raise ValueError("Capture provenance mismatch")
                content = read(f"{prefix}/native/{facing}/{file}")
                if not content.startswith(PNG) or sha256(content).hexdigest() != capture["sha256"]:
                    raise ValueError(f"F2 hash mismatch: {fixture}/{file}")
                (target / file).write_bytes(content)
                images[facing] = f"{raw}/{fixture}/{file}"
            assets = f"https://github.com/{REPO}/blob/{commit}/{TOOL_PATH}/fixtures/{fixture}"
            models.append({
                "id": IDS.get(fixture, fixture.upper().replace("_", "-") if re.fullmatch(r"rw_\d{3}", fixture) else fixture),
                "fixture": fixture, "version": commit[:12],
                "model": f"{assets}/model.json", "texture": f"{assets}/texture.png",
                "model_raw": f"https://raw.githubusercontent.com/{REPO}/{commit}/{TOOL_PATH}/fixtures/{fixture}/model.json",
                "texture_raw": f"https://raw.githubusercontent.com/{REPO}/{commit}/{TOOL_PATH}/fixtures/{fixture}/texture.png",
                "model_sha256": report["model_sha256"], "texture_sha256": report["texture_sha256"],
                "report": f"{github}/{fixture}/report.json", "comparison": f"{raw}/{fixture}/comparison.png",
                "capture_profile": profile,
                "native_f2": images,
            })
        if not models:
            raise ValueError("No complete F2 reports")
        manifest = {"schema": 1, "run_id": run_id, "attempt": attempt, "commit": commit,
                    "minecraft": "1.21.11", "models": models}
        write_json(out / "manifest.json", manifest)
        (out / "INSTANT_PROMPT.md").write_text(prompt(manifest, raw, github), encoding="utf-8")
        result = ["# 가구 인게임 F2 검수", "", f"[Instant용 프롬프트]({github}/INSTANT_PROMPT.md)",
                  f"[촬영 기록과 입력 모델]({github}/manifest.json)",
                  f"[Actions 실행](https://github.com/{REPO}/actions/runs/{run_id})", ""]
        for model in models:
            result.extend([f"## {model['id']} · {model['fixture']}", "",
                           f"![{model['fixture']} 방향별 비교]({model['comparison']})", ""])
        (out / "README.md").write_text("\n".join(result), encoding="utf-8")
        return ref
    finally:
        if archive:
            archive.close()


def ingest(event, out):
    issue = event["issue"]
    owner = REPO.split("/")[0]
    if event["repository"]["full_name"] != REPO or issue["user"]["login"] != owner or event["sender"]["login"] != owner:
        raise ValueError("Review must be submitted by the repository owner")
    match = re.fullmatch(r"\[Furniture F2\] ([1-9]\d{0,19})/([1-9]\d{0,5})", issue["title"])
    if not match:
        raise ValueError("Invalid issue title")
    run_id, attempt = map(int, match.groups())
    packet = json.loads(issue["body"])
    commit = packet["commit"]
    if packet["run_id"] != run_id or packet["attempt"] != attempt or not SHA.fullmatch(commit):
        raise ValueError("Review and issue identifiers differ")
    ref, raw, github = refs(run_id, attempt)
    with urlopen(f"{raw}/manifest.json", timeout=20) as response:
        manifest = json.load(response)
    if any(manifest[key] != value for key, value in {"run_id": run_id, "attempt": attempt, "commit": commit}.items()):
        raise ValueError("Review does not match the published evidence")
    lookup = {m["fixture"]: m for m in manifest["models"]}
    rows = packet["results"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= len(lookup):
        raise ValueError("Invalid number of review results")
    out.mkdir(parents=True, exist_ok=True)
    written = []
    used = set()
    for row in rows:
        fixture, status, findings = (row[key] for key in ("fixture", "status", "findings"))
        model = lookup[fixture]
        if (fixture in used or status not in STATES or not isinstance(findings, list) or len(findings) > 3
                or (status != "pass" and not findings)
                or any(not isinstance(x, str) or not 1 <= len(x.strip()) <= 500 for x in findings)):
            raise ValueError(f"Invalid review result for {fixture}")
        used.add(fixture)
        payload = {**model, "schema": 1, "commit": commit, "run_id": run_id, "attempt": attempt,
                   "status": status, "findings": findings, "issue": issue["html_url"]}
        write_json(out / f"{fixture}.json", payload)
        lines = [f"# {model['id']} · {fixture}", "", f"판정: {STATES[status]}", "",
                 f"- 촬영 입력: `{commit}`", f"- [촬영 증거]({github}/manifest.json)",
                 f"- [등록 이슈]({issue['html_url']})", ""]
        lines.extend(f"- {x.strip().replace(chr(10), ' ')}" for x in findings)
        (out / f"{fixture}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append({"fixture": fixture, "id": model["id"], "status": status})
    write_json(out / "manifest.json", {"schema": 1, "evidence": ref, "issue": issue["html_url"], "results": written})
    return f"reviews/f2-{run_id}-{attempt}-issue-{int(issue['number'])}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    build = subs.add_parser("publish")
    build.add_argument("--input", type=Path, required=True)
    build.add_argument("--output", type=Path, required=True)
    build.add_argument("--run-id", type=int, required=True)
    build.add_argument("--attempt", type=int, required=True)
    build.add_argument("--commit", required=True)
    review = subs.add_parser("ingest")
    review.add_argument("--event", type=Path, required=True)
    review.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "publish":
        print(publish(args.input, args.output, args.run_id, args.attempt, args.commit))
    else:
        print(ingest(json.loads(args.event.read_text(encoding="utf-8")), args.output))


if __name__ == "__main__":
    main()
