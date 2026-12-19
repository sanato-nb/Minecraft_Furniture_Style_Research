import csv, hashlib, io, json, platform, sys
sources = json.load(sys.stdin)
results = {}
for key, source in sources.items():
    content = source["content"]
    data = content.encode("utf-8")
    header = f"blob {len(data)}\0".encode("ascii")
    record = {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha1": hashlib.sha1(header + data).hexdigest(),
        "lines": len(content.splitlines()),
        "lfs_pointer": content.startswith("version https://git-lfs.github.com/spec/v1\n"),
    }
    if source["path"].endswith(".csv") and not record["lfs_pointer"]:
        reader = csv.reader(io.StringIO(content, newline=""), strict=True)
        fields = next(reader)
        records = 0
        width_errors = []
        selected_lines = {}
        for row in reader:
            records += 1
            if len(row) != len(fields):
                width_errors.append(reader.line_num)
            if row and row[0] in source.get("selected_keys", []):
                selected_lines.setdefault(row[0], []).append(reader.line_num)
        record.update(format="csv", schema=fields, rows=records,
                      width_error_lines=width_errors, selected_lines=selected_lines)
    elif source["path"].endswith(".json") and not record["lfs_pointer"]:
        value = json.loads(content)
        record.update(format="json", keys=list(value), array_counts={
            k: len(v) for k, v in value.items() if isinstance(v, list)})
    elif not record["lfs_pointer"]:
        record.update(format="markdown")
    results[key] = record
print(json.dumps({"python": platform.python_version(), "files": results}))
