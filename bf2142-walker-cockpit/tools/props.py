"""DICE's own props as polygons in my axes (x right, y forward, z up, metres): props(name) -> list of loose pieces."""
import sys;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools')
import numpy as np,bf2mesh as b
def pieces(name,geom=1):
    m=b.BundledMesh.load('G:/BF2142WalkerCockpit/stock/props/%s.bundledmesh'%name);t=m.geoms[geom][0].mats[0]
    v=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1)[t.vstart:t.vstart+t.vnum];I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1]
    P=v[:,[0,2,1]].astype(float);U=v[:,7:9].astype(float);k={};w=np.array([k.setdefault(tuple(np.round(p,3)),len(k)) for p in P]);par=list(range(len(k)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    for t3 in w[I]:
        for a in t3[1:]: par[f(a)]=f(t3[0])
    G={}
    for t3 in I: G.setdefault(f(w[t3[0]]),[]).append(t3)
    out=[(P[np.array(g)],U[np.array(g)]) for g in G.values()];out.sort(key=lambda q:-len(q[0]));return out
if __name__=='__main__':
    for n,g in (('eu_controlstation_v2_aa',1),('eu_console3',1),('eu_monitor1',0)):
        for i,(p,u) in enumerate(pieces(n,g)): q=p.reshape(-1,3);uu=u.reshape(-1,2);print(n,i,len(p),'lo',q.min(0).round(2),'hi',q.max(0).round(2),'uv',(uu.min(0)*512).round(),(uu.max(0)*512).round())
