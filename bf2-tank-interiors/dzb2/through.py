"""Through the gunner's sight: where DZB2's own outside model shows hull or gun, the first person model must show it too. blender -b -P through.py -- VEH"""
import sys, os, math; R = 'G:/BF2AbramsInterior'; sys.path[:0] = [R + '/tools', R + '/fleet/tools']; os.chdir(R)
import numpy as np, bf2mesh as b, rig
from mathutils.bvhtree import BVHTree
from mathutils import Vector
V = sys.argv[-1]; d = 'dzb2/mod/%s/meshes/' % V; rig.OVERRIDE[V] = R + '/dzb2/mod/' + V
f = [x for x in os.listdir(d) if 'dingbu' not in x.lower()][0]; m = b.BundledMesh.load(d + f); F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); io = m.attr(2)[0]
def tree(g, O, want):
    T = []
    for t in m.geoms[g][0].mats:
        if not want(t): continue
        I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) + t.vstart; q = B[I[:, 0], io]; X = F[I, :3].astype(float); ok = np.zeros(len(I), bool)
        for p in np.unique(q):
            if g and int(p) != 0: continue
            w = q == p; ok |= w
            if int(p) in O: X[w] = X[w] @ O[int(p)][1].T + O[int(p)][0]
        T.append(X[ok])
    T = np.concatenate(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)]), N
def hit(tr, e, d):
    p = Vector(e); far = 0
    for _ in range(60):
        h = tr[0].ray_cast(p, Vector(d))
        if h[0] is None: return None
        far += h[3]
        if tr[1][h[2]] @ d < 0: return far
        p = h[0] + Vector(d) * 1e-4; far += 1e-4
UP = 20 if V != 'ff_l2a6m' else 25; DN = dict(bf3_abrams=9).get(V, 5)
for elev, turn in ((0, 0), (-DN, 0), (UP, 0), (-DN, 30), (-DN, -30), (-DN, 90), (-DN, 180), (-DN, -90)):
    O = rig.pose(V, elev, turn); inn, all0, out = tree(0, O, lambda t: 'ockpit' in t.technique), tree(0, O, lambda t: 1), tree(1, O, lambda t: 1)
    c = [c for c in rig.campose(V, elev, turn) if c[0].lower().endswith('_camera') and 'view' not in c[0].lower()][0]; miss, tot, see = [], 0, 0
    for y in np.linspace(-24, 24, 61):
        for x in np.linspace(-40, 40, 101):
            v = np.array((math.tan(math.radians(x)), math.tan(math.radians(y)), 1.)); v = c[2] @ (v / np.linalg.norm(v)); h = hit(inn, c[1], v)
            if h is not None: continue
            tot += 1; o = hit(out, c[1] + v * 1.0, v)          # outside pieces less than 1 m from the eye are the turret's own front
            if o is None: continue
            see += 1
            if hit(all0, c[1], v) is None: miss.append((round(x), round(y), round(o + 1, 1)))
    print('THRU %s gun %+d turret %d: open rays %d, hull or gun %d, missing %d %s' % (V, elev, turn, tot, see, len(miss), miss[::max(1, len(miss) // 6)][:7]))
