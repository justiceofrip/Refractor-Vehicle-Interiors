"""Adds the outside plates of DZB2's model that belong in the gunner's view and are missing from it. Run after build_dz.py / fix_leo.py. blender -b -P fill.py -- VEH"""
import copy, random
src = open('G:/BF2AbramsInterior/dzb2/through.py').read().split('UP = 20 if')[0]; exec(src)
import re
SEAT = eval(re.search(r'SEAT = (dict\(.*?\))\[V\]', open('dzb2/check.py').read())[1])[V]
UP = 20 if V != 'ff_l2a6m' else 25; DN = dict(bf3_abrams=9).get(V, 5); OUTM = list(m.geoms[1][0].mats); lod = m.geoms[0][0]
IDX = [np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) for t in OUTM]
CUTUP = [np.zeros(len(i), bool) for i in IDX]
def cut_up(ks):
    """plates reaching under the crew: 64 small ones each, so the part outside can stay"""
    global F, B
    ks = sorted(ks); pend = {}
    for k, i in ks:
        t = OUTM[k]; P = [F[j + t.vstart].astype(float) for j in IDX[k][i]]; raw = B[IDX[k][i][0] + t.vstart, io:io + 4].copy(); N_ = 8; nv, tri = pend.setdefault(k, ([], [])); at = {}; CUTUP[k][i] = True
        for a in range(N_ + 1):
            for c_ in range(N_ + 1 - a): at[a, c_] = len(nv); z = (P[0] * (N_ - a - c_) + P[1] * a + P[2] * c_) / N_; z = z.astype('<f4').view('u1').copy(); z[io:io + 4] = raw; nv.append(z)
        for a in range(N_):
            for c_ in range(N_ - a):
                tri.append((at[a, c_], at[a + 1, c_], at[a, c_ + 1]))
                if a + c_ < N_ - 1: tri.append((at[a + 1, c_], at[a + 1, c_ + 1], at[a, c_ + 1]))
    for k, (nv, tri) in pend.items():
        n = copy.copy(OUTM[k]); n.maps = list(n.maps); n.vstart, n.vnum = m.vnum, len(nv); m.verts += np.array(nv, 'u1').tobytes(); OUTM.append(n); IDX.append(np.array(tri)); CUTUP.append(np.zeros(len(tri), bool))
    F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1)
def outside(O):
    T, ID = [], []
    for k, t in enumerate(OUTM):
        I = IDX[k] + t.vstart; q = B[I[:, 0], io]; X = F[I, :3].astype(float)
        for p in (0,):                                      # the hull only: the turret's own front sits right in front of the sight and would hang in the view
            w = np.nonzero((q == p) & ~CUTUP[k])[0]
            if len(w): T.append(X[w] @ O[p][1].T + O[p][0]); ID += [(k, int(i)) for i in w]
    T = np.concatenate(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return (BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)]), N), ID
def face(tr, e, d, skip=0):
    p = Vector(e)
    for _ in range(60):
        h = tr[0].ray_cast(p, Vector(d))
        if h[0] is None: return None
        if tr[1][h[2]] @ d < 0: return h[2]
        p = h[0] + Vector(d) * 1e-4
add = set(); bad = set(); random.seed(5); base = list(lod.mats)
def put():
    lod.mats = list(base)
    for k, t in enumerate(OUTM):
        w = sorted(i for a, i in add if a == k)
        if w: n = copy.copy(t); n.maps = list(t.maps); n.istart = len(m.indices); m.indices += IDX[k][w].reshape(-1).tolist(); n.inum = 3 * len(w); lod.mats.append(n)
keep_i = len(m.indices)
SPH = lambda n_: [np.array((math.cos(a) * math.sin(b_), math.cos(b_), math.sin(a) * math.sin(b_))) for i in range(n_) for a, b_ in [(math.pi * (1 + 5 ** .5) * (i + .5), math.acos(1 - 2 * (i + .5) / n_))]]
small = SPH(4000); full = SPH(15000)
for rnd in range(4):
    new = set()
    for elev, turns in ((-DN, range(0, 360, 20)), (0, range(10 * rnd, 360, 45)), (UP, range(0, 360, 90))):
        for turn in turns:
            O = rig.pose(V, elev, turn); inn, all0 = tree(0, O, lambda t: 'ockpit' in t.technique), tree(0, O, lambda t: 1); out, ID = outside(O)
            c = [c for c in rig.campose(V, elev, turn) if c[0].lower().endswith('_camera') and 'view' not in c[0].lower()][0]
            for y in np.arange(-22, 22, 1.1):
                for x in np.arange(-34, 34, 1.3):
                    a, b_ = math.tan(math.radians(x + random.random() * 1.3)), math.tan(math.radians(y + random.random() * 1.1)); v = np.array((a, b_, 1.)); v = c[2] @ (v / np.linalg.norm(v))
                    if face(all0, c[1], v) is not None: continue
                    i = face(out, c[1] + v, v)
                    if i is not None and ID[i] not in bad: new.add(ID[i])
    add |= new; del m.indices[keep_i:]; put(); gone = 0
    for elev, turn in ((0, 0), (UP, 0), (-DN, 0), (0, 90), (0, 200)):             # nobody may see an added plate from a seat, except out through the sight
        O = rig.pose(V, elev, turn); inn = tree(0, O, lambda t: 'ockpit' in t.technique); T, ids = [], []
        for a, i in add: t = OUTM[a]; I = IDX[a][i] + t.vstart; p = int(B[I[0], io]); T.append(F[I, :3].astype(float) @ O[p][1].T + O[p][0]); ids.append((a, i))
        if not T: break
        T = np.array(T); tr = (BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)]), np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
        Rt, R0 = rig.pose(V, 0, turn)[1], rig.pose(V)[1]; cam = [c for c in rig.campose(V, elev, turn) if c[0].lower().endswith('_camera') and 'view' not in c[0].lower()][0]
        for nm, e in [('gunner', cam[1])] + [(n_, Rt[1] @ (np.array(p) - R0[0]) + Rt[0] if n_ != 'driver' else np.array(p)) for n_, p in SEAT]:
            for d_ in (full if rnd in (1, 3) else small):
                g = hit(tr, e, d_)
                if g is None: continue
                h = hit(inn, e, d_)
                if (h is None and g > .95) or (h is not None and h < g): continue
                k = ids[face(tr, e, d_)]; bad.add(k); gone += k in add
        add -= bad
    if rnd == 1: cut_up(k for k in bad); print('  cut up', len(bad)); bad = set()
    del m.indices[keep_i:]; put(); print('FILL', V, 'round', rnd, 'plates added', len(add), 'kept out of the crew space', len(bad))
data = m.dump(); old = b.BundledMesh.load(d + f).verts; assert m.verts[:len(old)] == old; open(d + f, 'wb').write(data); assert b.BundledMesh.load(d + f).dump() == data
