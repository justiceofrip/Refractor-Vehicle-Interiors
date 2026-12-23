"""DICE's own outside geometry left inside our rooms: rays from every seat that hit a non-interior, non-sight triangle before our walls, not looking out of the sight.
blender -b --factory-startup -P intrude.py -- MESH VEH"""
import sys, os; sys.argv_ = list(sys.argv); exec(open('G:/BF2AbramsInterior/fleet/tools/leak.py').read().split("eyes = {}")[0])
B_ = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); io = m.attr(2)[0]
mine = lambda t: 'interior' in t.maps[0] or 'blur_cockpit' in t.maps[0] or 'hud_c' in t.maps[0] or 'cockpit_c' in t.maps[0]
OUT = tris(m, 0, lambda t: not mine(t), O); OT = tree(OUT); own = []
for t in m.geoms[0][0].mats:
    if mine(t): continue
    I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3) + t.vstart; q = B_[I[:, 0], io]
    for k in set(q.tolist()): pass
    own += q.tolist()
eyes = {} if M.SPR is None else {'gunner': M.EYE + M.CAM_BACK}
for i, e in enumerate(getattr(M, 'EYES', [])): eyes['seat %d' % (i + 1)] = e
for n, v in M.VIEWS.items(): eyes.setdefault(n, v[0])
N = 12000; k = np.arange(N) + .5; ph = np.arccos(1 - 2 * k / N); th = math.pi * (1 + 5 ** .5) * k; DD = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]; hit = {}
def window(e, d):
    if M.SPR is None: return False
    q = kit.V(*e) - M.EYE; b_ = q[1:] @ d[1:]; A_ = d[1:] @ d[1:]; r = b_ * b_ - A_ * (q[1:] @ q[1:] - M.s.RS ** 2)
    if r <= 0: return False
    t = (-b_ + math.sqrt(r)) / A_; p = q + d * t; a = math.degrees(math.atan2(p[2], p[1])); return t > 0 and abs(p[0]) < M.s.ax + .03 and -M.DOWN - M.s.av - 2.5 < a < M.UP + M.s.av + 2.5
def near(T, o, d):
    x = Vector(o); D = 0.; d = Vector(d)
    for _ in range(64):
        h, n, i, L = T.ray_cast(x, d)
        if h is None: return 1e9, None
        D += L
        if n.dot(d) < 0: return D, i
        x = h + d * 1e-4; D += 1e-4
    return 1e9, None
for nm, e in eyes.items():
    c = 0
    for d in DD:
        if window(e, d) or any((lambda w, t: t > 0 and np.linalg.norm(w - d * t) < r_)(np.array(c_) - e, (np.array(c_) - e) @ d) for _, c_, r_ in kit.OPEN): continue
        a, i = near(OT, e, d)
        if i is None: continue
        b, _ = near(IN, e, d)
        if b < 1e8 and a < b - 1e-3: c += 1; hit.setdefault(i, []).append(nm)
    print('INTRUDE %-13s %d of %d' % (nm, c, N))
P = {}
for i, n in hit.items(): P.setdefault(own[i], []).append((i, len(n)))
for p, L in sorted(P.items()):
    X = OUT[[i for i, _ in L]].reshape(-1, 3); print('INTRUDE   part %d: %d triangles, %d rays, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (p, len(L), sum(n for _, n in L), *[f(X[:, a]) for a in range(3) for f in (np.min, np.max)]))
    for i, n in sorted(L, key=lambda q: -q[1])[:6]: print('INTRUDE      x%-4d %s %s' % (n, OUT[i].round(2).tolist(), sorted(set(hit[i]))))

# what the crew can see outside, at every turret angle and gun elevation: those triangles stay
keep_ = set(); own = np.array(own); HT = OUT[own == M.HULLP]; hi_ = np.nonzero(own == M.HULLP)[0]; HTr = tree(HT) if len(HT) else None
if M.SPR is not None:
    e = kit.V(*(M.EYE + M.CAM_BACK)); W_ = [d for d in DD if window(e, d)]; c0 = np.array(M.RC[:2])
    for d in W_:
        a, i = near(OT, e + d * .45, d)
        if i is not None: keep_.add(i)
    for g in np.radians(np.arange(0, 360, 15)):
        Q = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]); o = Q @ np.array([e[0] - c0[0], e[1] - c0[1], 0]) + [c0[0], c0[1], e[2]]
        for d in W_:
            a, i = near(HTr, o + Q @ d * .45, Q @ d) if HTr else (0, None)
            if i is not None: keep_.add(int(hi_[i]))
import json; f_ = 'fleet/veh/%s/build/intrude.json' % veh; old = json.load(open(f_)) if os.path.exists(f_) else []; new = [[int(own[i])] + OUT[i].mean(0).round(3).tolist() for i in hit if i not in keep_]
print('INTRUDE outside view keeps %d, to drop %d, also seen from the sight %d' % (len(keep_), len(new), len(hit) - len(new))); [old.append(n) for n in new if n not in old]; json.dump(old, open(f_, 'w'))
