#!/usr/bin/env python3
"""Independent signed-matrix math versus official method output; no engine imports."""
import argparse,json,math
from pathlib import Path
FACES=("down","up","north","south","west","east")
def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(a):return [list(v) for v in zip(*a)]
def mv(a,b):return [sum(x*y for x,y in zip(row,b)) for row in a]
def rot(axis,d,quarter=False):
    c,s=math.cos(math.radians(d)),math.sin(math.radians(d))
    if quarter:c,s=round(c),round(s)
    return {"x":[[1,0,0],[0,c,-s],[0,s,c]],"y":[[c,0,s],[0,1,0],[-s,0,c]],"z":[[c,-s,0],[s,c,0],[0,0,1]]}[axis]
B={"south":rot("y",0,True),"north":rot("y",180,True),"east":rot("y",90,True),"west":rot("y",-90,True),"up":rot("x",-90,True),"down":rot("x",90,True)}
def state_matrix(x,y):return mm(rot("y",-y,True),rot("x",-x,True))
def locked_matrix(a,face):
    normal=mv(mm(a,B[face]),[0,0,1])
    dest=next(f for f in FACES if mv(B[f],[0,0,1])==normal)
    return mm(mm(tr(B[face]),tr(a)),B[dest])
def corners(face,lo,hi):
    x,y,z=lo;X,Y,Z=hi
    return {"down":[(x,y,Z),(x,y,z),(X,y,z),(X,y,Z)],"up":[(x,Y,z),(x,Y,Z),(X,Y,Z),(X,Y,z)],"north":[(X,Y,z),(X,y,z),(x,y,z),(x,Y,z)],"south":[(x,Y,Z),(x,y,Z),(X,y,Z),(X,Y,Z)],"west":[(x,Y,z),(x,y,z),(x,y,Z),(x,Y,Z)],"east":[(X,Y,Z),(X,y,Z),(X,y,z),(X,Y,z)]}[face]
def default_uv(face,lo,hi):
    x,y,z=lo;X,Y,Z=hi
    return {"down":(x,16-Z,X,16-z),"up":(x,z,X,Z),"north":(16-X,16-Y,16-x,16-y),"south":(x,16-Y,X,16-y),"west":(z,16-Y,Z,16-y),"east":(16-Z,16-Y,16-z,16-y)}[face]
def uv_corner(rect,rotation,index):
    u,v,U,V=rect
    return tuple(t/16 for t in [(u,v),(u,V),(U,V),(U,v)][(index+rotation//90)%4])
def parse(s):return [float(x) for x in s.split(",")]
def flat(m):return [x for c in tr(m) for x in c]
def err(a,b):
    if len(a)!=len(b):raise ValueError("length")
    return max(abs(x-y) for x,y in zip(a,b))
def compare(path):
    seen=set();counts={"face":0,"state":0,"uvlock":0};maxerr=0.;holds=[]
    for line in path.read_text().splitlines():
        q=line.split("\t")
        if q[0]=="FACE":
            _,f,r,j,p,u=q;r=int(r);j=int(j);key=("FACE",f,r,j)
            e=max(err(parse(p),corners(f,(2,3,5),(9,11,14))[j]),err(parse(u),uv_corner(default_uv(f,(2,3,5),(9,11,14)),r,j)))
            counts["face"]+=int(e<=1e-6)
        elif q[0]=="STATE":
            _,x,y,f,m,u=q;x=int(x);y=int(y);key=("STATE",x,y,f)
            a=state_matrix(x,y);e1=err(parse(m),flat(a));e2=err(parse(u),flat(locked_matrix(a,f)));e=max(e1,e2)
            counts["state"]+=int(e1<=1e-6);counts["uvlock"]+=int(e2<=1e-6)
        elif q[0]=="ELEMENT_HOLD":
            holds.append(q[1:]);continue
        elif q[0]=="ELEMENT":
            # Element matrices require separate explicit reference verification.
            holds.append(["element matrix not yet compared",*q[1:4]]);continue
        else:raise ValueError("unexpected row "+line)
        if key in seen:raise ValueError("duplicate key")
        seen.add(key);maxerr=max(maxerr,e)
    wanted={("FACE",f,r,j) for f in FACES for r in (0,90,180,270) for j in range(4)}|{("STATE",x,y,f) for x in (0,90,180,270) for y in (0,90,180,270) for f in FACES}
    if seen!=wanted or counts!={"face":96,"state":96,"uvlock":96}:raise ValueError("coverage/accuracy mismatch "+str(counts))
    # Two genuine negative controls: inverse state direction and missing lock.
    a=state_matrix(0,90)
    assert err(flat(a),flat(state_matrix(0,270)))>1e-6
    assert err(flat(locked_matrix(a,"up")),flat(rot("x",0,True)))>1e-6
    return dict(counts=counts,max_component_error=maxerr,negative_controls=2,element_holds=holds,status="PASS_BOUNDED_OFFICIAL_MATH")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("reference",type=Path);a=p.parse_args();print("VAN001_OFFICIAL_COMPARE "+json.dumps(compare(a.reference),sort_keys=True))
