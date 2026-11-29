"""Independent float32 position candidate derived from pinned rotation/helper semantics.
No official output or per-model exceptions used as candidate inputs.
"""
import math
import van001_math_compare as c
from van001_d4_float import f32

def element_matrix(axis,angle,rescale):
    # hqd$a uses binary32 degrees * radians constant, then rotationZYX.
    rad=f32(f32(angle)*f32(math.pi/180))
    s,co=f32(math.sin(rad)),f32(math.cos(rad))
    m={"x":[[1,0,0],[0,co,-s],[0,s,co]],"y":[[co,0,s],[0,1,0],[-s,0,co]],"z":[[co,-s,0],[s,co,0],[0,0,1]]}[axis]
    if rescale:
        factors=[f32(1/max(abs(m[i][j]) for i in range(3))) for j in range(3)]
        m=[[f32(m[i][j]*factors[j]) for j in range(3)] for i in range(3)]
    return m

def transform(m,p,origin,fused=False):
    v=[f32(a-b) for a,b in zip(p,origin)]
    # Right-nested multiply-add, as in JOML affine transform.
    def madd(a,b,z):
        return f32(a*b+z) if fused else f32(f32(a*b)+z)
    return [f32(madd(row[0],v[0],madd(row[1],v[1],f32(row[2]*v[2])))+o) for row,o in zip(m,origin)]

def vertices(e,face,x,y,fused=False):
    r=e.get("rotation")
    m=element_matrix(r["axis"],r["angle"],r.get("rescale",False)) if r else None
    pivot=[f32(f32(v)/16) for v in r["origin"]] if r else None
    state=c.state_matrix(x,y)
    out=[]
    for v in c.corners(face,e["from"],e["to"]):
        v=[f32(f32(t)/16) for t in v]
        if m is not None:v=transform(m,v,pivot,fused)
        if x or y:v=transform(state,v,[.5,.5,.5],fused)
        out.append(v)
    return out

def matrix_fixture(path):
    checked=set();bad=[]
    for line in path.read_text().splitlines():
        q=line.split("\t")
        if q[0]!="ELEMENT":continue
        _,axis,angle,scale,origin,matrix,point=q
        k=(axis,float(angle),scale=="true")
        assert k not in checked
        checked.add(k)
        actual=c.flat(element_matrix(*k));expected=[f32(float(v)) for v in matrix.split(",")]
        if actual!=expected:bad.append(dict(key=k,actual=actual,expected=expected))
    assert checked=={(a,b,s) for a in "xyz" for b in (-45,-22.5,0,22.5,45) for s in (False,True)}
    return dict(total=len(checked),match=len(checked)-len(bad),mismatches=bad)

def self_test():
    e={"from":[2,3,5],"to":[9,11,14]}
    assert vertices(e,"south",0,0)[0]==[.125,.6875,.875]
    assert vertices(e,"south",0,90)[0]==[.125,.6875,.125]
    assert element_matrix("x",45,True)[1][1]==f32(0.99999994)
    assert transform([[1,0,0],[0,1,0],[0,0,1]],[.125,.25,.5],[0,0,0])==[.125,.25,.5]
