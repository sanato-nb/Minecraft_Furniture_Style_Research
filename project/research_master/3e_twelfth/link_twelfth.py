"""Crosswalk existing F entry6 records, not a new asset measurement."""
import csv,json,sqlite3,hashlib,sys,re,collections
from pathlib import Path
old,cache,out=map(Path,sys.argv[1:4]); out.mkdir(exist_ok=True)
assert not (out/'linked_3e_twelfth.sqlite').exists()
base=sqlite3.connect(old)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dumps(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
assert sha(old)=='a459292a85c4a64c9241e961301f5a54387491c3a64d367e944332875db295a7'
db=sqlite3.connect(out/'linked_3e_twelfth.sqlite')
db.executescript("""
create table source_twelfth(sid integer primary key,path text not null,blob text not null,sha256 text not null,bytes integer not null);
create table f_crosswalk_twelfth(kind text not null, left_sid integer not null,left_locator text not null,right_sid integer not null,right_locator text not null,identity text not null,compared_fields text not null,discrepancies text not null,status text not null,primary key(kind,left_sid,left_locator,right_sid,right_locator),foreign key(left_sid) references source_twelfth(sid),foreign key(right_sid) references source_twelfth(sid));
""")
used=set(); cache_rows={}
def load(s):
 if s not in used:
  path,blob=base.execute('select path,blob from source_snapshot where sid=?',(s,)).fetchone()
  b=(cache/str(s)).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blob,(s,path)
  db.execute('insert into source_twelfth values(?,?,?,?,?)',(s,path,blob,sha(cache/str(s)),len(b)));used.add(s)
 return cache/str(s)
def R(s,key):
 r=list(csv.DictReader(load(s).open(encoding='utf-8-sig',newline='')))
 d={x[key]:(i,x) for i,x in enumerate(r,1)}
 assert len(d)==len(r),(s,key)
 return d
def J(s):return json.loads(load(s).read_text())
def add(kind,ls,ll,rs,rl,ident,fields,hold=False):
 load(ls);load(rs)
 bad={k:v for k,v in fields.items() if v[0]!=v[1]}
 status='MISMATCH_HOLD' if bad else ('AGREE_EXPLICIT_HOLD' if hold else 'AGREE_SCOPED')
 db.execute('insert into f_crosswalk_twelfth values(?,?,?,?,?,?,?,?,?)',(kind,ls,str(ll),rs,str(rl),ident,dumps(fields),dumps(bad),status))
def same(a,b,keys):return {k:[a[k],b[k]] for k in keys}
M=R(1992,'model_path');G=R(2013,'model_path');S=R(2021,'model_path');Q=R(2005,'source_path');P=R(2014,'model_path');T=R(2018,'model_path');H=R(1995,'model_path')
I=R(1993,'original_PNG_path');X=R(2047,'path')
assert set(M)==set(G)==set(S)==set(Q)==set(P)==set(T)
assert set(I)==set(X)
geo=['model_sha','geometry_provider_path','geometry_provider_sha','element_count','face_count']
for path,(i,m) in M.items():
 j,g=G[path];k,s=S[path];l,q=Q[path];o,p=P[path];t,tex=T[path]
 add('model_geometry_projection',1992,i,2013,j,path,same(m,g,geo)|{'geometry_tags':[m['geometry_tags'],g['tags']]})
 add('style_geometry_projection',2021,k,2013,j,path,same(s,g,[x for x in g if x!='model_path']))
 add('model_queue_identity',2014,o,2005,l,path,{'sha':[p['model_sha'],q['git_blob_sha']],'queue_index':[p['F_queue_index'],q['F_queue_index']],'D_direct':[p['D_direct_selected'],q['D_direct_model_selected']],'E_exception':[p['E_exception'].upper()=='TRUE',q['E_exception_owned']=='YES']})
 add('style_source_projection',2021,k,2014,o,path,same(s,p,['model_sha','F_queue_index','source_json_direct','parent_chain_json','geometry_provider_path','geometry_provider_sha','E_exception','D_direct_selected']))
 linked=json.loads(m['PNG_path_sha_firstframe_json'])
 bound={(x['path'],x['sha']) for x in json.loads(tex['F_original_PNG_paths_sha_json']) if x.get('path') and x.get('sha')}
 add('model_texture_set',1992,i,2018,t,path,{'model_sha':[m['model_sha'],tex['model_sha']],'bound_path_sha_set':[sorted((x['path'],x['sha']) for x in linked),sorted(bound)],'unique_count':[int(m['unique_bound_C_png']),int(tex['F_PNG_unique_count'])]})
 add('style_texture_set',2021,k,2018,t,path,{'model_sha':[s['model_sha'],tex['model_sha']],'bound_path_sha_set':[sorted(set(tuple(x) for x in json.loads(s['source_PNG_paths_json']))),sorted(bound)],'prior_faces':[s['C_prior_face_rows'],tex['C_prior_face_rows']]})
 hold=not linked or m['E_exception']=='true'
 add('model_style_scope',1992,i,2021,k,path,same(m,s,geo+['E_exception','D_direct_selected','F3_explicit_unresolved'])|{'visual_type':[m['F3_visual_vs_geometry_type'],s['F3_visual_type']],'observed_count':[int(m['observed_first_frame_png']),int(s['F3_linked_PNG_count'])],'sheet_ids':[sorted({int(x['contact_sheet']) for x in linked}),sorted(int(x) for x in re.findall(r'\d+',s['F3_contact_sheet_ids']))]},hold)
 for b in linked:
  n,im=I[b['path']]
  add('model_first_frame_reference',1992,i,1993,n,path+' | '+b['path'],{'git_sha':[b['sha'],im['original_PNG_git_sha']],'first_frame_sha256':[b['first_frame_sha256'],im['first_frame_RGBA_SHA256']],'alpha':[float(b['alpha']),float(im['first_frame_alpha_coverage'])],'sheet':[int(b['contact_sheet']),int(re.search(r'contact_(\d+)',im['contact_sheet_path']).group(1))]},hold)
 if path in H:
  n,h=H[path]
  add('unbound_hold_projection',1995,n,1992,i,path,same(h,m,[x for x in h if x!='model_path']),True)
assert set(H)=={p for p,(_,m) in M.items() if not json.loads(m['PNG_path_sha_firstframe_json'])}
for path,(i,a) in I.items():
 j,b=X[path]
 add('png_pixel_ledger_projection',1993,i,2047,j,path,{
  'index':[a['index'],b['index']],'git_sha':[a['original_PNG_git_sha'],b['source_git_sha']],'rgba_sha256':[a['original_RGBA_SHA256'],b['source_RGBA_SHA256']],'first_frame_sha256':[a['first_frame_RGBA_SHA256'],b['first_frame_sha256']],'full_dimensions':[a['full_dimensions'],b['full_width']+'x'+b['full_height']],'first_frame_dimensions':[a['first_frame_dimensions'],b['first_frame_width']+'x'+b['first_frame_height']],'alpha_coverage':[float(a['first_frame_alpha_coverage']),float(b['alpha_covered'])],'partial_alpha_pixels':[int(a['partial_alpha_pixels']),int(b['partly_transparent_pixels'])],'avg_visible_RGB':[json.loads(a['avg_visible_RGB']),json.loads(b['avg_visible_RGB'])]})
summary=J(1994);pixels=J(2048);audit=J(2001)
def aggregate(s,pointer,expected,rs,actual,scope):
 add('ledger_aggregate',s,pointer,rs,scope,pointer,{'value':[expected,actual]})
vals=[a for _,a in I.values()];ms=[m for _,m in M.values()];gs=[g for _,g in G.values()];qs=[q for _,q in Q.values()]
for key,val,src in [
 ('png_first_frames',len(I),1993),('first_frame_visually_screened',sum(v['visual_contact_status'].startswith('FIRST_FRAME_DIRECTLY_DISPLAYED_AND_SCREENED') for v in vals),1993),
 ('manual_descriptive_example_png',sum(v['description_type']=='DIRECT_VISIBLE_EXAMPLE' for v in vals),1993),
 ('alpha_partial_or_cutout_png',sum(float(v['first_frame_alpha_coverage'])<1 for v in vals),1993),
 ('full_alpha_png',sum(float(v['first_frame_alpha_coverage'])==1 for v in vals),1993),
 ('animated_tall_png',sum(int(v['full_height'])>int(v['first_frame_height']) for _,v in X.values()),2047),
 ('model_rows',len(M),1992),('models_with_observed_bound_png',sum(int(m['observed_first_frame_png'])>0 for m in ms),1992),
 ('models_without_bound_png_explicit_source_hold',len(H),1995),('model_source_scope_rows_accepted',sum(m['F3_style_scope_accepted']=='true' for m in ms),1992),('E_source_exceptions',sum(m['E_exception']=='true' for m in ms),1992),
 ('new_runtime_renderer_certifications',sum(s['F3_actual_game_renderer']!='UNVERIFIED' for _,s in S.values()),2021),('new_model_semantic_certifications',sum(s['F3_semantic_identity_certified']!='NO' for _,s in S.values()),2021)]:
 aggregate(1994,'/count/'+key,summary['count'][key],src,val,'all rows; alpha groups use coverage <1 vs =1' if 'alpha' in key else 'all rows')
for key,val in [('texture_paths',len(I)),('unique_full_images',len({v['source_RGBA_SHA256'] for _,v in X.values()})),('images_have_visible_first_frame',sum(float(v['alpha_covered'])>0 for _,v in X.values())),('fully_transparent_first_frame',sum(float(v['alpha_covered'])==0 for _,v in X.values())),('partially_transparent_first_frame',sum(float(v['alpha_covered'])<1 for _,v in X.values())),('animated_tall_png_count',sum(int(v['full_height'])>int(v['first_frame_height']) for _,v in X.values()))]:
 aggregate(2048,'/'+key,pixels[key],2047,val,'all rows; alpha groups use coverage <1' if key=='partially_transparent_first_frame' else 'all rows')
for key,val,src in [('source_applied_elements',sum(int(g['element_count']) for g in gs if g['element_count']!='N/A'),2013),('source_applied_faces',sum(int(g['face_count']) for g in gs if g['face_count']!='N/A'),2013),('source_model_direct_JSON_SHA_verified',sum(p['source_json_direct']=='YES' for _,p in P.values()),2014),('source_parent_chain_checked',sum(p['parent_chain_sha_verified']=='YES' for _,p in P.values()),2014),('E_exceptions',sum(m['E_exception']=='true' for m in ms),1992),('geometry_sources',sum(m['E_exception']=='false' for m in ms),1992),('C_linked_PNG_faces',sum(int(q['C_bound_png_faces_prior']) for q in qs),2005),('C_unbound_face_refs',sum(int(q['C_unbound_template_faces_prior']) for q in qs),2005),('D_direct_selected',sum(q['D_direct_model_selected']=='YES' for q in qs),2005),('D_not_direct_selected',sum(q['D_direct_model_selected']=='NO' for q in qs),2005),('original_D_choice_rows',sum(int(s['D_original_rule_choices']) for _,s in S.values()),2021)]:
 aggregate(2001,'/'+key,audit[key],src,val,'all rows')
# New exact report-field to computed ledger comparison, not earlier report-to-summary matching.
for sid,word,expect,rs,actual in [(1990,'고유 PNG→모델 참조',474,1992,sum(int(m['observed_first_frame_png']) for m in ms)),(1990,'고유 이미지 본문은',328,2047,len({v['source_RGBA_SHA256'] for _,v in X.values()})),(2008,'요소 **661개**',661,2013,sum(int(g['element_count']) for g in gs if g['element_count']!='N/A')),(2008,'face **2,412개**',2412,2013,sum(int(g['face_count']) for g in gs if g['face_count']!='N/A')),(2008,'모델 선택 **678행**',678,2021,sum(int(s['D_original_rule_choices']) for _,s in S.values()))]:
 lines=[(i,x) for i,x in enumerate(load(sid).read_text().splitlines(),1) if word in x];assert len(lines)==1,(sid,word,lines)
 i,line=lines[0]
 add('report_ledger_aggregate',sid,str(i)+':'+word,rs,'all rows',word,{'reported_vs_recounted':[expect,actual]})
db.commit()
for table in ['source_twelfth','f_crosswalk_twelfth']:
 cur=db.execute('select * from '+table+' order by 1,2,3')
 with (out/(table+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
roll=db.execute('select kind,status,count(*) from f_crosswalk_twelfth group by 1,2 order by 1,2').fetchall()
with (out/'rollup_twelfth.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['kind','status','records']);w.writerows(roll)
assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
assert not db.execute('pragma foreign_key_check').fetchall()
print(*roll,sep='\n')
print('sources',len(used))
print('fields',sum(len(json.loads(x[0])) for x in db.execute('select compared_fields from f_crosswalk_twelfth')))
print('mismatches',db.execute("select identity,kind,discrepancies from f_crosswalk_twelfth where status='MISMATCH_HOLD' limit 8").fetchall())
