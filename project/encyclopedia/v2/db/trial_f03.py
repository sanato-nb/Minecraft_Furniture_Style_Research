"""F03 limited table trial; approved reader and source-trace, original authored geometry/texture."""
import argparse, base64, copy, hashlib, json, platform, sqlite3, struct, subprocess, zlib
from pathlib import Path
from contextlib import closing
from init_db import ROOT, encode, load
from read_encyclopedia import Reader
REPO=ROOT.parents[2]
PLAN=ROOT/"results/F03/preflight.json"
DB=ROOT/"data/encyclopedia.sqlite"
FACES=("down","up","north","south","west","east")
def check(x,msg):
    if not x:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(("blob "+str(len(b))+chr(0)).encode()+b).hexdigest()
def git(*args):return subprocess.check_output(["git","-C",str(REPO),*args])
def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
def dims(a,b,face):
    x,y,z=[j-i for i,j in zip(a,b)]
    return (x,z) if face in ("down","up") else (x,y) if face in ("north","south") else (z,y)
def png(w,h,pixels):
    def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    raw=b"".join(b"\0"+bytes(c for rgb in pixels[y*w:(y+1)*w] for c in rgb) for y in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
def make_model(p,out):
    n=p["atlas"]; pixels=[(0,0,0,0)]*(n*n); jobs=[]
    for name,a,b in p["boxes"]:
        for face in FACES:
            w,h=dims(a,b,face);jobs.append((name,face,w,h))
    # Per-face atlas regions with one-pixel outer edge bleed; no original pixels.
    regions={};x=y=0;row_h=0
    for name,face,w,h in sorted(jobs,key=lambda t:(-t[3],-t[2],t[0],t[1])):
        if x+w+2>n:x=0;y+=row_h;row_h=0
        check(y+h+2<=n,"atlas capacity")
        u,v=x+1,y+1;regions[name,face]=[u,v,u+w,v+h]
        base=p["palette"]["top" if name=="top" else "leg" if name.startswith("leg") else "rail"]
        for j in range(-1,h+1):
            for i in range(-1,w+1):
                a=max(0,min(w-1,i));b=max(0,min(h-1,j))
                # Original deterministic, hand-authored pattern; phase is not validated continuity.
                axis=a if name=="top" or name.startswith("leg") else b
                line=-19 if name=="top" and face in ("up","down") and axis in (3,7,11) else 0
                noise=((a*19+b*7+(a*b)*3)%7)-3
                grain=(axis%3-1)*5
                light=5 if face=="up" else -8 if face=="down" else 0
                pixels[(v+j)*n+u+i]=tuple(max(0,min(255,c+grain+line+noise+light)) for c in base)+(255,)
        x+=w+2;row_h=max(row_h,h+2)
    elements=[]
    for name,a,b in p["boxes"]:
        faces={f:{"uv":[k*16/n for k in regions[name,f]],"texture":"#wood","rotation":0} for f in FACES}
        elements.append({"name":name,"from":a,"to":b,"faces":faces})
    model={"credit":"F03 isolated original validation prototype; not production","ambientocclusion":True,"textures":{"wood":"f03:block/medium_table","particle":"f03:block/medium_table"},"elements":elements}
    modelpath=out/"assets/f03/models/block/medium_table.json"
    texpath=out/"assets/f03/textures/block/medium_table.png"
    dump(modelpath,model);texpath.parent.mkdir(parents=True,exist_ok=True);texpath.write_bytes(png(n,n,pixels))
    dump(out/"uv_layout.json",{"atlas_pixels":[n,n],"java_uv_extent":16,"regions":[{"element":k[0],"face":k[1],"pixel_rect":r} for k,r in sorted(regions.items())],"palette":"authored candidate, not source palette"})
    return modelpath,texpath
def decode_png(raw):
    check(raw[:8]==b"\x89PNG\r\n\x1a\n","png signature");pos=8;chunks={};data=b""
    while pos<len(raw):
        n=struct.unpack(">I",raw[pos:pos+4])[0];k=raw[pos+4:pos+8];v=raw[pos+8:pos+8+n]
        check(zlib.crc32(k+v)&0xffffffff==struct.unpack(">I",raw[pos+8+n:pos+12+n])[0],"png CRC")
        if k==b"IDAT":data+=v
        else:chunks[k]=v
        pos+=12+n
    w,h,depth,color,comp,filt,interlace=struct.unpack(">IIBBBBB",chunks[b"IHDR"])
    check((depth,color,comp,filt,interlace)==(8,6,0,0,0) and b"IEND" in chunks,"PNG type")
    rows=zlib.decompress(data);check(len(rows)==h*(1+w*4),"PNG decode size")
    check(all(rows[i*(1+w*4)]==0 for i in range(h)),"PNG filters")
    pixels=b"".join(rows[i*(1+w*4)+1:(i+1)*(1+w*4)] for i in range(h))
    return w,h,pixels
def verify_model(p,mp,tp):
    m=load(mp);els=m["elements"];w,h,pix=decode_png(tp.read_bytes())
    expected=p["expected"];check([w,h]==expected["png_size"],"decoded texture size")
    check(len(els)==expected["elements"] and len({e["name"] for e in els})==len(els),"element IDs")
    check([(e["name"],e["from"],e["to"]) for e in els]==[(n,a,b) for n,a,b in p["boxes"]],"geometry lock")
    bounds=[[min(e["from"][i] for e in els) for i in range(3)],[max(e["to"][i] for e in els) for i in range(3)]]
    check(bounds==expected["bounds"],"bounds")
    uv_used=set();faces=0;contacts=[];overlap=[]
    for i,e in enumerate(els):
        a,b=e["from"],e["to"];check(all(0<=a[j]<b[j]<=16 for j in range(3)),"element extents")
        check(set(e["faces"])==set(FACES),"all six faces")
        for f,z in e["faces"].items():
            check(z["texture"]=="#wood" and m["textures"]["wood"]=="f03:block/medium_table" and z["rotation"]==0,"texture resolution")
            u0,v0,u1,v1=z["uv"];check(0<=u0<u1<=16 and 0<=v0<v1<=16,"UV normalized range")
            rect=[u0*w/16,v0*h/16,u1*w/16,v1*h/16];check(all(q==int(q) for q in rect),"texel boundary")
            x0,y0,x1,y1=map(int,rect);a1,b1=dims(a,b,f)
            check((x1-x0,y1-y0)==(a1,b1),"density 1x1")
            for y in range(y0,y1):
                for x in range(x0,x1):
                    check((x,y) not in uv_used,"atlas face overlap")
                    check(pix[(y*w+x)*4+3]==255,"nonopaque mapped face")
                    uv_used.add((x,y))
            faces+=1
        for q in els[i+1:]:
            d=[min(b[j],q["to"][j])-max(a[j],q["from"][j]) for j in range(3)]
            if min(d)>0:overlap.append([e["name"],q["name"]])
            if d.count(0)==1 and all(k>=0 for k in d):contacts.append([e["name"],q["name"],d])
    check(faces==expected["faces"],"face count")
    check(len(contacts)==expected["positive_face_contacts"] and len(overlap)==0,"contact/volume")
    check(all(e["from"][1]==0 for e in els if e["name"].startswith("leg")),"leg floor contact")
    return {"elements":len(els),"faces":faces,"bounds":bounds,"contacts":contacts,"positive_volume_overlaps":len(overlap),"atlas_size":[w,h],"mapped_texels":len(uv_used),"density_1x1_faces":faces,"opaque_mapped_faces":faces,"texture_references_resolved":True}
def read_and_trace(p):
    # The design lock is committed before historical source files are accessed.
    check(git("show","HEAD:"+PLAN.relative_to(REPO).as_posix())==PLAN.read_bytes(),"committed preflight")
    check(blob((ROOT/"data/views/dictionary.json").read_bytes())==p["dictionary_blob"],"dictionary pin")
    before=DB.read_bytes();check(sha(before)==p["db_sha256"] and blob(before)==p["db_blob"],"canonical pin")
    with closing(sqlite3.connect(DB.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        reader=Reader(db);check(reader.revision==p["revision"],"revision")
        queries={"판재":"dict:method:plate","상판":"dict:type:tables","의자":"pilot:mod:af-chair","UV":"dict:uv:frame","재질":"dict:material:surface"}
        hits={k:[z["page_id"] for z in reader.search(k)["results"]] for k in queries}
        check(all(v in hits[k] for k,v in queries.items()),"expected reader hits")
        pages={d["page"]:reader.page(d["page"]) for d in p["decisions"] if d["page"]}
        adopted=[]
        for d in p["decisions"]:
            if d["record"] is None:continue
            page=pages[d["page"]]
            value=page["records"][d["record"]]["fields"][d["field"]]
            check(value["status"]=="KNOWN" and d["claim"] in value["claims"],"decision field/claim "+d["id"])
            adopted.append({"id":d["id"],"page":d["page"],"record":d["record"],"field":d["field"],"value":value["value"],"claim":d["claim"],"disposition":d["status"]})
        claimids={x["claim"] for x in adopted}|{"AF-FACES","AF-VERSION","HC-CUSHION","AF-STATE"}
        anchors={i:json.loads(a) for i,a in db.execute("SELECT target_id,anchor_json FROM target WHERE revision_id=? AND target_kind='external'",(reader.revision,))}
        traces=[];cache={}
        for cid in sorted(claimids):
            stmt,kind,ev=db.execute("SELECT statement,historical_kind,evidence_json FROM claim_detail WHERE revision_id=? AND claim_id=?",(reader.revision,cid)).fetchone()
            for e in json.loads(ev):
                key="D03:"+e["source"]+":"+e["location"]+":sha256:"+e["sha256"]
                a=anchors[key];pin=(a["ref"],a["path"])
                if pin not in cache:cache[pin]=git("show",a["ref"]+":"+a["path"])
                raw=cache[pin]
                check(blob(raw)==a["blob"] and sha(raw)==e["sha256"],"source pin "+key)
                traces.append({"claim":cid,"kind":kind,"path":a["path"],"ref":a["ref"],"blob":a["blob"],"sha256":e["sha256"],"location":e["location"]})
    check(DB.read_bytes()==before,"canonical changed")
    return {"search_hits":hits,"adopted":adopted,"trace_edges":traces,"unique_report_pins":len(cache),"canonical_unchanged":True}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);args=ap.parse_args()
    out=args.out.resolve();check(not out.is_relative_to(ROOT/"data"),"no canonical output")
    p=load(PLAN);out.mkdir(parents=True,exist_ok=True)
    mp,tp=make_model(p,out);v=verify_model(p,mp,tp)
    # deterministic rebuild and actual byte comparison
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        a,b=make_model(p,Path(td));check(a.read_bytes()==mp.read_bytes() and b.read_bytes()==tp.read_bytes(),"rebuild bytes")
    trace=read_and_trace(p)
    result={"unit_id":"F03","technical_static":"PASS","identity":"PARTIAL","style":"PARTIAL","editor":"HOLD","game":"HOLD","user":"HOLD","python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"generated":v,"evidence":trace,"decisions":p["decisions"],"repeat_C05":p["repeat_C05"],"limits":p["limits"],"files":{str(k.relative_to(out)):{"sha256":sha(k.read_bytes()),"git_blob":blob(k.read_bytes()),"bytes":k.stat().st_size} for k in (mp,tp,out/"uv_layout.json")}}
    dump(out/"static_result.json",result)
    print("F03_STATIC "+encode(result),flush=True)
    for k in (mp,tp,out/"uv_layout.json"):
        print("F03_FILE "+encode({"path":str(k.relative_to(out)),"base64":base64.b64encode(k.read_bytes()).decode(),"blob":blob(k.read_bytes())}),flush=True)
if __name__=="__main__":main()
