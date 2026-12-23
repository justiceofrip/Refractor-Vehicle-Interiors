"""List loose pieces that run through each other (thin bars, bottles, boxes): blender -b --factory-startup -P tools/clip.py"""
import sys; sys.path.insert(0,'G:/BF2AbramsInterior/tools')
sys.path.insert(0,"G:/BF2AbramsInterior/fleet/tools"); import model; from scene import *  # noqa
from mathutils.bvhtree import BVHTree
clear(); P=[]
for p,o in build().items():
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        st=[f0]; seen.add(f0.index); fs=[]
        while st:
            f=st.pop(); fs.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        vs=[v.co.copy() for f in fs for v in f.verts]; idx=[]; k=0
        for f in fs: idx.append(range(k,k+len(f.verts))); k+=len(f.verts)
        lo=[min(v[i] for v in vs) for i in range(3)]; hi=[max(v[i] for v in vs) for i in range(3)]
        P.append((p,MATS[fs[0].material_index],lo,hi,BVHTree.FromPolygons(vs,[list(i) for i in idx]),len(fs)))
n=0; only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for i,a in enumerate(P):
    for b in P[i+1:]:
        if a[0]!=b[0] or any(a[2][k]>b[3][k] or b[2][k]>a[3][k] for k in range(3)): continue
        if only and not (a[1] in only or b[1] in only): continue
        ov=[min(a[3][k],b[3][k])-max(a[2][k],b[2][k]) for k in range(3)]
        if min(ov)<.012: continue
        h=a[4].overlap(b[4])
        if h: n+=1; print('CLIP',a[1],[round(x,2) for x in a[2]+a[3]],'x',b[1],[round(x,2) for x in b[2]+b[3]],'deep %.3f'%min(ov))
print('RESULT pieces',len(P),'clips',n)
