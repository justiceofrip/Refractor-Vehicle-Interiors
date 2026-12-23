"""Sealed pilot's capsule for the EU L-5 Riesig. ROOT space (the hips), so it stays still around a view pinned to the walker.
The pilot never looks out: he looks at camera screens, held in the tube frame DICE drew round the walker's nose-camera view.
x right, y forward, z up. DICE's Titan console, gunner's desk, seat and door art are fitted at close to their own scale."""
from geo import *  # noqa
import geo
import props
polys = geo.polys
EYE = V(0, 0, 1.25)
FL, SILL, HEAD, TOP = -.02, .70, 1.52, 1.86
mir = lambda L: L + [(-x, y) for x, y in L[::-1]]
halfF = [(.50, .90), (.86, .35), (.88, -.30), (.88, -.60), (.54, -.90)]
half = [(.56, .775), (.86, .12), (.90, -.30), (.90, -.60), (.55, -.90)]
halfT = [(.50, .86), (.785, .23775), (.80, -.30), (.80, -.60), (.44, -.90)]
halfU = [(.30, .55), (.50, .20), (.50, -.30), (.50, -.52), (.26, -.72)]
ring = lambda L, z: [V(x, y, z) for x, y in mir(L)]                     # clockwise from front right, seen from above
F_, S_, H_, U_ = ring(halfF, FL), ring(half, SILL), ring(halfT, HEAD), ring(halfU, TOP)
N = len(S_)                                                             # 0 front right .. 4 rear right, 5 rear left .. 9 front left
SCREENS = [9, 0, 8]                                                     # bulkhead i runs from corner i to i+1: 9 ahead, 0 right, 8 left
up = V(0, 0, 1)
unit_ = lambda v: v / np.linalg.norm(v)


def quad(a, b, c, d, mat, uv=None):
    """a-b along the bottom, c-d back along the top; turned to face the pilot."""
    q = [a, b, c, d]; n = np.cross(b - a, d - a)
    if n @ (V(0, 0, 1.0) - (a + b + c + d) / 4) < 0: q = q[::-1]; uv = uv[::-1] if uv else None
    poly(q, mat, uv)


def beam(a, b, w, d, mat, out, ch=.012, shift=0.):
    """Box beam a->b; w across, d deep along `out`, its inner face `shift` inside the line."""
    a, b = V(*a), V(*b); z = unit_(b - a); y = unit_(out - z * (out @ z)); x = np.cross(y, z); R = np.stack([x, y, z], 1)
    L = np.linalg.norm(b - a); c = (a + b) / 2 + y * (d / 2 - shift)
    h = [(-w / 2 + ch, -d / 2), (w / 2 - ch, -d / 2), (w / 2, -d / 2 + ch), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2 + ch)]
    P = [[c + R @ V(p, q, e * L / 2) for p, q in h] for e in (-1, 1)]
    for i in range(6):
        j = (i + 1) % 6; poly([P[0][i], P[0][j], P[1][j], P[1][i]], mat)
    poly(P[0][::-1], mat); poly(P[1], mat)


def art(a, b, c, d, name):
    """Art on the quad a (lower left as seen), b lower right, c upper right, d upper left."""
    a, b, c, d = (V(*q) for q in (a, b, c, d))
    if np.cross(b - a, d - a) @ (V(0, .05, 1.0) - (a + b + c + d) / 4) < 0: a, b, c, d = b, a, d, c   # always readable from the seat
    x0, y0, x1, y1 = ART[name]; poly([a, b, c, d], 'art', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def clip(q, uv, planes):
    for n, o in planes:                                                 # keep the side where (p-o).n >= 0
        r, s = [], []
        for i in range(len(q)):
            a, b, ua, ub = q[i], q[(i + 1) % len(q)], uv[i], uv[(i + 1) % len(q)]; da, db = (a - o) @ n, (b - o) @ n
            if da >= 0: r.append(a); s.append(ua)
            if (da >= 0) != (db >= 0): t = da / (da - db); r.append(a + (b - a) * t); s.append(ua + (ub - ua) * t)
        q, uv = r, s
        if len(q) < 3: return None, None
    return q, uv


def dice(piece, sheet, scale, R, t, keep=lambda c: True, planes=(), mirror=False):
    x0, y0, x1, y1 = ART[sheet]; n = 0
    for tri, uv in zip(*piece):
        if not keep(tri.mean(0)): continue
        q = [p * scale for p in tri]; u = [w % 1.0 if (w > 1).any() or (w < 0).any() else w for w in uv]
        if mirror: q = [p * V(-1, 1, 1) for p in q][::-1]; u = u[::-1]
        q = [R @ p + t for p in q]; q, u = clip(q, u, planes)
        if q is None: continue
        if np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) < 1e-7: continue
        poly(q, 'art', [(x0 + w[0] * (x1 - x0), y1 - w[1] * (y1 - y0)) for w in u]); n += 1
    return n


def monitor(c, w, h, name, yaw=None, pitch=None, mat='paintd'):
    """Eight-sided housing like DICE's Titan monitors, dark glass set back behind a lip, turned to the pilot."""
    c = V(*c); d = EYE - c
    if yaw is None: yaw = math.degrees(math.atan2(d[0], -d[1]))
    if pitch is None: pitch = -math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    R = face(yaw, pitch); k = .030; b = .022; P = lambda x, y, z: c + R @ V(x, y, z)
    oct_ = lambda W, H, K, y: [P(*p) for p in ((-W + K, y, -H), (W - K, y, -H), (W, y, -H + K), (W, y, H - K), (W - K, y, H), (-W + K, y, H), (-W, y, H - K), (-W, y, -H + K))]
    W, H = w / 2, h / 2; o0, o1, i1, i2, bk = oct_(W + b, H + b, k + .010, .045), oct_(W + b, H + b, k + .010, -.006), oct_(W + .004, H + .004, k, -.014), oct_(W, H, k, 0), oct_(W * .72, H * .62, k, .085)
    x0, y0, x1, y1 = ART[name]
    for i in range(8):
        j = (i + 1) % 8
        poly([o0[i], o0[j], o1[j], o1[i]], mat); poly([o1[i], o1[j], i1[j], i1[i]], mat); poly([i1[i], i1[j], i2[j], i2[i]], 'black'); poly([bk[i], bk[j], o0[j], o0[i]], 'dark')
    poly(bk[::-1], 'dark'); loc = [(-W + k, -H), (W - k, -H), (W, -H + k), (W, H - k), (W - k, H), (-W + k, H), (-W, H - k), (-W, -H + k)]
    poly(i2, 'art', [(x0 + (p + W) / w * (x1 - x0), y0 + (q + H) / h * (y1 - y0)) for p, q in loc])
    for sx in (-1, 1): box(P(sx * (W * .55), -.010, -H - b * .5), (.030, .012, .010), 'rubber', R)
    return R


# ------------------------------------------------------------------ helpers for this capsule
def cut(start, planes):
    """trim every polygon added since `start` to the inside of the given planes"""
    keep = []
    for p in polys[start:]:
        uv = p[3]; q, u = clip(list(p[2]), [np.array(c, float) for c in uv] if uv else [V(0, 0)] * len(p[2]), planes)
        if q is None or np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) < 1e-7: continue
        keep.append((p[0], p[1], np.array(q), [tuple(c) for c in u] if uv else None, p[4]))
    polys[start:] = keep


def rrect(w, h, r, n=5):
    """rounded rectangle, counter-clockwise from the lower right corner"""
    P = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        P += [(cx + r * math.cos(math.radians(a0 + 90 * k / (n - 1))), cy + r * math.sin(math.radians(a0 + 90 * k / (n - 1)))) for k in range(n)]
    return P


glass = []


def screen(c0, c1, c2, c3, cx, cy, w, h, r, name):
    """Bulkhead c0..c3 (lower left, lower right, upper right, upper left as the pilot sees it) with a rounded screen let into it."""
    x = unit_(c1 - c0); n = unit_(np.cross(x, c3 - c0)); y = np.cross(n, x); o = c0 + x * (np.linalg.norm(c1 - c0) / 2 + cx) + y * cy; m = 5
    L = lambda p, d=0.: o + x * p[0] + y * p[1] + n * d
    E = rrect(w, h, r, m); e = [L(p) for p in E]; co = (c1, c2, c3, c0)
    for k in range(4):                                                  # the plate, in four side pieces and four corner fans
        a = e[k * m:(k + 1) * m]
        for i in range(m - 1): poly([co[k], a[i + 1], a[i]], 'paintd')
        b0, b1 = a[-1], e[((k + 1) % 4) * m]; poly([co[k], co[(k + 1) % 4], b1, b0], 'paintd')
    M_ = len(E); big = rrect(w + .016, h + .016, r + .008, m)
    for i in range(M_):                                                 # black well behind the glass, opening outward so it never eats into the picture
        j = (i + 1) % M_; poly([e[i], e[j], L(big[j], -.045), L(big[i], -.045)], 'black')
    R = .026; T = rrect(w + 2 * R - .006, h + 2 * R - .006, r + R - .003, m); K = 8; rings = []   # DICE's round tube frame
    for i in range(M_):
        a, b, c = V(*T[i - 1]), V(*T[i]), V(*T[(i + 1) % M_]); t = unit_(unit_(b - a) + unit_(c - b)); s_ = V(t[1], -t[0])
        rings.append([L(b + s_ * R * math.cos(2 * math.pi * k / K), .012 + R * math.sin(2 * math.pi * k / K)) for k in range(K)])
    for i in range(M_):
        j = (i + 1) % M_
        for k in range(K): l = (k + 1) % K; poly([rings[i][k], rings[j][k], rings[j][l], rings[i][l]], 'steel', smooth=True)
    for k in range(4):                                                  # its couplings, just clear of every corner
        for i, s_ in ((k * m, -1), ((k + 1) * m - 1, 1)):
            q = V(*T[i]); t = unit_(V(*T[(i + 1) % M_]) - q) if s_ > 0 else unit_(q - V(*T[i - 1])); q = q + t * s_ * .035
            cyl(L(q - t * .020, .012), L(q + t * .020, .012), R * 1.32, 'dark', 10)
    glass.append((name, e and [L(p, -.006) for p in E], [(p[0] / w + .5, p[1] / h + .5) for p in E], n)); return L


# ------------------------------------------------------------------ shell: sealed all round
for i in range(N):
    j = (i + 1) % N
    quad(F_[i], F_[j], S_[j], S_[i], 'paintd' if i in SCREENS else 'paint')
    if i not in SCREENS: quad(S_[i], S_[j], H_[j], H_[i], 'paint')
    quad(H_[i], H_[j], U_[j], U_[i], 'paint')
poly([F_[i] for i in range(N)][::-1], 'floor')
poly([U_[i] for i in range(N)], 'paint')
screen(S_[9], S_[0], H_[0], H_[9], 0, .405, .94, .70, .11, 'main')
screen(S_[0], S_[1], H_[1], H_[0], -.020, .505, .50, .52, .10, 'side')
screen(S_[8], S_[9], H_[9], H_[8], .020, .505, .50, .52, .10, 'side')
inside = []                                                             # planes that keep fittings inside the bulkheads
for i in (0, 1, 7, 8, 9):
    j = (i + 1) % N
    for a, b, c in ((S_[i], S_[j], H_[j]), (F_[i], F_[j], S_[j])):
        n = unit_(np.cross(b - a, c - a)); n = n if n @ (V(0, 0, 1) - a) > 0 else -n; inside.append((n, a + n * .002))
# ribs on every joint, floor to roof
for i in range(N):
    o = unit_(S_[i] * V(1, 1, 0)); w = .080 if 2 <= i <= 7 else .055
    for a, b, oo in ((F_[i], S_[i], o), (S_[i], H_[i], o), (H_[i], U_[i], unit_(o + up))): z = unit_(b - a); beam(a - z * .01, b + z * .01, w, .05, 'paintd' if i in (3, 4, 5, 6) else 'dark', oo, ch=.014, shift=.030)
for i in range(N):
    j = (i + 1) % N
    if i not in SCREENS: beam(S_[i], S_[j], .055, .05, 'paintd', unit_((S_[i] + S_[j]) * V(1, 1, 0)), ch=.012, shift=.026)
    beam(H_[i], H_[j], .050, .05, 'paintd', unit_(unit_((H_[i] + H_[j]) * V(1, 1, 0)) + up * .5), ch=.012, shift=.020)

# ------------------------------------------------------------------ dash: DICE's Titan console, tabletop left off for the knees
n0 = len(polys)
K, TY, TZ = .85, .70, .555
con = props.pieces('eu_console3')[0]
dice(con, 'c3', K, np.eye(3), V(0, TY, TZ), keep=lambda c: c[2] > -.02 and c[1] > -.30, planes=[(V(0, 1, 0), V(0, TY - .20 * K, 0))])
FY = TY - .20 * K; FZ = TZ + .068
beam((-.80, FY - .012, FZ - .030), (.80, FY - .012, FZ - .030), .085, .06, 'rubber', V(0, 1, 0), ch=.024, shift=.02)
quad(V(-.95, FY + .03, .40), V(.95, FY + .03, .40), V(.95, FY + .03, FZ), V(-.95, FY + .03, FZ), 'dark')
quad(V(-.95, .895, FL), V(.95, .895, FL), V(.95, FY + .03, .40), V(-.95, FY + .03, .40), 'paintd')
for x in (-.30, .30): beam((x, FY + .045, .425), (x, .86, FL + .06), .05, .04, 'paint', V(0, 1, .9), ch=.010, shift=.035)
art((-.20, FY + .024, .42), (.20, FY + .024, .42), (.20, FY + .024, .58), (-.20, FY + .024, .58), 'duct')
cut(n0, inside)
# instrument monitors: a row under the roof, and one on the wall by each shoulder
for c, w, h, n in (((0, .650, 1.615), .28, .175, 's_walker'), ((-.285, .575, 1.615), .165, .165, 's_side'), ((.285, .575, 1.615), .165, .165, 's_top'), ((-.735, -.085, 1.185), .27, .27, 's_map'), ((.735, -.085, 1.185), .17, .36, 's_pitch')):
    monitor(c, w, h, n)
for sx in (-1, 1): box((sx * .825, -.085, 1.185), (.07, .10, .12), 'dark')

# ------------------------------------------------------------------ side desks: DICE's Titan gunner's desk, keypad, screen and stick
desk = props.pieces('eu_controlstation_v2_aa')[0]; ok = lambda c: c[1] < -.33 and .60 < c[2] < 1.0
for sx in (1, -1):
    n0 = len(polys); DY = .30
    R = rot(0, 0, -90 * sx); t = V(sx * 1.08, DY, -.07)
    dice(desk, 'cs', 1.0, R, t, keep=ok, mirror=sx < 0)
    cx = lambda x0, x1: ((x0 + x1) / 2 * sx)
    box((cx(.73, .925), DY - .165, .725), (.195, .73, .05), 'paintd', ch=.012)
    box((cx(.62, .925), DY - .165, .33), (.305, .72, .70), 'paint', skip='z-')
    cut(n0, inside)
    AY = DY - .400
    box((cx(.50, .915), AY - .295, .30), (.415, .28, .64), 'paint', skip='z-', ch=0); box((cx(.50, .915), AY - .295, .632), (.42, .29, .030), 'paintd', ch=.012)
    box((cx(.50, .60), AY - .235, .690), (.115, .34, .075), 'leather', ch=.026); box((cx(.52, .58), AY - .235, .645), (.05, .26, .03), 'dark')
    q = lambda y, z, x=.495: (sx * x, AY + y, z)
    art(q(-.165, .12), q(-.425, .12), q(-.425, .56), q(-.165, .56), 'panel' if sx > 0 else 'vents')
    art(q(.54, .10, .612), q(-.09, .10, .612), q(-.09, .30, .612), q(.54, .30, .612), 'duct')
    for k, n in enumerate(('fuse1', 'fuse2')):
        x0 = .665 + .115 * k; art((sx * x0, AY - .40, .650), (sx * (x0 + .10), AY - .40, .650), (sx * (x0 + .10), AY - .30, .650), (sx * x0, AY - .30, .650), n)

# ------------------------------------------------------------------ seat: DICE's leather pan, a full back and head pad behind it
seat = props.pieces('eu_controlstation_v2_aa')[1]; k = 1.18
dice(seat, 'cs', k, np.eye(3), V(0, 1.06, -.08))
RB = rot(11, 0, 0); bc = V(0, -.285, .92)
box(bc, (.47, .10, .66), 'leather', RB, ch=.07)
P = lambda x, y, z: bc + RB @ V(x, y, z)
art(P(.155, .0525, -.24), P(-.155, .0525, -.24), P(-.155, .0525, .26), P(.155, .0525, .26), 'backrest')
for sx in (-1, 1):
    box(P(sx * .235, .040, -.03), (.075, .13, .50), 'leather', RB, ch=.030)
    tube([P(sx * .10, .056, .30), P(sx * .105, .062, .10), P(sx * .12, .070, -.18), P(sx * .16, .10, -.34)], .013, 'cable', 5)
hc = V(0, -.335, 1.335); RH = rot(4, 0, 0); box(hc, (.27, .09, .17), 'leather', RH, ch=.040); art(*[hc + RH @ V(x, .0465, z) for x, z in ((.082, -.062), (-.082, -.062), (-.082, .062), (.082, .062))], 'head')
box(P(0, -.075, 0), (.36, .05, .74), 'paintd', RB, ch=.03)
for sx in (-1, 1): beam(P(sx * .13, -.09, -.36), P(sx * .13, -.09, .46), .045, .05, 'steel', V(0, -1, 0), ch=.010)
box((0, -.06, .26), (.34, .34, .30), 'dark', ch=.0); box((0, -.06, .06), (.44, .52, .16), 'paintd', ch=.05)
for sx in (-1, 1): box((sx * .16, .02, FL + .025), (.05, 1.10, .05), 'steel')
# pedals
for sx in (-1, 1):
    x = sx * .17; beam((x, .80, FL + .02), (x, .72, .16), .035, .03, 'steel', V(0, 1, 0), ch=.006); box((x, .70, .20), (.13, .025, .20), 'mesh', rot(28, 0, 0), ch=0); box((x, .688, .10), (.14, .035, .03), 'rubber', rot(28, 0, 0))
box((0, .50, FL + .012), (.62, .40, .024), 'mesh')

# ------------------------------------------------------------------ rear wall: DICE's armoured Titan door cut down to a crew hatch
RY = -.90; w2, z0, z1 = .335, .62, 1.44
box((0, RY + .020, (z0 + z1) / 2), (w2 * 2 + .10, .04, z1 - z0 + .10), 'paintd', skip='y-', ch=0)
box((0, RY + .055, (z0 + z1) / 2), (w2 * 2, .034, z1 - z0), 'dark', skip='y-')
art((w2 - .004, RY + .0725, z0 + .004), (-w2 + .004, RY + .0725, z0 + .004), (-w2 + .004, RY + .0725, z1 - .004), (w2 - .004, RY + .0725, z1 - .004), 'door')
for z in (z0 + .12, z1 - .12): cyl((w2 + .025, RY + .062, z - .05), (w2 + .025, RY + .062, z + .05), .022, 'steel', 8)
art((.24, RY + .003, .14), (-.24, RY + .003, .14), (-.24, RY + .003, .48), (.24, RY + .003, .48), 'grid')
for sx in (1, -1):                                                      # power cells on the chamfers
    a, b = V(sx * .545, -.90, 0), V(sx * .89, -.60, 0); L = np.linalg.norm(b - a); e = (b - a) / L; n = unit_(V(-sx * .30, .345, 0)) ; n = n if n @ (V(0, 0, 0) - a) > 0 else -n
    p = lambda s, z, d=.012: a + e * s * L + n * d + up * z
    q = (p(.08, .22), p(.92, .22), p(.92, .60), p(.08, .60)); q = q if sx < 0 else (q[1], q[0], q[3], q[2]); art(*q, 'cells')
    box((a + b) / 2 + n * .004 + up * .41, (L * .90, .014, .42), 'dark', rot(0, 0, math.degrees(math.atan2(e[1], e[0]))))
    th = lambda s, z: (S_[4 if sx > 0 else 5] * (1 - s) + S_[3 if sx > 0 else 6] * s) * (1 - (z - SILL) / (HEAD - SILL)) + (H_[4 if sx > 0 else 5] * (1 - s) + H_[3 if sx > 0 else 6] * s) * (z - SILL) / (HEAD - SILL) + n * .006
    art(th(.20, .98), th(.80, .98), th(.80, 1.30), th(.20, 1.30), 'vents'); art(th(.24, 1.42), th(.76, 1.42), th(.76, 1.475), th(.24, 1.475), 'num' if sx > 0 else 'num2')
    for i_ in ():                           # ribs on the rear corners, up over the roof
        o_ = unit_(S_[i_] * V(1, 1, 0)); beam(F_[i_], S_[i_] + up * .02, .085, .05, 'paintd', o_, ch=.016, shift=.038); beam(S_[i_], H_[i_], .085, .05, 'paintd', o_, ch=.016, shift=.038); beam(H_[i_], U_[i_], .085, .05, 'paintd', o_ + up, ch=.016, shift=.038)
for sx in (1, -1):                                                      # side walls by the shoulders
    q = lambda y, z: V(sx * (.90 - (z - SILL) * .10 / (HEAD - SILL) - .004), y, z)
    art(q(-.565, 1.00), q(-.435, 1.00), q(-.435, 1.13), q(-.565, 1.13), 'fusebox' if sx > 0 else 'knob')
    art(q(-.555, .88), q(-.445, .88), q(-.445, .935), q(-.555, .935), 'orange' if sx > 0 else 'box22')
    tube([(sx * .855, -.335, .64), (sx * .815, -.335, 1.10), (sx * .765, -.345, 1.46), (sx * .60, -.37, 1.70), (sx * .43, -.40, 1.825), (sx * .20, -.52, 1.83)], .019, 'cable', 7)
    tube([(sx * .860, -.385, .64), (sx * .820, -.385, 1.10), (sx * .768, -.395, 1.46), (sx * .60, -.42, 1.70), (sx * .43, -.45, 1.83), (sx * .20, -.56, 1.835)], .013, 'cable', 6)
    for z in (.80, 1.12, 1.40): box((sx * (.90 - (z - SILL) * .122 - .035), -.360, z), (.07, .12, .035), 'steel', rot(0, -sx * 7, 0))
    handle((sx * .685, .10, 1.62), (sx * .685, -.20, 1.62), (-sx * .050, 0, -.030), .013, 'rubber')
    box((sx * .385, -.05, TOP - .012), (.060, .46, .030), 'dark', ch=.0); box((sx * .385, -.05, TOP - .030), (.034, .40, .010), 'lamp')   # strip lights
# overhead: DICE's switch strip and latch panel on a closed roof, the vent trunk behind
box((0, .375, TOP - .012), (.50, .15, .028), 'paintd', ch=.010)
art((-.235, .438, TOP - .0275), (.235, .438, TOP - .0275), (.235, .312, TOP - .0275), (-.235, .312, TOP - .0275), 'strip')
box((0, .05, TOP - .008), (.44, .40, .020), 'paintd', ch=.03); art((-.19, .23, TOP - .0195), (.19, .23, TOP - .0195), (.19, -.13, TOP - .0195), (-.19, -.13, TOP - .0195), 'knob')
box((0, -.42, TOP - .035), (.46, .15, .07), 'paintd', ch=.02); art((-.18, -.343, TOP - .058), (.18, -.343, TOP - .058), (.18, -.343, TOP - .012), (-.18, -.343, TOP - .012), 'louvre')
