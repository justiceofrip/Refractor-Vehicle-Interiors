"""Give a finished tank its gun-camera screen. screen_mesh.py VEH [check]   The pristine mesh is kept in screen/before and always the starting point."""
import sys, os, glob, shutil, numpy as np
R = 'G:/BF2AbramsInterior/'; sys.path[:0] = [R + 'fleet/tools', R + 'tools']; import bf2mesh as b, rig
DZ = ('bf3_abrams', 'bf3_t90', 'bf4_ztz99', 'ff_l2a6m')
PART = dict(ustnk_m1a2=3, xpak_m1a2=3, aav_tunguska=9, aav_type95=10, apc_btr90=6, apc_wz551=5, rutnk_t90=4, tnk_type98=2, usaav_m6=7, usapc_lav25=6, xpak_bmp3=3, bf3_abrams=7, bf3_t90=25, bf4_ztz99=5, ff_l2a6m=4)
LANG = dict.fromkeys(PART, 'us'); LANG.update(dict.fromkeys(('aav_tunguska', 'apc_btr90', 'rutnk_t90', 'xpak_bmp3', 'bf3_t90'), 'ru')); LANG.update(dict.fromkeys(('aav_type95', 'apc_wz551', 'tnk_type98', 'bf4_ztz99'), 'cn'))
def folder(v):
    if v in DZ: return R + 'dzb2/mod/' + v
    if v == 'ustnk_m1a2': return R + 'build/mod/vehicles/land/ustnk_m1a2'
    return [d for d in glob.glob(R + 'fleet/veh/%s/mod/**/' % v, recursive=True) if os.path.isdir(d + 'meshes')][0].replace('\\', '/').rstrip('/')
def meshfile(v): return [p.replace('\\', '/') for p in glob.glob(folder(v) + '/meshes/*.bundledmesh') if 'dingbu' not in p.lower()][0]
# ---- shape, in the sight part's own axes (x right, y up, z forward); the eye sits at 0, .015, -.125
X, Y, IX, IY = .268, .138, .2235, .107; Z, ZG, ZB = .3495, .3535, .3610; KY, KZ = -.186, .331
Q = []                                                     # (4 corners seen from the eye: lower left, lower right, upper right, upper left; 4 uv)
px = lambda x, y: (x / 1024, (y + 512) / 1024)
def face(c, uv): Q.append((np.array(c, float), uv))
ux = lambda x: (x + X) / (2 * X) * 1024; uy = lambda y: (Y - y) / (2 * Y) * 400
def panel(x0, x1, y0, y1): face([(x0, y0, Z), (x1, y0, Z), (x1, y1, Z), (x0, y1, Z)], [px(ux(x0), uy(y0)), px(ux(x1), uy(y0)), px(ux(x1), uy(y1)), px(ux(x0), uy(y1))])
panel(-X, X, IY, Y); panel(-X, X, -Y, -IY); panel(-X, -IX, -IY, IY); panel(IX, X, -IY, IY)
dark = [px(445, 180), px(515, 180), px(515, 150), px(445, 150)]
for a, c in (((-IX, -IY), (IX, -IY)), ((IX, -IY), (IX, IY)), ((IX, IY), (-IX, IY)), ((-IX, IY), (-IX, -IY))): face([(*a, Z), (*c, Z), (*c, ZG + .001), (*a, ZG + .001)], dark)          # step down to the glass
for a, c in (((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))): face([(*a, ZB), (*c, ZB), (*c, Z), (*a, Z)][::-1], dark)      # outside edge
L, H_ = np.array([0, -Y, Z]), np.array([0, KY, KZ]); d = H_ - L; ln = np.linalg.norm(d); n = np.array([0, -d[2], d[1]]) / ln; n = n if n[2] < 0 else -n      # key strip, tipped up at the eyes
face([(-X, KY, KZ), (X, KY, KZ), (X, -Y, Z), (-X, -Y, Z)], [px(0, 496), px(1024, 496), px(1024, 400), px(0, 400)])
face([(-X, KY, KZ + .007), (X, KY, KZ + .007), (X, KY, KZ), (-X, KY, KZ)][::-1], dark)
for s in (-1, 1): t = [(s * X, KY, KZ), (s * X, KY, KZ + .007), (s * X, -Y, ZB), (s * X, -Y, Z)]; face(t if s > 0 else t[::-1], dark)
for i in range(8):                                         # keys
    x = (148 + i * 104) / 1024 * 2 * X - X; lit = i in (3, 5, 7); o = 320 if lit else 200; at = lambda dx, f, h: L + [x + dx, 0, 0] + d * f + n * h
    lo, hi, w, h = 64 / 96, 12 / 96, .0145, .0065; k = [at(-w, lo, h), at(w, lo, h), at(w, hi, h), at(-w, hi, h)]; g = [at(-w - .001, lo + .02, 0), at(w + .001, lo + .02, 0), at(w + .001, hi - .02, 0), at(-w - .001, hi - .02, 0)]
    face(k, [px(o, 208), px(o + 80, 208), px(o + 80, 128), px(o, 128)])
    for j in range(4): face([g[j], g[(j + 1) % 4], k[(j + 1) % 4], k[j]], dark)
for s in (-1, 1):                                          # knobs on the side rails
    for yy in (.062, 0, -.062):
        c = np.array([s * (X + IX) / 2, yy, Z]); r = .0105; A = [(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
        for j in range(8):
            p, q = A[j], A[(j + 1) % 8]; P = lambda t, rr, h: c + [t[0] * rr, t[1] * rr, -h]; face([P(p, r, 0), P(q, r, 0), P(q, r * .86, .012), P(p, r * .86, .012)], dark)
        for j in (0, 2, 4): P = lambda t: (c + [A[t % 8][0] * r * .86, A[t % 8][1] * r * .86, -.012]); face([P(0), P(j + 1), P(j + 2), P(j + 3 if j < 4 else 0)] if j else [P(0), P(1), P(2), P(3)], [px(225, 190), px(255, 190), px(255, 150), px(225, 150)]) if j in (0, 4) else face([P(0), P(3), P(4), P(4)], [px(225, 190), px(255, 190), px(255, 150), px(255, 150)])
# ---- the picture's lines and marks, all solid: a blended pane sat here up to 0.3.2 and dropped out in game
def bar(x0, x1, y0, y1, uv, z): face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [px(uv[0], uv[3] - 512), px(uv[2], uv[3] - 512), px(uv[2], uv[1] - 512), px(uv[0], uv[1] - 512)])
MARKS = os.environ.get('MARKS')      # scan lines, marks and labels: off, the player asked for a clean view with just the monitor
LINE, GREEN, BLACK = (20, 20, 80, 80), (140, 20, 200, 80), (260, 20, 320, 80); N = 40
for i in range(N if MARKS else 0):
    y = (i + .5) / N * 2 * IY - IY; h = .00030 + .00045 * max(0, (abs(y) / IY - .55) / .45) ** 1.5; bar(-IX, IX, y - h, y + h, LINE, ZG)
for s in (-1, 1):                                          # the tube's rounded corners and dark rim
    bar(-IX, IX, *sorted((s * IY, s * (IY - .004))), BLACK, ZG - .0005); bar(*sorted((s * IX, s * (IX - .004))), -IY, IY, BLACK, ZG - .0005)
    for t in (-1, 1):
        r = .026; c = np.array([s * (IX - .003 - r), t * (IY - .003 - r)]); A = [c + r * np.array([s * np.cos(a), t * np.sin(a)]) for a in np.linspace(0, np.pi / 2, 7)]; C = np.array([s * IX, t * IY])
        for p, q in zip(A, A[1:]): o = [(*C, ZG - .0005), (*p, ZG - .0005), (*q, ZG - .0005)]; o = o if s * t < 0 else o[::-1]; m_ = [px(290, 50 - 512), px(300, 50 - 512), px(300, 40 - 512)]; face(o + [o[-1]], m_ + [m_[-1]])
def mark(x0, x1, y0, y1): bar(x0 - .0006, x1 + .0006, y0 - .0006, y1 + .0006, BLACK, ZG - .0008); bar(x0, x1, y0, y1, GREEN, ZG - .0016)
if MARKS:
    MX, MY, w_ = .1908, .0820, .0013
    for s in (-1, 1):
        for t in (-1, 1): mark(*sorted((s * MX, s * (MX - .024))), *sorted((t * MY, t * (MY - w_)))); mark(*sorted((s * MX, s * (MX - w_))), *sorted((t * MY, t * (MY - .017))))
    for i in range(-4, 5): y = i * .0128; mark(MX - (.0127 if i % 4 == 0 else .0065), MX, y - .0006, y + .0006)
    for i, (x, y) in enumerate(((-.164, .0722), (-.164, -.0722), (.164, -.0722))): bar(x - .022, x + .022, y - .0044, y + .0044, (0, 200 + 80 * i, 320, 264 + 80 * i), ZG - .0012)
NB = len(Q)
EYE = np.array([0, .015, -.125])
def tris(q):
    P = q[0]; return [(0, 1, 2), (0, 2, 3)] if np.linalg.norm(P[2] - P[3]) > 1e-9 else [(0, 1, 2)]
BACK = dict(bf3_abrams=(3, 1.285), bf3_t90=(3, .825))      # gun part, where the add-on ends. The cockpit gun stops short of the turret wall, and leaning in VR showed its flat end: a separate piece carries it back to the wall's own edge.
# The gun itself must stay byte for byte: 0.3.5 stretched its end back instead, and the game then drew none of the stretched triangles (open tube from the seat). The add-on has the cabin's material type, which the game draws this close.
def back(v, m, io, no, t0):
    rig.OVERRIDE[v] = folder(v); g, to = BACK[v]; O = rig.parts(v)[g]; assert np.allclose(O[1], np.eye(3), atol=1e-3); raw = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1).copy(); F = raw.view('<f4'); n_ = no // 4; V, ix, src = [], [], None; to -= O[0][2]
    lod = m.geoms[0][0]; z = min(F[i, 2].min() for t in lod.mats if 'ockpit' not in t.technique for i in [np.unique(np.array(m.indices[t.istart:t.istart + t.inum], int) + t.vstart)] for i in [i[raw[i, io] == g]] if len(i))
    def add(r, x, n): r = r.copy(); f = r.view('<f4'); f[:3] = x; f[n_:n_ + 3] = n; V.append(r); return len(V) - 1
    def face(a, b_, c, n): X = [V[k].view('<f4')[:3] for k in (a, b_, c)]; ix.extend((a, b_, c) if np.cross(X[1] - X[0], X[2] - X[0]) @ n > 0 else (a, c, b_))
    for t in list(lod.mats):
        if 'ockpit' in t.technique or t.alphamode == 1: continue
        for tri in np.array(m.indices[t.istart:t.istart + t.inum], int).reshape(-1, 3) + t.vstart:
            if raw[tri[0], io] != g or (F[tri, 2] > z + .002).any(): continue
            rim = [i for i in tri if np.hypot(*F[i, :2]) > .02]; mid = [i for i in tri if i not in rim]; assert len(rim) == 2 and len(mid) == 1, 'not the end cap'; src = t; q = []
            for i in rim:
                e = np.array([F[i, 0], F[i, 1], 0]) / np.hypot(*F[i, :2]); x = F[i, :3] + e * .001; q += [add(raw[i], (x[0], x[1], z + .02), e), add(raw[i], (x[0], x[1], to), e)]
            e = V[q[0]].view('<f4')[n_:n_ + 3].copy(); face(q[0], q[1], q[2], e); face(q[2], q[1], q[3], e); d = np.array((0, 0, -1.)); c = [add(V[k], V[k].view('<f4')[:3].copy(), d) for k in (q[1], q[3])] + [add(raw[mid[0]], (F[mid[0], 0], F[mid[0], 1], to), d)]; face(*c, d)
    x = b.Material(); x.__dict__.update(vars(t0)); x.technique = 'Cockpit'; x.alphamode = 0; x.maps = [src.maps[0], t0.maps[-1]]; x.vstart, x.vnum, x.istart, x.inum = m.vnum, len(V), len(m.indices), len(ix); m.verts += np.array(V, 'u1').tobytes(); m.indices += ix; lod.mats.append(x)
    print('  gun add-on from z %.3f to %.3f, %d tris' % (z + O[0][2], to + O[0][2], len(ix) // 3))
DECK = dict(ff_l2a6m=1.62)                                # hull top the cockpit model lost: put back outside this distance from the turret's turning centre, so it never cuts into the crew space
def deck(v, m, io, no):
    rig.OVERRIDE[v] = folder(v); c = rig.parts(v)[1][0]; r_ = DECK[v]; n = m.vnum; raw = np.frombuffer(bytes(m.verts), 'u1').reshape(n, -1).copy(); F = raw.view('<f4'); a_ = np.arange(32) * 2 * np.pi / 32; D = np.c_[np.sin(a_), np.cos(a_)]
    key = lambda f: tuple(sorted(tuple(np.round(p, 3) + 0.) for p in f)); have = set(); out = 0; tech = {}
    def rows(t): return np.array(m.indices[t.istart:t.istart + t.inum], int).reshape(-1, 3) + t.vstart
    for t in m.geoms[0][0].mats:
        if t.alphamode == 1: continue
        if 'ockpit' not in t.technique: tech.setdefault(t.maps[0].lower(), t)
        I = rows(t); I = I[raw[I[:, 0], io] == 0]; have |= {key(f) for f in F[I, :3]}
    def lerp(p, q, k): x = p.copy() ; f, g = p.view('<f4'), q.view('<f4'); y = f + (g - f) * k; blend = x[io:io + 4].copy(); x[:] = y.astype('<f4').view('u1'); x[io:io + 4] = blend; return x
    def split(poly, d):                                     # -> (part beyond the side, part inside it)
        s = [float((q[:12].copy().view('<f4')[[0, 2]] - c[[0, 2]]) @ d) - r_ for q in poly]; o, i = [], []
        for j, q in enumerate(poly):
            k = (j + 1) % len(poly); (o if s[j] >= 0 else i).append(q)
            if (s[j] >= 0) != (s[k] >= 0): x = lerp(q, poly[k], s[j] / (s[j] - s[k])); o.append(x); i.append(x)
        return o, i
    for t in list(m.geoms[1][0].mats):
        if t.alphamode == 1: continue
        I = rows(t); I = I[raw[I[:, 0], io] == 0]; V, ix = [], []
        for tri in I:
            f = F[tri, :3]
            if f[:, 1].min() < .3 or F[tri, no // 4 + 1].mean() < .3 or key(f) in have: continue
            have.add(key(f)); poly = [raw[i].copy() for i in tri]
            for d in D:
                o, poly = split(poly, d)
                if len(o) > 2: j = len(V); V += o; ix += [j + e for h in range(1, len(o) - 1) for e in (0, h, h + 1)]
                if len(poly) < 3: break
        if not V: continue
        q = tech.get(t.maps[0].lower()); x = b.Material(); x.__dict__.update(vars(q or t)); x.maps = list((q or t).maps); x.vstart, x.vnum, x.istart, x.inum = m.vnum, len(V), len(m.indices), len(ix)
        m.verts += np.array(V, 'u1').tobytes(); m.indices += ix; m.geoms[0][0].mats.append(x); out += len(ix) // 3; print('  deck: %d pieces, %s, %s, own cockpit material %s' % (len(ix) // 3, t.maps[0].split('/')[-1], x.technique, bool(q)))
def build(v):
    f = meshfile(v); keep = R + 'screen/before/%s.bundledmesh' % v; os.makedirs(R + 'screen/before', exist_ok=True)
    if not os.path.exists(keep):
        assert b'crew_screen' not in open(f, 'rb').read(); shutil.copy2(f, keep)
    m = b.BundledMesh.load(keep); lod = m.geoms[0][0]; k = PART[v]; io = m.attr(2)[0]; no, uo, to = m.attr(3)[0], m.attr(5)[0], m.attr(6)[0]
    if v in DECK and not os.environ.get('NODECK'): deck(v, m, io, no)
    raw = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); fr = [t for t in lod.mats if t.technique == 'CockpitNoHemiLight' and set(raw[t.vstart:t.vstart + t.vnum, io]) == {k}]; assert fr, 'no sight frame on part %d' % k; t0 = fr[0]
    if v in BACK: back(v, m, io, no, t0)
    # which way round are front faces stored? take it from the frame itself: normals against winding
    F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); I = np.array(m.indices[t0.istart:t0.istart + t0.inum]).reshape(-1, 3) + t0.vstart; g = np.cross(F[I[:, 1], :3] - F[I[:, 0], :3], F[I[:, 2], :3] - F[I[:, 0], :3]); s = np.sign((g * F[I[:, 0], no // 4:no // 4 + 3]).sum(1)); sgn = 1 if (s > 0).mean() > .5 else -1; agree = max((s > 0).mean(), (s < 0).mean())
    tex = 'objects/vehicles/common/textures/crew_screen_%s_c.dds' % LANG[v]
    for qs, tech, a in ((Q, 'CockpitNoHemiLight', 0),):
        V, ix = [], []
        for q in qs:
            P, uv = q; nn = np.cross(P[1] - P[0], P[2] - P[0]); nn /= np.linalg.norm(nn); nn = -nn      # corners run counter-clockwise for the eye, z points away: flip
            r0 = raw[t0.vstart].copy(); j = len(V)
            for p, w in zip(P, uv): r = r0.copy(); r[0:12] = np.array(p, '<f4').view('u1'); r[no:no + 12] = np.array(nn, '<f4').view('u1'); r[uo:uo + 8] = np.array(w, '<f4').view('u1'); r[to:to + 12] = np.array((1, 0, 0), '<f4').view('u1'); V.append(r)
            for tr in tris(q):
                g = np.cross(P[tr[1]] - P[tr[0]], P[tr[2]] - P[tr[0]]); tr = tr if (g @ nn > 0) == (sgn > 0) else tr[::-1]; ix += [j + c for c in tr]
        t = b.Material(); t.fx, t.technique, t.alphamode, t.u4, t.u5, t.maps = t0.fx, tech, a, t0.u4, t0.u5, [tex, t0.maps[-1]]
        t.vstart, t.vnum, t.istart, t.inum = m.vnum, len(V), len(m.indices), len(ix); t.bmin, t.bmax = t0.bmin, t0.bmax; m.verts += np.array(V, 'u1').tobytes(); m.indices += ix; lod.mats.append(t)
    tf = R + 'screen/before/%s.trim.npy' % v                 # cabin backs seen only in the picture (trim.py): folded to nothing
    if os.path.exists(tf) and not os.environ.get('NOTRIM'):
        for i in np.load(tf).tolist(): m.indices[i + 1] = m.indices[i + 2] = m.indices[i]
    cf = R + 'screen/before/%s.chips.npy' % v                # leftover outside plates floating in the picture (leochips.py)
    if os.path.exists(cf):
        for i in np.load(cf).tolist(): m.indices[i + 1] = m.indices[i + 2] = m.indices[i]
    lod.mats = [t for t in lod.mats if t not in fr]        # DICE's periscope frame goes: its cut-out showed through the glass
    open(f, 'wb').write(m.dump()); assert b.BundledMesh.load(f).dump() == open(f, 'rb').read(); print('%-12s part %2d  winding %+d (%.0f%%)  %d tris  %s' % (v, k, sgn, agree * 100, lod.mats[-1].inum // 3, LANG[v]))
if __name__ == '__main__':
    P = np.concatenate([q[0] for q in Q]); print('widest turn radius %.4f (drum .400)' % np.hypot(P[:, 1], P[:, 2]).max())
    for v in (sys.argv[1:] or DZ): build(v)      # only DZB2's tanks have the screen; the normal game keeps DICE's viewport
