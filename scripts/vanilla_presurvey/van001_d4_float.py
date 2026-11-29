"""D4 follow-up: environment-specific candidates, never silently upgrade exact HOLD."""
import math,struct
DIRECTIONS=("down","up","north","south","west","east")
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def facing_float32(vertices):
    # Independent component arithmetic on the SAME precomputed vertices passed to Java.
    v=[[f32(t) for t in p] for p in vertices]
    a=[f32(x-y) for x,y in zip(v[1],v[0])]
    b=[f32(x-y) for x,y in zip(v[2],v[0])]
    n=[f32(f32(a[i]*b[j])-f32(a[j]*b[i])) for i,j in ((1,2),(2,0),(0,1))]
    squared=f32(f32(f32(n[0]*n[0])+f32(n[1]*n[1]))+f32(n[2]*n[2]))
    if not math.isfinite(squared) or squared<=0:return "NULL"
    inv=f32(1/math.sqrt(squared))
    x,y,z=[f32(t*inv) for t in n]
    scores=(-y,y,-z,z,-x,x)
    best=0.;direction="NULL"
    for name,dot in zip(DIRECTIONS,scores):
        if dot>best:best=dot;direction=name
    return direction
def mix_candidate(aa,bb,k):
    # Hypothesis selected using old half-tie rows; held-out non-discrepant channels
    # must also be compared. No claim that GLSL specifies this operation sequence.
    import numpy as np
    a=aa.astype(np.float32)*np.float32(1/255)
    b=bb.astype(np.float32)*np.float32(1/255)
    t=np.float32(k)/np.float32(1000)
    return a+(b-a)*t
def rgba_candidate(v):
    import numpy as np
    return np.rint(np.clip(v,0,1)*np.float32(255)).astype(np.uint8)
def facing_self_test():
    assert facing_float32([[0,0,0],[1,0,0],[0,1,0],[1,1,0]])=="south"
    assert facing_float32([[0,0,0],[0,1,0],[1,0,0],[1,1,0]])=="north"
    assert facing_float32([[0,0,0],[1,0,0],[2,0,0],[3,0,0]])=="NULL"
    assert facing_float32([[0,0,0],[1,-1,0],[0,0,1],[1,-1,1]])=="down"
def mix_self_test():
    import numpy as np
    a=np.array([0,1,2,255],dtype=np.uint8);b=np.array([1,2,3,0],dtype=np.uint8)
    assert np.array_equal(rgba_candidate(mix_candidate(a,b,0)),a)
    assert np.array_equal(rgba_candidate(mix_candidate(a,b,1000)),b)
    assert np.array_equal(rgba_candidate(np.array([.5/255,1.5/255,2.5/255],dtype=np.float32)),[0,2,2])
