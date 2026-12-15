"""Append reviewed field-level scopes to the preserved 3-B database."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from organize_3b_followup import Vanilla, js
import cleanup_history as history

BASE = 'a0e537eb1422b5ef7a270355cdca7f07c81f4e5d6232bc90490d555184edcf43'
COMMIT = '1ce43ae5bc2cc442e88c6178095e96b01f258033'
PROVISIONAL = 'CVKR'
EXPECTED = {'C':764920,'K':23794,'R':2432,'V':3024401}
CONTRACTS = {
 'D_OPTION':'D_DATA and analyze_states: state pin, rule ordinal and option ordinal; defaults and normalized angles preserved.',
 'D_SELECTION':'D option linked to exact C model key, resource, path and SHA; geometry status is C static status.',
 'D_RULE':'D rules use ordered selectors; option count independently joins the options ledger.',
 'D_STATE':'D_BLOCKSTATES pinned state and state-level source aggregates.',
 'D_DOMAIN':'D property domain is keyed by pinned blockstate and individual property.',
 'D_MULTIPART':'D evaluated assignment with matched rule indices, not a runtime state.',
 'C_MODEL':'C_DATA: model own declarations use its fixed asset and release key.',
 'C_EFFECTIVE':'C_DATA: applied geometry comes from a named provider; AABB is in the model frame.',
 'C_PARENT':'C_DATA: recorded ordered source chain anchored to exact C keys; unresolved terminal stays contextual.',
 'C_ELEMENT':'C declared element is indexed in the named provider. Calculated sizes and coordinates have that scope.',
 'C_FACE':'C declared face identity is provider, element ordinal and direction.',
 'F_PROJECTION':'Historical F typed origin crosswalk checks the specific value against the independently retained C or D row.',
 'F_HISTORY_METRIC':'Existing typed cleanup history contract and unique historical row key. Same-schema scope only.',
 'UV_PNG':'F texture handoff, entry01 PNG and entry02 counts agree on texture ID, resource, path and source pin.',
 'UV_REGION':'Entry02 measures fixed PNG pixels at a distinct UV rectangle and frame; source half-open pixel box retained.',
 'UV_SAMPLE_FACE':'Entry03 measurement attaches to sampled state, leaf/provider, element and face. PNG analyses preserve pinned texture and UV.',
 'UV_COMPARISON':'Entry03 paired states preserve both recorded cases and which metric was compared.',
 'UV_REGION_USAGE':'Entry02 region usage count combines the PNG-region with the recorded face census.',
 'V_FACE':'C vanilla face ledger: pinned leaf, contribution provider, element and declared face; element coordinates separate.',
 'V_FACE_TEXTURE':'Per-leaf slot resolution on a pinned contributing face; resolved resource stays an explicit operand.',
 'V_ELEMENT':'F/B declared element scope in the pinned provider as applied to its leaf; source geometry coordinates.',
 'V_MODEL':'B model ledger: fixed leaf or leaf-provider pair, source-frame metrics.',
 'V_ORIENTED_FACE':'R006 companion state coverage and rotated instance, R004 template and leaf plus R003 PNG pin.',
 'J_MODEL':'Exact pinned Git JSON copied inside a documented capture, with pointer resolved to model/slot/element/face.',
 'J_STATE_OPTION':'D JSONL: pinned blockstate, ordered rule and choice, each retained option value checked against source.',
 'J_STATE_CONTEXT':'D JSONL enumerated property assignment or source-domain member in the pinned study scope.',
}


def table(db,sid,section='table',roles=False):
    header=json.loads(db.execute('SELECT fields FROM extraction_section WHERE source_id=? AND section=?',(sid,section)).fetchone()[0])
    assert len(header)==len(set(header)),(sid,section)
    query="""SELECT r.locator,r.payload,t.roles FROM source_record r JOIN extraction_tabular t
          USING(source_id,section,locator) WHERE r.source_id=? AND r.section=? ORDER BY r.locator"""
    for loc,body,mask in db.execute(query,(sid,section)):
        values=history.atoms(body) if section.startswith('table:') else json.loads(body)
        r=dict(zip(header,values,strict=True))
        yield (loc,r,dict(zip(header,enumerate(mask),strict=True))) if roles else (loc,r)


def indexed(rows,key):
    result={}
    for loc,row in rows:
        k=key(row)
        assert k not in result,k
        result[k]=(loc,row)
    return result


def splitptr(pointer):
    return [x.replace('~1','/').replace('~0','~') for x in pointer.split('/')[1:]]


class Bulk:
    def __init__(self,db,repo):
        self.db=db
        self.van=Vanilla(db,repo)
        self.sources=dict(db.execute('SELECT path,id FROM source'))
        self.paths={v:k for k,v in self.sources.items()}
        self.known=set(db.execute("""SELECT i.source_id,i.locator,f.column_index
         FROM org3b_mod_projection_identity i JOIN mod_projection_row r USING(projection_id,source_record)
         JOIN mod_projection_field f ON f.projection_id=i.projection_id AND (r.mask & (1<<f.bit))<>0"""))
        self.mod={}
        for mod,pin,mc,version,release in db.execute('SELECT mod_id,source_pin,minecraft_version,mod_version,release_scope FROM org3b_release_context'):
            self.mod[mod]=(pin,mc,version,json.loads(release))
        self.assets={(p,h,k) for p,h,k in db.execute("""
          SELECT asset,blob,release_scope FROM mod_asset UNION SELECT path,blob,release_scope FROM org3bf_mod_asset_supplement""")}
        self.models=indexed(table(db,149),lambda r:r['model_key'])
        self.states=indexed(table(db,153),self.state_tuple)
        self.rules=indexed(table(db,163),lambda r:self.state_tuple(r)+(int(r['rule_index']),))
        self.options=indexed(table(db,164),lambda r:self.state_tuple(r)+(int(r['rule_index']),int(r['option_index'])))
        self.faces=indexed(table(db,144),lambda r:(r['source_key'],int(r['element_index']),r['direction']))
        self.elements=indexed(table(db,150),lambda r:(r['source_key'],int(r['element_index'])))
        self.modpins={}
        for key,(_,r) in self.models.items():
            if (r['path'],r['source_hash'],js(self.mod[r['mod']][3])) in self.assets and r['minecraft']==self.mod[r['mod']][1]:
                self.modpins[key]=[r['path'],r['source_hash'],r['mod'],self.mod[r['mod']][0],r['minecraft'],self.mod[r['mod']][2]]
        self.modstate={}
        for k,(_,r) in self.states.items():
            scope=self.mod[k[0]]
            if (r['path'],r['source_sha'],js(scope[3])) in self.assets:
                self.modstate[k]=[k[0],*scope[:3],r['path'],r['source_sha'],k[1]]
        self.proof=defaultdict(dict)
        for _,r in table(db,143):
            # C_VANILLA_PARENTS header is checked in the main replay audit.
            values=list(r.values())
            self.modpins[values[0]]=[values[3],values[4],'VANILLA_PROVIDER','C_PIN',values[1]]

    @staticmethod
    def state_tuple(r):
        return r['mod'],r['state_id']

    def put(self,sid,sec,loc,mask,groups):
        rows=[]
        seen=set()
        for contract,key,names,status in groups:
            if key is None:
                continue
            fields=[]
            for f in names.split():
                if f not in mask:
                    continue
                position,role=mask[f]
                if role not in PROVISIONAL+'L' or (sec=='table' and (sid,loc,position) in self.known):
                    continue
                assert position not in seen,(sid,sec,loc,f)
                seen.add(position); fields.append(position)
            if fields:
                rows.append((sid,sec,loc,contract,js(key),status,js(fields)))
        self.db.executemany('INSERT INTO org3bg_tabular VALUES(?,?,?,?,?,?,?)',rows)

    def scan(self,sid,assign,sec='table'):
        for loc,r,mask in table(self.db,sid,sec,True):
            self.put(sid,sec,loc,mask,assign(r,loc))

    def d_scope(self,key):
        state=self.modstate.get(key[:2])
        rule=self.rules.get(key[:3])
        if state and rule:
            r=rule[1]
            return ['mod-state-option' if len(key)==4 else 'mod-state-rule',state,key[2:],r['kind'],r['source_selector'],r['condition']]

    def mod_csv(self):
        option_count=Counter(k[:3] for k in self.options)
        def opt(r,loc):
            k=self.state_tuple(r)+(int(r['rule_index']),int(r['option_index']))
            choice=self.d_scope(k)
            assert all(int(r[axis])%360==int(r[axis+'_mod_360']) for axis in ('x','y'))
            assert r['uvlock'] in ('true','false') and int(r['weight'])>0
            fields='x y x_mod_360 y_mod_360 uvlock weight explicit_fields'
            m=self.models.get(r['model_key'])
            model=self.modpins.get(r['model_key'])
            linked=choice and model and m and all(r[a]==m[1][b] for a,b in [
                ('model_id','model_id'),('model_path','path'),('model_source_sha','source_hash'),('geometry_status','geometry_status')])
            return [('D_OPTION',choice,fields,'NEW_EXACT_VALUE'),
                    ('D_SELECTION',['state-selects-model',choice,model] if linked else None,
                     'geometry_status reference_status','NEW_EXACT_RELATION')]
        self.scan(164,opt)
        def rule(r,loc):
            k=self.state_tuple(r)+(int(r['rule_index']),)
            assert option_count[k]==int(r['options'])
            return [('D_RULE',self.d_scope(k),'condition source_selector options apply_form','NEW_EXACT_VALUE')]
        self.scan(163,rule)
        self.scan(153,lambda r,_:[('D_STATE',self.modstate.get(self.state_tuple(r)),
            'rule_count option_count observed_properties local vanilla_jar unresolved multipart_assignments variant_observed_domain_assignments variant_observed_domain_gaps variant_observed_domain_overlaps','NEW_EXACT_VALUE')])
        for tail,code,key,fields in [
            ('D_PROPERTY_DOMAINS.csv.gz','D_DOMAIN','property','observed_values rules_using_property'),
            ('D_MULTIPART_ASSEMBLIES.csv.gz','D_MULTIPART','observed_domain_assignment','selected_rule_indices selected_rule_count')]:
            sid=next(i for p,i in self.sources.items() if p.endswith('/D/'+tail))
            self.scan(sid,lambda r,_:[(code,[self.modstate[self.state_tuple(r)],r[key]] if self.state_tuple(r) in self.modstate else None,fields,'NEW_EXACT_VALUE')])
        def model(r,loc):
            leaf=self.modpins.get(r['model_key'])
            p=self.modpins.get(r['geometry_source_key'])
            return [('C_MODEL',['mod-model',*leaf] if leaf else None,'own_elements own_faces','NEW_EXACT_VALUE'),
                ('C_EFFECTIVE',['mod-applied-geometry',*leaf,p] if leaf and p else None,
                'geometry_status inherited_elements inherited_faces effective_elements effective_faces raw_bbox rotated_bbox rotated_size outside_raw outside_rotated faces_explicit_uv faces_implicit_uv faces_resolved faces_unbound faces_slot_cycle texture_resource_ids elements_nonvanilla_1_21_1_angle elements_outside_vanilla_1_21_1_coord_limit',
                'NEW_EXACT_VALUE' if leaf==p else 'NEW_EXACT_RELATION')]
        self.scan(149,model)
        def parents(r,loc):
            chain=r['chain_keys'].split('|')
            pins=[self.modpins.get(k) for k in chain]
            good=all(pins) and chain[0]==r['model_key'] and self.models[chain[0]][1]['model_id']==r['model_id'] and len(chain)==int(r['depth'])+1 and len(chain)>1 and r['terminal_status']=='ROOT'
            return [('C_PARENT',['mod-parent-chain',pins] if good else None,'declared_parent chain_keys depth','NEW_EXACT_RELATION')]
        self.scan(145,parents)
        self.scan(150,lambda r,_:[('C_ELEMENT',['mod-element',self.modpins[r['source_key']],int(r['element_index'])] if r['source_key'] in self.modpins else None,
            'source_from source_to pivot axis angle rescale raw_bbox rotated_bbox raw_size zero_axes reversed_axes outside_raw outside_rotated face_count nonvanilla_1_21_1_angle outside_vanilla_1_21_1_coord_limit','NEW_EXACT_VALUE')])
        self.scan(144,lambda r,_:[('C_FACE',['mod-face',self.modpins[r['source_key']],int(r['element_index']),r['direction']] if r['source_key'] in self.modpins else None,
            'direction texture_slot uv uv_declared uv_rotation cullface tintindex','NEW_EXACT_VALUE')])

    def historical(self):
        state_by_pin={tuple(v[4:7]):k for k,v in self.modstate.items()}
        assert len(state_by_pin)==len(self.modstate)
        state_map={}
        for _,r in table(self.db,192,'table:state'):
            k=state_by_pin.get((r['path'],r['sha'],r['state_id']))
            if k:
                state_map[r['id']]=k
        def option(r,_):
            k=state_map.get(r['state_id'])
            key=k+(r['rule_index'],r['option_index']) if k else ()
            original=self.options.get(key)
            if not original:
                return []
            o=original[1]
            cols='x y uvlock weight explicit_fields'
            values=(int(o['x']),int(o['y']),int(o['uvlock']=='true'),int(o['weight']),o['explicit_fields'])
            if tuple(r[c] for c in cols.split())!=values or (r['model_key'] or '')!=o['model_key']:
                return []
            return [('F_PROJECTION',self.d_scope(key),cols,'NEW_EXACT_VALUE')]
        self.scan(192,option,'table:option')
        def geometry(r,_):
            if r['model_key'] not in self.modpins or r['provider_key'] not in self.modpins:
                return []
            o=self.models[r['model_key']][1]
            if (r['provider_key'],r['element_instances'],r['face_instances'])!=(o['geometry_source_key'],int(o['effective_elements']),int(o['effective_faces'])):
                return []
            return [('F_PROJECTION',['mod-applied-geometry',*self.modpins[r['model_key']],self.modpins[r['provider_key']]],
                     'element_instances face_instances','NEW_EXACT_VALUE' if r['model_key']==r['provider_key'] else 'NEW_EXACT_RELATION')]
        self.scan(192,geometry,'table:geometry')
        def face(r,_):
            k=r['provider_key'],r['element_index'],r['direction']
            if k not in self.faces or k[0] not in self.modpins:
                return []
            o=self.faces[k][1]
            cols=('slot','uv','uv_declared','uv_rotation','cullface','tintindex')
            pairs=(o['texture_slot'],o['uv'],int(o['uv_declared']=='true'),int(o['uv_rotation']),o['cullface'],o['tintindex'])
            if tuple(str(r[c]) for c in cols)!=tuple(str(v) for v in pairs):
                return []
            return [('F_PROJECTION',['mod-face',self.modpins[k[0]],k[1],k[2]],'direction '+' '.join(cols),'NEW_EXACT_VALUE')]
        self.scan(192,face,'table:face')
        def element(r,_):
            k=r['provider_key'],r['element_index']
            if k not in self.elements or k[0] not in self.modpins:
                return []
            o=self.elements[k][1]
            same=lambda x: r[x]==o[x]
            names=[c for c in ('source_from','source_to','pivot','axis','rotated_bbox') if same(c)]
            if float(r['angle'])==float(o['angle']):
                names.append('angle')
            if r['rescale']==int(o['rescale']=='true'):
                names.append('rescale')
            return [('F_PROJECTION',['mod-element',self.modpins[k[0]],k[1]],' '.join(names),'NEW_EXACT_VALUE')]
        self.scan(192,element,'table:element')
        # Only metrics explicitly retained by the archival cleanup contract.
        # Keep local historical identity and require the same typed row address.
        for sid,sec in self.db.execute('SELECT DISTINCT source_id,section FROM org3bf_history_row'):
            if sid==192 and sec in ('table:option','table:geometry','table:face','table:element'):
                continue
            lookup={loc:(scope,json.loads(q),json.loads(cols)) for loc,scope,q,cols in self.db.execute(
                'SELECT locator,scope_source_id,qualifiers,metric_columns FROM org3bf_history_row WHERE source_id=? AND section=?',(sid,sec))}
            header=json.loads(self.db.execute('SELECT fields FROM extraction_section WHERE source_id=? AND section=?',(sid,sec)).fetchone()[0])
            def typed(r,loc):
                if loc not in lookup:
                    return []
                s,q,cols=lookup[loc]
                assert all(r[k]==v for k,v in q)
                return [('F_HISTORY_METRIC',['historical-metric',s,'recorded_'+sec[6:],q],
                    ' '.join(header[i] for i in cols),'HISTORICAL_METRIC_ONLY')]
            self.scan(sid,typed,sec)

    def uv(self):
        queue=indexed(table(self.db,181),lambda r:r['texture_id'])
        counts=indexed(table(self.db,453),lambda r:r['texture_id'])
        png=indexed(table(self.db,445),lambda r:r['texture_id'])
        textures={}
        for i,(_,c) in counts.items():
            _,q=queue[i]
            if not q['path'] or not q['source_sha'] or (q['resource_id'],q['source_sha'])!=(c['resource_id'],c['source_sha']):
                continue
            if i in png and (png[i][1]['computed_sha'],png[i][1]['pinned_path'])!=(q['source_sha'],q['path']):
                continue
            scope=self.mod.get(q['source_id'])
            textures[i]=['texture',q['minecraft'],q['source_id'],scope[0] if scope else q['source_hash_kind'],
                        q['path'],q['source_sha'],q['resource_id']]
        self.scan(445,lambda r,_:[('UV_PNG',textures.get(r['texture_id']),
          'png_bytes width height bit_depth png_color_type pixels_per_u pixels_per_v png_frames transparent partial_alpha opaque visible_rgb_colors top4_visible_rgba_counts','NEW_EXACT_VALUE')])
        self.scan(453,lambda r,_:[('UV_PNG',textures.get(r['texture_id']),
          'uv_regions face_instances static animated zero_uv outside_uv','NEW_EXACT_VALUE')])
        for i in range(455,466):
            def region(r,_):
                t=textures.get(r['texture_id'])
                c=counts[r['texture_id']][1]
                x,y,x2,y2=map(int,r['pixel_box'].split('|'))
                assert 0<=x<x2<=int(c['frame_width']) and 0<=y<y2<=int(c['frame_height'])
                assert 0<=int(r['frame'])<int(c['frame_count'])
                assert sum(int(r[k]) for k in ('transparent','partial_alpha','opaque'))==(x2-x)*(y2-y)
                key=['png-uv-region-frame',t,r['uv'],r['pixel_box'],int(r['frame'])] if t else None
                return [('UV_REGION',key,'uv pixel_box transparent partial_alpha opaque visible_rgb_colors top4_visible_rgba_counts','NEW_EXACT_VALUE'),
                        ('UV_REGION_USAGE',['png-region-census',key,'phase-1-4-entry02'] if key else None,'face_instances_per_uv','NEW_EXACT_VALUE')]
            self.scan(i,region)
        cases=indexed(table(self.db,468),lambda r:r['case'])
        def samples(r,_):
            c=cases[r['case']][1]
            model=self.models.get(r['model_key'])
            leaf=self.modpins.get(r['model_key'])
            provider=self.modpins.get(r['provider_key'])
            k=(r['provider_key'],int(r['element_index']),r['direction'])
            if not leaf or not provider or not model or model[1]['geometry_source_key']!=r['provider_key'] or k not in self.faces:
                return []
            if c['mod']!=model[1]['mod']:
                return []
            scope=['sampled-state-face',c['case'],c['mod'],c['block'],c['state'],c['assembly_sha'],leaf,provider,
                   r['rule_index'],r['option_index'],k[1],k[2],r['state_rotation_x'],r['state_rotation_y'],r['state_uvlock']]
            t=textures.get(r['texture_id'])
            pngproof=t and (t[-2],t[-1])==(r['texture_sha'],r['resource_id'])
            return [('UV_SAMPLE_FACE',scope,'direction local_size zero_thickness_axes slot uv_method uv_rotation u_reversed v_reversed tintindex cullface','NEW_EXACT_RELATION'),
                    ('UV_SAMPLE_FACE',['sampled-face-raster',scope,t,r['uv'],r['pixel_box'],r['status']] if pngproof else None,
                     'region_frame_count pixel_box pixels alpha_zero alpha_partial visible_rgb visible_luma_mean visible_luma_stddev visible_luma_span top_rgb rgba_sha256','NEW_EXACT_RELATION')]
        self.scan(475,samples)
        def paired(r,_):
            l=cases[r['case_a']][1]
            q=cases[r['case_b']][1]
            def key(c):
                return [c['case'],c['mod'],c['block'],c['state'],c['assembly_sha']]
            return [('UV_COMPARISON',['entry03-paired-state',key(l),key(q),r['comparison']],
              'same_assembly equal_index_direction_texture_uv_rgba_faces','NEW_EXACT_RELATION'),
              ('UV_COMPARISON',['entry03-case',key(l)],'elements_a sampled_faces_a texture_ids_a','NEW_EXACT_VALUE'),
              ('UV_COMPARISON',['entry03-case',key(q)],'elements_b sampled_faces_b texture_ids_b','NEW_EXACT_VALUE')]
        self.scan(472,paired)

    def valid_pin(self,path,blob):
        return bool(path and blob and self.van.tree.get(path)==blob)

    def vanilla_csv(self):
        for path,sid in sorted(self.sources.items()):
            is_face=bool(re.fullmatch(r'research/vanilla_models/phase_1-2-C/entry[1-5]/FACE_UV_EVIDENCE.csv',path))
            is_element=sid in (1385,1386,1387,1388) or bool(re.fullmatch(
               r'research/vanilla_models/phase_1-2-F/entry[1-6]/F_GEOMETRY_ELEMENTS.csv',path))
            if not (is_face or is_element):
                continue
            def claim(r,_):
                leaf=r.get('leaf_path',r.get('model_path'))
                lh=r.get('leaf_sha',r.get('model_sha'))
                p=r.get('geometry_path',r.get('provider_path'))
                ph=r.get('geometry_sha',r.get('provider_sha'))
                if not self.valid_pin(leaf,lh) or self.van.provider(leaf)!=(p,ph):
                    return []
                i=int(r['element_index'])
                els=self.van.doc(p).get('elements',[])
                if not 0<=i<len(els):
                    return []
                elem=['vanilla-applied-element',leaf,lh,p,ph,i]
                cols='raw_from raw_to raw_dimensions negative_axes zero_thickness_axes outside_0_16 rotation_present rotation_raw_json face_count face_directions cullface_refs face_cullface_values inherited from_json to_json axis_thickness_json rotation_json face_keys_json face_UV_explicit zero_thickness thin_le_1 element_from element_to'
                result=[('V_ELEMENT',elem,cols,'NEW_EXACT_VALUE' if leaf==p else 'NEW_EXACT_RELATION')]
                if is_face:
                    direction=r['direction']
                    if direction not in els[i].get('faces',{}):
                        return []
                    key=['vanilla-applied-face',*elem[1:],direction]
                    png=r['png_path']
                    expected='1.21.11/assets/minecraft/textures/'+r['resolved_texture'].removeprefix('minecraft:')+'.png'
                    resolved=bool(r['texture_status']=='resolved' and png==expected and png in self.van.tree)
                    result.extend([('V_FACE',key,'direction face_texture uv_type original_uv face_rotation_original uv_x_reversed uv_y_reversed cullface_original',
                                    'NEW_EXACT_VALUE' if leaf==p else 'NEW_EXACT_RELATION'),
                        ('V_FACE_TEXTURE',['vanilla-face-slot-resolution',key,r['slot_chain'],r['resolved_texture'],png,self.van.tree.get(png)],
                         'slot_chain resolved_texture texture_status','NEW_EXACT_RELATION' if resolved else 'CONDITIONAL_TEXTURE_REF')])
                return result
            self.scan(sid,claim)
        def model(r,_):
            p,h=r['full_source_path'],r['git_blob_sha']
            if not self.valid_pin(p,h):
                return []
            g=(r['geometry_provider_path'],r['geometry_provider_sha'])
            return [('V_MODEL',['vanilla-model',p,h],'leaf_own_element_declarations','NEW_EXACT_VALUE'),
              ('V_MODEL',['vanilla-applied-geometry',p,h,g] if self.van.provider(p)==g else None,
               'source_geometry_status effective_element_instances effective_face_declaration_refs effective_cullface_declaration_refs zero_thickness_elements rotated_elements outside_0_16_elements inverted_elements raw_bbox_min raw_bbox_max','NEW_EXACT_RELATION')]
        self.scan(1394,model)
        self.r006()

    def r006(self):
        states=indexed(table(self.db,1194),lambda r:r['state_id'])
        instances=indexed(table(self.db,1193),lambda r:(r['state_id'],r['model_index']))
        png=indexed(table(self.db,1177),lambda r:r['texture_id'])
        def oriented(r,_):
            state=states[r['state_id']][1]
            a=instances[r['state_id'],r['model_index']][1]
            tx=png[r['material_id']][1] if r['material_id'] in png else None
            if not tx or not self.valid_pin(tx['provided_path'],tx['provided_git_blob_sha']):
                return []
            p=self.resource_path('models',r['model_ref'])
            g=self.van.provider(p)
            b=self.resource_path('blockstates',state['blockstate'])
            if not g or not self.valid_pin(p,a['model_source_sha']) or b not in self.van.tree:
                return []
            if not all(r[c]==a[c] for c in ('model_ref','template','blockstate','block_x_rotation','block_y_rotation')):
                return []
            if g[0].rsplit('/',1)[-1]!=r['template']+'.json':
                return []
            el=int(r['element_index'])
            elements=self.van.doc(g[0])['elements']
            if not 0<=el<len(elements) or r['source_face'] not in elements[el].get('faces',{}):
                return []
            key=['r006-static-projection',b,self.van.tree[b],state['properties'],r['model_index'],
                 p,a['model_source_sha'],g,el,r['source_face'],r['block_x_rotation'],r['block_y_rotation']]
            return [('V_ORIENTED_FACE',key,'world_face_normal world_cullface world_x_min world_y_min world_z_min world_x_max world_y_max world_z_max world_normal_valid','NEW_EXACT_RELATION'),
              ('V_ORIENTED_FACE',['r006-projected-face-texture',key,tx['provided_path'],tx['provided_git_blob_sha']],
               'source_uv_slot source_uv_rotation uv_u0_px uv_v0_px uv_u1_px uv_v1_px texture_width uv_in_bounds material_resolved','NEW_EXACT_RELATION'),
              ('V_ORIENTED_FACE',['vanilla-declared-face',g,el,r['source_face']],'source_cullface','NEW_EXACT_VALUE')]
        self.scan(1191,oriented)

    @staticmethod
    def resource_path(kind,value):
        return '1.21.11/assets/minecraft/'+kind+'/'+value.removeprefix('minecraft:')+'.json'

    @staticmethod
    def model_pointer(path,blob,tail,doc):
        root=['vanilla-declared-model',path,blob]
        if len(tail)==1 and tail[0] in ('parent','ambientocclusion','render_type','gui_light','shade'):
            return root
        if len(tail)==2 and tail[0]=='textures':
            return ['vanilla-declared-texture-slot',path,blob,tail[1]]
        if len(tail)>=3 and tail[0]=='display':
            return ['vanilla-display-transform',path,blob,tail[1]]
        if len(tail)>=3 and tail[0]=='elements' and tail[1].isdigit():
            i=int(tail[1])
            elements=doc.get('elements',[])
            if not 0<=i<len(elements):
                return None
            if len(tail)>=5 and tail[2]=='faces' and tail[3] in elements[i].get('faces',{}):
                return ['vanilla-declared-face',path,blob,i,tail[3]]
            if tail[2] in ('from','to','rotation','shade','light_emission'):
                return ['vanilla-declared-element',path,blob,i]
        return None

    def captures(self):
        sources={}
        for p,sid in self.sources.items():
            if re.search(r'/phase_1-2-B/entry\d+/(SOURCE_JSON_CACHE_\d+|(?:LEAF_|PARENT_)?DIRECT_SOURCE_PROOF_[0-9_]+)\.json$',p):
                sources[sid]={'source_records':('sha','source'),'leaf_sources':('sha','source'),
                              'parent_sources':('sha','source'),'sources':('sha','source')}
            elif re.search(r'/phase_1-2-G/entry2/(?:rollup/G_ENTRY2_RECHECK_PART_\d+|source_batches/G_ENTRY2_ORIGINAL_SOURCE_\d+)\.json$',p):
                sources[sid]={'rows':('sha','raw_json'),'records':('expected_git_sha','content')}
        for sid,keys in sorted(sources.items()):
            root={}
            observed={}
            for loc,payload in self.db.execute("SELECT locator,payload FROM source_record WHERE source_id=? AND section='json'",(sid,)):
                obj=json.loads(payload)
                for section,(hashfield,bodyfield) in keys.items():
                    array=obj.get(section)
                    if not isinstance(array,list):
                        continue
                    for i,row in enumerate(array):
                        if not isinstance(row,dict):
                            continue
                        path,blob=row.get('path'),row.get(hashfield)
                        if not self.valid_pin(path,blob) or not path.endswith('.json'):
                            continue
                        body=row.get(bodyfield)
                        raw=self.van.doc(path)
                        if not isinstance(body,dict) or json.dumps(body,sort_keys=True)!=json.dumps(raw,sort_keys=True):
                            continue
                        root[loc,section,str(i),bodyfield]=(path,blob,raw)
                        observed[loc,section,str(i)]=(path,blob,raw,row.get('analysis',{}))
            links=[]
            for sec,loc,pointer,scalar in self.db.execute("""SELECT section,locator,pointer,scalar_json
                FROM extraction_json WHERE source_id=? AND role IN ('C','V','K','R') ORDER BY section,locator,pointer""",(sid,)):
                parts=splitptr(pointer)
                if len(parts)<4:
                    continue
                section,i,field,*tail=parts
                row=root.get((loc,section,i,field))
                key=None
                if row:
                    path,blob,raw=row
                    if '/models/' in path:
                        key=self.model_pointer(path,blob,tail,raw)
                    elif '/blockstates/' in path and len(tail)>=3 and tail[0]=='variants':
                        opts=raw.get('variants',{}).get(tail[1])
                        if isinstance(opts,list) and tail[2].isdigit() and len(tail)==4 and 0<=int(tail[2])<len(opts):
                            key=['vanilla-declared-option',path,blob,'variants',tail[1],int(tail[2])]
                        elif isinstance(opts,dict) and len(tail)==3:
                            key=['vanilla-declared-option',path,blob,'variants',tail[1],0]
                    elif '/blockstates/' in path and len(tail)>=4 and tail[0]=='multipart' and tail[1].isdigit():
                        iopt=int(tail[1])
                        rules=raw.get('multipart',[])
                        if 0<=iopt<len(rules) and tail[2]=='when':
                            key=['vanilla-declared-rule',path,blob,'multipart',iopt,rules[iopt].get('when')]
                        elif 0<=iopt<len(rules) and tail[2]=='apply':
                            apply=rules[iopt]['apply']
                            index=int(tail[3]) if isinstance(apply,list) and len(tail)==5 and tail[3].isdigit() else 0
                            key=['vanilla-declared-option',path,blob,'multipart',iopt,index,rules[iopt].get('when')]
                elif field=='analysis' and len(tail)==1 and (loc,section,i) in observed:
                    path,blob,raw,analysis=observed[loc,section,i]
                    if '/models/' in path and isinstance(analysis,dict):
                        elements=raw.get('elements',[])
                        direct={'own_element_count':len(elements),'own_face_count':sum(len(e.get('faces',{})) for e in elements),
                                'own_elements_key_explicit':'elements' in raw,'ambientocclusion_explicit':'ambientocclusion' in raw}
                        if tail[0] in direct and scalar==js(direct[tail[0]]):
                            key=['vanilla-model',path,blob]
                if key:
                    links.append((sid,sec,loc,pointer,'J_MODEL',js(key),'NEW_EXACT_VALUE'))
            self.db.executemany('INSERT INTO org3bg_json VALUES(?,?,?,?,?,?,?)',links)

    def state_jsonl(self):
        for sid in sorted(i for p,i in self.sources.items() if re.fullmatch(
          r'research/vanilla_models/phase_1-2-D/entry\d+/D_STATE_ASSEMBLY.jsonl',p)):
            docs={loc:json.loads(payload) for loc,payload in self.db.execute(
                "SELECT locator,payload FROM source_record WHERE source_id=? AND section='jsonl'",(sid,))}
            anchors={}
            for loc,r in docs.items():
                path,blob=r.get('blockstate_path'),r.get('blockstate_sha')
                if not self.valid_pin(path,blob):
                    continue
                raw=self.van.doc(path)
                variant='variants' in raw and 'multipart' not in raw
                rules=list(raw['variants'].items()) if variant else [(x.get('when'),x['apply']) for x in raw.get('multipart',())]
                proof={}
                for group_no,g in enumerate(r.get('simultaneous_model_groups',())):
                    for alt_no,a in enumerate(g['alternatives']):
                        rule,alt=a['rule_index'],a['choice_index']
                        if not 0<=rule<len(rules):
                            continue
                        cond,choices=rules[rule]
                        choices=choices if isinstance(choices,list) else [choices]
                        if not 0<=alt<len(choices):
                            continue
                        actual=choices[alt]
                        expected={'model_ref':actual['model'],**{k:actual.get(k) for k in ('x','y','uvlock','weight')},
                                  **{k+'_explicit':(k in actual) for k in ('x','y','uvlock','weight')}}
                        if all(js(a.get(k))==js(v) for k,v in expected.items()):
                            proof[str(group_no),str(alt_no)]=['vanilla-state-option',path,blob,rule,alt,cond,r['property_combination']]
                anchors[loc]=(path,blob,r,proof)
            out=[]
            for sec,loc,pointer in self.db.execute("""SELECT section,locator,pointer FROM extraction_json
                WHERE source_id=? AND role IN ('C','K','R','V') ORDER BY locator,pointer""",(sid,)):
                if loc not in anchors:
                    continue
                path,blob,r,proof=anchors[loc]
                parts=splitptr(pointer); key=None; code='J_STATE_OPTION'
                if len(parts)==5 and parts[0]=='simultaneous_model_groups' and parts[2]=='alternatives':
                    if parts[-1] in ('x','y','uvlock','weight','x_explicit','y_explicit','uvlock_explicit','weight_explicit','alternative_not_simultaneous'):
                        key=proof.get((parts[1],parts[3]))
                elif len(parts)==3 and parts[0]=='source_domain' and parts[1] in r['source_domain']:
                    code='J_STATE_CONTEXT';key=['vanilla-state-source-domain',path,blob,parts[1]]
                elif parts==['model_option_count'] and len(proof)==r['model_option_count']:
                    code='J_STATE_CONTEXT';key=['vanilla-enumerated-assignment',path,blob,r['property_combination'],r['matched_rules']]
                if key:
                    out.append((sid,sec,loc,pointer,code,js(key),'NEW_EXACT_VALUE'))
            self.db.executemany('INSERT INTO org3bg_json VALUES(?,?,?,?,?,?,?)',out)


def write_csv(path,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)


def audit(db,out):
    counts=Counter();roles=Counter(); contracts=Counter()
    for stage,path,section,prior,current,contract,role in db.execute(
       'SELECT stage,path,section,identity_status,current_status,identity_contract,role FROM org3bg_provisional'):
        counts[stage,path,section,prior,current]+=1
        roles[role]+=1
        if contract:
            contracts[contract,current]+=1
        if prior=='MOD_PROJECTED_CELL':
            assert current==prior
    assert roles==EXPECTED,roles
    assert sum(counts.values())==3815547
    write_csv(out/'coverage.csv',['stage','path','section','prior_status','status','positions'],
              ((*k,v) for k,v in sorted(counts.items())))
    write_csv(out/'contract_coverage.csv',['contract','status','positions'],((*k,v) for k,v in sorted(contracts.items())))
    write_csv(out/'contracts.csv',['contract','basis'],CONTRACTS.items())
    stage=Counter(); old_to_new=Counter(); status=Counter(); next_up=Counter()
    for (s,path,sec,old,new),n in counts.items():
        stage[s,new]+=n; old_to_new[old,new]+=n; status[new]+=n
        if new in ('NO_ADDRESS_CONTRACT','JSON_NO_SUBJECT_CONTRACT','VANILLA_ROW_CONTEXT','HISTORICAL_ROW_CONTEXT'):
            next_up[path,sec]+=n
    write_csv(out/'remaining.csv',['path','section','positions'],((*k,v) for k,v in next_up.most_common()))
    write_csv(out/'stage.csv',['stage','status','positions'],((*k,v) for k,v in sorted(stage.items())))
    improved=db.execute("""SELECT count(DISTINCT value_id),count(*) FROM org3bg_cleanup_address_evidence""").fetchone()
    catalog=dict(db.execute("""SELECT status,count(DISTINCT value_id) FROM org3bg_cleanup_address_evidence GROUP BY status"""))
    fields=db.execute('SELECT count(*) FROM org3bg_json').fetchone()[0]
    duplicates=db.execute('''SELECT 1 FROM org3bg_tabular t CROSS JOIN json_each(t.columns_json)
        GROUP BY source_id,section,locator,value HAVING count(*)>1 LIMIT 1''').fetchone()
    assert not duplicates
    return dict(baseline_sha256=BASE,baseline_commit=COMMIT,roles=dict(roles),statuses=dict(status),
        transitions=[[*k,v] for k,v in sorted(old_to_new.items())],
        stages=[[*k,v] for k,v in sorted(stage.items())],
        contract_counts=[[*k,v] for k,v in sorted(contracts.items())],
        catalog_address_values=improved[0],catalog_origin_links=improved[1],catalog_by_scope=catalog,
        json_link_addresses=fields,remaining_top=[[*k,v] for k,v in next_up.most_common(10)],
        status='PARTIAL_3B_FIELD_IDENTITY')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('db',type=Path)
    p.add_argument('repo',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    assert digest(a.db)==BASE
    a.out.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(a.db) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA cache_size=-65536')
        db.executescript('BEGIN IMMEDIATE;\n'+Path(__file__).with_suffix('.sql').read_text())
        db.executemany('INSERT INTO org3bg_contract VALUES(?,?)',CONTRACTS.items())
        runner=Bulk(db,a.repo)
        for apply in (runner.mod_csv,runner.historical,runner.uv,runner.vanilla_csv,runner.captures,runner.state_jsonl):
            apply()
            print(apply.__name__,flush=True)
        summary=audit(db,a.out)
        db.commit()
    summary.update(database_sha256=digest(a.db),database_bytes=a.db.stat().st_size)
    (a.out/'audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
