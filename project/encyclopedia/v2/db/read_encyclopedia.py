"""Read sealed encyclopedia pages and emit JSON or Markdown from the same SQL data."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from init_db import ROOT, encode, load
from pilot_read import slots
from query import links


class Reader:
    def __init__(self, db, scope=None, revision=None):
        self.db = db
        current = dict(db.execute("SELECT scope_id,revision_id FROM current_revision"))
        if scope is None and len(current) == 1:
            scope = next(iter(current))
        if scope not in current:
            raise ValueError("Choose a published scope from: " + ", ".join(sorted(current)))
        self.scope = scope
        self.current = current[scope]
        self.revision = revision or self.current
        self.lineage = [row[0] for row in db.execute("""
            WITH RECURSIVE history(id) AS (
                SELECT ? UNION
                SELECT parent_revision FROM revision JOIN history ON revision_id=id
                WHERE scope_id=? AND parent_revision IS NOT NULL
            )
            SELECT h.id FROM history h JOIN revision r ON r.revision_id=h.id
            WHERE r.scope_id=? AND r.state='SEALED'
        """, (self.current, scope, scope))]
        if self.revision not in self.lineage:
            raise ValueError("Revision is outside the sealed published lineage of " + scope)

        self.chapters = load(ROOT / "results/C03/toc_links.json")["chapters"]
        self.kinds = {kind: chapter["id"] for chapter in self.chapters for kind in chapter["page_kinds"]}
        self.pages = {}
        for pid, kind, title, subject in db.execute(
            "SELECT page_id,kind,title,subject_ref FROM page WHERE revision_id=? ORDER BY page_id",
            (self.revision,),
        ):
            self.pages[pid] = {"page_id": pid, "kind": kind, "title": title,
                               "subject": subject, "chapter": self.kinds[kind]}

    def context(self):
        approval, state, parent, manifest = self.db.execute(
            "SELECT approval_id,state,parent_revision,input_manifest_blob FROM revision WHERE revision_id=?",
            (self.revision,),
        ).fetchone()
        coverage = [
            dict(metric=metric, definition=definition, numerator=n, denominator=d, ratio=ratio)
            for metric, definition, n, d, ratio in self.db.execute("""
                SELECT d.metric_id,d.definition,c.numerator,c.denominator,c.ratio
                FROM denominator d LEFT JOIN coverage c USING(revision_id,metric_id)
                WHERE d.revision_id=? ORDER BY d.metric_id
            """, (self.revision,))
        ]
        return {
            "scope": self.scope, "revision": self.revision, "current": self.revision == self.current,
            "state": state, "parent_revision": parent, "approval": approval, "input_manifest_blob": manifest,
            "coverage": coverage, "global_knowledge_coverage": "UNKNOWN",
            "scope_limit": "승인 범위의 공개 정본만 제공. 미이관 자료는 열람 범위 밖이며 전체 지식 확보율은 미측정.",
        }

    def index(self, chapter=None):
        selected = []
        for entry in self.chapters:
            if chapter is None or entry["id"] == chapter:
                pages = [page for page in self.pages.values() if page["chapter"] == entry["id"]]
                selected.append({**entry, "status": "AVAILABLE" if pages else "NO_PUBLISHED_PAGES",
                                 "pages": pages})
        if not selected:
            raise ValueError("Unknown chapter: " + str(chapter))
        return {"type": "index", **self.context(), "chapters": selected}

    def page(self, page_id):
        if page_id not in self.pages:
            raise ValueError("Page is unavailable in this revision: " + page_id)
        rid = self.revision
        page = self.pages[page_id]
        sections = []
        for section, status, explanation in self.db.execute("""
            SELECT s.section_id,s.disposition,s.explanation FROM page_section s
            JOIN section_def d ON d.schema_id=s.schema_id AND d.page_kind=s.kind AND d.section_id=s.section_id
            WHERE s.revision_id=? AND s.page_id=? ORDER BY d.ordinal,s.section_id
        """, (rid, page_id)):
            members = [row[0] for row in self.db.execute("""
                SELECT record_id FROM page_record WHERE revision_id=? AND page_id=? AND section_id=?
                ORDER BY ordinal,record_id
            """, (rid, page_id, section))]
            sections.append(dict(section=section, status=status, reason=explanation, records=members))
        ids = {record for section in sections for record in section["records"]}
        records = {}
        claim_ids = set(ids)
        relationships = set()
        for record in sorted(ids):
            template, subject, right, provenance = self.db.execute("""
                SELECT template_id,subject_ref,rights_ref,provenance_json
                FROM record WHERE revision_id=? AND record_id=?
            """, (rid, record)).fetchone()
            fields = slots(self.db, rid, record)
            for field, applicability, research, presence, review in self.db.execute("""
                SELECT field_id,applicability,research_state,source_presence,review_state
                FROM field_slot WHERE revision_id=? AND record_id=?
            """, (rid, record)):
                fields[field].update(applicability=applicability, research_state=research,
                                     source_presence=presence, review_state=review)
                claim_ids.update(fields[field]["claims"])
            provenance = json.loads(provenance)
            claim_ids.update(provenance.get("claim_refs", []))
            records[record] = dict(template=template, subject=subject, rights=right,
                                   provenance=provenance, fields=fields)
            relationships.update(links(self.db, rid, record))
        claims = {
            claim: dict(statement=statement, historical_kind=kind, evidence=json.loads(evidence))
            for claim, statement, kind, evidence in self.db.execute("""
                SELECT claim_id,statement,historical_kind,evidence_json FROM claim_detail
                WHERE revision_id=? ORDER BY claim_id
            """, (rid,)) if claim in claim_ids
        }
        cases = [
            dict(case=case, subject=subject, state=state, application=application, model=model,
                 provider=provider, release=release, environment=environment, sources=json.loads(sources))
            for case, subject, state, application, model, provider, release, environment, sources
            in self.db.execute("""
                SELECT case_id,subject_ref,state_ref,application_ref,model_ref,provider_ref,
                       release_ref,environment_ref,source_refs_json
                FROM case_context WHERE revision_id=? ORDER BY case_id
            """, (rid,)) if ids.intersection((subject, state, application, model, provider, release, environment))
        ]
        return {"type": "page", **self.context(), **page, "sections": sections, "records": records,
                "links": sorted(relationships), "claims": claims, "cases": cases}

    def search(self, keyword, chapter=None):
        keyword = keyword.strip()
        if not keyword:
            raise ValueError("Supply a non-empty search phrase")
        pages = [page for group in self.index(chapter)["chapters"] for page in group["pages"]]
        needle = keyword.casefold()
        matches = []
        for page in pages:
            pid = page["page_id"]
            title_hit = any(needle in value.casefold() for value in page.values())
            evidence = set()
            for record, template, subject, field, value in self.db.execute("""
                SELECT DISTINCT r.record_id,r.template_id,r.subject_ref,f.field_id,f.value_json
                FROM page_record p JOIN record r USING(revision_id,record_id)
                JOIN field_slot f USING(revision_id,record_id)
                WHERE p.revision_id=? AND p.page_id=? AND f.value_status='KNOWN'
            """, (self.revision, pid)):
                if any(needle in text.casefold() for text in (record, template, subject, field, value)):
                    evidence.add((record, field))
            if title_hit or evidence:
                matches.append({**page, "page_metadata_match": title_hit, "matched_fields": sorted(evidence)})
        return {"type": "search", **self.context(), "keyword": keyword, "results": matches}


def markdown(data):
    lines = ["# " + data.get("title", "가구 연구 백과사전"), "", data["scope_limit"], "",
             f"- 범위 `{data['scope']}` · 리비전 `{data['revision']}` · {data['state']}",
             f"- 승인 `{data['approval']}` · 자료 `{data['input_manifest_blob']}`"]
    for item in data["coverage"]:
        lines.append(f"- {item['metric']} {item['numerator']}/{item['denominator']} · {item['definition']}")
    lines.append("")
    if data["type"] == "index":
        for chapter in data["chapters"]:
            lines.extend([f"## {chapter['id']} {chapter['title']}", "", chapter["purpose"], ""])
            lines.extend(f"- `{page['page_id']}` · {page['title']}" for page in chapter["pages"])
            if not chapter["pages"]:
                lines.append("- 승인 범위에 공개 페이지 없음")
            lines.append("")
    elif data["type"] == "search":
        lines.extend([f"검색어 {data['keyword']} · {len(data['results'])}개 페이지", ""])
        for page in data["results"]:
            lines.append(f"- `{page['page_id']}` · {page['title']}")
            for record, field in page["matched_fields"]:
                lines.append(f"  - `{record}` · `{field}`")
    else:
        for section in data["sections"]:
            lines.extend([f"## {section['section']} · {section['status']}", "",
                          section["reason"], "", ", ".join(section["records"]), ""])
        for record, item in data["records"].items():
            lines.extend([f"### {record} · {item['template']}", "",
                          f"- 출처 {encode(item['provenance'])} · 권리 `{item['rights']}`"])
            for field, entry in item["fields"].items():
                value = encode(entry["value"]) if entry["status"] == "KNOWN" else entry["reason"]
                suffix = [str(entry[key]) for key in ("unit", "resume") if entry[key] is not None]
                suffix.extend(entry["claims"])
                lines.append(f"- `{field}` · {entry['status']} · {value}" +
                             (" · " + " · ".join(suffix) if suffix else ""))
            lines.append("")
        for heading, rows in (
            ("관계", (f"`{left}` → {kind} → `{right}`" for kind, left, right in data["links"])),
            ("출처와 판정", (f"`{key}` · {encode(value)}" for key, value in data["claims"].items())),
            ("버전 및 비교 문맥", (encode(case) for case in data["cases"])),
        ):
            lines.extend(["## " + heading, ""])
            lines.extend("- " + row for row in rows)
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "data/encyclopedia.sqlite")
    parser.add_argument("--scope")
    parser.add_argument("--revision")
    parser.add_argument("--format", choices=("json", "md"), default="json")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("index").add_argument("--chapter", choices=[f"{i:02}" for i in range(1, 13)])
    commands.add_parser("page").add_argument("page_id")
    search = commands.add_parser("search")
    search.add_argument("keyword")
    search.add_argument("--chapter", choices=[f"{i:02}" for i in range(1, 13)])
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("BEGIN")
            reader = Reader(db, args.scope, args.revision)
            if args.command == "page":
                data = reader.page(args.page_id)
            elif args.command == "search":
                data = reader.search(args.keyword, args.chapter)
            else:
                data = reader.index(args.chapter)
        print(json.dumps(data, ensure_ascii=False, indent=2) if args.format == "json"
              else markdown(data), end="\n" if args.format == "json" else "")
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
