import collections as c
import csv,json,hashlib,re,sqlite3,subprocess,sys
from pathlib import Path
V=Path('project/encyclopedia/v2')
M=V/'migration'
O=M/'triage/historical_projection_02A_T6H'
base='ad643b5bc543e2ac6417808338c865601d10cc60'
P=Path('research/vanilla_models/phase_1-2-B')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def write(p,columns,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(columns.split());w.writerows(rows)
def load(p):
    b=p.read_bytes(); sha=blob(b)
    assert sha==subprocess.check_output(['git','rev-parse',f'{base}:{p}'],text=True).strip()
    with p.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.reader(f,strict=True); h=next(rd); rows=list(rd)
    assert len(h)==len(set(h)) and all(len(r)==len(h) for r in rows)
    return [dict(zip(h,x)) for x in rows],dict(path=str(p),sha=sha,bytes=len(b),rows=len(rows),columns=len(h))
def main():
    O.mkdir(exist_ok=True)
    aliases={}
    for group in [
        'leaf_path leaf_full_source_path','leaf_sha leaf_git_blob_sha',
        'provider_path effective_source_path source_geometry_provider_path effective_provider_path geometry_provider_path source_provider_path',
        'provider_sha effective_source_git_blob_sha source_geometry_provider_sha effective_provider_sha geometry_provider_git_sha source_provider_sha',
        'element_index original_element_index','raw_from source_from from original_from','raw_to source_to to original_to',
        'raw_dimensions source_dimensions_pre_rotation dimensions_pre_rotation dimensions_pre_rotation',
        'outside_0_16 out_of_0_16_source_coordinates','negative_axes negative_dimension_axes_source source_negative_dimension_axes negative_dimension_axes',
        'zero_thickness_axes source_zero_thickness_axes','rotation_present rotation_declared',
        'rotation_raw_json rotation_json rotation_source_json','face_count declared_faces source_face_declarations declared_face_count source_face_count',
        'face_directions source_face_directions declared_face_dirs face_dirs',
        'cullface_refs explicit_cullface_face_count source_faces_with_cullface source_cullface_refs',
        'inherited inherited_element_instance element_geometry_is_inherited geometry_inherited inherited_from_parent',
    ]:
        a,*others=group.split(); aliases.update(dict.fromkeys(others,a))
    def key(x):
        m={aliases.get(k,k):v for k,v in x.items()}
        result=tuple(m[k] for k in ('leaf_path','leaf_sha','provider_path','provider_sha','element_index'))
        assert all(result) and all(re.fullmatch('[0-9a-f]{40}',result[i]) for i in (1,3)) and re.fullmatch('[0-9]+',result[4])
        return result
    targets={}; receipts=[]; names={}
    for pri in ('P1','P2','P3'):
        p=P/f'entry10/ELEMENTS_{pri}_ALL.csv'; rows,r=load(p);receipts.append(r); names[pri]=r
        for line,x in enumerate(rows,2):
            k=key(x);assert k not in targets and x['priority']==pri
            targets[k]=(pri,line,x)
    stats=c.Counter(); links=[]; residual=[]; summary=[]; covered=set(); seen=c.Counter()
    for entry in range(1,11):
        p=P/f'entry{entry}/ELEMENTS.csv'; rows,r=load(p);receipts.append(r)
        group=c.defaultdict(c.Counter)
        for line,x in enumerate(rows,2):
            k=key(x);seen[k]+=1
            pri,tline,y=targets.get(k,('', '', {}))
            counts=group[pri]
            counts['rows']+=1
            counts['matched']+=bool(pri)
            if pri:covered.add(k)
            remainder=[]
            for f,value in x.items():
                dst=aliases.get(f,f)
                state='UNMATCHED_KEY' if not pri else 'ABSENT_TARGET_FIELD' if dst not in y else 'EXACT_FIELD' if value==y[dst] else 'DIFFERENT_VALUE_OR_REPRESENTATION'
                stats[state]+=1;counts[state]+=1
                if state!='EXACT_FIELD':
                    remainder.append([f,dst if dst in y else '',state])
            counts['exact_rows']+=not remainder
            if remainder:residual.append((entry,line,pri,tline,json.dumps(remainder,separators=(',',':'))))
            links.append((entry,line,pri,tline,len(x),len(remainder)))
        for pri,n in sorted(group.items()):
            summary.append((str(p),r['sha'],names.get(pri,{}).get('path',''),names.get(pri,{}).get('sha',''),n['rows'],n['matched'],n['exact_rows'],n['EXACT_FIELD'],n['DIFFERENT_VALUE_OR_REPRESENTATION'],n['ABSENT_TARGET_FIELD'],n['UNMATCHED_KEY']))
    assert len(seen)==len(links)
    assert sum(stats.values())==sum(x[4] for x in links)
    assert sum(x[5] for x in links)==sum(v for k,v in stats.items() if k!='EXACT_FIELD')
    write(O/'manifest.csv','source_path source_sha retained_target target_sha rows matched_rows exact_rows equal_cells different_cells absent_cells unmatched_cells',summary)
    write(O/'row_projection.csv','source_entry source_record target_priority target_record source_fields residual_fields',links)
    write(M/'partial/T6H_residual_row_index.csv','source_entry source_record target_priority target_record residual_field_target_state',residual)
    dbpath=Path(sys.argv[1]).resolve()
    db=sqlite3.connect(dbpath.as_uri()+'?mode=ro&immutable=1',uri=True)
    status=json.loads((M/'STATUS.json').read_text())
    canonical_blob=blob((V/'data/minecraft_encyclopedia.sqlite.xz').read_bytes())
    assert canonical_blob==status['canonical_db_packed_blob']
    sha=hashlib.file_digest(dbpath.open('rb'),'sha256').hexdigest()
    assert sha=='cdf04fd7a434d1baa30fb869a3ac36843c95c9a709b812477e0ee517866531db'
    kinds=dict(db.execute('select kind,count(*) from mc_item where revision=? group by kind',(status['canonical_revision'],)))
    assert sum(kinds.values())==status['canonical_records']
    assert db.execute('pragma quick_check').fetchone()==('ok',)
    evidence=db.execute('select count(*) from mc_source_file where path in ('+','.join('?' for _ in receipts)+')',[r['path'] for r in receipts]).fetchone()[0]
    source_groups=c.defaultdict(list)
    for r in summary:source_groups[r[0]].append(r)
    excluded=[p for p,rr in source_groups.items() if all(r[4]==r[6] for r in rr)]
    prio={x['path'] for f in (M/'triage').glob('*.csv') if f.name not in ('exact_blob_aliases.csv',) for x in csv.DictReader(f.open()) if x.get('priority')=='PRIMARY_REVIEW'}
    new_excluded=sorted(set(excluded)&prio)
    audit=dict(revision='MC-ENC-MIGRATION-QUEUE-02A-T6H',baseline_commit=base,verified_blobs=receipts,
      source_paths=10,target_paths=3,source_rows=len(links),target_rows=len(targets),target_rows_without_source=len(targets.keys()-covered),
      unmatched_source_rows=sum(not x[2] for x in links),exact_rows=sum(not x[5] for x in links),field_status_counts=stats,
      field_aliases=aliases,complete_source_projections=sorted(excluded),primary_read_exclusions=new_excluded,
      canonical=dict(blob=canonical_blob,sha256=sha,revision=status['canonical_revision'],kind_counts=kinds,matching_source_paths=evidence,source_paths_checked=len(receipts),element_rows=kinds.get('element',0),scope='Explicit element records and source path registry only. Related face/geometry fields are not ruled out.'),
      row_locator='1-based logical CSV record including header; residual triples [source field, target field or empty, state]')
    dump(O/'audit.json',audit)
    coverage=status['coverage_audit']
    coverage.update(unique_content_compared_files=143,unique_source_files=120,unique_target_files=23,unique_files_with_content_or_hash_comparison=154,
      unique_primary_read_exclusions=71+len(new_excluded),primary_queue_remaining=2504-len(new_excluded),basis='T6G baseline plus 13 disjoint T6H paths; T6H verified against Git blobs; T6H exclusion only when every original cell is exact.',
      report='triage/historical_projection_02A_T6H/audit.json')
    status['revision']=audit['revision']
    status['next']='02A-WORK-MASS: apply T1–T6H overlays; exact CSV row multiset comparisons and canonical provenance readback; explicitly retain uncertain pairs.'
    status['historical_projection_T6H']={k:audit[k] for k in ['source_rows','target_rows','exact_rows','field_status_counts','primary_read_exclusions','canonical']}
    dump(M/'STATUS.json',status)
    description=f"""# T6H 바닐라 요소 원장 대조

- 10개 원본과 3개 대표 원장을 고정 Git blob에 대조했다. 모델 경로·SHA, 형상 제공자 경로·SHA, 요소 번호로 대응했다. 비교는 대응 필드의 문자열을 그대로 사용했다.
- 원본 {len(links):,}행, 대표 {len(targets):,}행. 전체 일치 {audit['exact_rows']:,}행, 잔여 {sum(x[5] for x in links):,}필드. 우선 검토 재읽기 제외 {len(new_excluded)}개.
- [파일·대상](manifest.csv), [행 대응](row_projection.csv), [잔여 위치](../../partial/T6H_residual_row_index.csv), [상세 영수증](audit.json).
- 정본 읽기 전용 확인에서 요소 종류 레코드 {kinds.get('element',0)}개. 관련 면·모델 필드의 개별 이관 여부는 별도 대조 대상이다.
"""
    (O/'README.md').write_text(description)
    with (M/'pending/README.md').open('a') as f:
        f.write(f"\n## T6H 추가\n[요소 원장 대조](../triage/historical_projection_02A_T6H/README.md). 내용 검사 143/2911, 신규 제외 {len(new_excluded)}개. 다음은 02A-WORK-MASS 일괄 대조.\n")
    print(json.dumps({k:v for k,v in audit.items() if k not in ('verified_blobs','field_aliases')},ensure_ascii=False))
if __name__=='__main__':main()
