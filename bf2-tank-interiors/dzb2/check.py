"""Every fitted tank: holes seen from the seats (interior only), outside plates that show, moving parts through the walls. blender -b -P check.py -- VEH"""
import sys, os, math; R = 'G:/BF2AbramsInterior'; sys.path[:0] = [R + '/tools', R + '/fleet/tools']; os.chdir(R)
import numpy as np, bf2mesh as b, rig
from mathutils.bvhtree import BVHTree
from mathutils import Vector
V = sys.argv[-1]; N_ = dict(bf3_abrams='Abrams_TUSK', bf3_t90='BF3_T90', bf4_ztz99='BF4_ZTZ99', ff_l2a6m='ff_l2a6m')[V]; rig.OVERRIDE[V] = R + '/dzb2/mod/' + V
m = b.BundledMesh.load('dzb2/mod/%s/meshes/%s.bundledmesh' % (V, N_)); F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1)
SEAT = dict(bf3_abrams=[('commander', (.5, 1.7, -.3)), ('loader', (-.5, 1.6, -.4))], bf3_t90=[('commander', (.56, 1.3, -.55))], bf4_ztz99=[('commander', (.52, 1.39, -.25))], ff_l2a6m=[('commander', (.5, 1.32, -.24)), ('loader', (-.55, 1.25, -.10)), ('driver', (.42, .28, 1.75))])[V]
UP = 20 if V != 'ff_l2a6m' else 25; DN = dict(bf3_abrams=9).get(V, 5); n = int(os.environ.get("NR", 15000)); k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = math.pi * (1 + 5 ** .5) * k; D = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]
for elev, turn in ((0, 0), (UP, 0), (-DN, 0), (0, 90)):
    O = rig.pose(V, elev, turn); T, inn = [], []
    for t in m.geoms[0][0].mats:
        if t.alphamode: continue
        I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) + t.vstart; q = B[I[:, 0], 24]; X = F[I, :3].astype(float)
        for p in np.unique(q): X[q == p] = X[q == p] @ O[int(p)][1].T + O[int(p)][0] if int(p) in O else X[q == p]
        T.append(X); inn += ['ockpit' in t.technique] * len(I)
    T = np.concatenate(T); inn = np.array(inn); Nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); tr = BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)])
    cam = [c for c in rig.campose(V, elev, turn) if c[0].lower().endswith(('_camera',)) and 'view' not in c[0].lower()][0]; Rt = rig.pose(V, 0, turn)[1]; R0 = rig.pose(V)[1]; eyes = [('gunner', cam[1], cam[2])] + [(a, Rt[1] @ (np.array(p) - R0[0]) + Rt[0] if a != 'driver' else np.array(p), Rt[1] if a != 'driver' else np.eye(3)) for a, p in SEAT]
    for nm, e, M in eyes:
        sky, out, outd = 0, 0, []
        for d0 in D:
            d = M @ d0; x, v = Vector(e), Vector(d); h = None
            for _ in range(64):
                h, _n, i, L = tr.ray_cast(x, v)
                if h is None or Nn[i] @ d < 0: break
                x = h + v * 1e-4
            sight = nm == 'gunner' and abs(d0[0] / max(d0[2], 1e-6)) < .78 and abs(d0[1] / max(d0[2], 1e-6)) < .36 and d0[2] > 0
            if h is None: sky += not sight; outd += [] if sight else [('gap', d0)]
            elif not inn[i]: out += not sight; outd += [] if sight else [('plate', d0)]
        w = ''
        if outd: g = {}; [g.setdefault((a, int(round(math.degrees(math.atan2(d[0], d[2])) / 15) * 15), int(round(math.degrees(math.asin(d[1])) / 15) * 15)), []).append(1) for a, d in outd]; w = ' '.join('%s yaw %d pitch %d x%d;' % (*q, len(c)) for q, c in sorted(g.items(), key=lambda z: -len(z[1]))[:7])
        print('CHECK', V, 'gun %+d turret %d' % (elev, turn), nm, 'open to outside', sky, 'outside plates', out, w)
