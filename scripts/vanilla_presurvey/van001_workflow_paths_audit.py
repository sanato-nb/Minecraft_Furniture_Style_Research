"""Offline audit of this repository's pull_request paths and a synchronize delta proposal."""

import argparse
import json
from pathlib import Path
import re

import yaml


def matches(pattern, path):
    """The literal, *, ** and **/ subset used by the audited PR filters."""
    if any(token in pattern for token in "?+[]!"):
        raise ValueError(f"Unsupported path pattern: {pattern}")
    expression = ""
    for token in re.split(r"(\*\*/|\*\*|\*)", pattern):
        expression += {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}.get(token, re.escape(token))
    return re.fullmatch(expression, path) is not None


def pr_filters(root):
    for file in sorted(root.glob("*.y*ml")):
        cfg = yaml.load(file.read_bytes(), Loader=yaml.BaseLoader)
        trigger = cfg.get("on", {})
        if not isinstance(trigger, dict) or "pull_request" not in trigger:
            continue
        filters = trigger["pull_request"] or {}
        if set(filters) - {"paths", "paths-ignore"}:
            raise ValueError(f"Unsupported pull request filter in {file}")
        yield file.name, filters


def selected(filters, paths):
    if not filters:
        return True
    if "paths" in filters:
        return any(matches(rule, path) for rule in filters["paths"] for path in paths)
    return any(not any(matches(rule, path) for rule in filters["paths-ignore"]) for path in paths)


def review(root, pr_paths, delta_paths):
    configured = dict(pr_filters(root))
    pr = {name for name, rules in configured.items() if selected(rules, pr_paths)}
    delta = {name for name, rules in configured.items() if selected(rules, delta_paths)}
    # The proposed inner gate keeps current PR eligibility and fails open if the
    # event is not synchronize or the exact before..head diff can't be verified.
    proposal = pr & delta
    direct = []
    for name, filters in configured.items():
        workflow = f".github/workflows/{name}"
        if name in pr and name in delta:
            direct.append(name)
        if workflow in delta_paths and name in pr and name not in proposal:
            raise ValueError(f"Modified workflow skipped: {name}")
    return {
        "pr_changed_paths": len(pr_paths), "delta_changed_paths": len(delta_paths),
        "configured_pr_workflows": len(configured),
        "pr_eligible_count": len(pr), "delta_eligible_count": len(proposal),
        "run_on_delta": direct, "potential_expensive_repeats": sorted(pr - proposal),
        "always_runs_by_paths": sorted(name for name, rules in configured.items() if not rules),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("workflows", "pr_files", "delta_files"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    print(json.dumps(review(a.workflows, a.pr_files.read_text().splitlines(),
                            a.delta_files.read_text().splitlines()), indent=2))
