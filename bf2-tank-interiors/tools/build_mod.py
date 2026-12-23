"""Put the interior into ustnk_m1a2's first-person geometry and write the BF2 mod archives.

Reads the stock files from stock/ (extracted copies). Writes only under build/mod/.
"""
import os
import re
import struct
import sys
import zipfile
import numpy as np
sys.path.insert(0, 'tools')
import bf2mesh as b
import model

MESH = 'stock/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh'
TEX = 'objects/vehicles/land/ustnk_m1a2/textures/m1a2_interior_c.dds'
f3 = lambda v: '/'.join('%.6g' % x for x in v)

# ---- mesh
m = b.BundledMesh.load(MESH)
d = dict(np.load('build/interior.npz'))
# the drum's lower edge stops flush with the housing (-52 deg) so it does not hang over the gunner's display
q3 = d['part'] == 3; r3 = d['pos'][q3] - model.EYE; an = np.degrees(np.arctan2(r3[:, 2], r3[:, 1])); rr3 = np.hypot(r3[:, 1], r3[:, 2]); cl = np.radians(np.maximum(an, -52))
r3[:, 1], r3[:, 2] = np.cos(cl) * rr3, np.sin(cl) * rr3; d['pos'][q3] = r3 + model.EYE
# my dark sleeve round the tube shows outside past the rotor shield: leave it out, the textured barrel is run back instead
P3 = d['pos'].reshape(-1, 3, 3); yy = P3[:, :, 1]
drop = (d['part'].reshape(-1, 3)[:, 0] == 4) & (yy.min(1) > 1.36) & (yy.max(1) > 1.85) & (yy.max(1) < 1.87)
print('sleeve tris left out', drop.sum()); keep = np.repeat(~drop, 3); n_ = len(keep)
d = {k: (v[keep] if v.ndim and len(v) == n_ else v) for k, v in d.items()}
B = lambda v: v[:, [0, 2, 1]]                              # Blender axes -> BF2 axes (mirrors, so winding flips)
org = {0: np.zeros(3), 1: model.TURRET, 3: model.EYE, 4: model.GUN}
pos = d['pos'].astype(float).copy()
for p, o in org.items():
    pos[d['part'] == p] -= o
pos, nrm, tan = B(pos), B(d['nrm']), B(d['tan'])
uv = d['uv'].copy(); uv[:, 1] = 1 - uv[:, 1]
flag = (d['sgn'] < 0).astype(int)
key = np.concatenate([np.round(pos, 5), np.round(nrm, 3), np.round(uv, 6), d['part'][:, None], flag[:, None]], 1)
_, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
inv = inv.reshape(-1)
tri = inv.reshape(-1, 3)[:, ::-1]                          # flip winding for the mirrored axes
e = lambda i: pos[first][tri[:, i]]
keep = np.linalg.norm(np.cross(e(1) - e(0), e(2) - e(0)), axis=1) > 1e-9
tri = tri[keep]
nv, ni = len(first), tri.size
assert nv < 65536
o_pos, o_nrm, o_idx, o_uv, o_uv2, o_tan = (m.attr(u)[0] for u in (0, 3, 2, 5, 261, 6))
vb = np.zeros((nv, m.stride), 'u1')
put = lambda off, a: vb.__setitem__((slice(None), slice(off, off + 4 * a.shape[1])), np.ascontiguousarray(a, '<f4').view('u1').reshape(nv, -1))
put(o_pos, pos[first]); put(o_nrm, nrm[first]); put(o_uv, uv[first]); put(o_tan, tan[first])
put(o_uv2, np.zeros((nv, 2)))
vb[:, o_idx] = d['part'][first]; vb[:, o_idx + 2] = flag[first]

lod = m.geoms[0][0]
hull = lod.mats[0]                                         # DICE's hull deck and barrel stay as they are
assert hull.maps[0].endswith('ustnk_m1a2_c.dds')
# DICE left the deck ahead of the turret open in first person; borrow it from their own
# third-person model (same texture), clipped to ahead of the turret ring
fv = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1)
bv = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1)
have = {tuple(sorted(map(tuple, np.round(fv[hull.vstart + np.array(m.indices[hull.istart + i:hull.istart + i + 3]), :3], 3).tolist()))) for i in range(0, hull.inum, 3)}
YCUT = 1.29
dv, db = [], []
src_m = next(k for k in m.geoms[1][0].mats if k.technique == hull.technique)
ix = np.array(m.indices[src_m.istart:src_m.istart + src_m.inum]).reshape(-1, 3) + src_m.vstart
for tr in ix:
    P = fv[tr, :3]
    if (bv[tr, 24] != 0).any() or fv[tr, 4].mean() < .3 or P[:, 1].min() < .35 or P[:, 2].max() <= YCUT or np.abs(P[:, 0]).max() > 1.95:
        continue
    if tuple(sorted(map(tuple, np.round(P, 3).tolist()))) in have:
        continue
    pts = [fv[q].astype(float) for q in tr]; outp = []
    for p_, q_ in zip(pts, pts[1:] + pts[:1]):
        if p_[2] >= YCUT: outp.append(p_)
        if (p_[2] >= YCUT) != (q_[2] >= YCUT): outp.append(p_ + (q_ - p_) * (YCUT - p_[2]) / (q_[2] - p_[2]))
    for k in range(1, len(outp) - 1):
        for p_ in (outp[0], outp[k], outp[k + 1]):
            dv.append(p_.astype('<f4')); db.append(bv[tr[0], 24:28])
print('deck patch', len(dv) // 3, 'tris')
# DICE's first-person barrel has no faces on its lower right, which their camera never saw but the gunner's seat does:
# mirror the matching faces across from the left, only where nothing is there already
hx = np.array(m.indices[hull.istart:hull.istart + hull.inum]).reshape(-1, 3) + hull.vstart
bar = [(np.array([fv[q] for q in tr]), np.array([bv[q, 24:28] for q in tr])) for tr in hx if (bv[tr, 24] == 5).all()]
# The barrel is a stack of rings. Find the open edges of DICE's shell, then bridge each open strip with textured quads.
T5 = np.array([v[:, :3] for v, _ in bar]).astype(float); add = []
assert m.attr(3)[0] == 12 and m.attr(6)[0] == 44 and m.attr(5)[0] == 28
from collections import Counter
kp = lambda p_: tuple(np.round(p_, 3).tolist())
E_ = Counter(); own = {}
for v, k in bar:
    for a_, b_ in ((0, 1), (1, 2), (2, 0)):
        A_, B_ = kp(v[a_, :3]), kp(v[b_, :3]); E_[(A_, B_)] += 1; own[(A_, B_)] = (v[a_], v[b_], k[a_])
open_ = [e_ for e_ in E_ if (e_[1], e_[0]) not in E_ and e_[0] != e_[1]]
ang = lambda p_: np.degrees(np.arctan2(p_[1], p_[0])) % 360
chain = {0: [], 1: []}                                     # 0: edge near 288 deg, 1: edge near 345 deg; each as (low z, high z)
for e_ in open_:
    if abs(e_[0][2] - e_[1][2]) > .0005 and all(270 <= ang(q) < 359 for q in e_):
        va_, vb_, k_ = own[e_]; lo, hi = (va_, vb_) if va_[2] < vb_[2] else (vb_, va_)
        chain[int(ang(lo) > 316)].append((lo, hi, k_))
for c_ in chain.values(): c_.sort(key=lambda o_: o_[0][2] + o_[1][2])
assert len(chain[0]) == len(chain[1]) and all(abs(x[q][2] - y[q][2]) < .012 for x, y in zip(*chain.values()) for q in (0, 1)), 'barrel edges do not pair'
allv = np.unique(np.round(T5.reshape(-1, 3), 3), axis=0)
def centre(z_):                                            # least-squares circle through the ring
    r_ = allv[np.abs(allv[:, 2] - z_) < .004]; A_ = np.c_[2 * r_[:, :2], np.ones(len(r_))]
    x_ = np.linalg.lstsq(A_, (r_[:, :2] ** 2).sum(1), rcond=None)[0]; return x_[:2], np.sqrt(x_[2] + (x_[:2] ** 2).sum())
def beside(v_, lo, hi):                                    # uv of v_ and of the next vertex round the ring, from DICE's own face on that edge
    best = None
    for w, _ in bar:
        if w[:, 2].min() < lo - .002 or w[:, 2].max() > hi + .002 or np.ptp(w[:, 2]) < .0005: continue
        me_ = [q for q in range(3) if np.abs(w[q, :3] - v_[:3]).max() < .002]
        for q in range(3):
            if me_ and q not in me_ and abs(w[q, 2] - v_[2]) < .003:
                d_ = np.hypot(*(w[q, :2] - v_[:2]))
                if d_ > .004 and (best is None or d_ < best[0]): best = (d_, w[me_[0]], w[q])
    return best
for (al, ah, ak), (bl, bh, bk) in zip(chain[0], chain[1]):
    mid = []
    for x, y in ((al, bl), (ah, bh)):
        c_, r_ = centre(x[2]); d_ = x[:2] - c_; g_ = y[:2] - c_; d_ = d_ / np.linalg.norm(d_) + g_ / np.linalg.norm(g_); d_ /= np.linalg.norm(d_)
        mid.append((np.array([*(c_ + d_ * (np.linalg.norm(x[:2] - c_) + np.linalg.norm(y[:2] - c_)) / 2), (x[2] + y[2]) / 2]), d_))
    for lo, hi, k_ in ((al, ah, ak), (bl, bh, bk)):
        q4 = []
        for v_, (mp, mn) in ((lo, mid[0]), (hi, mid[1])):
            nb = beside(v_, min(lo[2], hi[2]), max(lo[2], hi[2])); e0 = v_.copy(); e1 = v_.copy(); e1[:3] = mp; e1[3:6] = [mn[0], mn[1], 0]
            if nb: e0[7:11] = nb[1][7:11]; e1[7:11] = nb[2][7:11]
            else: print('no neighbour uv at z %.2f' % v_[2])
            q4.append((e0, e1))
        k2 = k_.copy(); k2[2] ^= 1; (a0, a1), (b0, b1) = q4
        for tr in ((a0, a1, b1), (a0, b1, b0)):
            w = np.array(tr); n = np.cross(w[1, :3] - w[0, :3], w[2, :3] - w[0, :3])
            if np.linalg.norm(n) < 1e-9: continue
            if n @ w[:, 3:6].mean(0) < 0: w = w[::-1].copy()
            add.append((w, [k2] * 3))
for v, k in add:
    for x, y in zip(v, k): dv.append(x.astype('<f4')); db.append(y)
print('barrel underside', len(add), 'tris')
n0 = len(dv)                                               # DICE's barrel stops at the mount: run its rear tube back to the shield
for v, k in bar + add:
    if v[:, 2].min() < -.36:
        for x, y in zip(v, k):
            w = x.copy(); w[2] = -.367 if w[2] > 0 else -.80; dv.append(w); db.append(y)
print('barrel run back', (len(dv) - n0) // 3, 'tris')
deck = np.array(dv, '<f4').view('u1').reshape(len(dv), -1).copy(); deck[:, 24:28] = np.array(db)            # pack only once everything is in
assert deck.shape == (len(dv), m.stride)
base = m.vnum; ibase = len(m.indices)
hv = bytes(m.verts[hull.vstart * m.stride:(hull.vstart + hull.vnum) * m.stride]); hi_ = m.indices[hull.istart:hull.istart + hull.inum]
k_ = np.array(hi_).reshape(-1, 3); hi_ = k_[~np.isin(bv[k_[:, 0] + hull.vstart, 24], (1, 4))].reshape(-1).tolist()   # DICE's two stray placeholder triangles; those parts have real ones now
m.verts += hv + deck.tobytes(); m.indices += hi_ + list(range(hull.vnum, hull.vnum + len(dv)))
assert len(m.verts) == (base + hull.vnum + len(dv)) * m.stride
hull.vstart, hull.istart, hull.vnum, hull.inum = base, ibase, hull.vnum + len(dv), len(hi_) + len(dv)
t = b.Material()
t.fx, t.technique = 'BundledMesh.fx', 'Cockpit'            # same technique and maps as DICE's Cobra cockpit
t.maps = [TEX, 'Common\\Textures\\SpecularLUT_pow36.dds']
t.u4, t.u5 = hull.u4, hull.u5
t.vstart, t.vnum, t.istart, t.inum = m.vnum, nv, len(m.indices), ni
m.verts += vb.tobytes(); m.indices += tri.reshape(-1).tolist()
# DICE's own viewport (their mesh and texture), bent round the sight drum so it rides with the gun: the eyepiece you lean into
dp = next(k for k in m.geoms[0][0].mats if k.technique == 'CockpitNoHemiLight'); w = m.verts[dp.vstart * m.stride:(dp.vstart + dp.vnum) * m.stride]
vp = np.frombuffer(bytes(w), '<f4').reshape(dp.vnum, -1).copy(); X, Y, Z = (vp[:, 0] - .1249) / .195, (vp[:, 1] + .39) / .071, vp[:, 2]
def fit(v, inner, outer, edge):                            # keep DICE's opening shape, squeeze only their wide surround into our frame
    a_ = np.abs(v); return np.sign(v) * np.where(a_ <= 1.01, a_ * inner, inner + (a_ - 1) / (edge - 1) * (outer - inner))
x_ = fit(X, .216, .258, .2752 / .195); y_ = fit(Y, .096, .143, .1783 / .071); r_ = .404 + (Z + .4402) * 1.0; a_ = y_ / .42
vp[:, 0], vp[:, 1], vp[:, 2] = x_, np.sin(a_) * r_, np.cos(a_) * r_
port = b.Material(); port.fx, port.technique, port.maps, port.u4, port.u5 = dp.fx, dp.technique, list(dp.maps), dp.u4, dp.u5
port.vstart, port.vnum, port.istart, port.inum = m.vnum + 0, dp.vnum, len(m.indices), dp.inum
pi_ = m.indices[dp.istart:dp.istart + dp.inum]; m.verts += vp.astype('<f4').tobytes(); m.indices += pi_
print('viewport', dp.inum // 3, 'tris, part', set(np.frombuffer(bytes(w), 'u1').reshape(dp.vnum, -1)[:, o_idx].tolist()))
lod.mats = [hull, t, port]                                       # drops the three floating-sight materials
lo, hi = pos[first].min(0), pos[first].max(0)
lod.bmin = tuple(float(x) for x in np.minimum(lod.bmin, lo)); lod.bmax = tuple(float(x) for x in np.maximum(lod.bmax, hi))
out = 'build/mod/vehicles/land/ustnk_m1a2/'
os.makedirs(out + 'meshes', exist_ok=True); os.makedirs(out + 'textures', exist_ok=True)
data = m.dump(); open(out + 'meshes/ustnk_m1a2.bundledmesh', 'wb').write(data)

# ---- verify by reading the file back
v = b.BundledMesh.load(out + 'meshes/ustnk_m1a2.bundledmesh'); s = b.BundledMesh.load(MESH)
assert v.dump() == data
assert v.verts[:len(s.verts)] == s.verts and v.indices[:len(s.indices)] == s.indices
for g in (1, 2):                                           # third person and wreck untouched
    for x, y in zip(v.geoms[g], s.geoms[g]):
        assert [vars(k) for k in x.mats] == [vars(k) for k in y.mats] and (x.bmin, x.bmax, x.nodenum) == (y.bmin, y.bmax, y.nodenum)
for g in v.geoms:
    for l in g:
        for k in l.mats:
            assert max(v.indices[k.istart:k.istart + k.inum]) < k.vnum and k.vstart + k.vnum <= v.vnum
a = np.frombuffer(bytes(v.verts), '<f4').reshape(v.vnum, -1)[t.vstart:]
P, N = a[:, :3], a[:, 3:6]; I = np.array(v.indices[t.istart:t.istart + t.inum]).reshape(-1, 3)
fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
ok = ((fn * N[I[:, 0]]).sum(1) > 0).mean()
print('interior: %d verts, %d tris; winding agrees with normals %.4f (stock 0.99); parts %s < nodes %d' % (nv, ni // 3, ok, sorted(set(vb[:, o_idx])), lod.nodenum))
assert ok > .98 and vb[:, o_idx].max() < lod.nodenum

# ---- con / tweak: move the camera to the gunner's eye, light the cockpit
T = lambda v: V3(v)
def V3(v): return [v[0], v[2], v[1]]
src = 'stock/vehicles/land/ustnk_m1a2/'
con = open(src + 'ustnk_m1a2.con', newline='').read(); twk = open(src + 'ustnk_m1a2.tweak', newline='').read()
def sub(text, a, c, n=1):
    assert text.count(a) == n, (text.count(a), a); return text.replace(a, c)
con = sub(con, '-1.1422/1.1775/1.7950', f3(V3(model.EYE - model.TURRET)))
twk = sub(twk, 'ObjectTemplate.addTemplate ustnk_m1a2_Driver_Camera' + ('\r\n' if '\r\n' in twk else '\n') + 'ObjectTemplate.setPosition 0.12394/-0.38725/-0.55044',
          'ObjectTemplate.addTemplate ustnk_m1a2_Driver_Camera' + ('\r\n' if '\r\n' in twk else '\n') + 'ObjectTemplate.setPosition ' + f3(V3(model.CAM_BACK)))
twk = sub(twk, 'ObjectTemplate.hasRelativeOffset 1', 'ObjectTemplate.hasRelativeOffset 0')
twk = sub(twk, 'ObjectTemplate.relativePositionOffset 0.120352/-0.345475/0.185613', 'ObjectTemplate.relativePositionOffset 0/0/0')
twk = sub(twk, 'ObjectTemplate.relativePositionOffset -0.869999/1.82443/1.80276', 'ObjectTemplate.relativePositionOffset 0/0/0')
i = twk.index('ObjectTemplate.create Camera ustnk_m1a2_Driver_Camera'); j = twk.index('ObjectTemplate.activeSafe Sound S_ustnk_m1a2_Driver_Camera_RotationRpm')
cam = twk[i:j]
cam = sub(cam, 'setPivotPosition -0.2/-0.2/-0.3', 'setPivotPosition 0/-0.15/-0.1')
cam = sub(cam, 'insideStaticSunDirection -0.25/-0.5/2', 'insideStaticSunDirection 0/-1/0')
cam = sub(cam, 'insideStaticSunColor 0/0/0', 'insideStaticSunColor 0.25/0.25/0.24')
cam = sub(cam, 'insideStaticSunAmbientColor 0/0/0', 'insideStaticSunAmbientColor 0.88/0.88/0.88')
twk = twk[:i] + cam + twk[j:]
open(out + 'ustnk_m1a2.con', 'w', newline='').write(con); open(out + 'ustnk_m1a2.tweak', 'w', newline='').write(twk)
open(out + 'textures/m1a2_interior_c.dds', 'wb').write(open('textures/m1a2_interior_c.dds', 'rb').read())

# ---- archives
def pack(name, files):
    with zipfile.ZipFile('build/' + name, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc in files:
            z.write('build/mod/' + arc, arc)
    print(name, os.path.getsize('build/' + name))
R = 'vehicles/land/ustnk_m1a2/'
pack('AbramsInterior_client.zip', [R + 'ustnk_m1a2.con', R + 'ustnk_m1a2.tweak', R + 'meshes/ustnk_m1a2.bundledmesh', R + 'textures/m1a2_interior_c.dds'])
pack('AbramsInterior_server.zip', [R + 'ustnk_m1a2.con', R + 'ustnk_m1a2.tweak'])
