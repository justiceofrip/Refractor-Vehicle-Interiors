"""M1A2 interior geometry, real scale, fitted inside DICE's ustnk_m1a2 shell.

Pure Python + numpy: returns a list of polygons. Axes here are X right, Y forward,
Z up, metres, vehicle space, counter-clockwise = front face. (BF2 = X, Z, Y.)
Rig parts: 0 hull, 1 turret, 3 sight (pitches with the camera), 4 gun mount.
"""
import json
import math
import numpy as np

ART = json.load(open('build/art.json'))
V = lambda *a: np.array(a, float)

# Rig origins from ustnk_m1a2.con, converted to these axes
TURRET = V(0, .1737, .8270)
GUN = TURRET + V(.0740, 1.9823, .4905)
HATCH = TURRET + V(.4842, -.4380, .9875)      # commander's cupola centre
EYE = V(.58, .66, 1.30)                       # gunner's eye = new camera position
CAM_BACK = V(0, -.125, .015)                  # resting head position, back from the sight: lean in to look out
RING_R = 1.08                                 # 85 in turret ring
ROOF, FLOOR = 1.72, -.15
BORE_X, BORE_Z = -.012, 1.338

polys = []       # (part, material, verts Nx3, uvs or None, smooth)
_part = 1


def part(p):
    global _part
    _part = p


def poly(vs, mat, uv=None, smooth=False):
    polys.append((_part, mat, np.array(vs, float), uv, smooth))


def rot(ax=0, ay=0, az=0):
    ax, ay, az = map(math.radians, (ax, ay, az))
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @
            np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
            np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def box(c, s, mat, r=None, ch=0.0, skip='', taper=1.0):
    """Box; ch = chamfer on the four edges along local Z... kept for hero pieces.
    skip: any of 'x-','x+','y-','y+','z-','z+' (comma separated) faces to leave out."""
    c, h = V(*c), V(*s) / 2
    R = np.eye(3) if r is None else r
    sk = skip.split(',')
    P = lambda x, y, z: c + R @ V(x * h[0] * (taper if z > 0 else 1), y * h[1] * (taper if z > 0 else 1), z * h[2])
    if ch <= 0:
        F = {'x+': [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], 'x-': [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)],
             'y+': [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], 'y-': [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],
             'z+': [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], 'z-': [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
        for k, f in F.items():
            if k not in sk:
                poly([P(*q) for q in f], mat)
        return
    # chamfer: octagonal section in the plane of the two largest local axes
    ax = int(np.argmin(h))
    a, b = [i for i in range(3) if i != ax]
    pts = []
    for sa, sb, first in ((1, -1, 'a'), (1, 1, 'b'), (-1, 1, 'a'), (-1, -1, 'b')):
        p1, p2 = [sa * h[a], sb * h[b]], [sa * h[a], sb * h[b]]
        if first == 'a':
            p1[0] -= sa * ch; p2[1] -= sb * ch
        else:
            p1[1] -= sb * ch; p2[0] -= sa * ch
        pts += [p1, p2]

    def Q(p, d):
        v = V(0, 0, 0); v[a], v[b], v[ax] = p[0], p[1], d * h[ax]
        return c + R @ v
    flip = (ax == 1)
    top = [Q(p, 1) for p in pts]; bot = [Q(p, -1) for p in pts]
    if flip:
        top, bot = bot, top
    nm = 'xyz'[ax]
    if nm + ('-' if flip else '+') not in sk:
        poly(top, mat)
    if nm + ('+' if flip else '-') not in sk:
        poly(bot[::-1], mat)
    for i in range(8):
        j = (i + 1) % 8
        poly([bot[i], bot[j], top[j], top[i]], mat)


def frame(d):
    d = d / np.linalg.norm(d)
    u = np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)); u /= np.linalg.norm(u)
    return u, np.cross(d, u)


def cyl(p0, p1, r0, mat, n=10, r1=None, caps='both', capmat=None, art=None, inside=False):
    p0, p1 = V(*p0), V(*p1)
    r1 = r0 if r1 is None else r1
    u, w = frame(p1 - p0)
    A = [2 * math.pi * i / n for i in range(n)]
    ring = lambda p, r: [p + (u * math.cos(a) + w * math.sin(a)) * r for a in A]
    a, b = ring(p0, r0), ring(p1, r1)
    for i in range(n):
        j = (i + 1) % n
        q = [a[i], a[j], b[j], b[i]]
        poly(q[::-1] if inside else q, mat, smooth=True)
    cm = capmat or mat

    def cap(pts, flip):
        uv = None
        if art:
            x0, y0, x1, y1 = ART[art]
            uv = [((x0 + x1) / 2 + math.cos(t) * (x1 - x0) / 2 * (1 if flip else -1), (y0 + y1) / 2 + math.sin(t) * (y1 - y0) / 2) for t in A]
        poly(pts[::-1] if flip else pts, 'art' if art else cm, (uv[::-1] if flip else uv) if uv else None)
    if caps in ('both', 'start'):
        cap(a, True)
    if caps in ('both', 'end'):
        cap(b, False)


def tube(path, r, mat, n=6):
    path = [V(*p) for p in path]
    rings = []
    d0 = path[1] - path[0]
    u, w = frame(d0)
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        u = u - d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u)
        rings.append([p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            poly([a[k], a[j], b[j], b[k]], mat, smooth=True)
    poly(rings[0][::-1], mat); poly(rings[-1], mat)


def handle(a, b, out, r=.011, mat='steel'):
    """Grab handle from a to b standing off by vector out."""
    a, b, out = V(*a), V(*b), V(*out)
    k = (b - a) * .1
    tube([a, a + out * .8 + k * .3, a + out + k, b + out - k, b + out * .8 - k * .3, b], r, mat, 5)


def label(c, right, up, w, h, art):
    """Single art quad centred at c. Visible from right x up side."""
    c, r, u = V(*c), V(*right), V(*up)
    r = r / np.linalg.norm(r) * w / 2; u = u / np.linalg.norm(u) * h / 2
    x0, y0, x1, y1 = ART[art]
    poly([c - r - u, c + r - u, c + r + u, c - r + u], 'art', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def unit(c, w, h, d, art, R, body='dark', lip=.012):
    """Electronics box with an art face on its local -Y side."""
    box(c, (w, d, h), body, R, skip='y-')
    c = V(*c)
    f = c + R @ V(0, -d / 2, 0)
    label(f, R @ V(1, 0, 0), R @ V(0, 0, 1), w, h, art)
    for sx in (-1, 1):                                   # protective lips either side
        box(f + R @ V(sx * (w / 2 - lip / 2), -.008, 0), (lip, .016, h), body, R, skip='y+')


def face(yaw, pitch=0):
    """Rotation for a unit() whose art looks along -Y when yaw=0 (towards a viewer behind it)."""
    return rot(0, 0, yaw) @ rot(pitch, 0, 0)


# --------------------------------------------------------------------------- turret (1)
part(1)

# Plan of the inner wall, clockwise from rear right, seen from above. The flat front
# wall is interrupted by the gun opening and by the gunner's sight.
WX, WY_R, WY_F = 1.13, -.90, 1.02
FRX, FRY = .62, 1.50
Z0, Z1 = .93, 1.27


def wall_quad(a, b, z0, z1, inset0, inset1, mat='paint'):
    """Inner wall panel from a to b (plan points), leaning inwards by inset."""
    a, b = V(*a, 0), V(*b, 0)
    n = np.cross(V(0, 0, 1), b - a); n /= np.linalg.norm(n)
    p = [a + n * inset0, b + n * inset0, b + n * inset1, a + n * inset1]
    for q, z in zip(p, (z0, z0, z1, z1)):
        q[2] = z
    poly(p[::-1], mat)


# counter-clockwise plan so cross(up, edge) points inwards
plan = [(WX, WY_R), (WX, WY_F), (FRX + .34, FRY), (FRX - .31, FRY)]
planL = [(-FRX + .29, FRY), (-FRX, FRY), (-WX, WY_F), (-WX, WY_R)]
WC = (1.102, 1.10)                                        # where the sight housing's cheek meets the wall
ZH = EYE[2] - .40 * math.sin(math.radians(52))            # underside of the sight housing
for a, b in [(plan[0], plan[1]), (plan[1], WC)] + list(zip(planL, planL[1:])):
    wall_quad(a, b, Z0, Z1, 0, 0)
    wall_quad(a, b, Z1, ROOF, 0, .10)
wall_quad(WC, plan[2], Z0, ZH, 0, 0)                      # below the housing only: the sight looks out above
wall_quad(plan[2], (.165, FRY), Z0, ZH, 0, 0)
poly([(.165, 1.36, Z0), (.235, 1.05, Z0), (.235, 1.05, ROOF), (.165, 1.36, ROOF)], 'paintd')   # gun closure to sight housing; faces the crew only
# black closure behind the gun, close enough to stay out of the sight's field of view
GY = 1.36
poly([(-.33, GY, Z0), (.165, GY, Z0), (.165, GY, ROOF), (-.33, GY, ROOF)], 'paintd')
poly([(-.33, FRY, Z0), (-.33, GY, Z0), (-.33, GY, ROOF), (-.33, FRY, ROOF)], 'paint')
poly([(.165, GY, Z0), (.165, FRY, Z0), (.165, FRY, ROOF), (.165, GY, ROOF)], 'black')

# Turret floor plate between ring and walls, then the ring gear
N = 32
ang = [2 * math.pi * i / N for i in range(N)]
ringp = [V(math.cos(a) * RING_R, TURRET[1] + math.sin(a) * RING_R, Z0) for a in ang]


def out_to_wall(a):
    """Distance along angle a from the ring centre to the wall plan (or gun reveal)."""
    d = V(math.cos(a), math.sin(a)); best = 9
    outline = plan + planL + [plan[0]]
    for p, q in zip(outline, outline[1:]):
        p, q = V(*p) - TURRET[:2], V(*q) - TURRET[:2]
        e = q - p; det = d[0] * -e[1] + e[0] * d[1]
        if abs(det) < 1e-9:
            continue
        t = (p[0] * -e[1] + e[0] * p[1]) / det; k = (d[0] * p[1] - d[1] * p[0]) / det
        if t > 0 and -1e-6 <= k <= 1 + 1e-6:
            best = min(best, t)
    return best


wallr = [max(out_to_wall(a), RING_R + .002) for a in ang]
for i in range(N):
    j = (i + 1) % N
    a, b = ringp[i], ringp[j]
    wa = V(math.cos(ang[i]) * wallr[i], TURRET[1] + math.sin(ang[i]) * wallr[i], Z0)
    wb = V(math.cos(ang[j]) * wallr[j], TURRET[1] + math.sin(ang[j]) * wallr[j], Z0)
    poly([a, wa, wb, b], 'paintd')
    for c in [plan[0], plan[1], plan[2], planL[1], planL[2], planL[3]]:   # wall corners between two spokes
        t = math.atan2(c[1] - TURRET[1], c[0]) % (2 * math.pi)
        if ang[i] < t < ang[i] + 2 * math.pi / N:
            poly([wa, V(*c, Z0), wb], 'paintd')
    lo = V(0, 0, -.075)
    x0, y0, x1, y1 = ART['teeth']
    u0, u1 = x0 + (x1 - x0) * (i % 2) / 2, x0 + (x1 - x0) * (i % 2 + 1) / 2
    k_ = V(0, 0, -.085)                                    # skirt under the teeth: closes the gap to the hull roof
    poly([b + lo + k_, a + lo + k_, a + lo, b + lo], 'dark')
    poly([a, b, b + lo, a + lo][::-1] if False else [b + lo, a + lo, a, b], 'art', [(u1, y0), (u0, y0), (u0, y1), (u1, y1)])
for sx, y in ((1, FRY), (-1, FRY)):                       # floor corners outside the ring sweep
    c = [(sx * WX, WY_F), (sx * (FRX + (.34 if sx > 0 else 0)), FRY)]
    pass

# Roof with a round hole for the commander's cupola
HN = 16
hang = [2 * math.pi * (i + .5) / HN for i in range(HN)]
HR = .34
hole = [V(HATCH[0] + math.cos(a) * HR, HATCH[1] + math.sin(a) * HR, ROOF) for a in hang]
ro = .10
outline = [V(WX - ro, WY_R, ROOF), V(WX - ro, WY_F - .03, ROOF), V(FRX + .26, FRY, ROOF), V(FRX - .31, FRY, ROOF)]
outlineL = [V(-FRX + .29, FRY, ROOF), V(-FRX - .0, FRY, ROOF), V(-WX + ro, WY_F - .03, ROOF), V(-WX + ro, WY_R, ROOF)]
x_split = -.02
# square around the hole, then rectangles outside it
sq = .40
hx, hy = HATCH[0], HATCH[1]
corners = [V(hx + sq, hy - sq, ROOF), V(hx + sq, hy + sq, ROOF), V(hx - sq, hy + sq, ROOF), V(hx - sq, hy - sq, ROOF)]
for k in range(4):
    pts = [hole[(k * 4 + i - 2) % HN] for i in range(5)]
    c0, c1 = corners[k], corners[(k + 1) % 4]
    # order: looking up from below must be CCW
    ring = [c0, c1] + pts[::-1]
    poly(ring[::-1], 'paint')
R_ = lambda x0, x1, y0, y1: poly([(x0, y0, ROOF), (x0, y1, ROOF), (x1, y1, ROOF), (x1, y0, ROOF)], 'paint')
R_(hx + sq, WX - ro, WY_R, hy + sq)
R_(hx - sq, hx + sq, WY_R, hy - sq)
R_(-WX + ro, hx - sq, WY_R, hy + sq)
R_(-WX + ro, WX - ro, hy + sq, .62)
R_(-WX + ro, .24, .62, WY_F - .03)
R_(.92, WX - ro, .62, 1.12)
R_(.24, .92, .62, .70)                                    # just ahead of the gunner's forehead
poly([(-WX + ro, WY_F - .03, ROOF), (-FRX, FRY, ROOF), (.24, FRY, ROOF), (.24, WY_F - .03, ROOF)], 'paint')

# Cupola: eight vision blocks you can really see out of
CZ1, CZ2, CTOP = 1.755, 1.835, 1.875
WINR = .33
for i in range(8):
    a0 = math.radians(i * 45 - 13 + 90); a1 = math.radians(i * 45 + 13 + 90); a2 = math.radians(i * 45 + 32 + 90)
    P = lambda a, r, z: V(hx + math.cos(a) * r, hy + math.sin(a) * r, z)
    # solid post between windows, full height
    poly([P(a2, WINR, ROOF - .03), P(a1, WINR, ROOF - .03), P(a1, WINR, CTOP), P(a2, WINR, CTOP)], 'paint', smooth=True)
    # below and above the window
    poly([P(a1, WINR, ROOF - .03), P(a0, WINR, ROOF - .03), P(a0, WINR, CZ1), P(a1, WINR, CZ1)], 'paint')
    poly([P(a1, WINR, CZ2), P(a0, WINR, CZ2), P(a0, WINR, CTOP), P(a1, WINR, CTOP)], 'paint')
    ro_ = WINR + .055                                    # reveal: black prism body, open to the world
    A, B, C, D = P(a0, WINR, CZ1), P(a1, WINR, CZ1), P(a1, WINR, CZ2), P(a0, WINR, CZ2)
    E, F_, G, H = P(a0, ro_, CZ1), P(a1, ro_, CZ1), P(a1, ro_, CZ2), P(a0, ro_, CZ2)
    poly([A, E, F_, B], 'black'); poly([D, C, G, H], 'black')
    poly([A, D, H, E], 'black'); poly([B, F_, G, C], 'black')
    # padded frame standing proud of the block
    am = (a0 + a1) / 2; Rz = rot(0, 0, math.degrees(am) + 90)
    m = P(am, WINR - .016, (CZ1 + CZ2) / 2)
    for dz in (-.052, .052):
        box(m + V(0, 0, dz), (.17, .024, .022), 'rubber', Rz, skip='y-' if False else '')
lid = [V(hx + math.cos(a) * (WINR + .03), hy + math.sin(a) * (WINR + .03), CTOP) for a in hang]
poly(lid[::-1], 'paint')
cyl((hx, hy, CTOP), (hx, hy, CTOP - .035), .10, 'pad', 10, caps='end')
handle((hx - .22, hy + .05, CTOP), (hx - .22, hy - .12, CTOP), (0, 0, -.05))
box((hx + .2, hy - .06, CTOP - .02), (.05, .16, .04), 'steel')
cyl((hx, hy, ROOF - .03), (hx, hy, ROOF + .004), HR + .022, 'steel', 16, caps=None, r1=HR + .022)
for i in range(HN):                                       # lower lip of the cupola ring
    a, b = hang[i], hang[(i + 1) % HN]
    Pp = lambda a, r: V(hx + math.cos(a) * r, hy + math.sin(a) * r, ROOF - .03)
    poly([Pp(a, HR + .036), Pp(b, HR + .036), Pp(b, WINR - .022), Pp(a, WINR - .022)][::-1], 'steel')

# Loader's hatch, closed, with its rotating periscope
lh = V(-.56, -.22, ROOF)
cyl(lh + V(0, 0, .001), lh - V(0, 0, .028), .30, 'paint', 16, caps='end')
cyl(lh + V(0, 0, 0), lh - V(0, 0, .045), .10, 'pad', 10, caps='end')
handle(lh + V(-.20, -.10, -.028), lh + V(-.20, .10, -.028), (0, 0, -.05))
box(lh + V(.18, .13, -.075), (.17, .10, .10), 'dark', rot(0, 0, 25)); box(lh + V(.158, .083, -.075), (.13, .012, .05), 'glass', rot(0, 0, 25))
box(lh + V(.31, -.12, -.03), (.09, .05, .05), 'steel')

# Dome lights
for x, y in ((-.62, .55), (.10, -.52), (.90, .28)):
    cyl((x, y, ROOF), (x, y, ROOF - .035), .075, 'dark', 10, caps='end')
    cyl((x, y, ROOF - .03), (x, y, ROOF - .05), .062, 'lamp', 10, r1=.05, caps='end')

# Rear bulkhead with blast doors; the loader's door is part open
by = WY_R
DZ0, DZ1 = 1.00, 1.62
B_ = lambda x0, x1, z0, z1, m='paint': poly([(x1, by, z0), (x0, by, z0), (x0, by, z1), (x1, by, z1)], m)
B_(-WX, WX, Z0 - .0, DZ0); B_(-WX, -.98, DZ0, DZ1); B_(-.06, .06, DZ0, DZ1); B_(.98, WX, DZ0, DZ1); B_(.06, .98, DZ0, DZ1, 'paintd')
poly([(WX, by, DZ1), (-WX, by, DZ1), (-WX + .10, by, ROOF), (WX - .10, by, ROOF)], 'paint')
# door tracks
for z in (DZ0 - .02, DZ1 + .02):
    box((0, by + .03, z), (2.0, .06, .035), 'steel', skip='y-')
# commander's side door: closed
box((.52, by + .012, 1.31), (.94, .034, .61), 'white', ch=.02, skip='y-')
label((.56, by + .031, 1.42), (-1, 0, 0), (0, 0, 1), .36, .13, 'semi')
label((.72, by + .031, 1.12), (-1, 0, 0), (0, 0, 1), .12, .06, 'warn_door')
for z in (1.10, 1.31, 1.52):
    box((.52, by + .034, z), (.92, .016, .03), 'white', skip='y-')
handle((.14, by + .03, 1.20), (.14, by + .03, 1.42), (0, .05, 0))
# loader's side door: slid right two thirds, showing the ready rack
box((-.24, by + .058, 1.31), (.44, .034, .61), 'white', ch=.02)
label((-.24, by + .0765, 1.43), (-1, 0, 0), (0, 0, 1), .32, .117, 'ready')
label((-.20, by + .0765, 1.13), (-1, 0, 0), (0, 0, 1), .12, .06, 'warn_door')
handle((-.43, by + .075, 1.20), (-.43, by + .075, 1.42), (0, .045, 0))
box((-.24, by + .0755, .985), (.44, .004, .05), 'steel')
# ready compartment
cx0, cx1, cy = -.98, -.06, by - .32
poly([(cx0, by, DZ0), (cx0, cy, DZ0), (cx0, cy, DZ1), (cx0, by, DZ1)][::-1], 'paintd')
poly([(cx1, by, DZ0), (cx1, cy, DZ0), (cx1, cy, DZ1), (cx1, by, DZ1)], 'paintd')
poly([(cx0, by, DZ0), (cx1, by, DZ0), (cx1, cy, DZ0), (cx0, cy, DZ0)][::-1], 'paintd')
poly([(cx0, by, DZ1), (cx1, by, DZ1), (cx1, cy, DZ1), (cx0, cy, DZ1)], 'paintd')
poly([(cx1, cy, DZ0), (cx0, cy, DZ0), (cx0, cy, DZ1), (cx1, cy, DZ1)], 'black')
for row in range(3):
    for col in range(4):
        x = -.885 + col * .195 + (.0975 if row % 2 else 0)
        if x > -.14:
            continue
        z = 1.115 + row * .19
        cyl((x, by - .31, z), (x, by - .03, z), .092, 'paintd', 10, caps=None, inside=False)
        if (row, col) in ((2, 0), (1, 1)):               # two empty tubes: rounds already fired
            cyl((x, by - .30, z), (x, by - .03, z), .080, 'black', 10, caps=None, inside=True)
            q = [2 * math.pi * k / 10 for k in range(10)]
            for k in range(10):
                c, d = q[k], q[(k + 1) % 10]
                S_ = lambda t, r: V(x - math.cos(t) * r, by - .03, z + math.sin(t) * r)
                poly([S_(c, .092), S_(d, .092), S_(d, .080), S_(c, .080)], 'steel')
        else:
            cyl((x, by - .10, z), (x, by - .022, z), .078, 'brass', 10, caps='end', art='case')
            cyl((x, by - .05, z), (x, by - .03, z), .092, 'steel', 10, caps='end')
# loader's knee switch
box((-.70, by + .07, .80), (.13, .09, .10), 'dark', rot(20)); box((-.70, by + .118, .80), (.09, .02, .06), 'red', rot(20))
tube([(-.70, by + .05, .86), (-.70, by + .02, .97)], .012, 'cable', 5)

# Basket: floor, kick rim, uprights, mesh-guard panels
BR = 1.0
tcx, tcy = TURRET[0], TURRET[1]
BN = 24
bp = [V(tcx + math.cos(2 * math.pi * i / BN) * BR, tcy + math.sin(2 * math.pi * i / BN) * BR, FLOOR) for i in range(BN)]
x0, y0, x1, y1 = ART['tread']
TILE = .5
M = 4                                                      # floor in tread tiles clipped to the disc


def clip(poly2, inside, inter):
    out = []
    for a, b in zip(poly2, poly2[1:] + poly2[:1]):
        ia, ib = inside(a), inside(b)
        if ia:
            out.append(a)
        if ia != ib:
            out.append(inter(a, b))
    return out


for ix in range(-2, 2):
    for iy in range(-2, 2):
        cell = [V(tcx + ix * TILE, tcy + iy * TILE), V(tcx + (ix + 1) * TILE, tcy + iy * TILE),
                V(tcx + (ix + 1) * TILE, tcy + (iy + 1) * TILE), V(tcx + ix * TILE, tcy + (iy + 1) * TILE)]
        for i in range(BN):
            a, b = bp[i][:2], bp[(i + 1) % BN][:2]
            n = V(-(b - a)[1], (b - a)[0])
            f = lambda p: (p - a) @ n
            if not cell:
                break
            cell = clip(cell, lambda p: f(p) > 1e-9, lambda p, q: p + (q - p) * (f(p) / (f(p) - f(q))))
        if len(cell) > 2:
            uv = [(x0 + (x1 - x0) * ((p[0] - tcx) / TILE - ix), y0 + (y1 - y0) * ((p[1] - tcy) / TILE - iy)) for p in cell]
            poly([(p[0], p[1], FLOOR) for p in cell], 'art', uv)
for i in range(BN):
    a, b = bp[i], bp[(i + 1) % BN]
    poly([b, a, a + V(0, 0, .07), b + V(0, 0, .07)], 'paintd', smooth=True)
for deg in (28, 62, 118, 152, 208, 242, 298, 332):
    a = math.radians(deg)
    p = V(tcx + math.cos(a) * .985, tcy + math.sin(a) * .985, 0)
    box(p + V(0, 0, (FLOOR + Z0) / 2 - .03), (.045, .03, Z0 - FLOOR - .05), 'paintd', rot(0, 0, deg + 90), skip='z-')
for d0, d1 in ((208, 242), (298, 332), (152, 180), (0, 28)):   # guard panels, both-sided thin boxes
    a, b = math.radians(d0), math.radians(d1)
    p, q = (V(tcx + math.cos(t) * .985, tcy + math.sin(t) * .985, 0) for t in (a, b))
    m = (p + q) / 2; L = np.linalg.norm(q - p)
    box(m + V(0, 0, .22), (L - .03, .012, .58), 'mesh', rot(0, 0, math.degrees(math.atan2(*(q - p)[1::-1]))))

# --- Gunner's station ------------------------------------------------------------------
# Sight housing: a drum concentric with the eye, slotted so the sight can elevate
HW0, HW1 = EYE[0] - .345, EYE[0] + .345                   # housing width
SW0, SW1 = EYE[0] - .262, EYE[0] + .262                   # slot width
RH = .40
E_ = lambda x, deg, r: V(x, EYE[1] + math.cos(math.radians(deg)) * r, EYE[2] + math.sin(math.radians(deg)) * r)
steps = [-52, -44, -35, -26]
for a, b in zip(steps, steps[1:]):
    poly([E_(HW0, a, RH), E_(HW1, a, RH), E_(HW1, b, RH), E_(HW0, b, RH)], 'dark', smooth=True)
slot = [-26, -12, 2, 16, 30, 46]
for a, b in zip(slot, slot[1:]):
    poly([E_(HW0, a, RH), E_(SW0, a, RH), E_(SW0, b, RH), E_(HW0, b, RH)], 'dark', smooth=True)
    poly([E_(SW1, a, RH), E_(HW1, a, RH), E_(HW1, b, RH), E_(SW1, b, RH)], 'dark', smooth=True)
    for x, s in ((SW0, 1), (SW1, -1)):                    # slot edge thickness
        q = [E_(x, a, RH), E_(x, a, RH + .03), E_(x, b, RH + .03), E_(x, b, RH)]
        poly(q if s > 0 else q[::-1], 'black')
top = [46, 58, 70, 81]
for a, b in zip(top, top[1:]):
    poly([E_(HW0, a, RH), E_(HW1, a, RH), E_(HW1, b, RH), E_(HW0, b, RH)], 'dark', smooth=True)
poly([E_(SW0, -26, RH), E_(SW1, -26, RH), E_(SW1, -26, RH + .03), E_(SW0, -26, RH + .03)][::1], 'black')
poly([E_(HW0, 81, RH), E_(HW1, 81, RH), V(HW1, .70, ROOF), V(HW0, .70, ROOF)], 'dark')
poly([V(HW0, .70, 1.69), V(HW0, FRY, 1.69), V(HW0, FRY, ROOF), V(HW0, .70, ROOF)][::-1], 'dark'); poly([V(HW0, .83, ZH), V(HW0, FRY, ZH), V(HW0, FRY, 1.69), V(HW0, .83, 1.69)][::-1], 'dark')   # cheeks up to the roof
poly([V(HW1, .70, 1.69), V(1.012, 1.07, 1.69), V(1.012, 1.07, ROOF), V(HW1, .70, ROOF)], 'dark')
arcd = steps + slot[1:] + top[1:]
cw = lambda z: V(WC[0] - .9428 * .10 * max(0, (z - Z1) / (ROOF - Z1)) + .004, WC[1] - .3333 * .10 * max(0, (z - Z1) / (ROOF - Z1)) - .004, z)
for a, b in zip(arcd, arcd[1:]):                          # cheeks: left straight forward, right flared to the wall
    p, q = E_(HW0, a, RH), E_(HW0, b, RH)
    poly([p, V(HW0, FRY, p[2]), V(HW0, FRY, q[2]), q][::-1], 'dark')
    p, q = E_(HW1, a, RH), E_(HW1, b, RH)
    poly([p, cw(p[2]), cw(q[2]), q], 'dark')
z_ = E_(0, -52, RH)[2]; y_ = E_(0, -52, RH)[1]
poly([(HW0, y_, z_), (HW0, FRY, z_), (.98, FRY, z_), (WC[0] + .03, WC[1], z_), (HW1, y_, z_)], 'dark')
for x in (HW0 + .035, HW1 - .035):                        # housing bolts and brow-pad brackets
    for d in (-40, -25, 28, 52):
        p = E_(x, d, RH); n = (V(0, EYE[1], EYE[2]) - V(0, p[1], p[2])) / RH
        cyl(p, p + n * .008, .012, 'steel', 6, caps='end')
label(E_(EYE[0], -30.4, RH - .004), (1, 0, 0), (E_(0, -26, RH) - E_(0, -35, RH)), .15, .044, 'gps')

# grab handles either side of the sight, to pull yourself into it
for x in (HW0 + .036, HW1 - .036):
    a_, b_, c_ = E_(x, -16, RH), E_(x, 16, RH), V(0, -.055, 0)
    tube([a_, a_ + c_ * .85, a_ + c_ + V(0, 0, .02), b_ + c_ - V(0, 0, .02), b_ + c_ * .85, b_], .012, 'rubber', 7)
    for q_ in (a_, b_):
        cyl(q_ + V(0, .006, 0), q_ + V(0, -.012, 0), .022, 'steel', 8, caps='end')

# Control panels under and beside the sight
unit((EYE[0] - .02, EYE[1] + .30, .885), .50, .268, .10, 'gcdp', face(0, -34))
unit((HW1 + .115, EYE[1] + .17, 1.23), .20, .26, .09, 'swB', face(-42, 0))
unit((HW1 + .10, EYE[1] + .13, 1.45), .28, .133, .08, 'tis', face(-42, 8))
unit((1.03, .40, 1.10), .24, .185, .09, 'conn', face(-90, 0))
# elbow shelf below the GCDP + power control handles ("cadillacs")
box((EYE[0], EYE[1] + .37, .62), (.46, .16, .20), 'dark', ch=.02)
cyl((EYE[0], EYE[1] + .30, .64), (EYE[0], EYE[1] + .19, .67), .055, 'dark', 10)
box((EYE[0], EYE[1] + .17, .675), (.20, .07, .07), 'dark', ch=.015)
for s in (-1, 1):
    b0 = V(EYE[0] + s * .10, EYE[1] + .17, .675); b1 = b0 + V(s * .055, 0, .005)
    cyl(b0, b1, .018, 'steel', 8)
    g0 = b1 + V(s * .012, -.005, -.06); g1 = b1 + V(s * .012, -.03, .085)
    cyl(g0, g1, .021, 'rubber', 8)
    box(b1 + V(s * .012, .012, .058), (.016, .014, .03), 'red')
    box(b1 + V(s * .012, -.03, .09), (.036, .036, .012), 'dark')
# manual elevation and traverse cranks
box((.30, 1.00, .70), (.09, .12, .13), 'steel', ch=.015)
cyl((.30, .94, .70), (.30, .90, .70), .02, 'steel', 8); box((.30, .895, .745), (.024, .016, .12), 'steel')
cyl((.30, .89, .80), (.30, .81, .80), .017, 'rubber', 8)
cyl((.97, .92, .78), (.97, .84, .78), .06, 'steel', 10); box((.97, .835, .825), (.026, .018, .12), 'steel')
cyl((.97, .83, .88), (.97, .75, .88), .018, 'rubber', 8)
# auxiliary sight: slim tube beside the gun with rubber eyepiece
cyl((.272, .86, 1.21), (.272, 1.06, 1.22), .030, 'dark', 8); cyl((.272, .80, 1.207), (.272, .865, 1.21), .034, 'rubber', 8, r1=.026)


def seat(x, y, z, w=.42, back=.42, mat='vinyl', lean=8, yaw=0):
    R = rot(0, 0, yaw); o = V(x, y, z)
    box(o, (w, .40, .075), mat, R, ch=.05)
    box(o + V(0, 0, -.05), (w - .06, .34, .03), 'dark', R, skip='z+')
    Rb = R @ rot(-lean + 0)
    box(o + R @ V(0, -.215, .09 + back / 2), (w - .02, .07, back), mat, R @ rot(lean), ch=.05)
    for s in (-1, 1):
        box(o + R @ V(s * (w / 2 - .06), -.235, .05), (.035, .02, .20), 'dark', R @ rot(lean))
    return o


seat(EYE[0], .50, .52)
cyl((EYE[0], .48, FLOOR), (EYE[0], .48, .47), .045, 'paintd', 10, caps=None)
cyl((EYE[0], .48, FLOOR), (EYE[0], .48, FLOOR + .02), .13, 'steel', 10, caps='end')
box((EYE[0], 1.00, .07), (.44, .16, .02), 'steel', rot(18)); box((EYE[0], 1.02, -.04), (.06, .10, .20), 'paintd', skip='z-')

# --- Commander's station ---------------------------------------------------------------
cx = hx
seat(cx, -.38, .84, .42, .36)
box((cx, -.585, .47), (.10, .05, 1.20), 'paintd', skip='z-')
box((cx, -.50, .78), (.08, .24, .05), 'paintd')
box((cx, .03, .40), (.40, .20, .025), 'steel', rot(10)); box((cx + .22, .03, .13), (.03, .05, .54), 'paintd', skip='z-')
unit((.90, .02, 1.42), .38, .279, .13, 'cid', face(-48, 12))
box((1.00, .12, 1.56), (.06, .10, .10), 'steel', rot(0, 0, -48))
label((.862, -.055, 1.232), rot(0, 0, -48) @ V(1, 0, 0), rot(0, 0, -48) @ rot(-55) @ V(0, 0, 1), .26, .112, 'kbd')
box((.873, -.042, 1.217), (.28, .13, .022), 'dark', rot(0, 0, -48) @ rot(35))
# commander's control handle
box((.93, -.36, 1.00), (.12, .16, .08), 'dark', ch=.015)
cyl((.93, -.36, 1.03), (.90, -.35, 1.17), .021, 'rubber', 8); cyl((.90, -.35, 1.17), (.896, -.349, 1.195), .027, 'dark', 8); box((.888, -.33, 1.155), (.014, .016, .03), 'red')
# primary-sight extension: relay tube from the housing to the commander's eyepiece
tube([(HW0 + .06, .74, 1.655), (.30, .42, 1.645), (.30, .22, 1.60), (.33, .10, 1.55)], .028, 'dark', 8)
cyl((.33, .10, 1.55), (.345, .03, 1.535), .034, 'rubber', 10, r1=.040)
unit((1.0, -.35, 1.36), .19, .19, .10, 'icom', face(-90, 10), 'olive')
unit((1.0, -.62, 1.42), .36, .172, .20, 'radio', face(-90, 6), 'olive')
unit((1.0, -.62, 1.235), .36, .172, .20, 'radio', face(-90, 0), 'olive')
box((1.0, -.62, 1.11), (.24, .42, .05), 'steel')

# --- Loader's station ------------------------------------------------------------------
seat(-.80, -.02, .62, .38, .36, yaw=-90)
box((-1.0, -.02, .64), (.05, .24, .56), 'paintd')
unit((-1.02, .52, 1.42), .27, .198, .09, 'loader', face(90, 8))
unit((-1.03, .80, 1.40), .19, .19, .09, 'icom', face(90, 8), 'olive')
unit((-1.03, .328, 1.13), .30, .195, .12, 'swA', face(90, 0))
unit((-1.03, .60, 1.12), .22, .183, .12, 'brk', face(90, 0))
box((-.86, 1.18, 1.10), (.36, .26, .32), 'olive', rot(0, 0, 47), ch=.02)         # NBC filter unit
label(V(-.86, 1.18, 1.10) + rot(0, 0, 47) @ V(0, -.1325, 0), rot(0, 0, 47) @ V(1, 0, 0), (0, 0, 1), .20, .20, 'grille')
tube([(-.80, 1.00, 1.24), (-.78, .92, 1.42), (-.84, .80, 1.58), (-.94, .52, 1.62), (-.98, .18, 1.60), (-.96, -.2, 1.56)], .032, 'rubber', 8)
# coax ammunition bin ahead of the loader, feed chute to the gun on part 4
box((-.47, .90, .98), (.30, .26, .10), 'olive'); box((-.43, .76, .60), (.32, .28, .66), 'olive', ch=.02)
for z in (.42, .78):
    box((-.43, .76, z), (.33, .29, .02), 'steel')
# fire extinguishers clipped to the basket
for x, y in ((-.805, .520), (-.725, .640)):       # stand inside the basket posts and mesh, strapped to a bracket
    for z in (.07, .30):
        cyl((x, y, z), (x, y, z + .022), .0655, 'dark', 10)
    cyl((x, y, -.02), (x, y, .36), .062, 'red', 10, caps='start'); cyl((x, y, .36), (x, y, .42), .062, 'red', 10, r1=.022, caps=None)
    cyl((x, y, .42), (x, y, .47), .02, 'brass', 6); box((x, y - .03, .485), (.02, .11, .016), 'dark')
    d = V(.62, -.78, 0); label(V(x, y, .20) + d * .0635, (.78, .62, 0), (0, 0, 1), .075, .094, 'ext')
box((-.828, .621, .19), (.17, .012, .30), 'paintd', rot(0, 0, 56.3))
# spent-case-base bin and a stowed ammunition can
box((-.35, -.41, .06), (.34, .30, .40), 'olive', rot(0, 0, 20), skip='z+,z-')
box((-.35, -.41, .20), (.30, .26, .01), 'black', rot(0, 0, 20), skip='z-')
box((.20, -.62, -.03), (.16, .30, .22), 'olive', rot(0, 0, -8), ch=.012); handle((.20, -.70, .08), (.20, -.54, .08), (0, 0, .03), .007)
box((.02, .86, -.06), (.22, .30, .17), 'olive', rot(0, 0, 14), ch=.012)
# hydraulic lines, cable runs and grab handles
for z, x in ((1.31, -1.105), (1.285, -1.105)):
    tube([(x, -.85, z), (x, .10, z), (x + .01, .95, z)], .010, 'cable', 5)
tube([(1.095, -.40, 1.03), (1.10, .25, 1.02), (1.08, .60, 1.05), (.98, 1.0, 1.06)], .013, 'cable', 5)
tube([(1.095, -.40, 1.00), (1.10, .25, .985), (1.08, .62, 1.0), (.98, 1.05, 1.0)], .013, 'cable', 5)
tube([(.98, .02, 1.60), (1.0, .3, 1.66), (.98, .55, 1.62), (1.0, .72, 1.52)], .014, 'cable', 5)
tube([(-.95, .52, 1.52), (-.97, .52, 1.6), (-.9, .3, 1.69), (-.3, .15, 1.70)], .010, 'cable', 5)
handle((-.30, .20, ROOF), (-.30, -.02, ROOF), (0, 0, -.06)); handle((.98, .55, ROOF - .02), (.98, .80, ROOF - .02), (-.06, 0, -.02))
handle((-.94, .90, 1.60), (-.80, 1.14, 1.60), (.05, -.03, 0))
for y, w in ((-.66, .34), (.72, .40), (.18, .52)):          # spall liner panels, left upper wall
    a = V(-1.128, y - w / 2, Z1 + .03); lean = V(.093, 0, ROOF - Z1 - .06)
    n_ = V(.014, 0, -.003)
    c0, c1, c2, c3 = a, a + V(0, w, 0), a + V(0, w, 0) + lean, a + lean
    f0, f1, f2, f3 = (c + n_ for c in (c0, c1, c2, c3))
    poly([f0, f1, f2, f3], 'white'); poly([c1, c2, f2, f1], 'white'); poly([f0, f3, c3, c0], 'white'); poly([f0, c0, c1, f1], 'white')
for y in (-.52, -.40):                                      # two stowed carbines, muzzle up, behind the loader
    box((-1.09, y, 1.20), (.045, .05, .20), 'dark'); box((-1.09, y - .01, 1.045), (.035, .075, .14), 'dark', rot(-10))
    cyl((-1.09, y, 1.30), (-1.075, y, 1.60), .012, 'dark', 6); box((-1.09, y + .05, 1.17), (.025, .06, .11), 'dark', rot(-18)); box((-1.085, y, 1.38), (.05, .05, .15), 'dark', ch=.012)
box((-1.09, -.46, 1.44), (.05, .26, .02), 'steel'); box((-1.10, -.46, 1.02), (.10, .28, .02), 'steel')
box((.36, -.76, 1.0 - .035), (.30, .20, .012), 'steel')     # map case and thermos on the commander's shelf
box((.30, -.78, 1.06), (.05, .20, .17), 'olive', rot(0, 0, 8), ch=.012); cyl((.44, -.78, .97), (.44, -.78, 1.20), .042, 'olive', 10); cyl((.44, -.78, 1.20), (.44, -.78, 1.245), .034, 'steel', 10)
for y in (-.10, .30):                                       # right wall cable clamps + first aid pouch
    box((1.10, y, 1.01), (.05, .035, .07), 'steel')
box((1.085, .22, 1.40), (.07, .20, .15), 'olive', rot(0, 8, 0), ch=.02)
# hydraulic traverse gearbox on the ring, right front
box((.98, .98, .885), (.18, .22, .16), 'steel', rot(0, 0, -40), ch=.02); cyl((.98, .98, .80), (.98, .98, .55), .07, 'steel', 10)
# slip ring in the middle of the basket floor
cyl((0, tcy, FLOOR), (0, tcy, FLOOR + .10), .13, 'dark', 12, caps='end', r1=.11)

# --------------------------------------------------------------------------- sight (3)
part(3)
RS = .428
AX, AV = .247, 17.0                                        # aperture half width, half angle
bands = [-60, -48, -37, -27, -AV]                         # long enough to cover the slot through the gun's whole travel
for sgn in (1, -1):
    for a, b in zip(bands, bands[1:]):
        a_, b_ = (a, b) if sgn > 0 else (-b, -a)
        poly([E_(HW0 + .01, a_, RS), E_(HW1 - .01, a_, RS), E_(HW1 - .01, b_, RS), E_(HW0 + .01, b_, RS)], 'black', smooth=True)
mid = [-AV, -6, 6, AV]
for a, b in zip(mid, mid[1:]):
    poly([E_(HW0 + .01, a, RS), E_(EYE[0] - AX, a, RS), E_(EYE[0] - AX, b, RS), E_(HW0 + .01, b, RS)], 'black', smooth=True)
    poly([E_(EYE[0] + AX, a, RS), E_(HW1 - .01, a, RS), E_(HW1 - .01, b, RS), E_(EYE[0] + AX, b, RS)], 'black', smooth=True)
# rubber surround and a short sight tunnel, flared so it never clips the picture
fr = [(-AX, -AV), (AX, -AV), (AX, AV), (-AX, AV)]
o = [E_(EYE[0] + x * 1.0, d, RS - .012) for x, d in fr]
i_ = [E_(EYE[0] + x * .93, d * .93, RS - .020) for x, d in fr]
t_ = [E_(EYE[0] + x * 1.06, d * 1.0, RS + .06) for x, d in fr]
for k in range(4):
    j = (k + 1) % 4
    poly([o[k], o[j], i_[j], i_[k]], 'rubber'); poly([i_[k], i_[j], t_[j], t_[k]], 'black')
    b = [E_(EYE[0] + x, d, RS) for x, d in fr]
    poly([b[k], b[j], o[j], o[k]], 'rubber')

# brow pad and side cushions: the part you put your face against
for k in range(4):
    x0_, x1_ = (-.20 + .10 * k, -.10 + .10 * k)
    zc = lambda x: AV + 3.2 - 9 * x * x
    A_, B_2 = E_(EYE[0] + x0_, zc(x0_), RS - .012), E_(EYE[0] + x1_, zc(x1_), RS - .012)
    tube([A_, A_ + V(0, -.045, .004), B_2 + V(0, -.045, .004), B_2], .017, 'pad', 6) if k in (0, 3) else None
tube([E_(EYE[0] + x, zc(x), RS - .034) for x in (-.215, -.14, -.05, .05, .14, .215)], .021, 'pad', 8)
for sx in (-1, 1):
    tube([E_(EYE[0] + sx * .262, d, RS - .03) for d in (-13, -4, 5, 14)], .013, 'pad', 6)

# --------------------------------------------------------------------------- gun (4)
part(4)
bx, bz = BORE_X, BORE_Z
# breech ring with the vertical sliding block open below the bore
box((bx - .155, .52, bz), (.11, .54, .37), 'gunwhite', ch=0); box((bx + .155, .52, bz), (.11, .54, .37), 'gunwhite')
box((bx, .52, bz + .1425), (.20, .54, .085), 'gunwhite', skip='x-,x+'); box((bx, .56, bz - .145), (.20, .46, .08), 'gunwhite', skip='x-,x+')
rn = 12                                                     # bright chamber face and bore
for k in range(rn):
    a, b = 2 * math.pi * k / rn, 2 * math.pi * (k + 1) / rn
    sq_ = lambda t: V(np.clip(math.cos(t) * 1.5, -1, 1) * .10, 0, np.clip(math.sin(t) * 1.5, -1, 1) * .10)
    c = V(bx, .40, bz)
    f = lambda t, r: c + V(math.cos(t) * r, 0, math.sin(t) * r)
    poly([c + sq_(a), c + sq_(b), f(b, .078), f(a, .078)], 'bright')
cyl((bx, .40, bz), (bx, .95, bz), .078, 'bright', 12, caps=None, inside=True)
poly([V(bx + math.cos(t) * .078, .95, bz + math.sin(t) * .078) for t in [2 * math.pi * k / 12 for k in range(12)]], 'black')
for sx in (-1, 1):                                          # slot walls behind the chamber face
    x = bx + sx * .10
    q = [(x, .25, bz - .1), (x, .40, bz - .1), (x, .40, bz + .1), (x, .25, bz + .1)]
    poly(q if sx < 0 else q[::-1], 'bright')
box((bx, .345, bz - .20), (.19, .13, .16), 'bright')        # dropped breechblock
label((bx + .155, .2492, bz + .06), (1, 0, 0), (0, 0, 1), .095, .056, 'plate')
cyl((bx - .19, .62, bz - .22), (bx - .26, .62, bz - .22), .03, 'steel', 8); box((bx - .275, .56, bz - .22), (.02, .15, .03), 'steel'); cyl((bx - .285, .49, bz - .22), (bx - .37, .49, bz - .22), .016, 'red', 8)
# tube, cradle and recoil sleeve running into the mantlet
cyl((bx, .79, bz), (bx, .90, bz), .185, 'gunwhite', 14, r1=.165, caps='start')
cyl((bx, .90, bz), (bx, 1.37, bz), .165, 'gunwhite', 14, caps=None)
for y in (1.02, 1.30):
    cyl((bx, y, bz), (bx, y + .05, bz), .182, 'steel', 14)
box((bx, 1.10, bz - .185), (.20, .62, .09), 'gunwhite', ch=0)
# rotor shield that closes the gun opening as it elevates
box((bx, 1.33, bz - .01), (.40, .04, .60), 'dark', skip='y+')
# recoil guard and deflector tray
for s in (-1, 1):
    x = bx + s * .238
    yb = -.02 if s > 0 else .10
    box((x, (yb + .80) / 2, bz - .02), (.014, .80 - yb, .24), 'white', ch=0)
    tube([(x, .78, bz + .115), (x, yb + .03, bz + .115), (x, yb - .01, bz + .06), (x, yb - .01, bz - .10), (x, yb + .03, bz - .155), (x, .78, bz - .155)], .013, 'steel', 6)
tube([(bx - .238, .11, bz - .155), (bx - .20, .08, bz - .24), (bx + .20, .08, bz - .24), (bx + .238, -.01, bz - .155)], .013, 'steel', 6)
poly([(bx - .2, .09, bz - .24), (bx + .2, .09, bz - .24), (bx + .2, .30, bz - .27), (bx - .2, .30, bz - .27)], 'steel')
label((bx + .2455, .50, bz + .06), (0, 1, 0), (0, 0, 1), .080, .0215, 'warn_recoil')
# 7.62 coaxial machine gun and feed chute
box((.188, 1.04, bz + .115), (.072, .42, .10), 'steel', ch=0); cyl((.188, 1.24, bz + .12), (.188, 1.33, bz + .12), .022, 'steel', 8)
box((.188, .81, bz + .105), (.05, .06, .11), 'dark'); tube([(.17, 1.05, bz + .165), (.10, 1.05, bz + .215), (-.12, 1.05, bz + .20), (-.26, 1.04, bz + .06), (-.33, 1.02, bz - .10)], .036, 'steel', 6)
# firing and stabiliser cables
tube([(bx - .10, .78, bz - .18), (bx - .22, .95, bz - .30), (bx - .24, 1.25, bz - .28), (bx - .2, 1.55, bz - .16)], .011, 'cable', 5)
tube([(bx + .06, .78, bz + .19), (bx + .02, .95, bz + .215), (bx + .03, 1.4, bz + .19)], .010, 'cable', 5)

# --------------------------------------------------------------------------- hull (0)
part(0)
HX, HF, HR_ = 1.065, 3.02, -1.22                            # tub half width, front, firewall
FZ = -.215
# deck around the ring (underside) and the tub
DECK = .84
for i in range(N):
    j = (i + 1) % N
    p = lambda k: V(math.cos(ang[k]) * 1.105, TURRET[1] + math.sin(ang[k]) * 1.105, DECK)
poly([(-HX, HR_, FZ), (HX, HR_, FZ), (HX, HF, FZ), (-HX, HF, FZ)], 'paintd')
for s in (-1, 1):
    x = s * HX
    q = [(x, HR_, FZ), (x, 1.30, FZ), (x, 1.30, DECK + .016), (x, HR_, DECK + .016)]
    poly(q[::-1] if s > 0 else q[::1], 'paint') if s < 0 else poly([q[1], q[0], q[3], q[2]], 'paint')
poly([(-HX, HR_, FZ), (-HX, HR_, DECK), (HX, HR_, DECK), (HX, HR_, FZ)][::1], 'paint')
# hull roof between the ring and the tub, seen from below
def tub(a):
    c, d = math.cos(a), math.sin(a)
    t = [HX / abs(c)] if abs(c) > 1e-6 else []
    if abs(d) > 1e-6:
        t.append((1.30 - TURRET[1]) / d if d > 0 else (HR_ - TURRET[1]) / d)
    return min(t)


for i in range(N):
    j = (i + 1) % N
    P_ = lambda a, r: V(math.cos(a) * r, TURRET[1] + math.sin(a) * r, DECK)
    r0, r1 = max(tub(ang[i]), 1.09), max(tub(ang[j]), 1.09)
    if r0 > 1.091 or r1 > 1.091:
        poly([P_(ang[i], 1.09), P_(ang[j], 1.09), P_(ang[j], r1), P_(ang[i], r0)], 'paint')
    for c in ((HX, HR_), (-HX, HR_), (HX, 1.30), (-HX, 1.30)):
        t = math.atan2(c[1] - TURRET[1], c[0]) % (2 * math.pi)
        if ang[i] < t < ang[i] + 2 * math.pi / N:
            poly([P_(ang[i], r0), P_(ang[j], r1), V(*c, DECK)], 'paint')
# front fuel tanks each side of the driver
TX = .43
gz = lambda y: .765 if y < 1.85 else .765 - (y - 1.85) * .175     # under DICE's deck, which dips here
for s in (-1, 1):
    for y0_, y1_ in ((1.30, 1.85), (1.85, HF)):
        q = [(s * TX, y0_, FZ), (s * TX, y1_, FZ), (s * TX, y1_, gz(y1_)), (s * TX, y0_, gz(y0_))]
        poly(q[::-1] if s > 0 else q, 'paint') if s < 0 else poly(q[::-1], 'paint')
    q = [(s * HX, 1.30, FZ), (s * TX, 1.30, FZ), (s * TX, 1.30, .90), (s * HX, 1.30, .90)]
    poly(q if s < 0 else q[::-1], 'paint')
    for z in (.10, .48):                                   # stiffeners
        box((s * (TX - .012), 2.1, z), (.03, 1.5, .035), 'paint', skip='x+' if s > 0 else 'x-')
poly([(-TX, HF, FZ), (TX, HF, FZ), (TX, HF, gz(HF)), (-TX, HF, gz(HF))], 'paint')
poly([(-TX, 1.22, .765), (TX, 1.22, .765), (TX, 1.22, .90), (-TX, 1.22, .90)], 'paint')
# driver's roof with three periscopes and hatch
YS = [1.22, 1.85, 2.36, 2.50, HF]
for a, b in zip(YS, YS[1:]):
    if a == 2.36:                                          # periscope row: three openings to the world
        xs = [-TX, -.33, -.15, -.09, .09, .15, .33, TX]
        for k, (x0_, x1_) in enumerate(zip(xs, xs[1:])):
            if k % 2 == 0:
                poly([(x0_, a, gz(a)), (x0_, b, gz(b)), (x1_, b, gz(b)), (x1_, a, gz(a))], 'paint')
            else:
                m = (x0_ + x1_) / 2
                box((m, a + .02, gz(a) - .045), (.18, .05, .09), 'dark', skip='z+')
                box((m, a - .008, gz(a) - .048), (.145, .008, .052), 'glass')
                poly([(x0_, a, gz(a)), (x0_, b, gz(b)), (x1_, b, gz(b)), (x1_, a, gz(a))], 'black')
    else:
        poly([(-TX, a, gz(a)), (-TX, b, gz(b)), (TX, b, gz(b)), (TX, a, gz(a))], 'paint')
cyl((0, 2.08, gz(2.08) + .004), (0, 2.085, gz(2.08) - .022), .245, 'paint', 14, caps='end'); cyl((0, 2.08, gz(2.08)), (0, 2.087, gz(2.08) - .045), .09, 'pad', 10, caps='end')
handle((.17, 1.98, gz(2) - .02), (.17, 2.16, gz(2.1) - .02), (0, 0, -.045))
# reclined seat
box((0, 1.98, .02), (.44, .52, .08), 'vinyl', rot(10), ch=.05); box((0, 1.52, .20), (.44, .56, .08), 'vinyl', rot(-38), ch=.05)
box((0, 1.27, .455), (.26, .17, .07), 'vinyl', rot(-48), ch=.04); box((0, 1.95, -.10), (.30, .50, .16), 'dark', skip='z-')
# steering T-bar, pedestal, displays
cyl((0, 2.70, .16), (0, 2.46, .30), .035, 'dark', 8); cyl((0, 2.47, .295), (0, 2.42, .32), .065, 'dark', 10)
for s in (-1, 1):
    tube([(0, 2.44, .31), (s * .12, 2.43, .315), (s * .17, 2.39, .33)], .016, 'steel', 6); cyl((s * .165, 2.395, .33), (s * .225, 2.33, .345), .022, 'rubber', 8)
unit((0, 2.74, .50), .42, .21, .10, 'did', face(0, -14))
unit((.36, 2.05, .42), .30, .23, .08, 'master', face(-90, 0)); unit((-.37, 2.10, .40), .26, .20, .07, 'conn', face(90, 0)); unit((-.37, 1.80, .42), .19, .19, .07, 'icom', face(90, 0), 'olive')
box((.10, 2.80, .02), (.12, .03, .20), 'steel', rot(-35)); box((.10, 2.86, -.02), (.03, .14, .03), 'dark')
box((-.13, 2.82, -.02), (.09, .03, .13), 'steel', rot(-35))
cyl((-.33, 2.55, -.18), (-.33, 2.55, .12), .055, 'red', 10); cyl((-.33, 2.55, .12), (-.33, 2.55, .18), .018, 'brass', 6)
# hull ammunition door and firewall fittings behind the basket
box((-.56, HR_ + .02, .42), (.52, .05, .56), 'white', ch=.02, skip='y-'); label((-.56, HR_ + .0465, .50), (-1, 0, 0), (0, 0, 1), .13, .065, 'warn_door')
box((.50, HR_ + .10, .20), (.60, .20, .50), 'olive', ch=.02)
tube([(-.98, HR_ + .05, .74), (.98, HR_ + .05, .74)], .022, 'steel', 6); tube([(1.03, -1.1, .60), (1.03, 1.2, .60)], .018, 'steel', 5); tube([(-1.03, -1.1, .60), (-1.03, 1.2, .60)], .018, 'steel', 5)

if __name__ == '__main__':
    t = sum(len(p[2]) - 2 for p in polys)
    print('polys', len(polys), 'tris', t)
    for k in (0, 1, 3, 4):
        print(' part', k, 'tris', sum(len(p[2]) - 2 for p in polys if p[0] == k))
    bad = 0
    for p in polys:
        v = p[2]; n = np.cross(v[1] - v[0], v[2] - v[0]); bad += np.linalg.norm(n) < 1e-9
    print('degenerate', bad, 'materials', sorted({p[1] for p in polys}))
