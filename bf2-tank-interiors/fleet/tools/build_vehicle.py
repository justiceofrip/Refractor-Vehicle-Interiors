"""Interior -> BF2 files for one vehicle. Reads stock/, writes only fleet/veh/<VEH>/mod/. Third-person and wreck models are byte-for-byte DICE's.
usage: build_vehicle.py VEH"""
import math, os, re, sys
sys.path[:0] = ['G:/BF2AbramsInterior/fleet/tools', 'G:/BF2AbramsInterior/tools']
import model, numpy as np, bf2mesh as b, rig, ports
VEH = sys.argv[1]; M = model.m; W = 'G:/BF2AbramsInterior/fleet/veh/%s/' % VEH; STOCK = rig._f(VEH); REL = 'vehicles/' + STOCK.split('/vehicles/')[1]; OUT = W + 'mod/' + REL + '/'
MESH = STOCK + '/meshes/%s.bundledmesh' % VEH; TEX = 'objects/%s/textures/%s_interior_c.dds' % (REL, VEH); SPR = M.SPR; HUD = set(ports.HUD[VEH][1]) if VEH in ports.HUD else set(getattr(M, 'HUDPARTS', ()))
f3 = lambda v: '/'.join('%.6g' % x for x in v); bf = lambda v: np.array([v[0], v[2], v[1]], float)
m = b.BundledMesh.load(MESH); d = dict(np.load(W + 'build/interior.npz')); O = rig.parts(VEH); org = {p: O[p][:2] for p in set(d['part'].tolist()) if p in O}
if SPR is not None: org[SPR] = (bf(M.EYE), np.eye(3)); assert np.allclose(O[SPR][1], np.eye(3))
B = lambda v: v[:, [0, 2, 1]]; pos, nrm, tan = B(d['pos'].astype(float)), B(d['nrm']).astype(float), B(d['tan']).astype(float)
for p, (o, R) in org.items(): q = d['part'] == p; pos[q] = (pos[q] - o) @ R; nrm[q] = nrm[q] @ R; tan[q] = tan[q] @ R
assert set(d['part'].tolist()) <= set(org), 'part without a place'
uv = d['uv'].copy(); uv[:, 1] = 1 - uv[:, 1]; flag = (d['sgn'] < 0).astype(int)
key = np.concatenate([np.round(pos, 5), np.round(nrm, 3), np.round(uv, 6), d['part'][:, None], flag[:, None]], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
tri = inv.reshape(-1).reshape(-1, 3)[:, ::-1]; e = lambda i: pos[first][tri[:, i]]; tri = tri[np.linalg.norm(np.cross(e(1) - e(0), e(2) - e(0)), axis=1) > 1e-9]; nv, ni = len(first), tri.size; assert nv < 65536
o_pos, o_nrm, o_idx, o_uv, o_uv2, o_tan = ((m.attr(u) or (None,))[0] for u in (0, 3, 2, 5, 261, 6)); vb = np.zeros((nv, m.stride), 'u1')
put = lambda off, a: vb.__setitem__((slice(None), slice(off, off + 4 * a.shape[1])), np.ascontiguousarray(a, '<f4').view('u1').reshape(nv, -1))
put(o_pos, pos[first]); put(o_nrm, nrm[first]); put(o_uv, uv[first]); put(o_tan, tan[first]); 
if o_uv2 is not None: put(o_uv2, np.zeros((nv, 2)))
vb[:, o_idx] = d['part'][first]; vb[:, o_idx + 2] = flag[first]
lod = m.geoms[0][0]; bv = lambda: np.frombuffer(bytes(m.verts), 'u1').reshape(-1, m.stride); keep = []; BV = bv(); L0 = len(m.indices), m.vnum
cnt = np.zeros(256, int)
for t in lod.mats: I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); cnt += np.bincount(BV[I[:, 0] + t.vstart, o_idx], minlength=256)
STRAY = [k for k in range(256) if 0 < cnt[k] <= 2]
for t in lod.mats:                                          # DICE's materials minus the triangles of the floating sight
    I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); drop = np.isin(BV[I[:, 0] + t.vstart, o_idx], sorted(HUD)); extra = getattr(M, 'drop_stock', None)
    if extra is not None: drop |= extra(t, I + t.vstart, np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1), BV)
    if getattr(M, 'INSIDE', None):                          # DICE's outer shell where it would cut through the crew space
        ps, plan, zlo, zhi = M.INSIDE; FF = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); q_ = BV[I[:, 0] + t.vstart, o_idx]; C_ = np.stack([FF[I[:, i] + t.vstart, :3].astype(float) for i in range(3)], 1)
        for k in ps:
            s_ = q_ == k
            if s_.any(): X = (C_[s_] @ O[k][1].T + O[k][0]).mean(1); ins = (X[:, 1] > zlo) & (X[:, 1] < zhi); 
            else: continue
            for a_, b_ in zip(plan, plan[1:] + plan[:1]): ins &= (b_[0] - a_[0]) * (X[:, 2] - a_[1]) - (b_[1] - a_[1]) * (X[:, 0] - a_[0]) > 0
            z_ = np.zeros(len(I), bool); z_[np.nonzero(s_)[0][ins]] = True; drop |= z_
    few = {k for k in STRAY if k}; drop |= np.isin(BV[I[:, 0] + t.vstart, o_idx], sorted(few))      # DICE's stray placeholder triangles
    if drop.all(): continue
    if drop.any(): t.istart = len(m.indices); m.indices += I[~drop].reshape(-1).tolist(); t.inum = int((~drop).sum()) * 3
    keep.append(t)
def bore(t, part_, planes, y0, y1):
    """cut a convex upright hole out of DICE's first-person deck (all vertex data interpolated); planes in BF2 x,z: (nx, nz, d), inside = n.p < d"""
    F = np.frombuffer(bytes(m.verts), '<f4').reshape(-1, m.stride // 4)[t.vstart:t.vstart + t.vnum]; R = np.frombuffer(bytes(m.verts), 'u1').reshape(-1, m.stride)[t.vstart:t.vstart + t.vnum]; I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); o, Rm = O[part_][:2] if part_ in O else (np.zeros(3), np.eye(3)); P = F[:, :3].astype(float) @ Rm.T + o; q = R[I[:, 0], o_idx] == part_
    X = P[I]; inb = q & (X[:, :, 1].min(1) >= y0) & (X[:, :, 1].max(1) <= y1); hit = inb & np.all([(X[:, :, 0] * a_ + X[:, :, 2] * c_ < e_ - 1e-6).any(1) for a_, c_, e_ in planes], 0); keepI, nv_, ni_, gone = [I[~hit].reshape(-1)], [], [], 0
    for tr in I[hit]:
        poly_ = [(P[k], F[k].astype(float)) for k in tr]; out = []
        for a_, c_, e_ in planes:
            if len(poly_) < 3: break
            s_ = [p[0] * a_ + p[2] * c_ - e_ for p, _ in poly_]; A_, B_ = [], []
            for i in range(len(poly_)):
                j = (i + 1) % len(poly_)
                if s_[i] >= 0: A_.append(poly_[i])
                if s_[i] <= 0: B_.append(poly_[i])
                if s_[i] * s_[j] < 0: w = s_[i] / (s_[i] - s_[j]); x = tuple(u + (v - u) * w for u, v in zip(poly_[i], poly_[j])); A_.append(x); B_.append(x)
            if len(A_) > 2: out.append(A_)
            poly_ = B_
        gone += 1; raw = R[tr[0]]
        for pg in out:
            k0 = t.vnum + len(nv_)
            for _, row in pg: r_ = row.astype('<f4').view('u1').copy(); r_[o_idx:o_idx + 4] = raw[o_idx:o_idx + 4]; nv_.append(r_)
            for i in range(1, len(pg) - 1): ni_ += [k0, k0 + i, k0 + i + 1]
    if not gone: return
    block_ = bytes(m.verts[t.vstart * m.stride:(t.vstart + t.vnum) * m.stride]) + (np.array(nv_, 'u1').tobytes() if nv_ else b''); vs = len(m.verts) // m.stride; ii = np.concatenate(keepI).tolist() + ni_; m.verts += block_; t.istart, t.inum = len(m.indices), len(ii); m.indices += ii; t.vstart, t.vnum = vs, t.vnum + len(nv_); print('bored', gone, 'deck triangles ->', len(ni_) // 3)
for part_, shape, y0, y1 in getattr(M, 'BORE', ()):         # shape: (cx, cy, r) circle or (x0, x1, y0, y1) box, plan coordinates
    if len(shape) == 3: pl = [(math.cos(g_), math.sin(g_), shape[2] * math.cos(math.pi / 32) + shape[0] * math.cos(g_) + shape[1] * math.sin(g_)) for g_ in [math.pi * (2 * i + 1) / 32 for i in range(32)]]
    else: pl = [(1, 0, shape[1]), (-1, 0, -shape[0]), (0, 1, shape[3]), (0, -1, -shape[2])]
    for t in keep: bore(t, part_, pl, y0, y1)
if os.path.exists(W + 'build/intrude.json'):               # DICE's outside plates that would show inside the crew space (found by intrude.py, never one the sight can see)
    import json; J = json.load(open(W + 'build/intrude.json')); JP = np.array([j[0] for j in J]); JC = np.array([j[1:] for j in J]).reshape(-1, 3); gone = 0
    for t in keep if J else []:
        FF = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); BB = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); q_ = BB[I[:, 0] + t.vstart, o_idx]; X = FF[I + t.vstart, :3].astype(float).mean(1)
        for k in set(q_.tolist()):
            if k in O: X[q_ == k] = X[q_ == k] @ O[k][1].T + O[k][0]
        drop = np.array([((JP == k) & (np.abs(JC - x[[0, 2, 1]]).max(1) < 2e-3)).any() for k, x in zip(q_, X)])
        if drop.any(): t.istart = len(m.indices); m.indices += I[~drop].reshape(-1).tolist(); t.inum = int((~drop).sum()) * 3; gone += int(drop.sum())
    print('dropped', gone, 'of DICE\'s outside triangles from inside the crew space'); keep = [t for t in keep if t.inum]
base = keep[0]; t = b.Material(); t.fx, t.technique, t.maps, t.u4, t.u5 = 'BundledMesh.fx', 'Cockpit', [TEX, 'Common\\Textures\\SpecularLUT_pow36.dds'], base.u4, base.u5
t.vstart, t.vnum, t.istart, t.inum = len(m.verts) // m.stride, nv, len(m.indices), ni; m.verts += vb.tobytes(); m.indices += tri.reshape(-1).tolist(); mats = keep + [t]
if SPR is not None:
    # DICE's own sight frame, exactly as their camera saw it, laid round the drum so it pitches with the gun
    fr = getattr(M, 'FRAME', VEH); FM = b.BundledMesh.load(rig._f(fr) + '/meshes/%s.bundledmesh' % fr); H = ports.hud(fr); sp = ports.HUD[fr][0]; cam = [c for c in rig.cams(fr) if c[2] is not None][0][1] - rig.parts(fr)[sp][0]; best = []
    for tm, f, by, I in H:
        if tm.alphamode: continue
        P = f[:, :3].astype(float) - cam; ok = (P[I][:, :, 2] > .02).all(1); best.append((tm, f, by, I[ok], P))
    A = np.concatenate([P[I] for _, _, _, I, P in best]); T = A[:, :, :2] / A[:, :, 2:3]; g = np.linspace(-1.3, 1.3, 521); X, Y = np.meshgrid(g, g); free = np.ones(X.shape, bool)
    for a, c, q in T:
        s = lambda u, v: (v[0] - u[0]) * (Y - u[1]) - (v[1] - u[1]) * (X - u[0]); u, v, w = s(a, c), s(c, q), s(q, a); free &= ~(((u >= 0) & (v >= 0) & (w >= 0)) | ((u <= 0) & (v <= 0) & (w <= 0)))
    from collections import deque
    i0, j0 = min(zip(*np.nonzero(free)), key=lambda k: (k[0] - 260) ** 2 + (k[1] - 260) ** 2); seen = np.zeros(free.shape, bool); Q = deque([(i0, j0)]); seen[i0, j0] = True
    while Q:
        i, j = Q.popleft()
        for a, c in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < 521 and 0 <= c < 521 and free[a, c] and not seen[a, c]: seen[a, c] = True; Q.append((a, c))
    ii, jj = np.nonzero(seen); x0, x1, y0, y1 = g[jj.min()], g[jj.max()], g[ii.min()], g[ii.max()]; edge = max(abs(T[:, :, 0]).max(), abs(T[:, :, 1]).max()); print('sight opening seen from DICE\'s camera: %.0f..%.0f deg wide, %.0f..%.0f high' % (*np.degrees(np.arctan([x0, x1])), *np.degrees(np.arctan([y0, y1])))); assert -1.25 < x0 and x1 < 1.25 and y1 < 1.25 and y0 > -1.25, 'frame is not closed round the view'
    ax, av = M.s.ax, np.radians(M.s.av); dep = A[:, :, 2]; z0, z1 = np.percentile(dep, 2), np.percentile(dep, 98)
    def fit(v, inner, outer): a_ = np.abs(v); return np.sign(v) * np.where(a_ <= 1, a_ * inner, inner + (outer - inner) * (1 - np.exp(-(a_ - 1) / .5)))
    for tm, f, by, I, P in best:
        if len(I) < 3 or len(np.unique(I)) < 5: continue
        u_, iv = np.unique(I, return_inverse=True); q = P[u_]; f2 = f[u_].copy(); by2 = by[u_].copy(); tx = (q[:, 0] / q[:, 2] - (x0 + x1) / 2) / ((x1 - x0) / 2); ty = (q[:, 1] / q[:, 2] - (y0 + y1) / 2) / ((y1 - y0) / 2)
        x_ = fit(tx, ax - .030, ax + .020); y_ = fit(ty, .985 * av - .045, av + .06); r_ = .396 + .026 * np.clip((q[:, 2] - z0) / max(z1 - z0, 1e-6), 0, 1); f2[:, 0], f2[:, 1], f2[:, 2] = x_, np.sin(y_) * r_, np.cos(y_) * r_
        sb = f2.astype('<f4').view('u1').reshape(len(f2), -1); raw = np.zeros((len(f2), m.stride), 'u1')      # frames borrowed from another vehicle may use another vertex layout
        for us, n_ in ((0, 12), (3, 12), (5, 8), (261, 8), (6, 12)):
            if m.attr(us) and FM.attr(us): raw[:, m.attr(us)[0]:m.attr(us)[0] + n_] = sb[:, FM.attr(us)[0]:FM.attr(us)[0] + n_]
        raw[:, o_idx:o_idx + 4] = by2[:, FM.attr(2)[0]:FM.attr(2)[0] + 4]; raw[:, o_idx] = SPR; k = b.Material(); k.fx, k.technique, k.maps, k.u4, k.u5 = tm.fx, 'CockpitNoHemiLight', [tm.maps[0], tm.maps[-1]], base.u4, base.u5
        k.vstart, k.vnum, k.istart, k.inum = len(m.verts) // m.stride, len(raw), len(m.indices), I.size; m.verts += raw.tobytes(); m.indices += iv.reshape(-1).tolist(); mats.append(k)
lod.mats = mats; lo, hi = pos[first].min(0), pos[first].max(0); lod.bmin = tuple(float(x) for x in np.minimum(lod.bmin, lo)); lod.bmax = tuple(float(x) for x in np.maximum(lod.bmax, hi))
os.makedirs(OUT + 'meshes', exist_ok=True); os.makedirs(OUT + 'textures', exist_ok=True); data = m.dump(); mp = OUT + 'meshes/%s.bundledmesh' % VEH; open(mp, 'wb').write(data)
v, s = b.BundledMesh.load(mp), b.BundledMesh.load(MESH); assert v.dump() == data and v.verts[:len(s.verts)] == s.verts and v.indices[:len(s.indices)] == s.indices
for gx in range(1, len(v.geoms)):
    for x, y in zip(v.geoms[gx], s.geoms[gx]): assert [vars(k) for k in x.mats] == [vars(k) for k in y.mats] and (x.bmin, x.bmax, x.nodenum) == (y.bmin, y.bmax, y.nodenum)
for gx in v.geoms:
    for l in gx:
        for k in l.mats: assert max(v.indices[k.istart:k.istart + k.inum]) < k.vnum and k.vstart + k.vnum <= v.vnum
a = np.frombuffer(bytes(v.verts), '<f4').reshape(v.vnum, -1)[t.vstart:]; Pp, Nn = a[:, :3], a[:, 3:6]; I = np.array(v.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); fn = np.cross(Pp[I[:, 1]] - Pp[I[:, 0]], Pp[I[:, 2]] - Pp[I[:, 0]]); ok = ((fn * Nn[I[:, 0]]).sum(1) > 0).mean()
print('%s: %d verts, %d tris, winding %.4f, parts %s < nodes %d, materials %s' % (VEH, nv, ni // 3, ok, sorted(set(vb[:, o_idx].tolist())), lod.nodenum, [(k.technique, k.inum // 3) for k in lod.mats])); assert ok > .98 and vb[:, o_idx].max() < lod.nodenum
# ---- .con / .tweak
rd = lambda x: open(STOCK + '/' + VEH + x, newline='', encoding='latin1').read(); con, twk = rd('.con'), rd('.tweak'); NL = '\r\n' if '\r\n' in twk else '\n'
if getattr(M, 'EDIT', None):                               # rig changes this vehicle needs before anything is placed
    con, twk = M.EDIT(con, twk); open(OUT + VEH + '.con', 'w', newline='', encoding='latin1').write(con); open(OUT + VEH + '.tweak', 'w', newline='', encoding='latin1').write(twk); rig.OVERRIDE[VEH] = OUT.rstrip('/'); rig.load.cache_clear()
def place(text, child, v):
    r = re.compile(r'(ObjectTemplate\.addTemplate %s[ \t]*\r?\n)(ObjectTemplate\.setPosition )[^\r\n]*' % re.escape(child), re.I); n = len(r.findall(text)); return r.sub(lambda k: k[1] + k[2] + f3(v), text), n
def block(text, name, edits):
    k = re.search(r'ObjectTemplate\.(create|activeSafe) \w+ %s[ \t]*\r?\n' % re.escape(name), text, re.I); assert k, name; i = k.start(); j = re.search(r'\r?\nObjectTemplate\.(create|activeSafe) ', text[k.end():]); j = k.end() + j.start() if j else len(text); c = text[i:j]
    for key_, val in edits.items():
        r = re.compile(r'(ObjectTemplate\.%s )[^\r\n]*' % key_, re.I)
        if r.search(c): c = r.sub(lambda q: q[1] + val, c)
        elif not key_.lower().startswith(('hasrel', 'relative')): c += NL + 'ObjectTemplate.%s %s' % (key_, val)
    return text[:i] + c + text[j:]
LIGHT = dict(allowInsideStaticSun='1', insideStaticSunDirection='0/-1/0', insideStaticSunColor='0.25/0.25/0.24', insideStaticSunAmbientColor='0.88/0.88/0.88')
if SPR is not None:
    T_ = rig.load(VEH); nm = O[SPR][2]; par = [k for k in T_.values() if any(c['n'] == nm.lower() for c in k['kids'])]; assert len(par) == 1; pp = [q for q in rig.resolve(VEH) if q[1] == par[0]['name']][0]; rel = pp[5].T @ (bf(M.EYE) - pp[4])
    con, n1 = place(con, nm, rel); twk, n2 = place(twk, nm, rel); assert n1 + n2 >= 1; cam = M.CAMERA; twk, n3 = place(twk, cam, bf(M.CAM_BACK)); con, n4 = place(con, cam, bf(M.CAM_BACK)); assert n3 + n4 >= 1, 'camera not placed'
    for q in rig.resolve(VEH):
        if q[3] == SPR: twk = block(twk, q[1], dict(hasRelativeOffset='0', relativePositionOffset='0/0/0'))
    twk = block(twk, cam, dict(LIGHT, setPivotPosition='0/-0.15/-0.1'))
for c, at in getattr(M, 'CAMS', {}).items():                # passenger seats: light, and a new place where the stock one would be inside a wall
    if at is not None: twk, n5 = place(twk, c, at); con, n6 = place(con, c, at); assert n5 + n6 >= 1, c
    twk = block(twk, c, LIGHT)
open(OUT + VEH + '.con', 'w', newline='', encoding='latin1').write(con); open(OUT + VEH + '.tweak', 'w', newline='', encoding='latin1').write(twk); open(OUT + 'textures/%s_interior_c.dds' % VEH, 'wb').write(open(W + 'build/interior_c.dds', 'rb').read())
if SPR is not None:
    rig.OVERRIDE[VEH] = OUT.rstrip('/'); rig.load.cache_clear(); c = [q for q in rig.cams(VEH) if q[0].lower() == M.CAMERA.lower()][0]; want = bf(M.EYE) + bf(M.CAM_BACK); print('camera now at', c[1].round(3), 'wanted', want.round(3)); assert np.abs(c[1] - want).max() < 2e-3
