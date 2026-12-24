"""Leopard: drop the outside plates whose backs show from the seats, and carry the barrel back to the turret front. blender -b -P fix_leo.py"""
import sys, os, math; R = 'G:/BF2AbramsInterior'; sys.path[:0] = [R + '/tools', R + '/fleet/tools']; os.chdir(R)
import numpy as np, bf2mesh as b, rig
from mathutils.bvhtree import BVHTree
from mathutils import Vector
V = 'ff_l2a6m'; O = rig.parts(V); P = 'fleet/veh/%s/mod/vehicles/land/%s/meshes/%s.bundledmesh' % (V, V, V); m = b.BundledMesh.load(P); io = 24; lod = m.geoms[0][0]
F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); T = []; W = []
for ti, t in enumerate(lod.mats):
    I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); q = B[I[:, 0] + t.vstart, io]; X = F[I + t.vstart, :3].astype(float)
    for k in np.unique(q): X[q == k] += O[int(k)][0]
    T.append(X); W += [(ti, i, int(k), 'ockpit' in t.technique, t.alphamode) for i, k in enumerate(q)]
T = np.concatenate(T); inner = np.array([w[3] for w in W]); part = np.array([w[2] for w in W]); cand = ~inner & np.isin(part, (0, 1, 2)); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
eye = np.array((.56, 1.285, .675)); eyes = [eye + np.array(d) for d in ((0, 0, 0), (.09, 0, 0), (-.09, 0, 0), (0, .07, 0), (0, -.07, 0), (0, 0, .10), (.15, 0, -.25), (-.15, .05, -.25))] + [np.array(p) for p in ((.50, 1.32, -.24), (.50, 1.42, -.42), (-.55, 1.25, -.10), (.42, .28, 1.75), (.25, 1.20, .30), (.30, 1.05, -.60), (-.50, 1.05, -.42), (-.50, 1.05, .40), (.50, 1.05, .10))]
n = 40000; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = math.pi * (1 + 5 ** .5) * k; D = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]; f = D[(D[:, 2] > .8)]; g = np.linspace(-.72, .72, 150); gx, gy = np.meshgrid(g, g * .5); f2 = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]; f2 /= np.linalg.norm(f2, axis=1)[:, None]
dead = np.zeros(len(T), bool)
for rnd in range(14):
    live = np.nonzero(~dead)[0]; tr = BVHTree.FromPolygons([tuple(v) for v in T[live].reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(live) * 3, 3)]); hit = set()
    for ei, e in enumerate(eyes):
        for d in (np.concatenate([D, f2]) if ei < 8 else D):
            x = Vector(e); v = Vector(d)
            for _ in range(48):
                h, _n, i, L = tr.ray_cast(x, v)
                if h is None: break
                j = live[i]
                if N[j] @ d < 0: break                      # the side BF2 draws
                x = h + v * 1e-4
            else: h = None
            if h is not None and cand[j] and not (part[j] == 0 and T[j][:, 2].min() > 1.9): hit.add(j)
    print('LEO round', rnd, 'outside plates in view', len(hit), {int(q): int((part[list(hit)] == q).sum()) for q in (0, 1, 2)} if hit else ''); 
    if not hit: break
    dead[list(hit)] = True
C = T.mean(1); small = np.linalg.norm(N, axis=1) < .004       # bolt heads and handles that poke into the hatches
for hx, hz, r, top in ((.50, -.42, .30, 1.69), (-.50, -.42, .29, 1.63)): dead |= cand & (part == 1) & small & (np.hypot(C[:, 0] - hx, C[:, 2] - hz) < r) & (C[:, 1] < top)
c = 0
for ti, t in enumerate(lod.mats):
    k_ = t.inum // 3; d = dead[c:c + k_]; c += k_
    if d.any(): I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); t.istart = len(m.indices); m.indices += I[~d].reshape(-1).tolist(); t.inum = int((~d).sum()) * 3
lod.mats = [t for t in lod.mats if t.inum]
# barrel sleeve
CUT = 1.46; late = []; done = 0
for ring in np.arange(2.0, 3.2, .01):
    seen = np.zeros(72, bool); E = []
    for t in lod.mats:
        if 'ockpit' in t.technique: continue
        I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) + t.vstart; I = I[B[I[:, 0], io] == 3]
        for tri in I:
            x = F[tri].astype(float); z = x[:, 2] + O[3][0][2]
            if not z.min() < ring < z.max(): continue
            p = []
            for i in range(3):
                a, c_ = z[i] - ring, z[(i + 1) % 3] - ring
                if a * c_ < 0: p.append((x[i] + (x[(i + 1) % 3] - x[i]) * (a / (a - c_)), a > 0))
            if len(p) == 2:
                A, C = (p[0][0], p[1][0]) if p[0][1] else (p[1][0], p[0][0]); E.append((t, A, C, B[tri[0], io:io + 4])); g_ = [math.atan2(r[1], r[0]) for r in (A, C)]; dd = (g_[1] - g_[0] + math.pi) % (2 * math.pi) - math.pi; seen[((g_[0] + dd * np.linspace(0, 1, 20)) / (2 * math.pi) * 72).astype(int) % 72] = True
    if seen.sum() >= 71: break
else: raise SystemExit('no ring')
t0 = E[0][0]; nv, ni = [], []
for t, A, C, raw in E:
    k = len(nv)
    for r, back in ((A, 0), (C, 0), (A, 1), (C, 1)): r = r.copy(); r[2] -= back * (ring - CUT); r = r.astype('<f4').view('u1').copy(); r[io:io + 4] = raw; nv.append(r)
    ni += [k + 1, k, k + 2, k + 1, k + 2, k + 3]
nv = np.array(nv, 'u1'); w = nv.view('<f4').reshape(len(nv), -1); i = np.array(ni).reshape(-1, 3); fn = np.cross(w[i[:, 1], :3] - w[i[:, 0], :3], w[i[:, 2], :3] - w[i[:, 0], :3]); print('LEO sleeve from', round(ring, 2), 'winding', ((fn * w[i].mean(1)[:, 3:6]).sum(1) >= 0).mean(), 'mats', len({id(e[0]) for e in E}))
s = b.Material(); s.__dict__.update(vars(t0)); s.maps = list(t0.maps); s.vstart, s.vnum, s.istart, s.inum = m.vnum, len(nv), len(m.indices), len(ni); m.verts += nv.tobytes(); m.indices += ni; lod.mats.append(s)
for t in lod.mats:
    if 'blur_cockpit' in t.maps[0]: t.maps = ['objects/vehicles/land/ff_l2a6m/textures/ff_l2a6m_sight_c.dds'] + list(t.maps[1:])
OUT = 'dzb2/mod/%s/' % V; import shutil
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(os.path.dirname(os.path.dirname(P)), OUT); data = m.dump(); open(OUT + 'meshes/%s.bundledmesh' % V, 'wb').write(data); shutil.copy('dzb2/mod/bf3_t90/textures/bf3_t90_sight_c.dds', OUT + 'textures/ff_l2a6m_sight_c.dds')
v, st = b.BundledMesh.load(OUT + 'meshes/%s.bundledmesh' % V), b.BundledMesh.load('stock/vehicles/land/%s/meshes/%s.bundledmesh' % (V, V)); assert v.dump() == data
for a, c in zip(v.geoms[1:], st.geoms[1:]):
    for x, y in zip(a, c): assert [vars(k) for k in x.mats] == [vars(k) for k in y.mats]
print('LEO dropped', int(dead.sum()), 'of', int(cand.sum()))
