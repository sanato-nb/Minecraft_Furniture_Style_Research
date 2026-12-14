"""Compare report assertions that explicitly name a ledger and its whole row count."""
from collections import Counter
from pathlib import Path
import posixpath
import re

import common as c

REF=re.compile(r'`(?P<inline>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)`|\[[^\]]+\]\((?P<link>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)\)|(?P<bare>[\w./-]+\.(?:csv|tsv)(?:\.(?:gz|xz))?)\s*\(')
TRAIL=re.compile(r'^\s*[:—–\-]?[\s*(]*(?:원문\s+)?(?P<number>[\d,]+)\s*(?:rows?\b|행)(?![\d/])',re.I)
KNOWN={'FULL_SOURCE_FIELDS','PARTIAL_OR_TARGET_COMPARISON'}


def capture(rows):
    checked=[]
    for path,r in rows.items():
        if r['format']!='TEXT' or Path(path).suffix not in ('.md','.txt'):
            continue
        lines=Path(path).read_text(encoding='utf-8-sig').splitlines()
        for n,line in enumerate(lines,1):
            for m in REF.finditer(line):
                tail=TRAIL.match(line[m.end():])
                if not tail:
                    continue
                name=next(x for x in m.groupdict().values() if x)
                other=name if name.startswith('research/') else posixpath.normpath(posixpath.join(posixpath.dirname(path),name))
                target=rows.get(other)
                if not target or target['format']!='TABLE' or target['method']=='FORMAT_HOLD':
                    continue
                observed=int(tail['number'].replace(',',''))
                expected=int(target['source_rows_or_json_nodes'])
                checked.append((path,n,other,observed,expected,'E' if observed==expected else 'D'))
    return checked


def supplement(out):
    from collections import defaultdict
    import json

    path=out/'file_status.csv'
    old=list(c.read(path))
    rows={r['path']:r for r in old}
    counts=Counter()
    seen=defaultdict(list)
    for result in capture(rows):
        seen[result[0]].append(result)
        counts[result[-1]]+=1
    c.write(out/'report_ledger_claims.csv','path original_line target_ledger claimed_rows target_source_rows verdict',
            (row for entries in seen.values() for row in entries))
    next_status={}
    for p,source in seen.items():
        report=rows[p]
        if report['content_scope'] in KNOWN:
            continue
        # A ledger-size difference by itself does not justify raising file coverage
        # where the report's scope could be narrower than the listed table.
        qualified=next((entry for entry in source if entry[-1]=='E'),None)
        if qualified is None:
            continue
        report.update(content_scope='PARTIAL_OR_TARGET_COMPARISON',outcome='NON_APPLICABLE_WITH_CONTENT_PAIR',
                      method='EXPLICIT_REPORT_LEDGER_ROW_CLAIM',comparison_target=qualified[2])
        next_status[p]=report
    c.write(path,' '.join(old[0]),(tuple(r.values()) for r in old))
    f=out/'new_content_comparison.csv'
    added=list(c.read(f))
    old_columns=tuple(added[0]) if added else ('id','path','stage','scope','comparison_target','method')
    total=[tuple(x.values()) for x in added]+[
        (r['id'],p,r['stage'],r['content_scope'],r['comparison_target'],r['method']) for p,r in next_status.items()]
    c.write(f,' '.join(old_columns),sorted(total,key=lambda r:int(r[0])))
    for name in ('non_applicable.csv','unfinished.csv','independent_review.csv'):
        f=out/name
        previous=list(c.read(f))
        if previous:
            changed=[]
            for row in previous:
                new=next_status.get(row['path'])
                if new and name=='independent_review.csv':
                    continue
                if new:
                    for k in ('method','outcome','comparison_target'):
                        if k in row:
                            row[k]=new[k]
                changed.append(tuple(row.values()))
            c.write(f,' '.join(previous[0]),changed)
    f=out/'audit.json'
    audit=json.loads(f.read_text())
    added_by_stage=Counter(r['stage'] for r in next_status.values())
    for stage,n in added_by_stage.items():
        audit['stages'][stage]['after_comparison']+=n
    audit['metrics']['after_comparison']+=len(next_status)
    audit['new_content_comparison_files']+=len(next_status)
    audit['supplemental_report_claims']={'checked':sum(counts.values()),'codes':dict(counts),'new_comparison_files':len(next_status)}
    c.dump(f,audit)
    return audit
