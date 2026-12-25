"""DZB2 tank <- one of my finished interiors. usage: build_dz.py bf3_abrams|bf3_t90|bf4_ztz99
DZB2's own outside and wreck models stay as they are; only the first-person model, the seat camera and its pivot change."""
import sys, os, re, numpy as np
R = 'G:/BF2AbramsInterior/'; os.chdir(R); sys.path[:0] = [R + 'fleet/tools', R + 'tools']
import bf2mesh as b, rig
V = sys.argv[1]
# source tank, its finished files, {source part: target part}, offset (BF2 axes), eye (BF2 axes, source tank), gun parts, camera, outside mesh name, front of the crew space (z, target)
C = dict(
 bf3_abrams=('ustnk_m1a2', 'build/mod/vehicles/land/ustnk_m1a2', {0: 0, 1: 1, 3: 'S', 4: 2}, (-.009, .145, -.093), 'bf3_abrams_M256_Base', 3, 'bf3_abrams_Camera', 'bf3_abrams_ZoomCamera', 'Abrams_TUSK', 'm1a2_interior_c.dds'),
 bf3_t90=('rutnk_t90', 'fleet/veh/rutnk_t90/mod/vehicles/land/rutnk_t90', {0: 0, 1: 1, 2: 2, 4: 'S'}, (0, .386, -.272), 'bf3_t90_2A46M_Base', 3, 'bf3_t90_Camera', 'bf3_t90_ZoomCamera', 'BF3_T90', 'rutnk_t90_interior_c.dds'),
 bf4_ztz99=('tnk_type98', 'fleet/veh/tnk_type98/mod/vehicles/land/tnk_type98', {0: 0, 1: 1, 2: 'S', 4: 2}, (0, -.031, -.412), 'bf4_ztz99_ZPT98Base', 3, 'bf4_ztz99_Camera', 'bf4_ztz99_ZoomCamera', 'BF4_ZTZ99', 'tnk_type98_interior_c.dds'))[V]
SRC, SP, MAP, OFF, BASE, BARREL, CAM, ZOOM, NAME, TEX = C; OFF = np.array(OFF)
O = rig.parts(V); m = b.BundledMesh.load(R + 'stock/vehicles/land/%s/meshes/%s.bundledmesh' % (V, V)); raw0 = m.dump(); g1 = m.geoms[1][0]; PIV = g1.nodenum      # first free part number
FREED = None
if PIV > 25:                                               # the game's shaders hold 26 parts (0..25). All taken: weld the engine block, which never moves, to the hull and use its number
    FREED = PIV = next(k for k in O if O[k][2].lower().endswith('_engine')); a_ = m.attr(2)[0]; X_ = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1).copy(); B_ = X_.view('u1').reshape(m.vnum, -1); w = B_[:, a_] == FREED; Q = O[FREED][1]
    assert np.allclose(O[0][0], 0) and np.allclose(O[0][1], np.eye(3)); X_[w, :3] = X_[w, :3] @ Q.T + O[FREED][0]
    for c_ in (3, 11): X_[w, c_:c_ + 3] = X_[w, c_:c_ + 3] @ Q.T
    B_[w, a_] = 0; m.verts[:] = X_.tobytes(); print('  welded', O[FREED][2], 'to the hull:', int(w.sum()), 'vertices; the sight takes part', PIV); WELD = bytes(m.verts)
rig.OVERRIDE[SRC] = R + SP; rig.load.cache_clear(); OS = rig.parts(SRC); cs = {c[0].lower(): c for c in rig.cams(SRC)}; EYE = [c for c in rig.cams(SRC)][0][1]; s = b.BundledMesh.load(R + SP + '/meshes/%s.bundledmesh' % SRC); sprung = [k for k, v in MAP.items() if v == 'S'][0]
eye = OS[sprung][0]; new_eye = eye + OFF; cam_back = EYE - eye; org = {k: (new_eye if v == 'S' else O[v][0]) for k, v in MAP.items()}; tgt = {k: (PIV if v == 'S' else v) for k, v in MAP.items()}
F = np.frombuffer(bytes(s.verts), '<f4').reshape(s.vnum, -1); io = s.attr(2)[0]; assert s.stride == m.stride == 56 and [s.attr(u) for u in (0, 2, 3, 5, 6, 261)] == [m.attr(u) for u in (0, 2, 3, 5, 6, 261)]
D = 'objects/vehicles/land/%s/textures/' % V; mats = []; P_all = []
# ---- my interior and the sight frame
for t in s.geoms[0][0].mats:
    if 'ockpit' not in t.technique: continue
    v = F[t.vstart:t.vstart + t.vnum].copy(); by = v.view('u1').reshape(t.vnum, -1); q = by[:, io].copy()
    for k in np.unique(q):
        w = q == k; assert k in MAP, k; Q = OS[k][1]; v[w, :3] = v[w, :3] @ Q.T + OS[k][0] + OFF - org[k]; v[w, 3:6] = v[w, 3:6] @ Q.T; v[w, 11:14] = v[w, 11:14] @ Q.T;  by[w, io] = tgt[k]; P_all.append(v[w, :3] + org[k])
    if V == 'bf4_ztz99' and 'NoHemi' in t.technique and t.inum == 24: v[(v[:, 8] > .329) & (v[:, 8] < .345), 8] = .325      # the frame's lower lip ran onto a white line of the texture
    more_v, more_i = b'', []
    if V == 'bf4_ztz99' and t.technique == 'Cockpit':       # DZB2's gun rises 5 degrees more than the Type 98's: a longer lower lip on the sight's shutter
        w = np.nonzero(q == sprung)[0]; r_ = np.hypot(v[w, 1], v[w, 2]); g_ = np.degrees(np.arctan2(v[w, 1], v[w, 2])); on = abs(r_ - .428) < .004; lo = g_[on].min(); edge = w[on][g_[on] < lo + .5]; hw = abs(v[edge, 0]).max(); row = v[edge[0]].copy(); print('  shutter reaches', round(float(lo), 1), 'deg, half width', round(float(hw), 3), '-> 9 deg longer')
        for st in range(3):
            k0 = t.vnum + 4 * st; c_ = [(-hw, lo - 3 * st - 3), (hw, lo - 3 * st - 3), (hw, lo - 3 * st + (.4 if not st else 0)), (-hw, lo - 3 * st + (.4 if not st else 0))]
            for x_, d_ in c_: z_ = row.copy(); d_ = np.radians(d_); z_[:3] = x_, .4285 * np.sin(d_), .4285 * np.cos(d_); z_[3:6] = 0, -np.sin(d_), -np.cos(d_); more_v += z_.astype('<f4').tobytes()
            more_i += [k0, k0 + 1, k0 + 2, k0, k0 + 2, k0 + 3]
        e0 = np.frombuffer(more_v, '<f4').reshape(-1, 14); fn = np.cross(e0[1, :3] - e0[0, :3], e0[2, :3] - e0[0, :3])
        if fn @ e0[0, 3:6] < 0: more_i = [x for k in range(0, len(more_i), 3) for x in (more_i[k], more_i[k + 2], more_i[k + 1])]
    n = b.Material(); n.fx, n.technique, n.u4, n.u5 = t.fx, t.technique, t.u4, t.u5; n.maps = [D + (TEX.replace(SRC, V).replace('m1a2_', V + '_') if 'interior' in t.maps[0] else V + '_sight_c.dds'), t.maps[-1]]
    n.vstart, n.vnum, n.istart, n.inum = m.vnum, t.vnum + len(more_v) // 56, len(m.indices), t.inum + len(more_i); m.verts += v.tobytes() + more_v; m.indices += list(s.indices[t.istart:t.istart + t.inum]) + more_i; mats.append(n)
P_all = np.concatenate(P_all); front = P_all[:, 2].max(); print(V, 'eye', new_eye.round(3), 'crew space', P_all.min(0).round(2), P_all.max(0).round(2), 'pivot part', PIV)
# ---- what the gunner sees of the tank through the sight: DZB2's own barrel and front deck, same vertices
FF = np.frombuffer(bytes(m.verts), '<f4').reshape(-1, 14); B1 = np.frombuffer(bytes(m.verts), 'u1').reshape(-1, 56); shown = 0
tz = P_all[P_all[:, 1] > O[1][0][1]][:, 2].max()
out = []
def clipped(t, I, q, X, cut, w=None):
    """triangles of the gun crossing the plane z = cut, cut there; returns new material holding them, or None"""
    gun = w is None
    if gun: w = (q == BARREL) & (X[:, :, 2].max(1) > cut + 1e-4)
    if not w.any(): return None
    nv, ni = [], []
    for tri, x in zip(I[w], X[w]):
        P = [(x[i], FF[tri[i] + t.vstart].astype(float)) for i in range(3)]; o = []; e = []
        for i in range(3):
            a, c = P[i], P[(i + 1) % 3]; da, dc = a[0][2] - cut, c[0][2] - cut
            if da >= 0: o.append(a[1])
            if da * dc < 0: f = da / (da - dc); o.append(a[1] + (c[1] - a[1]) * f); e.append((len(o) - 1, da >= 0))
        raw = B1[tri[0] + t.vstart, io:io + 4]; k = len(nv)
        for r in o: r = r.astype('<f4').view('u1').copy(); r[io:io + 4] = raw; nv.append(r)
        for i in range(1, len(o) - 1): ni += [k, k + i, k + i + 1]
        if gun and len(e) == 2 and cut > CUT + 1e-3:               # carry the gun's own section straight back to the turret front
            (i1, out1), (i2, _) = e; A, C_ = (o[i1], o[i2]) if out1 else (o[i2], o[i1]); k = len(nv)      # edge A -> C_ runs along the cut, the kept side lies on its other side
            for r, back in ((A, 0), (C_, 0), (A, 1), (C_, 1)): r = r.copy(); r[2] -= back * (cut - CUT); r = r.astype('<f4').view('u1').copy(); r[io:io + 4] = raw; nv.append(r)
            ni += [k + 1, k, k + 2, k + 1, k + 2, k + 3]
            a_, c_ = nv[k + 2].view('<f4').copy(), nv[k + 3].view('<f4').copy(); mid = a_.copy(); mid[:2] = 0; k = len(nv)      # and close its back end
            for q_ in (a_, c_, mid): q_[3:6] = 0, 0, -1; q_ = q_.view('u1').copy(); q_[io:io + 4] = raw; nv.append(q_)
            ni += [k, k + 1, k + 2] if np.cross(c_[:3] - a_[:3], mid[:3] - a_[:3])[2] < 0 else [k, k + 2, k + 1]
    n = b.Material(); n.__dict__.update(vars(t)); n.maps = list(t.maps); return n, np.array(nv, 'u1'), ni
CUT = tz + .02
late = []
H_ = P_all[(P_all[:, 2] > CUT) & (P_all[:, 1] < O[1][0][1] + .1)]; HTOP, HWID = H_[:, 1].max(), abs(H_[:, 0]).max(); print('  crew walls ahead of the turret: top %.2f, half width %.2f' % (HTOP, HWID))
DECK = O[1][0][1] - .75                                    # anything lower is running gear
def fullring():
    """first place in front of the turret where the gun's section goes all the way round"""
    T = np.concatenate([(FF[I[w] + t.vstart, :3].astype(float) @ O[BARREL][1].T + O[BARREL][0]) for t in g1.mats if 'Animated' not in t.technique for I in [np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3)] for w in [B1[I[:, 0] + t.vstart, io] == BARREL] if w.any()])
    ax = T.reshape(-1, 3)[:, :2]; cx, cy = (ax.min(0) + ax.max(0)) / 2; cx, cy = O[BARREL][0][:2]
    for c in np.arange(CUT, CUT + 2, .01):
        seen = np.zeros(72, bool)
        for x in T[(T[:, :, 2].min(1) < c) & (T[:, :, 2].max(1) > c)]:
            p = [x[i] + (x[(i + 1) % 3] - x[i]) * ((c - x[i][2]) / (x[(i + 1) % 3][2] - x[i][2])) for i in range(3) if (x[i][2] - c) * (x[(i + 1) % 3][2] - c) < 0]
            if len(p) == 2: g = [np.arctan2(r[1] - cy, r[0] - cx) for r in p]; d = (g[1] - g[0] + np.pi) % (2 * np.pi) - np.pi; seen[((g[0] + d * np.linspace(0, 1, 20)) / (2 * np.pi) * 72).astype(int) % 72] = True
        if seen.sum() >= 71: return c
    raise SystemExit('no full ring')
RING = fullring()
def shade(c):
    """brightness of the gun's paint along the section at z = c"""
    o = []
    for t in g1.mats:
        if 'Animated' in t.technique: continue
        I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) + t.vstart; I = I[B1[I[:, 0], io] == BARREL]
        if not len(I): continue
        X = FF[I, :3].astype(float) @ O[BARREL][1].T + O[BARREL][0]; w = (X[:, :, 2].min(1) < c) & (X[:, :, 2].max(1) > c)
        if not w.any(): continue
        nm = t.maps[0].split('/')[-1].lower().rsplit('.', 1)[0]; f = [x for x in os.listdir('fleet/tex') if x.lower().endswith('__' + nm + '.dds') and V in x.lower()]; assert f, nm
        A = np.asarray(TX.setdefault(f[0], Image.open('fleet/tex/' + f[0]).convert('L')))
        for tri, x in zip(I[w], X[w]):
            e = [(FF[tri[i], 7:9] + (FF[tri[(i + 1) % 3], 7:9] - FF[tri[i], 7:9]) * ((c - x[i][2]) / (x[(i + 1) % 3][2] - x[i][2]))) for i in range(3) if (x[i][2] - c) * (x[(i + 1) % 3][2] - c) < 0]
            for u, v_ in e: o.append(A[int(v_ % 1 * A.shape[0]) % A.shape[0], int(u % 1 * A.shape[1]) % A.shape[1]])
    return np.percentile(o, 10) if o else 0
from PIL import Image; TX = {}; cand = [(shade(c), -c) for c in np.arange(RING, RING + .6, .02)]; top = max(x[0] for x in cand); old = shade(RING); RING = next(-c for x, c in cand if x >= .85 * top); print('  gun section paint %d -> %d' % (old, shade(RING)), end='')
print('  gun section carried back from z %.2f' % RING)
for t in g1.mats:
    if 'Animated' in t.technique: continue
    I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3); q = B1[I[:, 0] + t.vstart, io]; X = FF[I + t.vstart, :3].astype(float)
    for k in (0, BARREL): X[q == k] = X[q == k] @ O[k][1].T + O[k][0]
    z = X[:, :, 2].min(1); g = clipped(t, I, q, X, RING); late += [g] if g else []; keep = (q == 0) & (z > front + .10)
    # the hull's top all round, as seen through the sight. It faces up, so nobody sitting under it can see it
    up = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); up = (q == 0) & (up[:, 1] / (np.linalg.norm(up, axis=1) + 1e-12) > .2) & (X[:, :, 1].min(1) > DECK) & ~keep
    side = (q == 0) & (X[:, :, 1].min(1) > DECK) & ~keep & ((X[:, :, 1].min(1) > HTOP + .02) | (abs(X[:, :, 0]).min(1) > HWID + .02))      # fender boxes and the like: outside the crew's walls
    ahead = (up | side) & (X[:, :, 2].max(1) > CUT + .01); g = clipped(t, I, q, X, CUT, ahead) if ahead.any() else None; late += [g] if g else []
    keep |= up & ~ahead & ((X[:, :, 2].max(1) < P_all[:, 2].min() - .05) | (abs(X[:, :, 0]).min(1) > abs(P_all[:, 0]).max() + .03))
    if not keep.any(): continue
    n = b.Material(); n.__dict__.update({k: v for k, v in vars(t).items()}); n.maps = list(t.maps); n.istart = len(m.indices); m.indices += I[keep].reshape(-1).tolist(); n.inum = int(keep.sum()) * 3; out.append(n); shown += int(keep.sum())
for n, nv, ni in late: n.vstart, n.vnum, n.istart, n.inum = m.vnum, len(nv), len(m.indices), len(ni); m.verts += nv.tobytes(); m.indices += ni; out.append(n); shown += len(ni) // 3
print('  gun shown from z %.2f' % CUT)
for n, nv, ni in late:                                     # winding: every new triangle faces the way its normals do
    w = nv.view('<f4').reshape(-1, 14); i = np.array(ni).reshape(-1, 3); fn = np.cross(w[i[:, 1], :3] - w[i[:, 0], :3], w[i[:, 2], :3] - w[i[:, 0], :3]); good = (fn * w[i].mean(1)[:, 3:6]).sum(1) >= 0; print('  gun winding %.3f' % good.mean())
lod = m.geoms[0][0]; trk = lod.mats; lod.mats = trk + out + mats; lod.nodenum = max(list(tgt.values()) + [BARREL]) + 1; lod.bmin = tuple(float(x) for x in np.minimum(lod.bmin, P_all.min(0))); lod.bmax = tuple(float(x) for x in np.maximum(lod.bmax, P_all.max(0)))
OUT = R + 'dzb2/mod/%s/' % V; [os.makedirs(OUT + d, exist_ok=True) for d in ('meshes', 'textures')]; data = m.dump(); fn = OUT + 'meshes/%s.bundledmesh' % NAME; open(fn, 'wb').write(data)
# ---- checks on the written file
v, st = b.BundledMesh.load(fn), b.BundledMesh.load(R + 'stock/vehicles/land/%s/meshes/%s.bundledmesh' % (V, V)); assert v.dump() == data and v.verts[:len(st.verts)] == (WELD if FREED else st.verts) and v.indices[:len(st.indices)] == st.indices
for a, c in zip(v.geoms[1:], st.geoms[1:]):
    for x, y in zip(a, c): assert [vars(k) for k in x.mats] == [vars(k) for k in y.mats] and (x.bmin, x.bmax, x.nodenum) == (y.bmin, y.bmax, y.nodenum)
by = np.frombuffer(bytes(v.verts), 'u1').reshape(v.vnum, -1)
for k in v.geoms[0][0].mats:
    i = np.array(v.indices[k.istart:k.istart + k.inum]); assert i.max() < k.vnum and k.vstart + k.vnum <= v.vnum and by[i + k.vstart, io].max() < v.geoms[0][0].nodenum
print('  first person: tracks %d, outside pieces %d, interior %s' % (sum(t.inum for t in trk) // 3, shown, [(t.technique, t.inum // 3) for t in mats]))
for a, c in ((TEX, mats[0].maps[0]),): open(OUT + 'textures/' + c.split('/')[-1], 'wb').write(open(R + SP + '/textures/' + a, 'rb').read())
import zipfile; g = zipfile.ZipFile('G:/Battlefield 2/mods/bf2/Objects_client.zip'); open(OUT + 'textures/%s_sight_c.dds' % V, 'wb').write(g.read('Vehicles/Common/textures/blur_cockpit.dds'))
# ---- con / tweak: a pivot of its own for the seat, at the gunner's eye, driven by the same stick as the gun
rd = lambda x: open(R + 'stock/vehicles/land/%s/%s%s' % (V, V, x), newline='', encoding='latin1').read(); con, twk = rd('.con'), rd('.tweak'); NL = '\r\n' if '\r\n' in twk else '\n'; NC = '\r\n' if '\r\n' in con else '\n'; f3 = lambda a: '/'.join('%.6g' % x for x in a); SPV = V + '_SightPivot'
def sub1(p, r, t):
    t, n = re.subn(p, r, t, flags=re.I | re.M); assert n == 1, (p, n); return t
tur = O[1][2]; con = sub1(r'(ObjectTemplate\.create RotationalBundle %s\r?\n(?:(?!\r?\n\r?\n)[\s\S])*)' % re.escape(tur), lambda k: k[1] + NC + 'ObjectTemplate.addTemplate ' + SPV + NC + 'ObjectTemplate.setPosition ' + f3(new_eye - O[1][0]), con)
con = sub1(r'(?=^ObjectTemplate\.create RotationalBundle %s[ \t]*\r?$)' % re.escape(BASE), 'ObjectTemplate.create RotationalBundle %s' % SPV + NC + 'ObjectTemplate.hasMobilePhysics 1' + NC + 'ObjectTemplate.geometryPart %d' % PIV + NC + NC, con)
if FREED: con = sub1(r'(^ObjectTemplate\.create Engine %s[ \t]*\r?\n(?:ObjectTemplate\.(?!create|geometryPart)[^\n]*\n)*)ObjectTemplate\.geometryPart %d[ \t]*\r?\n' % (re.escape(O[FREED][2]), FREED), lambda k: k[1], con)
if V == 'bf3_abrams':                                      # the game loses a part added after a child that has its own model: the sight goes ahead of Abrams_Kits
    k = re.search(r'ObjectTemplate\.addTemplate %s\r?\nObjectTemplate\.setPosition [^\r\n]+\r?\n' % SPV, con)[0]; con = con.replace(k, '', 1).replace('ObjectTemplate.addTemplate Abrams_Kits', k + 'ObjectTemplate.addTemplate Abrams_Kits', 1)
for c in (CAM, ZOOM): twk = sub1(r'ObjectTemplate\.addTemplate %s[ \t]*\r?\nObjectTemplate\.setPosition [^\r\n]*\r?\n' % c, '', twk)
k = re.search(r'ObjectTemplate\.activeSafe RotationalBundle %s[ \t]*\r?\n' % BASE, twk, re.I); e = re.search(r'\r?\n[ \t]*\r?\n?(?=ObjectTemplate\.(create|activeSafe) )', twk[k.end():]); body = twk[k.end():k.end() + e.start()]
move = [l.strip() for l in body.splitlines() if re.match(r'ObjectTemplate\.(setMinRotation|setMaxRotation|setMaxSpeed|setAcceleration|setDeAcceleration|setInputToPitch|regulatePitch|capMaxSpeed|setContinousRotationSpeed)\b', l.strip(), re.I)]; print('  pivot moves with', move); assert any('PIMouseLookY' in x for x in move)
new = ['ObjectTemplate.activeSafe RotationalBundle ' + SPV, 'ObjectTemplate.floaterMod 0', 'ObjectTemplate.hasMobilePhysics 1', 'ObjectTemplate.addTemplate ' + CAM, 'ObjectTemplate.setPosition ' + f3(cam_back), 'ObjectTemplate.addTemplate ' + ZOOM, 'ObjectTemplate.setPosition ' + f3(cam_back)] + move
i = k.start(); twk = twk[:i] + NL.join(new) + NL + NL + twk[i:]
L = dict(cockpitSubGeom='0', setPivotPosition='0/-0.15/-0.1', allowInsideStaticSun='1', insideStaticSunDirection='0/-1/0', insideStaticSunColor='0.25/0.25/0.24', insideStaticSunAmbientColor='0.88/0.88/0.88')
for c in (CAM, ZOOM):
    k = re.search(r'ObjectTemplate\.create Camera %s[ \t]*\r?\n' % c, twk, re.I); e = re.search(r'\r?\nObjectTemplate\.(create|activeSafe) ', twk[k.end():]); j = k.end() + (e.start() if e else len(twk) - k.end()); t = twk[k.end():j]
    for a, w in L.items(): t = sub1(r'(ObjectTemplate\.%s )[^\r\n]*' % a, lambda q: q[1] + w, t)
    twk = twk[:k.end()] + t + twk[j:]
if V == 'bf3_abrams':                                      # DZB2's passenger piece: keep the hatches, drop the room (and its two screens) that fills the same space
    d = b.BundledMesh.load(R + 'dzb2/stock/bf3_abrams_dingbu.bundledmesh')
    for ge in d.geoms:
        for l in ge: l.mats = [t for t in l.mats if t.maps[0].split('/')[-1].lower() not in ('neibu.dds', '1.dds', '2.dds')]; print('  hatch piece keeps', [(t.maps[0].split('/')[-1], t.inum // 3) for t in l.mats])
    x = d.dump(); open(OUT + 'meshes/BF3_Abrams_dingbu.bundledmesh', 'wb').write(x); assert b.BundledMesh.load(OUT + 'meshes/BF3_Abrams_dingbu.bundledmesh').dump() == x
open(OUT + V + '.con', 'w', newline='', encoding='latin1').write(con); open(OUT + V + '.tweak', 'w', newline='', encoding='latin1').write(twk)
rig.OVERRIDE[V] = OUT.rstrip('/'); rig.load.cache_clear(); N = rig.parts(V); assert np.allclose(N[PIV][0], new_eye, atol=1e-4) and all(np.allclose(N[k][0], O[k][0]) for k in O if k != FREED); got = {c[0]: c[1] for c in rig.cams(V)}
for c in (CAM, ZOOM): assert np.allclose(got[c], new_eye + cam_back, atol=1e-3); print('  ', c, got[c].round(3))
