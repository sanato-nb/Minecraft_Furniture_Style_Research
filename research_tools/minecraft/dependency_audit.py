import ast,csv,json,sys,pathlib,re,collections,hashlib,argparse
parser=argparse.ArgumentParser(description='Audit only the current work-tree paths in the research tool catalog; no code is executed.')
parser.add_argument('source_root',type=pathlib.Path)
parser.add_argument('output',type=pathlib.Path)
parser.add_argument('--catalog',required=True,type=pathlib.Path)
args=parser.parse_args();root=args.source_root;output=args.output
std=set(sys.stdlib_module_names)|{'__future__'}
with args.catalog.open(encoding='utf-8',newline='') as f:
 records=[r for r in csv.DictReader(f) if r['scope']=='encyclopedia_work_tree']
files=[]
for r in records:
 p=root/r['path'];b=p.read_bytes();sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 if sha!=r['blob_sha']:raise ValueError(f'Blob mismatch: {r["path"]}')
 files.append(p)
files=sorted(files)
local={p.stem for p in files if p.suffix=='.py'}|{'mcfr'}
def pathrefs(s):
 return sorted(set(re.findall(r'(?:harness|registry|\.github)/[A-Za-z0-9_.\-/]+',s)))
def dotted(n):
 if isinstance(n,ast.Name):return n.id
 if isinstance(n,ast.Attribute):return dotted(n.value)+'.'+n.attr
 return ''
def scan(p):
 source=p.read_text(encoding='utf-8'); rel=p.relative_to(root).as_posix()
 row={'path':rel,'language':p.suffix[1:],'parse':'not_python','local_imports':'','external_candidates':'','relative_imports':'','harness_registry_references':'','exec_indicators':'','network_indicators':'','entrypoint':'','notes':''}
 row['harness_registry_references']=';'.join(pathrefs(source))
 if p.suffix!='.py':
  row['notes']='text reference scan only';return row
 try:t=ast.parse(source,filename=rel)
 except SyntaxError as e:row['parse']='syntax_error';row['notes']=str(e);return row
 row['parse']='ok';imports=set();relative=set();calls=set()
 for n in ast.walk(t):
  if isinstance(n,ast.Import): imports.update(a.name for a in n.names)
  elif isinstance(n,ast.ImportFrom):
   if n.level:relative.add('.'*n.level+(n.module or '')+(':'+','.join(a.name for a in n.names)))
   elif n.module:imports.add(n.module)
  elif isinstance(n,ast.Call):calls.add(dotted(n.func))
 row['local_imports']=';'.join(sorted(x for x in imports if x.split('.')[0] in local))
 row['external_candidates']=';'.join(sorted(x for x in imports if x.split('.')[0] not in local|std))
 row['relative_imports']=';'.join(sorted(relative))
 row['exec_indicators']=';'.join(sorted(x for x in calls if x.startswith(('subprocess.','runpy.','os.system','os.exec','os.spawn','exec','eval','importlib.import_module'))))
 row['network_indicators']=';'.join(sorted(x for x in calls if x.startswith(('requests.','urllib.','httpx.','socket.','urlopen','build_opener','aiohttp.'))))
 row['entrypoint']='yes' if re.search(r'if\s+__name__\s*==\s*[\'"]__main__[\'"]',source) else 'no'
 return row
rows=[scan(p) for p in files]
with output.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary={'files':len(rows),'python':sum(r['language']=='py' for r in rows),'parse':dict(collections.Counter(r['parse'] for r in rows)),'harness_refs':sum(bool(r['harness_registry_references']) for r in rows),'exec_indicators':sum(bool(r['exec_indicators']) for r in rows),'network_indicators':sum(bool(r['network_indicators']) for r in rows),'entrypoints':sum(r['entrypoint']=='yes' for r in rows),'external_candidates':dict(collections.Counter(x for r in rows for x in r['external_candidates'].split(';') if x)),'core':[{k:r[k] for k in ('path','local_imports','relative_imports','external_candidates','harness_registry_references','exec_indicators','network_indicators')} for r in rows if r['path'].startswith('src/mcfr/') and r['language']=='py'],'direct_harness_refs':[r['path'] for r in rows if r['harness_registry_references']],'syntax_errors':[r for r in rows if r['parse']=='syntax_error']}
print(json.dumps(summary,ensure_ascii=False))
