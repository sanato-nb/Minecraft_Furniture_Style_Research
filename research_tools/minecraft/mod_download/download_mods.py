"""Resolve official mod releases and download them without running their code."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen
from zipfile import is_zipfile


MODRINTH = "https://api.modrinth.com/v2"
CURSEFORGE = "https://api.curseforge.com/v1"
LOADER_IDS = {"forge": 1, "fabric": 4, "neoforge": 6}
USER_AGENT = "sanato-nb/Minecraft_Furniture_Style_Research mods-download/1.0"


class Unavailable(Exception):
    """The requested release cannot be downloaded through its official API."""


def request(url, headers=None):
    return urlopen(Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})}), timeout=35)


def api(url, headers=None):
    with request(url, headers) as response:
        return json.load(response)


def one(items, description):
    if len(items) != 1:
        raise Unavailable(f"{description}: {len(items)} matches")
    return items[0]


def modrinth_release(entry):
    slug = quote(entry["slug"], safe="")
    filters = urlencode({
        "loaders": json.dumps([entry["loader"]]),
        "game_versions": json.dumps([entry["game"]]),
    })
    if "id" in entry:
        versions = [api(f"{MODRINTH}/version/{quote(entry['id'], safe='')}")]
    else:
        versions = api(f"{MODRINTH}/project/{slug}/version?{filters}")
    project = api(f"{MODRINTH}/project/{slug}")
    version = one([
        data for data in versions
        if data["project_id"] == project["id"]
        and entry["game"] in data["game_versions"]
        and entry["loader"] in data["loaders"]
        and (
            data["version_number"] == entry["version"]
            or data["version_number"].startswith(entry["version"] + "+")
        )
    ], "공식 버전")
    jars = [file for file in version["files"] if file["filename"].endswith(".jar")]
    matching = [
        file for file in jars
        if re.search(r"(?<![a-z])" + re.escape(entry["loader"]) + r"(?![a-z])", file["filename"], re.I)
    ]
    file = one(matching or [file for file in jars if file["primary"]] or jars, "공식 JAR")
    return version["id"], file["filename"], file["url"], "sha512", file["hashes"]["sha512"]


def curseforge_release(entry, token):
    if not token:
        raise Unavailable("CURSEFORGE_API_KEY 필요")
    headers = {"x-api-key": token}
    query = urlencode({"gameId": 432, "slug": entry["slug"]})
    project = one([
        row for row in api(f"{CURSEFORGE}/mods/search?{query}", headers)["data"]
        if row["slug"] == entry["slug"]
    ], "CurseForge 공식 프로젝트")
    root = f"{CURSEFORGE}/mods/{project['id']}/files"
    target = {entry["game"], entry["loader"].lower()}
    if "id" in entry:
        matches = [api(f"{root}/{entry['id']}", headers)["data"]]
    else:
        query = urlencode({
            "gameVersion": entry["game"], "modLoaderType": LOADER_IDS[entry["loader"]], "pageSize": 50,
        })
        pattern = re.compile(r"(?<![\d.])" + re.escape(entry["version"]) + r"(?!\d|\.\d)", re.I)
        matches = [
            row for row in api(f"{root}?{query}", headers)["data"]
            if pattern.search(row["fileName"]) or pattern.search(row["displayName"])
        ]
    file = one([
        row for row in matches
        if target <= {value.lower() for value in row["gameVersions"]}
    ], "CurseForge 공식 파일 및 로더")
    if not file["downloadUrl"]:
        raise Unavailable("공식 API에 다운로드 URL이 제공되지 않음")
    hashes = {item["algo"]: item["value"] for item in file["hashes"]}
    if 1 not in hashes:
        raise Unavailable("공식 SHA-1 확인 불가")
    return str(file["id"]), file["fileName"], file["downloadUrl"], "sha1", hashes[1]


def download(output, release):
    _, filename, url, algorithm, expected = release
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+() -]*\.jar", filename):
        raise Unavailable("JAR 파일명 확인 불가")
    host = urlsplit(url)
    if host.scheme != "https" or not host.hostname or not (
        host.hostname == "cdn.modrinth.com" or host.hostname.endswith(".forgecdn.net")
    ):
        raise Unavailable("공식 CDN URL 확인 불가")
    output.mkdir(parents=True, exist_ok=True)
    digest = hashlib.new(algorithm)
    sha256 = hashlib.sha256()
    size = 0
    with tempfile.TemporaryDirectory(dir=output) as temp:
        partial = Path(temp) / filename
        with request(url) as response, partial.open("wb") as destination:
            while block := response.read(1 << 20):
                size += len(block)
                if size > 512 * (1 << 20):
                    raise Unavailable("512 MiB 러너 파일 한도 초과")
                digest.update(block)
                sha256.update(block)
                destination.write(block)
        if digest.hexdigest().lower() != expected.lower() or not is_zipfile(partial):
            raise ValueError("공식 해시 또는 JAR 구조 불일치")
        partial.replace(output / filename)
    return {"filename": filename, "sha256": sha256.hexdigest(), "bytes": size}


def resolve(entry, output, token):
    row = {key: value for key, value in entry.items() if key != "hold"}
    try:
        if entry.get("hold"):
            raise Unavailable(entry["hold"])
        resolver = modrinth_release(entry) if entry["provider"] == "modrinth" else curseforge_release(entry, token)
        row.update(file_id=resolver[0], **download(output / entry["slug"], resolver), status="downloaded")
    except Unavailable as error:
        row.update(status="unavailable", detail=str(error))
    except HTTPError as error:
        row.update(status="failed", detail=f"공식 서버 HTTP {error.code}")
    except (URLError, OSError, ValueError, KeyError) as error:
        row.update(status="failed", detail=type(error).__name__)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", default="", help="Collect a single manifest project slug")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    catalog = json.loads(Path(__file__).with_name("mods.json").read_text(encoding="utf-8"))
    entries = [entry for entry in catalog if not args.slug or entry["slug"] == args.slug]
    if not entries:
        parser.error("등록된 모드 ID를 입력하세요.")
    token = os.environ.get("CURSEFORGE_API_KEY")
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    for entry in entries:
        result = resolve(entry, args.output / "jars", token)
        results.append(result)
        print(f"{entry['slug']}: {result['status']} {result.get('detail', '')}".rstrip(), flush=True)
    (args.output / "downloads.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as report:
            report.write("## 모드 다운로드 결과\n\n")
            report.write("| 모드 | 버전 / 로더 | 상태 | 파일 또는 사유 |\n| --- | --- | --- | --- |\n")
            for result in results:
                report.write(
                    f"| {result['name']} | {result.get('game', '미확인')} / "
                    f"{result.get('loader', '미확인')} · {result.get('version', '파일 ID 기준')} | "
                    f"{result['status']} | {result.get('filename', result.get('detail', ''))} |\n"
                )
    return 0 if all(result["status"] == "downloaded" for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
