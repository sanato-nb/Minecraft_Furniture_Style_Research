"""Run from project root with pinned 3D+3E first/second/third and cached files."""
from table_scan import *
import hashlib,posixpath,sys
from decimal import ROUND_HALF_UP
from pathlib import Path
root=Path('stage3e_fourth'); out=root/'linked_3e_fourth.sqlite';assert not out.exists()
base=sqlite3.connect('file:integrated_thirtysecond.sqlite?immutable=1',uri=True)
d=sqlite3.connect('stage3e_third/linked_3e_third.sqlite')
c=sqlite3.connect(out)
c.executescript("""
create table reference_review_fourth(doc_sid int,line_no int,token text,status text,reason text,excerpt text,primary key(doc_sid,line_no,token)) without rowid;
create table citation_fourth(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table doc_reference_fourth(doc_sid int,target_sid int,line_no int,token text,excerpt text,method text,primary key(doc_sid,target_sid,line_no,token)) without rowid;
create table unlinked_doc_review_fourth(doc_sid int primary key,path text,structured_links int,doc_links int,decision text);
create table claim_mapping_fourth(doc_sid int,target_sid int,header_line int,report_col int,report_header text,key_field text,source_field text,component int,primary key(doc_sid,target_sid,header_line,report_col,source_field)) without rowid;
create table claim_review_fourth(doc_sid int,line_no int,report_col int,target_sid int,source_field text,row_key text,report_value text,source_value text,loc text,col int,source_hash text,db_hash text,outcome text,rep_sid int,rep_sec text,rep_loc text,rep_col int,rep_ptr text,status text,reason text,primary key(doc_sid,line_no,report_col,target_sid,source_field)) without rowid;
create table claim_source_fourth(sid int primary key,path text,blob text,sha256 text);
""")
regfull={sid:(path,blob,fmt) for sid,path,blob,fmt in p.execute('select sid,path,blob,format from source_snapshot')}
by_path={v[0]:k for k,v in regfull.items()}
docids={r[0] for r in p.execute('select sid from document')}
def verified_doc(ds):
 raw=Path('stage3e_first/documents/'+str(ds)).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==regfull[ds][1]
 return raw.decode('utf-8-sig').splitlines()
manual={(1192,28,'LEAF_MODEL_DIRECT_AUDIT.csv'):[1181],(1192,28,'MODEL_ELEMENT_GEOMETRY.csv'):[1182],(1192,30,'TEMPLATE_UV_FACE_VALIDATION.csv'):[1186],(1351,26,'04_SOURCE_REVIEW_LEDGER_544.csv'):[2876],(1352,15,'A_TO_BCDEFG_HANDOFF_QUEUE.csv'):[1338],(1368,3,'A_ASSET_REGISTRY_4669.csv'):[1324],(1611,17,'TEXTURE_BINDINGS.csv'):[1522,1534,1547,1560,1583],(2216,4,'D_ENTRY3_REMAINING_217_RULES.csv'):[1654]}
for ds,ln,t,method,line in d.execute("select doc_sid,line_no,token,method,excerpt from reference_review_third where status='deferred' and method in ('not_in_pinned_structured_registry','registered_name_without_unique_explicit_scope')"):
 assert verified_doc(ds)[ln-1]==line and t in line
 ids=manual.get((ds,ln,t),[])
 reason='explicit prior run/phase or exact blob from document'
 if ds==1351 and ids:assert regfull[2876][1] in line
 if ds==1611 and ids:assert '다섯 Entry' in line
 if not ids:
  reason={217:'generated action output not pinned as this run',473:'generated CLI output',1274:'generated recheck output',1608:'planned outputs, not completed source',1668:'C entry subset not specified',2078:'planned outputs',2276:'replayed output outside pinned registry',2279:'historical database outside pinned registry'}[ds]
 c.execute('insert into reference_review_fourth values(?,?,?,?,?,?)',(ds,ln,t,'resolved_structured' if ids else 'deferred',reason,line))
 for sid in ids:c.execute('insert into citation_fourth values(?,?,?,?,?,?)',(ds,sid,ln,t,line,reason))
# Only exact repository URLs or filenames explicitly present in the document's same directory. 
for ds,dp in d.execute("select doc_sid,path from unlinked_doc_review_third where outcome='no_exact_reference'"):
 counts=[0,0]
 for i,line in enumerate(verified_doc(ds),1):
  hits={}
  for m in re.finditer(r'https://github\.com/sanato-nb/Minecraft_Furniture_Style_Research/blob/(?:main|[0-9a-f]{40})/([^\s)`<>]+)',line):
   from urllib.parse import unquote
   path=unquote(m[1]);sid=by_path.get(path)
   if sid and sid!=ds:hits[sid]=(m[0],'explicit_repository_path_not_version_claim')
  # standalone tokens only; do not reinterpret a qualified path as same-directory
  for m in re.finditer(r'(?<![\w/.-])([\w.-]+\.(?:csv|tsv|jsonl|json|md|sqlite)(?:\.gz|\.xz)?)(?![\w/.-])',line):
   sid=by_path.get(posixpath.join(posixpath.dirname(dp),m[1]))
   if sid and sid!=ds:hits.setdefault(sid,(m[1],'explicit_same_directory_filename'))
  for sid,(tok,method) in hits.items():
   fmt=regfull[sid][2]
   if sid in docids:table='doc_reference_fourth';k=1
   elif fmt in ('TABLE','JSON','SQLITE'):table='citation_fourth';k=0
   else:continue
   c.execute('insert or ignore into '+table+' values(?,?,?,?,?,?)',(ds,sid,i,tok,line,method));counts[k]+=1
 c.execute('insert into unlinked_doc_review_fourth values(?,?,?,?,?)',(ds,dp,*counts,'exact reference recovered' if sum(counts) else 'no explicit pinned source reference; no inferred link'))
# Explicitly inspected semantic mappings; column names, units, and scope checked.
M=[
(220,231,31,'name',[(1,'elements'),(2,'uv')]),
(233,235,46,'n',[(1,'els'),(2,'rot'),(3,'flat')]),
(778,1308,26,'texture_id',[(1,'mean_luma'),(2,'luma_std'),(3,'mean_saturation'),(4,'unique_rgb_visible')]),
(831,1308,23,'texture_id',[(1,'png_bytes')]),
(837,835,22,'texture_id',[(1,'lr_exact_rgba_pairs_out_of_16'),(2,'tb_exact_rgba_pairs_out_of_16'),(3,'lr_exact_alpha_pairs_out_of_16'),(4,'tb_exact_alpha_pairs_out_of_16'),(5,'lr_rgb_mean_absolute_delta'),(6,'tb_rgb_mean_absolute_delta'),(7,'alpha_horizontal_adjacent_changes_out_of_240',0),(7,'alpha_vertical_adjacent_changes_out_of_240',1)]),
(1017,1308,20,'texture_id',[(1,'mean_luma'),(2,'luma_std')]),
(1071,1072,11,'texture_id',[(1,'visible_pixels'),(2,'edge_transparent_pixels'),(3,'transitions_total'),(4,'left_right_seam_alpha_mismatches'),(5,'top_bottom_seam_alpha_mismatches')]),
(1284,1286,37,'texture_id',[(1,'unique_rgb_visible'),(2,'mean_luma'),(3,'luma_std'),(4,'visible_pct'),(5,'fully_opaque_pct')]),
(1303,1296,32,'texture_id',[(1,'unique_rgb_visible'),(2,'luma_std'),(3,'visible_pct'),(4,'fully_opaque_pct')]),
(2280,2281,14,'model_id',[(1,'own_elements'),(2,'face_declarations')])]
for ds,sid,ln,key,maps in M:
 assert sid in pairs[ds];verified_doc(ds)
 raw=Path(cache[sid]).read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==regfull[sid][1]
 c.execute('insert or ignore into claim_source_fourth values(?,?,?,?)',(sid,reg[sid],regfull[sid][1],hashlib.sha256(raw).hexdigest()))
 source=read(sid);header=source[0];ki=header.index(key)
 idx=collections.defaultdict(list)
 for rn,row in enumerate(source[1:],1):
  if len(row)==len(header):idx[row[ki]].append((rn,row))
 _,hd,rows=next(x for x in tables(ds) if x[0]==ln)
 for j,f,*component in maps:
  co=component[0] if component else -1;k=header.index(f)
  c.execute('insert into claim_mapping_fourth values(?,?,?,?,?,?,?,?)',(ds,sid,ln,j,hd[j],key,f,co))
  for line_no,row in rows:
   rv=row[j].split('/')[co].strip() if co>=0 else row[j]
   found=idx[row[0]];sv=loc=sh=dh=oc=None;rep=[None]*5;status='deferred';reason='row key missing or nonunique (aggregate rows are not individual source rows)'
   if len(found)==1:
    rn,vals=found[0];loc=str(rn);sv=vals[k]
    x,y=decimal(rv.rstrip('%')),decimal(sv)
    sh=hashlib.sha256(json.dumps(sv,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
    mode=None
    if x is not None and y is not None and x.is_finite() and y.is_finite():
     if x==y:mode='exact_numeric'
     elif x.as_tuple().exponent<0 and y.quantize(Decimal(1).scaleb(x.as_tuple().exponent),rounding=ROUND_HALF_UP)==x:mode='report_precision_rounding'
    reason='numeric mismatch or unsupported representation'
    if mode:
     actual=base.execute("""select a.field,hex(a.raw_hash),a.outcome,r.rep_sid,r.rep_sec,r.rep_loc,r.rep_col,r.rep_ptr from address_state a join address_representative r using(sid,sec,loc,col,ptr) where a.sid=? and a.sec='table' and a.loc=? and a.col=? and a.ptr=''""",(sid,loc,k)).fetchone()
     if actual and actual[0]==f:
      _,dh,oc,*rep=actual
      if dh==sh and oc not in ('domain_definition_unverified','incomplete_prior_component_or_unresolved_prior_scope'):
       status='integrated_verified';reason=mode
      elif not dh and oc=='merged':
       status='source_verified_address_only';reason=mode+'; merged address has no raw hash; not full DB value proof'
      else:reason='DB address hash/outcome not verified'
     elif actual:reason='DB field mismatch'
     else:status='source_verified_no_address';reason=mode+'; no indexed cell; not full DB value proof'
   c.execute('insert into claim_review_fourth values('+','.join('?'*20)+')',(ds,line_no,j,sid,f,row[0],rv,sv,loc,k,sh,dh,oc,*rep,status,reason))
c.commit()
for table in ['reference_review_fourth','citation_fourth','doc_reference_fourth','unlinked_doc_review_fourth','claim_mapping_fourth','claim_review_fourth','claim_source_fourth']:
 cur=c.execute('select * from '+table)
 with (root/(table+'.csv')).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur)
print('references',c.execute('select status,count(*) from reference_review_fourth group by 1').fetchall())
print('isolated',c.execute('select decision,count(*) from unlinked_doc_review_fourth group by 1').fetchall())
print('claims',c.execute('select status,count(*) from claim_review_fourth group by 1').fetchall())
print('citation/doc',c.execute('select count(*) from citation_fourth').fetchone(),c.execute('select count(*) from doc_reference_fourth').fetchone())
assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
