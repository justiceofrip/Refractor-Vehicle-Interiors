"""Look for holes: rays from every seat, back faces ignored as BF2 does. blender -b --factory-startup -P leak.py -- MESH VEH
Lists directions that reach the outside other than through the sight, vision blocks or firing ports."""
import sys, os, math
R = 'G:/BF2AbramsInterior'; sys.path[:0] = [R + '/fleet/tools', R + '/tools']; os.chdir(R)
import model, kit, numpy as np, bf2mesh, rig                # model first: it reads DICE's stock hull
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; mesh, veh = a[:2]; M = model.m; ST = rig._f(veh) + '/meshes/%s.bundledmesh' % veh; rig.load.cache_clear(); rig.OVERRIDE[veh] = os.path.dirname(os.path.dirname(mesh)); O = rig.pose(veh)
def tris(m, g, sel, pose):
    F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); io = m.attr(2)[0]; T = []
    for t in m.geoms[g][0].mats:
        if not sel(t): continue
        I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3)[:, ::-1] + t.vstart; P = F[I, :3].astype(float); q = B[I[:, 0], io]
        for k in set(q.tolist()):
            if k in pose: P[q == k] = P[q == k] @ pose[k][1].T + pose[k][0]
        T.append(P[:, :, [0, 2, 1]])
    return np.concatenate(T) if T else np.zeros((0, 3, 3))
def tree(T, hole=0):
    if hole: big = np.argsort(-np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)); T = np.delete(T, big[5:5 + hole], 0)      # LEAKTEST=n knocks out n large triangles to prove the check
    return BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)])
m = bf2mesh.BundledMesh.load(mesh); IN = tree(tris(m, 0, lambda t: t.alphamode == 0 and ('interior' in t.maps[0] or 'blur_cockpit' in t.maps[0] or 'hud_c' in t.maps[0] or 'cockpit_c' in t.maps[0]), O), int(os.environ.get('LEAKTEST', 0))); s = bf2mesh.BundledMesh.load(ST); rig.OVERRIDE.pop(veh); rig.load.cache_clear(); SH = tree(tris(s, 1, lambda t: True, rig.pose(veh)))
def first(T, o, d):
    x = Vector(o); D = 0.
    for _ in range(64):
        h, n, i, L = T.ray_cast(x, Vector(d))
        if h is None: return None
        D += L
        if n.dot(Vector(d)) < 0: return D
        x = h + Vector(d) * 1e-4; D += 1e-4
eyes = {} if M.SPR is None else {'gunner': M.EYE + M.CAM_BACK, 'gunner back': M.EYE + kit.V(0, -.45, .0)}
for i, e in enumerate(getattr(M, 'EYES', [])): eyes['seat %d' % (i + 1)] = e
for n, v in M.VIEWS.items():
    if min([np.linalg.norm(np.array(v[0]) - x) for x in eyes.values()], default=9) > .02: eyes.setdefault(n, v[0])
N = 40000; k = np.arange(N) + .5; ph = np.arccos(1 - 2 * k / N); th = math.pi * (1 + 5 ** .5) * k; DD = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; bad = {}; tot = 0
for nm, e in eyes.items():
    c = 0
    for d in DD:
        if first(IN, e, d) is not None: continue
        if M.SPR is not None:                               # through the sight itself
            q = kit.V(*e) - M.EYE; b_ = q[1:] @ d[1:]; A_ = d[1:] @ d[1:]; r = b_ * b_ - A_ * (q[1:] @ q[1:] - M.s.RS ** 2)
            if r > 0:
                t = (-b_ + math.sqrt(r)) / A_; p = q + d * t
                if t > 0 and abs(p[0]) < M.s.ax + .03 and abs(math.degrees(math.atan2(p[2], p[1]))) < M.s.av + 2.5: continue
        if any((lambda w, t: t > 0 and np.linalg.norm(w - d * t) < r_)(np.array(c_) - e, (np.array(c_) - e) @ d) for _, c_, r_ in kit.OPEN): continue
        c += 1; h = SH.ray_cast(Vector(e), Vector(d))[0]; key = (nm, tuple(np.round(np.array(h) / .15) * .15 if h else np.round(np.degrees([math.atan2(d[0], d[1]), math.asin(d[2])]) / 10) * 10)); bad.setdefault(key, []).append(d)
    tot += c; print('LEAK %-12s %d of %d' % (nm, c, N))
for (nm, p), D in sorted(bad.items(), key=lambda x: -len(x[1]))[:14]: d = np.mean(D, 0); print('LEAK   %-12s x%-4d leaves near %s, yaw %.0f pitch %.0f' % (nm, len(D), tuple(round(float(x), 2) for x in p), math.degrees(math.atan2(d[0], d[1])), math.degrees(math.asin(np.clip(d[2] / np.linalg.norm(d), -1, 1)))))
print('LEAK total', tot)
