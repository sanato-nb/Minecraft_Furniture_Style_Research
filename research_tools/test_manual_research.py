import hashlib,json,os,pathlib,shutil,subprocess,sys,tempfile
from PIL import Image
import argparse
parser=argparse.ArgumentParser(description='Run offline synthetic manual-research integration checks')
parser.add_argument('--source-root',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1] / 'archive' / 'legacy')
parser.add_argument('--runner',type=pathlib.Path,default=pathlib.Path(__file__).with_name('manual_research.py'))
args=parser.parse_args();full=args.source_root.resolve();runner=args.runner.resolve()
with tempfile.TemporaryDirectory(prefix='mcfr-manual-') as d:
 work=pathlib.Path(d); root=work/'isolated'; dst=root/'src/mcfr'; dst.mkdir(parents=True)
 for p in (full/'src/mcfr').iterdir():
  if p.name in {'__init__.py','foundation.py','research_db.py','research_engine.py','source_jobs.py','cross_research.py','visual_check.py'} or p.suffix=='.sql':shutil.copy2(p,dst/p.name)
 sys.path.insert(0,str(root/'src'))
 from mcfr import research_db as dbm,research_engine as engine,source_jobs
 from contextlib import closing
 dbpath=work/'fixture.sqlite'; dbm.initialize(dbpath)
 src=work/'source';src.mkdir();(src/'a.json').write_bytes(b'{}')
 ids=[]
 with closing(dbm.open_db(dbpath,'rw')) as db:
  for key in ['left','right']:
   with dbm.write_transaction(db):
    dbm.register_release(db,dict(release_key=key,profile='mods',target_id=key,version='1',minecraft_version='1.21.11',loader='fabric',pin_algorithm='SHA256',pin_digest='a'*64,source='synthetic'),[{ 'source_path':'a.json','kind':'model','resource_id':'fixture:block/a','hash_algorithm':'SHA256','digest':hashlib.sha256(b'{}').hexdigest()}])
    dbm.create_run(db,key,key,'FRESH',None)
   job=source_jobs.scan(db,key+'-job',key,src);assert job['status']=='PASS';ids.append(job['execution_id'])
 a=work/'a.png';b=work/'b.png';Image.new('RGBA',(2,2),(0,0,0,255)).save(a);Image.new('RGBA',(2,2),(0,0,0,128)).save(b)
 before=hashlib.sha256(dbpath.read_bytes()).hexdigest()
 cases=[(('visual',str(a),str(b)),lambda x:x['status']=='DIFFERENCE' and x['changed_pixels']==4), (('db-summary','--db',str(dbpath)),lambda x:len(x['releases'])==2), (('plan','--db',str(dbpath),'left'),lambda x:x['counts']['all']==1), (('execution-show','--db',str(dbpath),'left'),lambda x:len(x)==1 and x[0]['status']=='PASS'), (('compare','--db',str(dbpath),*ids),lambda x:x['shared_profiles']==1), (('scan-status','--db',str(dbpath),'left-job'),lambda x:x['status']=='PASS'), (('source-verify','--db',str(dbpath),'left','--source',str(src)),lambda x:x['status']=='PASS' and x['verified']==1)]
 def run(args):return subprocess.run([sys.executable,str(runner),'--source-root',str(root),*args],capture_output=True,text=True)
 for args,check in cases:
  cp=run(args);assert cp.returncode==0,(args,cp.stderr);assert check(json.loads(cp.stdout)),(args,cp.stdout);print('PASS',args[0])
 assert before==hashlib.sha256(dbpath.read_bytes()).hexdigest();print('PASS database bytes unchanged')
 missing=work/'missing.sqlite';cp=run(('db-summary','--db',str(missing)));assert cp.returncode!=0 and not missing.exists();print('PASS missing DB rejected without creation')
 (dst/'research_engine.py').write_text('# changed\n');cp=run(('db-summary','--db',str(dbpath)));assert cp.returncode!=0 and 'Unexpected source blob' in cp.stderr;print('PASS mismatched source rejected')
 assert not (root/'harness').exists() and not (root/'registry').exists() and not (dst/'ai_review.py').exists();print('PASS standalone without harness/registry/AI modules')
