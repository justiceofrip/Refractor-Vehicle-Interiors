"""Every polygon of build/interior.blend with its atlas UVs, plate group and hard edges -> build/faces.npz (for paint.py)."""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/fleet/tools')
from scene import *  # noqa
me = bpy.data.objects['interior'].data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
ua, uv = bm.loops.layers.uv['art'], bm.loops.layers.uv['atlas']; G = {}; n = 0
def soft(e):
    if len(e.link_faces) != 2: return False
    a, b = e.link_faces
    return a.material_index == b.material_index and (e.smooth or e.calc_face_angle(3) < math.radians(4))
for f0 in bm.faces:
    if f0.index in G: continue
    st = [f0]; G[f0.index] = n
    while st:
        for e in st.pop().edges:
            if soft(e):
                for g in e.link_faces:
                    if g.index not in G: G[g.index] = n; st.append(g)
    n += 1
S = [(G[f.index], *e.verts[0].co, *e.verts[1].co) for f in bm.faces for e in f.edges if not soft(e)]
V_ = [(f.index, *l.vert.co, *l[uv].uv, *l[ua].uv) for f in bm.faces for l in f.loops]
np.savez(ROOT + '/build/faces.npz', seg=np.array(S), loop=np.array(V_), group=np.array([G[f.index] for f in bm.faces]), mat=np.array([f.material_index for f in bm.faces]), nrm=np.array([tuple(f.normal) for f in bm.faces]), mats=np.array(MATS))
print('RESULT faces', len(bm.faces), 'plates', n, 'hard edges', len(S))
