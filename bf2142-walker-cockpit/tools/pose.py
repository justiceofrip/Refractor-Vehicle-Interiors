"""Where every rig part sits, root space (x right, y up, z fwd): parts(anim, frame, yaw, pitch) -> {part: 4x4}."""
import sys,io,contextlib;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import sweep
rig=sweep.rig;T=lambda *t:rig.M((0,0,0,1),t)
NAMES=sweep.names;BONE={sweep.gp[n]:i for i,n in enumerate(NAMES) if n in sweep.gp}
def Ry(a):
    a=np.radians(a);m=np.eye(4);m[0,0]=m[2,2]=np.cos(a);m[0,2]=np.sin(a);m[2,0]=-np.sin(a);return m
def parts(anim=None,frame=0,yaw=0):
    A=rig.baf('stock/us_heavy_mech/animations/us_heavy_mech_%s.baf'%anim)[1] if anim else {}
    X={0:np.eye(4)}
    for pt,i in BONE.items():
        q,t=(A[i][frame][:4],A[i][frame][4:]) if i in A else (rig.B[i][2],rig.B[i][3]);X[pt]=rig.M(q,t)
    X[10]=X[9]@T(0,.4805,-.0429)@Ry(yaw)
    z=np.load('build/stock.npz')
    for pt,o in {20:(1.3763,-.4432,1.6013),23:(-1.3763,-.4432,1.6013),21:(1.484,-.5979,1.5961),24:(-1.4885,-.5979,1.5961)}.items(): X[pt]=X[10]@T(*o)
    for pt,o in OFF.items(): X.setdefault(pt,X[10]@T(*o))
    return X
def _off():
    """offsets of the other torso parts, worked out from the stock mesh itself"""
    import bf2mesh as b
    m=b.BundledMesh.load('stock/pristine/us_heavy_mech.bundledmesh');f=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);u=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);z=np.load('build/stock.npz');r={}
    for g in (1,0):
        q=np.concatenate([u[t.vstart:t.vstart+t.vnum,24] for t in m.geoms[g][0].mats]);l=np.concatenate([f[t.vstart:t.vstart+t.vnum,:3] for t in m.geoms[g][0].mats]);P=z['g%dP'%g]
        for k in np.unique(q):
            if k<27 and k not in (0,1,9,10): d=P[q==k]-l[q==k];r[int(k)]=tuple(d.mean(0)) if d.std(0).max()<1e-3 else r.get(int(k))
    return {k:v for k,v in r.items() if v}
OFF=_off()
