"""Initialize independent MC book; read current navigation; historical R08 corrected routes.
No research data migration and no mutation of historical sealed DB."""
import argparse, hashlib, json, lzma, re, shutil, sqlite3, subprocess, tempfile
from pathlib import Path
from contextlib import closing, contextmanager
from init_db import ROOT, initialize, load, encode
from read_encyclopedia import Reader
HERE=ROOT/'results/MC_ENC/05'
NEW=ROOT/'data/minecraft_encyclopedia.sqlite'
OLD=ROOT/'data/encyclopedia.sqlite'
R08=ROOT/'results/F01/R08'
R07=ROOT/'results/F01/R07/knowledge_links.json'
TOPICS={
'wood':'04','fabric':'04','metal':'04','leather':'04','color':'04','glass':'04','uv':'06','seam':'06','light':'10',
'parts':'05','scale':'05','plate':'05','anchor':'10','shape':'05','joint':'05','geometry_texture':'08','assembly':'09',
'complexity':'08','chair':'07','table':'07','storage':'07','sofa_bed':'07','appliance':'07','decor':'07','format':'01',
'state':'10','function':'10','extras':'10','retrieval':'12'}
# Only vocabulary for navigation, not candidate knowledge. Exclude named target/requirements and target-dependent topics.
EXCLUDE={'녹색 방석','목재 좌판','패딩 등받이','protected parts','부품 보호','재질 보호','2칸 책상','green dinner chair','녹색 방석 의자','medium table','중형 목재 탁자','세탁기','washing machine','무광 도장 외장'}
def norm(s):return ' '.join(s.casefold().split())
def blob(path):
    x=Path(path).read_bytes()
    return hashlib.sha1(('blob '+str(len(x))+'\0').encode()+x).hexdigest()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def open_ro(path):return sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
@contextmanager
def open_book(path):
    path=Path(path)
    packed=path if path.suffix=='.xz' else path.with_suffix(path.suffix+'.xz')
    if packed.exists() and (path==NEW or path.suffix=='.xz' or not path.exists()):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'minecraft_encyclopedia.sqlite'
            with lzma.open(packed,'rb') as src,dest.open('wb') as dst:shutil.copyfileobj(src,dst)
            with closing(open_ro(dest)) as db:yield db
    else:
        with closing(open_ro(path)) as db:yield db
def init(path):
    if Path(path).resolve()==OLD.resolve():raise ValueError('historical DB protected')
    db=initialize(path)
    try:
        db.executescript((HERE/'schema.sql').read_text(encoding='utf-8'))
        tax=load(ROOT/'results/MC_ENC/02/taxonomy.json')
        with db:
            for c in tax['chapters']:
                db.execute('INSERT INTO mc_chapter VALUES(?,?,?)',(c['id'],c['title'],c['ownership']))
                db.executemany('INSERT INTO mc_subtopic VALUES(?,?,?)',[(c['id'],i,s) for i,s in enumerate(c['subtopics'],1)])
            for t in load(R07)['topics']:
                if t['id'] not in TOPICS:continue
                db.execute('INSERT INTO mc_topic VALUES(?,?,?)',(t['id'],TOPICS[t['id']],t['title'].replace('·보호','').replace('·플라스틱','')))
                for a in t['aliases']:
                    if norm(a) in EXCLUDE:continue
                    db.execute('INSERT OR IGNORE INTO mc_alias VALUES(?,?,?)',(t['id'],a,norm(a)))
        return db
    except Exception:
        db.close();Path(path).unlink(missing_ok=True);raise
def index(db):
    return {'scope':'MINECRAFT_ONLY' if db.execute('select count(*) from mc_available_item').fetchone()[0] else 'MINECRAFT_ONLY_PREPARED','chapters':[{'id':i,'title':t,'subtopics':[s for s, in db.execute('SELECT title FROM mc_subtopic WHERE chapter_id=? ORDER BY ordinal',(i,))]} for i,t in db.execute('SELECT id,title FROM mc_chapter ORDER BY id')],'published_bulk_rows':db.execute('SELECT count(*) FROM mc_available_item').fetchone()[0],'published_synthesis_revisions':db.execute('SELECT count(*) FROM publication').fetchone()[0]}
def search(db,phrase):
    topics=[dict(id=i,chapter=c,title=t) for i,c,t in db.execute('SELECT DISTINCT t.id,t.chapter_id,t.title FROM mc_alias a JOIN mc_topic t ON t.id=a.topic_id WHERE a.normalized=? ORDER BY t.id',(norm(phrase),))]
    hits=[dict(revision=r,item_id=i,relation=k,topic=t) for r,i,k,t in db.execute('SELECT DISTINCT m.revision,m.item_id,m.relation,m.topic_id FROM mc_item_topic m JOIN mc_available_item i USING(revision,item_id) JOIN mc_alias a ON a.topic_id=m.topic_id WHERE a.normalized=? ORDER BY CASE m.relation WHEN \'DIRECT\' THEN 0 ELSE 1 END,m.item_id',(norm(phrase),))]
    return {'scope':'MINECRAFT_ONLY','query':phrase,'navigation_topics':topics,'results':hits,'note':'Navigation alias is not evidence. No unpublished batch is returned.'}
def lookup(db,value):
    # Exact source path or resource basename, independent of navigation aliases.
    if not value:raise ValueError('lookup needs source path or basename')
    rows=db.execute("""select revision,item_id,kind,natural_key,payload,status from mc_available_item
      where kind in ('model','texture','asset') and
      (json_extract(natural_key,'$[0]')=? or json_extract(natural_key,'$[0]') like ? escape '!') order by kind,natural_key""",
      (value,'%/'+value.replace('!','!!').replace('%','!%').replace('_','!_'))).fetchall()
    out=[]
    for r,i,k,key,p,st in rows:
        ev=[dict(group=g,path=f,blob=b,locator=json.loads(l)) for g,f,b,l in db.execute("""select e.field_path,s.path,s.blob,l.locator from mc_item_evidence e join mc_source_locator l on l.id=e.locator_id join mc_source_file s on s.id=l.source_id where e.revision=? and e.item_id=? order by e.field_path,s.path,l.locator""",(r,i))]
        out.append(dict(revision=r,item_id=i,kind=k,natural_key=json.loads(key),payload=json.loads(p),status=st,evidence=ev))
    return {'scope':'MINECRAFT_ONLY','query':value,'results':out}
def history_routes(db,phrase):
    reader=Reader(db)
    if reader.revision!='F01-R08-DERIVED-01-1':raise ValueError('only fixed R08 history')
    disp={x['candidate_id']:x for x in load(R08/'execution.json')['candidate_dispositions'] if x['status']=='INCLUDED'}
    out=[]
    for t in load(R07)['topics']:
        if norm(phrase) not in {norm(x) for x in t['aliases']}:continue
        for typ in ('direct','support'):
            for cid in t[typ]:
                d=disp.get(cid)
                if d and d['page_id'] in reader.pages:
                    out.append({'candidate':cid,'relation':typ.upper(),'record_id':d['record_id'],'page_id':d['page_id'],'claim_ids':d['claims']})
    return {'scope':'HISTORICAL_R08_ONLY_NOT_MC_BOOK','query':phrase,'routes':out,'note':'Historical routing, not proof of material or target-specific technique. Direct/support separate.'}
def expected_claims(db):
    r=Reader(db); assert r.revision=='F01-R08-DERIVED-01-1'
    c=load(R08/'integration_candidates.json'); a=load(R08/'approval.json')
    assert blob(R08/'integration_candidates.json')==a['candidate_pin']['blob']
    assert [x['candidate_id'] for x in c['candidates']]==a['candidate_ids']
    base=ROOT.parents[2]
    out=[]
    for x in c['candidates']:
        cid=x['candidate_id']; s=x['source_candidate']; path=base/s['path']
        assert blob(path)==s['blob'],s['path']
        match=re.fullmatch(r'(records|procedures)\[id=(.+)\]',s['locator'])
        assert match and match[2]==cid and sum(z['id']==cid for z in load(path)[match[1]])==1
        for role in ('source','guidance'):
            claim='claim-'+cid.lower()+'-'+role
            statement,ev=db.execute('SELECT statement,evidence_json FROM claim_detail WHERE revision_id=? AND claim_id=?',(r.revision,claim)).fetchone()
            expected=x['evidence_anchors']+([s] if role=='guidance' else [])
            old=[]
            for e in json.loads(ev):
                ar=db.execute('SELECT anchor_json FROM target WHERE revision_id=? AND target_id=?',(r.revision,e['source'])).fetchone()
                old.append(json.loads(ar[0]))
            assert len(old)==len(expected)
            def key(z):return (z.get('repository','sanato-nb/Minecraft_Furniture_Style_Research'),z['ref'],z['path'],z['blob'])
            assert all(key(u)==key(v) for u,v in zip(old,expected))
            assert statement==x['field_draft']['synthesis.summary' if role=='source' else 'synthesis.application_guidance']
            fixed=[]
            for u,v in zip(old,expected):
                ident=(*key(v),v['locator'])
                fixed.append({'anchor_id':'mc-locator-'+hashlib.sha256(encode(ident).encode()).hexdigest()[:24],**v,'prior_locator':u.get('locator'),'locator_changed':u.get('locator')!=v['locator']})
            out.append({'claim_id':claim,'candidate':cid,'role':role,'anchors':fixed})
    return out
def check(path):
    before=sha(OLD)
    with closing(open_ro(OLD)) as old:
        fixes=expected_claims(old)
        assert len(fixes)==84
        routes={s:history_routes(old,s)['routes'] for s in ('거친 판재','무광 도장 외장','녹색 방석')}
        assert all(routes.values())
        assert all(x['relation'] in ('DIRECT','SUPPORT') for v in routes.values() for x in v)
    with closing(open_ro(path)) as db:
        ix=index(db); assert len(ix['chapters'])==12 and ix['published_bulk_rows']==ix['published_synthesis_revisions']==0
        assert db.execute('select count(*) from template_def').fetchone()[0]==36
        assert db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall()
        assert search(db,'거친 판재')['navigation_topics'] and not search(db,'거친 판재')['results']
        assert not search(db,'녹색 방석')['navigation_topics']
        assert not search(db,'Washing Machine')['navigation_topics']
        stats={'chapters':12,'subtopics':db.execute('select count(*) from mc_subtopic').fetchone()[0],'templates':36,'topics':db.execute('select count(*) from mc_topic').fetchone()[0],'aliases':db.execute('select count(*) from mc_alias').fetchone()[0],'bulk_rows':0,'published_revisions':0}
    # Exercise new constraints on a disposable copy; never insert test rows in the real book.
    with tempfile.TemporaryDirectory() as td:
        with closing(open_ro(path)) as src, closing(sqlite3.connect(Path(td)/'test.sqlite')) as db:
            src.backup(db);db.execute('pragma foreign_keys=on')
            v=('TEST','test-model','B','model','TEST','["model"]','{}','SOURCE',None)
            try:db.execute('INSERT INTO mc_item VALUES(?,?,?,?,?,?,?,?,?)',v)
            except sqlite3.IntegrityError:pass
            else:raise AssertionError('unapproved row accepted')
            db.execute("insert into mc_batch values('B','TEST','synthetic fixture',?,'APPROVED')",('0'*40,))
            db.execute('INSERT INTO mc_item VALUES(?,?,?,?,?,?,?,?,?)',v)
            assert db.execute('select count(*) from mc_available_item').fetchone()[0]==0
            db.execute("insert into mc_source_file values(1,'fixture','ref','test.csv',?,'APPROVED_DERIVED')",('0'*40,))
            db.execute("insert into mc_source_locator values(1,1,'CSV_KEY','id=A')")
            db.execute("insert into mc_source_locator values(2,1,'CSV_KEY','id=B')")
            db.execute("insert into mc_item_evidence values('TEST','test-model','size',2)")
            assert db.execute('select count(*) from mc_source_locator').fetchone()[0]==2
            db.execute("update mc_batch set status='SEALED' where batch_id='B'")
            assert db.execute('select count(*) from mc_available_item').fetchone()[0]==1
    assert sha(OLD)==before
    result={'status':'STRUCTURE_READY_NO_MIGRATION','stats':stats,'new_db_sha256':sha(path),'old_db_sha256':before,'old_db_unchanged':True,'claim_count':len(fixes),'claims_with_locator_changes':sum(any(a['locator_changed'] for a in x['anchors']) for x in fixes),'changed_locator_occurrences':sum(a['locator_changed'] for x in fixes for a in x['anchors']),'historical_corrections':fixes,'historical_route_probes':routes,'checks':{'integrity':'ok','foreign_keys':0,'unapproved_row_rejected':True,'draft_hidden':True,'same_file_distinct_row_locators':True,'sealed_fixture_visible':True,'scope_navigation_separated':True},'limits':'Corrected historical claim lookup uses approved proposal locators; external report locator content is not newly certified. Historical SQLite remains sealed, no canonical claim rewrites. New book has no transferred knowledge.'}
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('--db',type=Path,default=NEW);p.add_argument('command',choices=['init','index','search','history-search','history-claim','check','lookup']);p.add_argument('value',nargs='?');a=p.parse_args()
    if a.command=='init':
        with closing(init(a.db)) as db:out=index(db)
    elif a.command=='check':out=check(a.db)
    elif a.command.startswith('history-'):
        with closing(open_ro(OLD)) as db:
            out=history_routes(db,a.value) if a.command=='history-search' else next(x for x in expected_claims(db) if x['claim_id']==a.value)
    else:
        with open_book(a.db) as db:out=index(db) if a.command=='index' else lookup(db,a.value) if a.command=='lookup' else search(db,a.value)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
