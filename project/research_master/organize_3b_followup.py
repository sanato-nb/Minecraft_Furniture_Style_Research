"""Append identity and address coverage to the verified vanilla 3-B checkpoint."""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess

import cleanup_history as history

BASE = '11640d87e58fdcdc847c8e1a358a71a3ece4502f7faa010a7851e6bd390cdab4'
COMMIT = 'fed325720b8bc57bb34a7e6a864d87afe33b4f4a'
PREFIX = '1.21.11/assets/minecraft/'
ROLES = {'C':764920,'K':23794,'R':2432,'V':3024401}
DEFERRED = {'org30_tabular':94050,'org30_json':28571,'org30_document':25271,'org30_mismatch':291}


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def js(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'))


def export(db,path,query):
    with path.open('w',encoding='utf-8',newline='') as f:
        rows=db.execute(query)
        out=csv.writer(f)
        out.writerow([c[0] for c in rows.description])
        out.writerows(rows)


class Vanilla:
    def __init__(self,db,repo):
        self.db=db
        self.tree={}
        self.repo=repo
        output=subprocess.check_output(['git','-C',str(repo),'ls-tree','-r',COMMIT,'--',PREFIX],text=True)
        for line in output.splitlines():
            meta,path=line.split('\t',1)
            _,kind,blob=meta.split()
            if kind=='blob':
                self.tree[path]=blob

    @lru_cache(maxsize=None)
    def doc(self,path):
        blob=self.tree.get(path)
        if blob is None:
            return None
        return json.loads(subprocess.check_output(['git','-C',str(self.repo),'cat-file','blob',blob]))

    @lru_cache(maxsize=None)
    def provider(self,path):
        visited=set()
        while path not in visited:
            visited.add(path)
            body=self.doc(path)
            if not isinstance(body,dict):
                return None
            if body.get('elements'):
                return path,self.tree[path]
            parent=body.get('parent')
            if not isinstance(parent,str):
                return None
            resource=parent.removeprefix('minecraft:')
            if ':' in resource:
                return None
            path=PREFIX+'models/'+resource+'.json'
        return None

    def check(self,kind,path,blob,q,row_option=None):
        if self.tree.get(path)!=blob:
            return 'HOLD_ASSET_BLOB','Recorded path/blob did not match Git tree'
        if kind in ('model','texture','blockstate') and not q:
            return 'EXACT_GIT_ASSET_SCOPE','Path and blob agree in protected Git tree'
        if kind in ('model','element','face'):
            got=self.provider(path)
            if got!=tuple(q[:2]):
                return 'HOLD_PROVIDER_CHAIN','Recorded provider differs from explicit nonempty-elements parent chain'
            if kind!='model':
                elements=self.doc(got[0])['elements']
                if not 0<=q[2]<len(elements) or (kind=='face' and q[3] not in elements[q[2]].get('faces',{})):
                    return 'HOLD_ELEMENT_OR_FACE','Element or face absent in recorded provider'
            return 'EXACT_GIT_PROVIDER_CHAIN','Pinned leaf/provider and requested geometry address'
        if kind=='state_option':
            family,condition,rule,option=q
            doc=self.doc(path)
            if family in ('variants','variant'):
                pairs=list(doc.get('variants',{}).items())
                selected=pairs[rule] if 0<=rule<len(pairs) else None
            else:
                rules=doc.get('multipart',[])
                selected=(rules[rule].get('when',{}),rules[rule].get('apply')) if 0<=rule<len(rules) else None
                # The catalog used get('when',{}). G ledgers can encode an omitted
                # when as JSON null. Confirm omission in the pinned object first.
                if selected is not None and condition=='null' and 'when' not in rules[rule]:
                    condition='{}'
            if selected is not None:
                key,choices=selected
                choices=choices if isinstance(choices,list) else [choices]
                if key==json.loads(condition) and 0<=option<len(choices) and isinstance(choices[option],dict) and (row_option is None or json.dumps(row_option,sort_keys=True)==json.dumps(choices[option],sort_keys=True)):
                    return 'EXACT_GIT_STATE_OPTION','Declared condition and ordered rule/option among pinned selectors'
        return 'HOLD_SELECTOR_SCOPE','Selector address or condition not confirmed in Git source'

    def inspect(self,lists):
        for aid,path,blob in self.db.execute('SELECT id,path,blob FROM org3b_vanilla_asset'):
            tree_blob=self.tree.get(path)
            status='EXACT_REPOSITORY_BLOB' if blob==tree_blob else 'TREE_HASH_DIFFERS' if tree_blob else 'TREE_PATH_ABSENT'
            self.db.execute('INSERT INTO org3bf_vanilla_tree VALUES(?,?,?)',(aid,tree_blob,status))
        specs={
            'vanilla_assets_pending.csv':('SELECT id FROM org3b_vanilla_asset WHERE status=\'CATALOG_ONLY\'',39),
            'vanilla_subjects_catalog_only.csv':('SELECT id FROM org3b_vanilla_subject WHERE status=\'RECORDED_CATALOG_QUALIFIERS_ONLY\'',6012)}
        for file,(sql,count) in specs.items():
            with (lists/file).open(encoding='utf-8',newline='') as f:
                ids=[int(row['id']) for row in csv.DictReader(f)]
            assert len(ids)==count and len(set(ids))==count and set(ids)=={x[0] for x in self.db.execute(sql)}
        for sid,kind,path,blob,q in self.db.execute("""SELECT s.id,s.kind,a.path,a.blob,s.qualifiers
            FROM org3b_vanilla_subject s JOIN org3b_vanilla_asset a ON a.id=s.asset_id
            WHERE s.status='RECORDED_CATALOG_QUALIFIERS_ONLY' ORDER BY s.id"""):
            status,basis=self.check(kind,path,blob,json.loads(q))
            self.db.execute('INSERT INTO org3bf_vanilla_subject_review VALUES(?,?,?)',(sid,status,basis))
        self.review_rows(lists/'vanilla_selected_rows_unmatched.csv')

    def review_rows(self,path):
        subj={(k,p,h,q):i for i,k,p,h,q in self.db.execute("""
          SELECT s.id,s.kind,a.path,a.blob,s.qualifiers FROM org3b_vanilla_subject s
          JOIN org3b_vanilla_asset a ON a.id=s.asset_id""")}
        with path.open(encoding='utf-8',newline='') as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==56
        for row in rows:
            sid=int(row['source_id']); sec=row['section']; loc=row['locator']
            payload,fields=self.db.execute("""SELECT r.payload,e.fields FROM source_record r
              JOIN extraction_section e USING(source_id,section) WHERE r.source_id=? AND r.section=? AND r.locator=?""",
              (sid,sec,loc)).fetchone()
            assert json.loads(payload)==json.loads(row['payload'])
            r=dict(zip(json.loads(fields),json.loads(payload),strict=True))
            candidate=None
            if 'blockstate_path' in r:
                name,blob=r['blockstate_path'],r['sha']
                q=['variant' if r['kind']=='variants' else r['kind'],r['condition_json'],
                   int(r['rule_index']),int(r['alternative_index'])]
                kind='state_option'
                status,_=self.check(kind,name,blob,q,json.loads(r['raw_apply_json']))
                if status.startswith('EXACT'):
                    if q[0]=='multipart' and q[1]=='null' and 'when' not in self.doc(name)['multipart'][q[2]]:
                        q[1]='{}'
                    candidate=subj.get((kind,name,blob,js(q)))
                    status='RESOLVED_EXISTING_SUBJECT' if candidate else 'PIN_CONFIRMED_NO_CATALOG_SUBJECT'
            elif 'provider_path' in r and 'model_path' in r:
                name,blob=r['model_path'],r['model_sha']
                pin=self.provider(name)
                if self.tree.get(name)==blob and pin and pin[0]==r['provider_path'] and r['provider_sha'] in ('',pin[1]):
                    kind='face' if 'direction' in r else 'element'
                    q=[*pin,int(r.get('element_index',r.get('element')))]
                    if kind=='face':
                        q.append(r['direction'])
                    status,_=self.check(kind,name,blob,q)
                    if status.startswith('EXACT'):
                        candidate=subj.get((kind,name,blob,js(q)))
                        status='RESOLVED_EXISTING_SUBJECT' if candidate else 'PIN_CONFIRMED_NO_CATALOG_SUBJECT'
                else:
                    status='HOLD_PROVIDER_ROW'
            else:
                status='HOLD_UNHANDLED_ROW_CONTRACT'
            self.db.execute('INSERT INTO org3bf_row_review VALUES(?,?,?,?,?,?)',
                            ('vanilla',sid,sec,loc,status,candidate))


def history_rows(db):
    sources={p:(i,b) for i,p,b in db.execute('SELECT id,path,git_blob FROM source')}
    base=sources[history.F14][0]
    follow=sources[history.E14][0]
    inherited=set(history.inherited_tables(db,base,follow))
    for path,spec in ((history.F13,history.CORE),(history.F14,history.UV),
                      (history.E14,{**history.UV,**history.UV_RUNTIME}),(history.E15,history.CROSS)):
        sid,_=sources[path]
        for table,(keys,metrics) in spec.items():
            header=history.schema(db,sid,table)
            if not header or not metrics:
                continue
            indices=[(key,header.index(key)) for key in keys.split()]
            cols=[header.index(field) for field in metrics.split()]
            scope=base if sid==follow and table in inherited else sid
            by_key=defaultdict(list)
            for loc,payload in history.records(db,sid,table):
                row=history.atoms(payload)
                q=[(k,row[i]) for k,i in indices]
                if all(v not in (None,'') for _,v in q):
                    by_key[js(q)].append(loc)
            rows=((sid,'table:'+table,locs[0],scope,q,js(cols)) for q,locs in by_key.items() if len(locs)==1)
            db.executemany('INSERT INTO org3bf_history_row VALUES(?,?,?,?,?,?)',rows)


def supplemental_assets(db):
    # Reuse the three source-body ledgers read by the first mod checkpoint.
    # These exact asset-level references have no existing projected asset ID.
    db.execute("""WITH recorded AS (
        SELECT c.release_scope,json_extract(r.payload,'$[2]') path,
          json_extract(r.payload,'$[4]') blob,json_extract(r.payload,'$[1]') family,
          r.source_id,r.section,r.locator
        FROM source_record r JOIN org3b_release_context c ON c.mod_id=json_extract(r.payload,'$[0]')
        WHERE r.source_id IN (122,124,127) AND r.section='table'
          AND json_extract(r.payload,'$[6]')='STRICT_JSON'
        )
        INSERT INTO org3bf_mod_asset_supplement(release_scope,path,blob,family,source_id,section,locator)
        SELECT p.release_scope,p.path,p.blob,p.family,min(p.source_id),min(p.section),min(p.locator)
        FROM recorded p
        WHERE NOT EXISTS (SELECT 1 FROM mod_asset a WHERE a.release_scope=p.release_scope AND a.asset=p.path AND a.blob=p.blob)
          AND NOT EXISTS (SELECT 1 FROM recorded q WHERE q.release_scope=p.release_scope AND q.path=p.path AND q.blob<>p.blob)
        GROUP BY p.release_scope,p.path,p.blob,p.family HAVING count(*)=1
        ORDER BY p.release_scope,p.path,p.blob,p.family""")
    db.execute("""INSERT INTO org3bf_cleanup_scope
      SELECT v.id,'MOD_ASSET_SUPPLEMENT',NULL,NULL,min(a.id) FROM cleanup_value v
      JOIN org3bf_mod_asset_supplement a ON a.path=v.asset AND a.blob=v.asset_blob AND 'mod_'||a.family=v.kind
      JOIN org3b_release_context r ON r.release_scope=a.release_scope
      WHERE json(v.conditions)=json_array(r.mod_id,r.source_pin)
      GROUP BY v.id HAVING count(*)=1""")


def catalog_and_mod(db):
    db.execute("""INSERT INTO org3bf_cleanup_scope
      SELECT c.id,'MOD_ASSET',min(a.id),NULL,NULL FROM cleanup_value c JOIN mod_asset a
       ON a.asset=c.asset AND a.blob=c.asset_blob
       AND json_extract(a.release_scope,'$[0]')=json_extract(c.conditions,'$[0]')
       AND json_extract(a.release_scope,'$[1]')=json_extract(c.conditions,'$[1]')
      JOIN org3b_mod_asset_evidence e ON e.asset_id=a.id AND e.status='EXACT_LEDGER_PATH_HASH'
      WHERE c.kind IN ('mod_models','mod_items','mod_blockstates') AND json_array_length(c.conditions)=2
      GROUP BY c.id HAVING count(*)=1""")
    supplemental_assets(db)
    db.execute("""INSERT INTO org3bf_cleanup_scope
      SELECT c.id,'HISTORICAL_KEY',NULL,min(s.id),NULL
      FROM cleanup_value c JOIN source s ON s.path=c.asset AND s.git_blob=c.asset_blob
      JOIN cleanup_origin o ON o.value_id=c.id AND o.field=c.metric AND o.record_pointer=''
      JOIN org3bf_history_row h ON h.source_id=o.source_id AND h.section=o.section AND h.locator=o.locator
        AND h.scope_source_id=s.id AND h.qualifiers=json(c.conditions) AND c.kind='recorded_'||substr(h.section,7)
      WHERE o.basis IN ('DECLARED_SNAPSHOT_VALUE','DECLARED_SNAPSHOT_RUNTIME')
      GROUP BY c.id HAVING count(DISTINCT s.id)=1""")
    db.execute("""INSERT INTO org3bf_row_review
      SELECT 'mod',i.source_id,i.locator_section,i.locator,
      CASE WHEN coalesce(json_extract(r.payload,'$['||j.key||']'),'')=''
            THEN 'HOLD_GEOMETRY_SOURCE_KEY_ABSENT' ELSE 'HOLD_GEOMETRY_QUALIFIER_UNCONFIRMED' END,NULL
      FROM (SELECT *, 'table' locator_section FROM org3b_mod_projection_identity WHERE subject_id IS NULL) i
      JOIN source_record r ON r.source_id=i.source_id AND r.section=i.locator_section AND r.locator=i.locator
      JOIN extraction_section e ON e.source_id=i.source_id AND e.section=i.locator_section
      CROSS JOIN json_each(e.fields) j WHERE j.value='geometry_source_key'""")
    assert db.execute("SELECT count(*) FROM org3bf_row_review WHERE cohort='mod'").fetchone()[0]==108


def reports(db,out):
    summary={}
    for name,sql in {
      'catalog_status':"""SELECT catalog,status,count(*) FROM org3bf_catalog GROUP BY 1,2""",
      'provisional_coverage':"""SELECT stage,path,section,identity_status,role,count(*) positions
        FROM org3bf_provisional GROUP BY 1,2,3,4,5""",
      'pending_rows':"""SELECT x.*,s.path,s.git_blob FROM org3bf_row_review x JOIN source s ON s.id=x.source_id""",
      'subject_review':"""SELECT x.*,s.kind,s.qualifiers,a.path,a.blob FROM org3bf_vanilla_subject_review x
        JOIN org3b_vanilla_subject s ON s.id=x.subject_id JOIN org3b_vanilla_asset a ON a.id=s.asset_id""",
      'asset_review':"""SELECT t.*,a.path,a.blob,a.status previous_status FROM org3bf_vanilla_tree t
        JOIN org3b_vanilla_asset a ON a.id=t.asset_id""",
      'unresolved_catalog':"""SELECT c.id,c.kind,c.asset,c.asset_blob,c.conditions,c.metric,c.unit,o.source_id,o.section,o.locator,o.record_pointer,o.field
        FROM org3bf_catalog q JOIN cleanup_value c ON c.id=q.value_id
        LEFT JOIN cleanup_origin o ON o.value_id=c.id
        WHERE q.catalog='cleanup_value' AND q.status='UNRESOLVED_CATALOG_SCOPE'""",
      'shared_bytes':"""SELECT * FROM org3b_shared_mod_bytes_members ORDER BY release_scope,blob,asset_id""",
    }.items():
        export(db,out/(name+'.csv'),sql)
    with (out/'provisional_coverage.csv').open() as f:
        totals=Counter()
        roles=Counter()
        for r in csv.DictReader(f):
            totals[r['identity_status']]+=int(r['positions'])
            roles[r['role']]+=int(r['positions'])
        assert roles==ROLES,roles
        summary['provisional_status']=dict(totals)
        summary['provisional_roles']=dict(roles)
    summary['catalog']={f'{c}:{s}':n for c,s,n in
        db.execute('SELECT catalog,status,count(*) FROM org3bf_catalog GROUP BY 1,2')}
    assert sum(n for k,n in summary['catalog'].items() if k.startswith('cleanup_value:'))==1022406
    assert summary['catalog']['verified_fact:VANILLA_SUBJECT']==199689
    summary['subject_review']=dict(db.execute('SELECT status,count(*) FROM org3bf_vanilla_subject_review GROUP BY 1'))
    summary['tree_status']=dict(db.execute('SELECT status,count(*) FROM org3bf_vanilla_tree GROUP BY 1'))
    summary['row_review']={f'{c}:{s}':n for c,s,n in db.execute('SELECT cohort,status,count(*) FROM org3bf_row_review GROUP BY 1,2')}
    summary['deferred']={t:db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in DEFERRED}
    assert summary['deferred']==DEFERRED
    summary['supplemental_mod_assets']=db.execute('SELECT count(*) FROM org3bf_mod_asset_supplement').fetchone()[0]
    summary['history_rows']=db.execute('SELECT count(*) FROM org3bf_history_row').fetchone()[0]
    summary['shared_byte_groups']=db.execute('SELECT count(*) FROM org3b_shared_mod_bytes').fetchone()[0]
    summary['shared_bytes_confirmed_aliases']=0
    summary['status']='PARTIAL_3B_IDENTITY_COVERAGE'
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('db',type=Path)
    p.add_argument('repo',type=Path)
    p.add_argument('lists',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    assert sha(a.db)==BASE
    a.out.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(a.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-65536')
        db.executescript('BEGIN IMMEDIATE;\n'+Path(__file__).with_suffix('.sql').read_text())
        Vanilla(db,a.repo).inspect(a.lists)
        print('vanilla reviewed',flush=True)
        history_rows(db)
        catalog_and_mod(db)
        print('catalog scopes registered',flush=True)
        result=reports(db,a.out)
        db.commit()
    result.update(baseline_sha256=BASE,baseline_commit=COMMIT,database_sha256=sha(a.db),database_bytes=a.db.stat().st_size)
    (a.out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
