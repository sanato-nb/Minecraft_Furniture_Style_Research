"""Package or restore the private bulk12 SQLite using SHA-256-pinned ZIP parts."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pack(db, folder):
    folder.mkdir(mode=0o700, exist_ok=True)
    require(not (folder / "manifest.json").exists(), "Backup manifest already exists")
    parts = []
    digest = hashlib.sha256()
    archive_bytes = 0
    with subprocess.Popen(["zstd", "-q", "-5", "-T2", "-c", str(db)],
                          stdout=subprocess.PIPE) as process:
        while chunk := process.stdout.read(28 * 1024 * 1024):
            number = len(parts) + 1
            name = f"minecraft_research_master_organization_3b_bulk12_{number:02d}.zip"
            member = f"minecraft_research_master.sqlite.zst.part{number:02d}"
            path = folder / name
            with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_STORED) as archive:
                info = zipfile.ZipInfo(member)
                info.external_attr = 0o100600 << 16
                archive.writestr(info, chunk)
            parts.append(dict(name=name, piece=member, bytes=path.stat().st_size, sha256=sha(path)))
            digest.update(chunk)
            archive_bytes += len(chunk)
        require(process.wait() == 0, "zstd compression failed")
    manifest = dict(database_bytes=db.stat().st_size, database_sha256=sha(db),
                    archive=dict(bytes=archive_bytes, sha256=digest.hexdigest()), parts=parts)
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    sums = [(item["name"], item["sha256"]) for item in parts]
    sums.append(("manifest.json", sha(folder / "manifest.json")))
    (folder / "SHA256SUMS.txt").write_text("".join(f"{h}  {name}\n" for name, h in sums))


def restore(folder, output=None):
    manifest = json.loads((folder / "manifest.json").read_text())
    if output is not None:
        require(not output.exists(), "Output already exists")
    with tempfile.TemporaryFile(dir=folder) as compressed:
        for part in manifest["parts"]:
            path = folder / part["name"]
            require(path.stat().st_size == part["bytes"] and sha(path) == part["sha256"], path)
            with zipfile.ZipFile(path) as archive:
                require(archive.namelist() == [part["piece"]], path)
                with archive.open(part["piece"]) as piece:
                    shutil.copyfileobj(piece, compressed)
        require(compressed.tell() == manifest["archive"]["bytes"], "Compressed size")
        compressed.seek(0)
        require(hashlib.file_digest(compressed, "sha256").hexdigest() ==
                manifest["archive"]["sha256"], "Compressed SHA-256")
        compressed.seek(0)
        temporary = output.with_suffix(".partial.sqlite") if output is not None else None
        created = False
        try:
            decoded = hashlib.sha256()
            size = 0
            with subprocess.Popen(["zstd", "-q", "-d", "-c"], stdin=compressed,
                                  stdout=subprocess.PIPE) as process:
                stream = temporary.open("xb") if temporary is not None else None
                created = stream is not None
                try:
                    while chunk := process.stdout.read(1024 * 1024):
                        size += len(chunk)
                        decoded.update(chunk)
                        if stream is not None:
                            stream.write(chunk)
                finally:
                    if stream is not None:
                        stream.close()
                require(process.wait() == 0, "zstd decompression failed")
            require(size == manifest["database_bytes"] and decoded.hexdigest() ==
                    manifest["database_sha256"], "Restored SQLite size or SHA-256")
            if temporary is not None:
                temporary.replace(output)
            print("Verified restored SQLite SHA-256", decoded.hexdigest())
        except BaseException:
            if created and temporary.exists():
                temporary.unlink()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    make = actions.add_parser("pack")
    make.add_argument("database", type=Path)
    make.add_argument("folder", type=Path)
    check = actions.add_parser("restore")
    check.add_argument("folder", type=Path)
    check.add_argument("database", type=Path, nargs="?")
    opts = parser.parse_args()
    if opts.action == "pack":
        pack(opts.database, opts.folder)
    else:
        restore(opts.folder, opts.database)


if __name__ == "__main__":
    main()
