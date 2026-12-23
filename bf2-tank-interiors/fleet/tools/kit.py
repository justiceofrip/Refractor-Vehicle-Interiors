"""Kit for BF2 vehicle interiors: primitives from the Abrams, walls fitted to DICE's own hull, and crew fittings.
Axes X right, Y forward, Z up, metres, vehicle space, counter-clockwise = front face."""
import json, math, os, sys
import numpy as np
R0 = 'G:/BF2AbramsInterior'
sys.path[:0] = [p for p in (R0 + '/tools',) if p not in sys.path]
import rig, bf2mesh
ART = json.load(open(R0 + '/build/art.json'))
V = lambda *a: np.array(a, float)
OPEN = []          # legitimate openings to the outside: (name, centre, radius)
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


def seat(x, y, z, w=.42, back=.42, mat='vinyl', lean=8, yaw=0):
    R = rot(0, 0, yaw); o = V(x, y, z)
    box(o, (w, .40, .075), mat, R, ch=.05)
    box(o + V(0, 0, -.05), (w - .06, .34, .03), 'dark', R, skip='z+')
    Rb = R @ rot(-lean + 0)
    box(o + R @ V(0, -.215, .09 + back / 2), (w - .02, .07, back), mat, R @ rot(lean), ch=.05)
    for s in (-1, 1):
        box(o + R @ V(s * (w / 2 - .06), -.235, .05), (.035, .02, .20), 'dark', R @ rot(lean))
    return o




def up(v): return V(v[0], v[2], v[1])                      # BF2 <-> modelling axes


class Shell:
    """DICE's third-person hull, posed, for fitting walls to."""
    def __init__(s, veh):
        m = bf2mesh.BundledMesh.load(rig.folder(veh) + '/meshes/%s.bundledmesh' % veh); F = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); B = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1); O = rig.parts(veh); T, Q = [], []
        for k in m.geoms[1][0].mats:
            if 'blur_cockpit' in k.maps[0].lower() or 'kit' in k.maps[0].lower(): continue
            I = np.array(m.indices[k.istart:k.istart + k.inum]).reshape(-1, 3) + k.vstart; P = F[I, :3].astype(float); q = B[I[:, 0], m.attr(2)[0]]
            for x in set(q.tolist()):
                if x in O: P[q == x] = P[q == x] @ O[x][1].T + O[x][0]
            T.append(P[:, :, [0, 2, 1]]); Q.append(q)
        s.T, s.Q = np.concatenate(T), np.concatenate(Q)

    def polar(s, parts, ax, level, o, rmin, n=240):
        """distance from o to the hull in the plane axis=level, at n angles (outermost skin beyond rmin that is hit first)"""
        T = s.T[np.isin(s.Q, parts)]; u, w = [i for i in range(3) if i != ax]; d = T[:, :, ax] - level; S = []
        for i in range(3):
            a, c = d[:, i], d[:, (i + 1) % 3]; S.append((((a > 0) != (c > 0)), T[:, i] + (T[:, (i + 1) % 3] - T[:, i]) * (a / np.where(a == c, 1, a - c))[:, None]))
        M = np.array([x[0] for x in S]).T; X = np.array([x[1] for x in S]).transpose(1, 0, 2); ok = M.sum(1) == 2; E = X[ok][M[ok]].reshape(-1, 2, 3)[:, :, [u, w]] - np.array(o)
        r = np.full(n, np.nan)
        for k in range(n):
            t = 2 * math.pi * k / n; D = np.array([math.cos(t), math.sin(t)]); p, e = E[:, 0], E[:, 1] - E[:, 0]; det = D[0] * -e[:, 1] + e[:, 0] * D[1]; det = np.where(np.abs(det) < 1e-9, np.nan, det)
            z = (p[:, 0] * -e[:, 1] + e[:, 0] * p[:, 1]) / det; f = (D[0] * p[:, 1] - D[1] * p[:, 0]) / det; g = z[(z > rmin) & (f >= -1e-6) & (f <= 1 + 1e-6)]
            if len(g): r[k] = g.min()
        bad = np.isnan(r); assert bad.mean() < .7, (parts, ax, level, 'nothing to fit to'); i = np.arange(n); r[bad] = np.interp(i[bad], np.r_[i[~bad] - n, i[~bad], i[~bad] + n], np.tile(r[~bad], 3))
        return np.median([np.roll(r, k) for k in (-1, 0, 1)], 0)


def corners(r, tol, most=18):
    """the fewest angles that describe a polar outline to within tol metres"""
    n = len(r); t = 2 * np.pi * np.arange(n) / n; P = np.c_[np.cos(t) * r, np.sin(t) * r]; K = [0, n // 4, n // 2, 3 * n // 4]
    while len(K) < most:
        K.sort(); best = (tol, None)
        for a, b in zip(K, K[1:] + [K[0] + n]):
            for k in range(a + 1, b):
                p, q, c = P[a], P[b % n], P[k % n]; e = q - p; h = abs(e[0] * (c - p)[1] - e[1] * (c - p)[0]) / max(np.linalg.norm(e), 1e-9)
                if h > best[0]: best = (h, k % n)
        if best[1] is None: break
        K.append(best[1])
    # drop starting angles that carry nothing
    for k in list(K):
        if len(K) < 6: break
        J = sorted(x for x in K if x != k); a = max([x for x in J if x < k], default=J[-1]); b = min([x for x in J if x > k], default=J[0]); e = P[b] - P[a]
        if abs(e[0] * (P[k] - P[a])[1] - e[1] * (P[k] - P[a])[0]) / max(np.linalg.norm(e), 1e-9) < tol * .6: K.remove(k)
    return sorted(K)


def rings(shell, parts, ax, levels, o, inset, tol=.03, rmin=.45, ref=None, limit=None, most=18):
    n = 240; R = [shell.polar(parts, ax, l, o if not callable(o) else o(l), rmin) for l in levels]; K = corners(R[len(R) // 2 if ref is None else ref], tol, most); out = []
    u, w = [i for i in range(3) if i != ax]
    for l, r in zip(levels, R):
        c = o if not callable(o) else o(l); ring = []
        for k in K:
            t = 2 * math.pi * k / n; q = r[k] - inset; p = V(0, 0, 0); p[ax] = l; p[u] = c[0] + math.cos(t) * q; p[w] = c[1] + math.sin(t) * q
            ring.append(limit(p) if limit else p)
        out.append(ring)
    return out


def quad(a, b, c, d, mat, smooth=False):
    n = np.cross(b - a, c - a); L = np.linalg.norm(n)
    if L > 1e-9 and abs((d - a) @ n / L) < .0015: poly([a, b, c, d], mat, smooth=smooth)
    else: poly([a, b, c], mat, smooth=smooth); poly([a, c, d], mat, smooth=smooth)


def skin(R, mat, flip=False, mats=None):
    """walls between successive rings, seen from inside. Plan rings (z levels) and forward stations need opposite winding: flip."""
    for i, (A, B) in enumerate(zip(R, R[1:])):
        for k in range(len(A)):
            j = (k + 1) % len(A); q = [A[j], A[k], B[k], B[j]]; m = mats(i, (A[k] + A[j] + B[k] + B[j]) / 4) if mats else mat
            quad(*(q[::-1] if flip else q), m)


faces_down = lambda p, k=.25: (lambda n: n[2] < -k * np.linalg.norm(n))(sum(np.cross(p[2][i] - p[2][0], p[2][i + 1] - p[2][0]) for i in range(1, len(p[2]) - 1)))


def cap(ring, o, mat, flip=False):
    for k in range(len(ring)):
        t = [V(*o), ring[k], ring[(k + 1) % len(ring)]]; poly(t[::-1] if flip else t, mat)


def _clip(P, n, d):
    """split a convex polygon by the plane n.x=d -> (part with n.x>d, part with n.x<d)"""
    s = [p @ n - d for p in P]; A, B = [], []
    for i, p in enumerate(P):
        q, a, b = P[(i + 1) % len(P)], s[i], s[(i + 1) % len(P)]
        if a >= -1e-9: A.append(p)
        if a <= 1e-9: B.append(p)
        if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9): x = p + (q - p) * a / (a - b); A.append(x); B.append(x)
    ok = lambda Q: Q if len(Q) > 2 and np.linalg.norm(sum(np.cross(Q[i] - Q[0], Q[i + 1] - Q[0]) for i in range(1, len(Q) - 1))) > 1e-8 else None
    return ok(A), ok(B)


def punch(planes, start=0, end=None, push=None, mat='paintd', only=None, sides=None):
    """Cut a convex volume (list of (n, d), inside = n.x < d) out of polys[start:end]. push(point)->point closes the cut edge with a reveal."""
    global polys
    planes = [(V(*n) / np.linalg.norm(n), d / np.linalg.norm(n)) for n, d in planes]; end = len(polys) if end is None else end; new, rev = [], []
    for p in polys[start:end]:
        part_, m, P, uv, sm = p
        if uv is not None or (only and not only(p)): new.append(p); continue
        rest, keep = [np.array(x) for x in P], []
        for n, d in planes:
            if rest is None: break
            a, rest = _clip(rest, n, d)
            if a: keep.append(a)
        if rest is None: new.append(p); continue
        new += [(part_, m, np.array(k), None, sm) for k in keep]
        if push:
            for i, a in enumerate(rest):
                b = rest[(i + 1) % len(rest)]
                for k, (n, d) in enumerate(planes):
                    if (sides is None or k in sides) and abs(a @ n - d) < 1e-6 and abs(b @ n - d) < 1e-6 and np.linalg.norm(a - b) > 1e-5:
                        q = [a, b, push(b), push(a)]; f = np.cross(q[1] - q[0], q[2] - q[0])
                        if np.linalg.norm(f) < 1e-9: f = np.cross(q[2] - q[0], q[3] - q[0])
                        rev.append((part_, mat, np.array(q if f @ n < 0 else q[::-1]), None, False)); break
    polys[start:end] = new + rev
    return len(new) + len(rev)


def prism(ring, z0=-99, z1=99):
    """vertical prism over a counter-clockwise plan ring"""
    P = []
    for a, b in zip(ring, ring[1:] + ring[:1]): e = V(b[0] - a[0], b[1] - a[1], 0); n = V(e[1], -e[0], 0); P.append((n, n @ V(a[0], a[1], 0)))
    return P + [((0, 0, 1), z1), ((0, 0, -1), -z0)]


slab = lambda x0, x1, y0, y1, z0, z1: [((1, 0, 0), x1), ((-1, 0, 0), -x0), ((0, 1, 0), y1), ((0, -1, 0), -y0), ((0, 0, 1), z1), ((0, 0, -1), -z0)]
circ = lambda cx, cy, r, n, z=0, a0=0: [V(cx + math.cos(a0 + 2 * math.pi * i / n) * r, cy + math.sin(a0 + 2 * math.pi * i / n) * r, z) for i in range(n)]


def tread(x0, x1, y0, y1, z, tile=.5, inside=None):
    """diamond-plate floor, optionally clipped to a convex plan ring"""
    u0, v0, u1, v1 = ART['tread']
    for i in range(math.ceil((x1 - x0) / tile - 1e-6)):
        for j in range(math.ceil((y1 - y0) / tile - 1e-6)):
            a, b = x0 + i * tile, y0 + j * tile; P = [V(a, b, z), V(min(a + tile, x1), b, z), V(min(a + tile, x1), min(b + tile, y1), z), V(a, min(b + tile, y1), z)]
            for n, d in (prism(inside)[:-2] if inside else []):
                if P is not None: _, P = _clip(P, V(*n), d)
            if P: poly(P, 'art', [(u0 + (u1 - u0) * (p[0] - a) / tile, v0 + (v1 - v0) * (p[1] - b) / tile) for p in P])


def ringgear(cx, cy, r, z0, z1, n=32, skirt=.10):
    """turret race seen from inside: painted lip, DICE's toothed strip, dark skirt"""
    P = circ(cx, cy, r, n); u0, v0, u1, v1 = ART['teeth']; m = z1 - (z1 - z0) * .45
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; h = lambda p, z: V(p[0], p[1], z); s0, s1 = u0 + (u1 - u0) * (i % 2) / 2, u0 + (u1 - u0) * (i % 2 + 1) / 2
        poly([h(b, m), h(a, m), h(a, z1), h(b, z1)], 'steel', smooth=True); poly([h(b, z0), h(a, z0), h(a, m), h(b, m)], 'art', [(s1, v0), (s0, v0), (s0, v1), (s1, v1)]); poly([h(b, z0 - skirt), h(a, z0 - skirt), h(a, z0), h(b, z0)], 'dark', smooth=True)
        o = lambda p, z: V(cx + (p[0] - cx) * (1 + .006 / r), cy + (p[1] - cy) * (1 + .006 / r), z); w = lambda p, z: V(cx + (p[0] - cx) * (1 + .11 / r), cy + (p[1] - cy) * (1 + .11 / r), z)
        poly([o(a, z0 - skirt), o(b, z0 - skirt), o(b, z1 - .012), o(a, z1 - .012)], 'dark', smooth=True); poly([h(a, z0 - skirt), h(b, z0 - skirt), o(b, z0 - skirt), o(a, z0 - skirt)][::-1], 'dark'); poly([o(a, z1 - .012), o(b, z1 - .012), w(b, z1 - .012), w(a, z1 - .012)], 'dark')


def annulus(cx, cy, r, ring, z, mat, up_=True, n=32):
    """flat plate at height z between a circle and an outer ring (counter-clockwise plan)"""
    k0 = len(polys); cap([V(p[0], p[1], z) for p in ring], (cx, cy, z), mat, flip=not up_); punch(prism(circ(cx, cy, r, n))[:-2], k0)


def lamp(x, y, z, r=.07):
    cyl((x, y, z + .02), (x, y, z - .032), r, 'dark', 10, caps='end'); cyl((x, y, z - .028), (x, y, z - .046), r * .82, 'lamp', 10, r1=r * .66, caps='end')


def hatch(cx, cy, z, r, h=.10, mat='paint', start=0, windows=0, face_=90, spread=150, only=None):
    """Raised hatch or cupola let into the roof above z. windows = vision blocks you can really see out of."""
    n = 16; ring = circ(cx, cy, r, n, a0=math.pi / n); Z = z + h
    punch(prism(ring, z - .25)[:-2] + [((0, 0, -1), .25 - z)], start, push=lambda p: V(p[0], p[1], Z), mat=mat, only=only or (lambda p: np.cross(p[2][1] - p[2][0], p[2][2] - p[2][0])[2] < 0 and p[2][:, 2].min() > z - .25), sides=range(n))
    ZW, ZT = Z + .075, Z + .105
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]; h_ = lambda p, q: V(p[0], p[1], q); am = math.degrees(2 * math.pi * (i + 1) / n); on = windows and abs((am - face_ + 180) % 360 - 180) < spread / 2 and i % 2 == 0
        if not on: poly([h_(b, Z), h_(a, Z), h_(a, ZT), h_(b, ZT)], mat, smooth=True); continue
        k = lambda t, q: V(*(a + (b - a) * t)[:2], q); o_ = lambda p: V(cx + (p[0] - cx) * 1.16, cy + (p[1] - cy) * 1.16, p[2]); w = [k(.88, Z + .012), k(.12, Z + .012), k(.12, ZW), k(.88, ZW)]
        poly([h_(b, Z), h_(a, Z), w[1], w[0]], mat); poly([w[3], w[2], h_(a, ZT), h_(b, ZT)], mat); poly([h_(a, Z), h_(a, ZT), w[2], w[1]], mat); poly([h_(b, ZT), h_(b, Z), w[0], w[3]], mat)
        for q in range(4): poly([w[q], o_(w[q]), o_(w[(q + 1) % 4]), w[(q + 1) % 4]][::-1] if False else [w[(q + 1) % 4], w[q], o_(w[q]), o_(w[(q + 1) % 4])][::-1], 'black')
        OPEN.append(('vision block', (w[0] + w[2]) / 2, .13)); m_ = (w[0] + w[1]) / 2; box(V(m_[0], m_[1], Z + .002) + (V(cx, cy, 0) - V(m_[0], m_[1], 0)) * .04, (np.linalg.norm(b - a) * .9, .022, .018), 'rubber', rot(0, 0, am + 90))
    poly([V(p[0], p[1], ZT) for p in ring][::-1], mat); cyl((cx, cy, ZT), (cx, cy, ZT - .035), r * .42, 'pad', 10, caps='end'); handle((cx - r * .62, cy - .08, ZT), (cx - r * .62, cy + .08, ZT), (0, 0, -.045)); box((cx + r * .55, cy, ZT - .02), (.05, .14, .04), 'steel')
    for i in range(n): a, b = ring[i], ring[(i + 1) % n]


class Sight:
    """Gunner's sight housing: a drum round the eye with a slot, and a black shutter that pitches with the view and carries DICE's own sight frame."""
    RH, RS = .40, .428

    def __init__(s, eye, up_max, down_max, hw=.335, ax=.247, av=17., body='dark', flare=.42, low=-52, front=.62, back=0):
        s.back = back; s.E, s.up, s.dn, s.hw, s.ax, s.av, s.body, s.fl, s.low, s.fr = V(*eye), up_max, down_max, hw, ax, av, body, flare, low, front
        s.top = up_max + av + 6; s.bot = max(-down_max - av - 5, low + 4); s.a1 = max(s.top + 10, 80)

    def at(s, x, deg, r): return s.E + V(x, math.cos(math.radians(deg)) * r, math.sin(math.radians(deg)) * r)

    def wall(s, x, z, start, end):
        """y where the armour is, straight ahead at (x, z), looking from just behind the eye; None above the roof"""
        o = V(x, s.E[1] - .12, z); best = 99.
        for p in polys[start:end]:
            P = p[2]
            for i in range(1, len(P) - 1):
                a, u, v = P[0], P[i] - P[0], P[i + 1] - P[0]; n = np.cross(u, v)
                if abs(n[1]) < 1e-9: continue
                t = (a - o) @ n / n[1]
                if t < 0 or t > best: continue
                q = o + V(0, t, 0) - a; m = n @ n; g, h = np.cross(q, v) @ n / m, np.cross(u, q) @ n / m
                if g > -1e-6 and h > -1e-6 and g + h < 1 + 1e-6: best = t
        return o[1] + best

    def open_shell(s, start=0, end=None, wellmat='dark'):
        s.fr = max(p[2][:, 1].max() for p in polys[start:end]) + .03 - s.E[1]
        s.W = {(g, k): s.wall(s.E[0] + g * (s.hw + .002), s.E[2] + math.sin(math.radians(k)) * s.RH, start, end) for g in (-1, 1) for k in range(-60, 84, 6)}
        zl = s.E[2] + math.sin(math.radians(s.low)) * s.RH; yl = s.E[1] + math.cos(math.radians(s.low)) * s.RH; s.C = {}
        for g in (-1, 1):
            q = [(w, s.wall(s.E[0] + g * (s.hw - w), zl - .004, start, end)) for w in np.arange(-.002, s.hw, .03)]; s.C[g] = (q[0][1], next((w for w, y in q if y > yl + .01), s.hw))
        """remove wall and roof where the sight looks out; the roof gets a raised well over the drum"""
        E, h, f = s.E, s.hw, s.fl; s.zt = E[2] + s.RH * math.sin(math.radians(min(s.a1, 90))) + (0 if s.a1 < 90 else .0); zb = E[2] + s.RH * math.sin(math.radians(s.low))
        y0 = E[1] + min(s.RH * math.cos(math.radians(s.a1)), .0, .06 - s.back) - .06; s.y0 = y0; wx = lambda sg: ((sg, -f, 0), h + sg * E[0] - f * (E[1] + s.RH))
        vol = [((1, 0, 0), E[0] + h), ((-1, 0, 0), h - E[0]), ((0, -1, 0), -y0), ((0, 0, -1), -zb), ((0, 1, 0), E[1] + s.RH * .8)]
        down = lambda p: np.cross(p[2][1] - p[2][0], p[2][2] - p[2][0])[2] < 0
        punch(vol, start, end, push=lambda p: V(p[0], p[1], max(s.zt, p[2] + .002)), mat=wellmat, only=down, sides=(0, 1, 2))
        for V_ in ([((1, 0, 0), E[0] + h), ((-1, 0, 0), h - E[0]), ((0, -1, 0), -(E[1] + s.RH * .8)), ((0, 1, 0), E[1] + s.RH), ((0, 0, -1), -zb)], [wx(1), wx(-1), ((0, -1, 0), -(E[1] + s.RH)), ((0, 0, -1), -zb)]): punch(V_, start, len(polys) if end is None else None)
        punch(vol[:2] + [((0, -1, 0), -y0), ((0, 0, -1), -zb), ((0, 1, 0), E[1] + s.RH * .8)], start, len(polys) if end is None else None, only=lambda p: not down(p) and p[1] != wellmat)

    def build(s, fixed, moving):
        E, HW, RH, RS, B = s.E, s.hw, s.RH, s.RS, s.body; SW = HW - .072; at = s.at; part(fixed)
        lo = np.linspace(s.low, s.bot, 4 if s.bot - s.low > 12 else 2); sl = np.linspace(s.bot, s.top, max(4, round((s.top - s.bot) / 13) + 1)); hi = np.linspace(s.top, s.a1, 4)
        for A in (lo, hi):
            for a, b in zip(A, A[1:]): poly([at(-HW, a, RH), at(HW, a, RH), at(HW, b, RH), at(-HW, b, RH)], B, smooth=True)
        for a, b in zip(sl, sl[1:]):
            poly([at(-HW, a, RH), at(-SW, a, RH), at(-SW, b, RH), at(-HW, b, RH)], B, smooth=True); poly([at(SW, a, RH), at(HW, a, RH), at(HW, b, RH), at(SW, b, RH)], B, smooth=True)
            for x, g in ((-SW, 1), (SW, -1)):
                q = [at(x, a, RH), at(x, a, RH + .03), at(x, b, RH + .03), at(x, b, RH)]; poly(q if g > 0 else q[::-1], 'black')
        poly([at(-SW, s.bot, RH), at(SW, s.bot, RH), at(SW, s.bot, RH + .03), at(-SW, s.bot, RH + .03)], 'black'); poly([at(SW, s.top, RH), at(-SW, s.top, RH), at(-SW, s.top, RH + .03), at(SW, s.top, RH + .03)], 'black')
        # top of the well, from the drum back over the crewman's head
        t = at(0, s.a1, RH); zt = getattr(s, 'zt', t[2]); poly([V(E[0] - HW - .008, s.y0 - .008, zt - .003), V(E[0] - HW - .008, t[1] + (.09 if s.a1 > 90 else .008), zt - .003), V(E[0] + HW + .008, t[1] + (.09 if s.a1 > 90 else .008), zt - .003), V(E[0] + HW + .008, s.y0 - .008, zt - .003)], 'dark') if t[1] > s.y0 + .01 else None
        # cheeks seen from the room, flared forward to the armour
        Y1 = E[1] + s.fr; ang = sorted({*lo, *sl, *hi}); ang = [a for a in ang if a <= 72]
        for a, b in zip(ang, ang[1:]):
            for g in (-1, 1):
                p, q = at(g * HW, a, RH), at(g * HW, b, RH); fx = lambda y: E[0] + g * (HW + s.fl * max(0, y - E[1] - RH)); P, Q = V(fx(Y1), Y1, p[2]), V(fx(Y1), Y1, q[2]); quad(*([p, P, Q, q] if g > 0 else [P, p, q, Q]), B)
        # where the casting curves in behind the drum, the sides of the well face the eye instead
        yw = lambda g, a: (lambda Y: min(Y[int(np.clip((a + 59.4) // 6, 0, 23))], Y[int(np.clip(-((-a - 60.6) // 6), 0, 23))]))([s.W[g, k] if s.W[g, k] < 50 else min(E[1] + RH * .8, max([s.W[g, j] for j in range(-60, 84, 6) if s.W[g, j] < 50], default=9.)) for k in range(-60, 84, 6)])
        dr = sorted({*lo, *sl, *hi}); fine = sorted({*np.linspace(s.low, min(s.a1, 84), 15), *[a for a in dr if a <= min(s.a1, 84)]})
        rim = lambda x, a: at(x, a, RH + .006) + (0 if any(abs(a - k) < 1e-9 for k in dr) else (lambda i: (lambda A, B_, t: A + (B_ - A) * t - at(x, a, RH))(at(x, dr[i - 1], RH), at(x, dr[i], RH), (a - dr[i - 1]) / (dr[i] - dr[i - 1])))(int(np.searchsorted(dr, a))))      # stay on the drum's own flats
        for a, b in zip(fine, fine[1:]):
            for g in (-1, 1):
                x = g * (HW - .004); ya, yb = rim(x, a), rim(x, b); wa, wb = yw(g, a) - .09, yw(g, b) - .09
                if wa >= ya[1] and wb >= yb[1]: continue
                q = [V(E[0] + x, min(wa, ya[1] - .001), ya[2]), ya, yb, V(E[0] + x, min(wb, yb[1] - .001), yb[2])]; poly(q if g < 0 else q[::-1], B)
        for g in (-1, 1):                                   # floor of the well where the wall curves in under the drum
            y0, w = s.C[g]; pl = at(g * HW, s.low, RH)
            if y0 < pl[1]: t = [V(pl[0], y0 - .10, pl[2]), pl + V(0, .02, 0), V(pl[0] - g * (w + .08), pl[1] + .02, pl[2])]; poly(t if g > 0 else t[::-1], B)
        p = at(0, s.low, RH); fx = HW + s.fl * max(0, Y1 - E[1] - RH); poly([V(E[0] - HW, p[1], p[2]), V(E[0] - fx, Y1, p[2]), V(E[0] + fx, Y1, p[2]), V(E[0] + HW, p[1], p[2])], B)
        for x in (-HW + .036, HW - .036):
            for d in (s.low + 12, s.bot - 1 if s.bot - s.low > 20 else s.low + 24): p = at(x, d, RH); cyl(p, p + (E + V(x, 0, 0) - p) / RH * .008, .012, 'steel', 6, caps='end')
            a_, b_, c_ = at(x, -16, RH), at(x, 16, RH), V(0, -.055, 0); tube([a_, a_ + c_ * .85, a_ + c_ + V(0, 0, .02), b_ + c_ - V(0, 0, .02), b_ + c_ * .85, b_], .012, 'rubber', 7)
            for q_ in (a_, b_): cyl(q_ + V(0, .006, 0), q_ + V(0, -.012, 0), .022, 'steel', 8, caps='end')
        # moving shutter
        part(moving); AX, AV = s.ax, s.av; W = HW - .01
        for g, reach in ((1, min(-s.bot + s.up + 3, -s.low + 1)), (-1, s.top + s.dn + 5)):
            n = max(2, round((reach - AV) / 13)); bands = np.linspace(-reach, -AV, n + 1)
            for a, b in zip(bands, bands[1:]):
                a_, b_ = (a, b) if g > 0 else (-b, -a); poly([at(-W, a_, RS), at(W, a_, RS), at(W, b_, RS), at(-W, b_, RS)], 'black', smooth=True)
        M = [-AV, -6, 6, AV]
        for a, b in zip(M, M[1:]): poly([at(-W, a, RS), at(-AX, a, RS), at(-AX, b, RS), at(-W, b, RS)], 'black', smooth=True); poly([at(AX, a, RS), at(W, a, RS), at(W, b, RS), at(AX, b, RS)], 'black', smooth=True)
        zc = lambda x: AV + 3.2 - 9 * x * x; tube([at(x, zc(x), RS - .034) for x in (-.215, -.14, -.05, .05, .14, .215)], .021, 'pad', 8)
        for g in (-1, 1): tube([at(g * .262, d, RS - .03) for d in (-13, -4, 5, 14)], .013, 'pad', 6)


def grips(x, y, z, mat='dark'):
    """gunner's two-handed control"""
    cyl((x, y + .11, z - .03), (x, y, z), .05, mat, 10); box((x, y - .02, z), (.19, .07, .065), mat, ch=.015)
    for s in (-1, 1):
        a = V(x + s * .10, y - .02, z); b = a + V(s * .05, 0, .005); cyl(a, b, .017, 'steel', 8); g0, g1 = b + V(s * .012, -.005, -.06), b + V(s * .012, -.03, .085); cyl(g0, g1, .021, 'rubber', 8); box(b + V(s * .012, .012, .058), (.016, .014, .03), 'red'); box(b + V(s * .012, -.03, .09), (.036, .036, .012), mat)


def pedestal(x, y, z0, z1, r=.045): cyl((x, y, z0), (x, y, z1), r, 'paintd', 10, caps=None); cyl((x, y, z0), (x, y, z0 + .02), r * 2.6, 'steel', 10, caps='end')


def tankgun(p, bx, bz, y0, y1, w=.40, h=.36, bore=.078, tube_r=.16, shield=(.42, .62), y_shield=None, guard=True, art='plate'):
    """big gun: breech with sliding block, cradle, recoil guard, and the shield that closes the turret front"""
    part(p); L = min(.52, (y1 - y0) * .55); yb = y0 + L; M = 'gunwhite'; r = bore; hw = w / 2
    for s in (-1, 1): box((bx + s * (hw - w * .14), y0 + L / 2, bz), (w * .28, L, h), M)
    k = w * .44 / 2; box((bx, y0 + L / 2, bz + h * .385), (k * 2, L, h * .23), M, skip='x-,x+'); box((bx, y0 + L / 2 + .03, bz - h * .385), (k * 2, L - .06, h * .23), M, skip='x-,x+')
    c = V(bx, y0 + .14, bz); N = 12
    for i in range(N):
        a, b = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N; sq = lambda t: c + V(np.clip(math.cos(t) * 1.5, -1, 1) * k, 0, np.clip(math.sin(t) * 1.5, -1, 1) * h * .27); f = lambda t: c + V(math.cos(t) * r, 0, math.sin(t) * r); poly([sq(a), sq(b), f(b), f(a)], 'bright')
    cyl(c, c + V(0, .5, 0), r, 'bright', N, caps=None, inside=True); poly([c + V(math.cos(t) * r, .5, math.sin(t) * r) for t in [2 * math.pi * i / N for i in range(N)]], 'black')
    for s in (-1, 1):
        x = bx + s * k; q = [(x, y0, bz - h * .27), (x, y0 + .14, bz - h * .27), (x, y0 + .14, bz + h * .27), (x, y0, bz + h * .27)]; poly(q if s < 0 else q[::-1], 'bright')
    box((bx, y0 + .085, bz - h * .52), (k * 1.9, .13, h * .42), 'bright'); label((bx + w * .36, y0 - .001, bz + .05), (1, 0, 0), (0, 0, 1), w * .24, w * .14, art)
    cyl((bx - hw, y0 + .3, bz - h * .5), (bx - hw - .07, y0 + .3, bz - h * .5), .028, 'steel', 8); box((bx - hw - .08, y0 + .24, bz - h * .5), (.02, .15, .03), 'steel'); cyl((bx - hw - .09, y0 + .17, bz - h * .5), (bx - hw - .17, y0 + .17, bz - h * .5), .015, 'red', 8)
    ys = y1 if y_shield is None else y_shield; cyl((bx, yb, bz), (bx, yb + .10, bz), tube_r * 1.14, M, 14, r1=tube_r, caps='start'); cyl((bx, yb + .10, bz), (bx, ys, bz), tube_r, M, 14, caps=None)
    for y in np.arange(yb + .22, ys - .06, .28): cyl((bx, y, bz), (bx, y + .045, bz), tube_r * 1.1, 'steel', 14)
    box((bx, (yb + ys) / 2 - .02, bz - tube_r - .02), (w * .5, ys - yb - .1, .09), M); cyl((bx + w * .3, yb - .1, bz + tube_r + .06), (bx + w * .3, ys, bz + tube_r + .06), .038, 'steel', 8)
    box((bx, ys, bz), (shield[0], .04, shield[1]), 'dark', skip='y+')
    if guard:
        e = hw + .035; g0 = y0 - .30
        for s in (-1, 1):
            x = bx + s * e; box((x, (g0 + yb) / 2, bz - .055), (.014, yb - g0, .15), 'white'); [box((x + s * .010, y_, bz - .055), (.010, .022, .15), 'steel') for y_ in np.linspace(g0 + .10, yb - .06, 4)]; tube([(x, yb, bz + .10), (x, g0 + .03, bz + .10), (x, g0, bz + .04), (x, g0, bz - .09), (x, g0 + .03, bz - .145), (x, yb, bz - .145)], .012, 'steel', 6)
        unit((bx - e - .035, y0 + .20, bz - .05), .17, .13, .05, 'brk', face(-90 if False else 90, 0)); box((bx - e - .03, y0 - .06, bz - .05), (.04, .09, .10), 'olive', ch=.01); cyl((bx - e - .05, y0 - .06, bz - .03), (bx - e - .075, y0 - .06, bz - .03), .016, 'red', 8)
        label((bx + e + .0075, y0 + .06, bz + .04), (0, 1, 0), (0, 0, 1), .08, .0215, 'warn_recoil'); label((bx - e - .0075, y0 + .06, bz + .04), (0, -1, 0), (0, 0, 1), .08, .0215, 'warn_recoil')
    tube([(bx - .08, yb - .05, bz - h * .5), (bx - .20, yb + .10, bz - h * .7), (bx - .20, ys - .05, bz - h * .6)], .011, 'cable', 5); tube([(bx + .05, yb - .05, bz + h * .5), (bx + .02, yb + .12, bz + tube_r + .03), (bx + .03, ys, bz + tube_r + .02)], .010, 'cable', 5)


def autocannon(p, bx, bz, y0, ys, feed=1, shield=(.30, .46), w=.17, h=.21, art='plate'):
    """25-30 mm gun: receiver, cocking gear, double feed chutes to one side, barrel into the shield"""
    part(p); L = min(.72, (ys - y0) * .72); box((bx, y0 + L / 2, bz), (w, L, h), 'dark'); box((bx, y0 + L * .30, bz + h / 2 + .022), (w * .8, L * .5, .044), 'gunwhite', ch=.012); box((bx, y0 - .02, bz), (w * .7, .05, h * .6), 'steel', skip='y+')
    for z in (-.055, .055): cyl((bx, y0 - .044, bz + z), (bx, y0 - .058, bz + z), .024, 'bright', 8, caps='end')
    cyl((bx, y0 + L, bz), (bx, y0 + L + .06, bz), .075, 'steel', 12, r1=.055, caps='start'); cyl((bx, y0 + L + .06, bz), (bx, ys, bz), .050, 'dark', 12, caps=None)
    for s in (-1, 1): cyl((bx + s * w * .36, y0 + L * .7, bz - h * .62), (bx + s * w * .36, ys, bz - h * .62), .028, 'steel', 8)
    box((bx, (y0 + ys) / 2 + .05, bz - h * .80), (w * 1.5, ys - y0 - .15, .04), 'paintd'); box((bx, ys, bz), (shield[0], .04, shield[1]), 'dark', skip='y+')
    label((bx - w / 2 - .001, y0 + L * .5, bz + .02), (0, -1, 0), (0, 0, 1), .10, .045, art); box((bx - feed * (w / 2 + .012), y0 + L * .34, bz - .03), (.024, .16, .05), 'red')
    for k, (yy, zz) in enumerate(((y0 + L * .52, bz + .05), (y0 + L * .74, bz - .035))):          # feed chutes: ribbed flat hoses
        a = V(bx + feed * w / 2, yy, zz); path = [a, a + V(feed * .07, 0, .03 - .03 * k), a + V(feed * .15, .01, -.03 - .03 * k), a + V(feed * .19, .02, -.16), a + V(feed * .20, .03, -.34)]
        for i, (q, r) in enumerate(zip(path, path[1:])):
            d = r - q; n = max(1, round(np.linalg.norm(d) / .055))
            for j in range(n): c = q + d * (j + .5) / n; an = math.degrees(math.atan2(d[2], d[0])); box(c, (np.linalg.norm(d) / n * .86, .12, .052), 'steel' if (i + j) % 2 else 'bright', rot(0, -an, 0))
    return [V(bx + feed * (w / 2 + .20), y0 + L * .52 + .03, bz - .29), V(bx + feed * (w / 2 + .20), y0 + L * .74 + .03, bz - .375)]


def shells(x, y, z, nx, nz, dx, dz, r, l, axis, rack='paintd', nose=False):
    """rack of rounds, bases towards the viewer; axis = direction the bases face"""
    d = V(*axis); d /= np.linalg.norm(d); s = np.cross(V(0, 0, 1), d)
    for i in range(nx):
        for j in range(nz):
            c = V(x, y, z) + s * (i - (nx - 1) / 2) * dx + V(0, 0, j * dz); cyl(c - d * l, c - d * .02, r * 1.12, rack, 10, caps=None); cyl(c - d * .06, c, r, 'brass', 10, caps='end', art='case'); cyl(c - d * .022, c - d * .008, r * 1.12, 'steel', 10, caps='end')


def bench(x, y0, y1, z, side, back=True, d=.40, n=None):
    """troop bench along a wall; side -1 left wall, +1 right"""
    n = n or max(1, round((y1 - y0) / .52)); w = (y1 - y0) / n
    for i in range(n):
        y = y0 + w * (i + .5); box((x - side * d / 2, y, z), (d, w - .03, .07), 'vinyl', ch=.022); box((x - side * d / 2, y, z - .05), (d - .05, w - .08, .03), 'dark', skip='z+')
        if back: box((x - side * .035, y, z + .28), (.06, w - .04, .38), 'vinyl', rot(0, side * 5, 0), ch=.022)
        tube([(x - side * .02, y - w * .32, z + .50), (x - side * .10, y - w * .30, z + .30), (x - side * .14, y - .04, z + .05)], .012, 'olive', 4); box((x - side * .14, y - .02, z + .042), (.05, .06, .014), 'steel')
    for y in (y0 + .06, (y0 + y1) / 2, y1 - .06): box((x - side * (d - .05), y, z / 2 + FLOOR_Z[0] / 2 - .03), (.03, .03, max(z - FLOOR_Z[0] - .06, .05)), 'steel', skip='z-,z+')


FLOOR_Z = [0.]


def ammobox(c, s=(.20, .30, .22), yaw=0, mat='olive'): R = rot(0, 0, yaw); box(c, s, mat, R, ch=min(s) * .06); box(V(*c) + V(0, 0, s[2] / 2 - .02), (s[0] * 1.03, s[1] * 1.03, .02), mat, R); handle(V(*c) + R @ V(0, -s[1] * .25, s[2] / 2), V(*c) + R @ V(0, s[1] * .25, s[2] / 2), (0, 0, .03), .007)


def bottle(x, y, z, h=.40, r=.06, wall=None):
    cyl((x, y, z), (x, y, z + h), r, 'red', 10, caps='start'); cyl((x, y, z + h), (x, y, z + h + .06), r, 'red', 10, r1=.022, caps=None); cyl((x, y, z + h + .06), (x, y, z + h + .11), .02, 'brass', 6)
    d = V(*(wall or (0, 1, 0))); d /= np.linalg.norm(d); a = math.degrees(math.atan2(d[1], d[0])); box(V(x, y, z + h + .122) - d * .03, (.11, .02, .016), 'dark', rot(0, 0, a))
    for k in (.2, .75): cyl((x, y, z + h * k), (x, y, z + h * k + .022), r * 1.06, 'dark', 10); box(V(x, y, z + h * k + .011) + d * (r + .018), (.05, .05, .022), 'dark', rot(0, 0, a))
    label(V(x, y, z + h * .5) - d * r * .97, np.cross(-d, V(0, 0, 1)) * -1, (0, 0, 1), r * 1.2, r * 1.5, 'ext')


def rifle(x, y, z, yaw=0):
    R = rot(0, 0, yaw); o = V(x, y, z); b = lambda c, s, r=None, m='dark', ch=0: box(o + R @ V(*c), s, m, R @ (np.eye(3) if r is None else r), ch=ch)
    b((0, 0, .20), (.045, .05, .20)); b((0, -.01, .045), (.035, .075, .14), rot(-10)); cyl(o + V(0, 0, .30), o + V(0, 0, .62), .012, 'dark', 6); b((0, .05, .17), (.025, .06, .11), rot(-18)); b((0, 0, .38), (.05, .05, .15), None, 'dark', .012)


def pipe(path, r=.012, mat='cable'): tube(path, r, mat, 5)


def cabinet(c, s, mat='paint', yaw=0, side='x', doors=1):
    """locker with raised doors and latches on the side facing the crew ('x-','x+','y-','y+')"""
    R = rot(0, 0, yaw); box(c, s, mat, R, ch=.012 if min(s) > .1 else 0); ax = 0 if side[0] == 'x' else 1; g = -1 if side[1] == '-' else 1; o = 1 - ax; w = s[o] / doors
    for i in range(doors):
        q = V(0, 0, 0); q[ax] = g * (s[ax] / 2 + .008); q[o] = -s[o] / 2 + w * (i + .5); e = V(0, 0, s[2] - .07); e[ax] = .016; e[o] = w - .05; box(V(*c) + R @ q, e, mat, R); q2 = q.copy(); q2[ax] += g * .014; q2[o] += w / 2 - .06; e2 = V(0, 0, .07); e2[ax] = .016; e2[o] = .025; box(V(*c) + R @ q2, e2, 'steel', R)


def driver(x, y, z, roof, wall, art='did', bars=True, slope=0):
    """driver's place: seat, bars or wheel, pedals, dash, three periscopes. y = seat centre."""
    box((x, y, z + .20), (.44, .46, .08), 'vinyl', rot(8), ch=.05); box((x, y - .30, z + .46), (.44, .08, .52), 'vinyl', rot(16), ch=.05); box((x, y, z + .08), (.30, .40, .16), 'dark', skip='z-'); unit((x, y + .92, z + .62), .42, .21, .10, art, face(0, -14))
    if bars:
        for s in (-1, 1): cyl((x + s * .24, y + .52, z), (x + s * .22, y + .40, z + .52), .014, 'steel', 6); cyl((x + s * .22, y + .40, z + .52), (x + s * .219, y + .385, z + .62), .021, 'rubber', 8)
    else:
        c = V(x, y + .48, z + .52); R = rot(-28); cyl(c, c + R @ V(0, .34, 0), .022, 'dark', 8); P = [c + R @ V(math.cos(t) * .19, 0, math.sin(t) * .19) for t in np.linspace(0, 2 * math.pi, 13)]; tube(P, .014, 'rubber', 6)
        for t in (0, 2.1, 4.2): cyl(c, c + R @ V(math.cos(t) * .18, 0, math.sin(t) * .18), .011, 'steel', 6)
    for k in (-.13, .10): box((x + k, y + .86, z + .13), (.10, .03, .17), 'steel', rot(-35))
    for k in (-1, 0, 1): box((x + k * .23, y + .42 - abs(k) * .05, roof - .06), (.17, .06, .10), 'dark', rot(0, 0, -k * 22), skip='z+'); box(V(x + k * .23, y + .385 - abs(k) * .05, roof - .062) + V(k * .0, 0, 0), (.135, .012, .055), 'glass', rot(0, 0, -k * 22))


def planrings(plan, c, levels):
    """copies of a counter-clockwise plan outline at (z, scale) about c"""
    return [[V(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z) for x, y in plan] for z, k in levels]


def turret(R, c, ring, zr, mat='paint', shelf='paintd', skirt=.07, roofmat=None):
    """turret walls and roof from plan rings, shelf out to the wall, and the race"""
    skin(R, mat); cap(R[-1], (c[0], c[1], R[-1][0][2]), roofmat or mat, flip=True); annulus(ring[0], ring[1], ring[2], [V(c[0] + (p[0] - c[0]) * 1.015, c[1] + (p[1] - c[1]) * 1.015, p[2]) for p in R[0]], R[0][0][2], shelf); ringgear(ring[0], ring[1], ring[2], zr, R[0][0][2], skirt=skirt)


def hull(sections, mat='paint', floor='paintd', floorz=None, ends=(True, True)):
    """hull from stations [(y, [(x, z) right side, bottom to top])]; mirrored"""
    H = [[V(x, y, z) for x, z in p] + [V(-x, y, z) for x, z in p[::-1]] for y, p in sections]; zf = min(p[0][1] for _, p in sections) + .04 if floorz is None else floorz
    skin(H, mat, flip=True, mats=lambda i, c: floor if c[2] < zf else mat)
    for h, e, fl in ((H[0], ends[0], True), (H[-1], ends[1], False)):
        if e: cap(h, (0, h[0][1], (h[0][2] + h[len(h) // 2 - 1][2]) / 2), mat, flip=fl)
    return H


def basket(cx, cy, r, z, ztop, posts=(35, 90, 145, 215, 325), tile=.5):
    """turret floor hung from the race"""
    P = circ(cx, cy, r, 24, z); tread(cx - r - .05, cx + r + .05, cy - r - .05, cy + r + .05, z, tile, inside=P); C = V(cx, cy, 0)
    for i in range(24):
        a, b = P[i], P[(i + 1) % 24]; o = lambda p, q: V(cx + (p[0] - cx) * 1.012, cy + (p[1] - cy) * 1.012, q); poly([b, a, V(a[0], a[1], z + .06), V(b[0], b[1], z + .06)], 'paintd', smooth=True); poly([o(a, z - .03), o(b, z - .03), o(b, z + .06), o(a, z + .06)], 'paintd', smooth=True); poly([V(a[0], a[1], z + .06), V(b[0], b[1], z + .06), o(b, z + .06), o(a, z + .06)][::-1], 'paintd'); poly([o(b, z - .03), o(a, z - .03), V(cx, cy, z - .03)], 'paintd')
    for d in posts: a = math.radians(d); box((cx + math.cos(a) * r * 1.0, cy + math.sin(a) * r * 1.0, (z + ztop) / 2), (.05, .028, ztop - z), 'paintd', rot(0, 0, d + 90), skip='z-')


def gunner(E, art='gcdp', panel=True):
    """panel, handles and seat under the sight, placed from the eye point"""
    x, y, z = E
    if panel: unit((x, y + .26, z - .47), .44, .20, .10, art, face(0, -38))
    grips(x, y + .10, z - .59); box((x, y + .24, z - .60), (.20, .18, .10), 'dark', ch=.02); seat(x, y - .17, z - .64, .40, .40); pedestal(x, y - .19, FLOOR_Z[0], z - .68)


def port(n, lo, hi, start=0, grip=True, reach=.30, cham=0):
    """Casing round one of DICE's firing-port sights (they only modelled its inside), with the hull opened behind it. n = outward direction."""
    ax = 0 if n[0] else 1; g = n[ax]; o = 1 - ax; lo, hi = V(*lo), V(*hi); i_, x_ = (lo[ax], hi[ax]) if g > 0 else (hi[ax], lo[ax]); e = .03; X = x_ + g * reach
    a0, a1, z0, z1 = lo[o], hi[o], lo[2], hi[2]; N = V(0, 0, 0); N[ax] = -g; K = V(0, 0, 0); K[o] = 1
    vol = [(-N, 99.), (N, -(i_ + g * .02) * g), (K, a1 + .006), (-K, -(a0 - .006)), ((0, 0, 1), z1 + .006), ((0, 0, -1), -(z0 - .006))]; punch(vol, start)
    P = lambda d, u, z: (lambda q: (q.__setitem__(ax, d), q.__setitem__(o, u), q.__setitem__(2, z), q)[3])(V(0, 0, 0))
    A = [(a0 - e, z0 - e), (a1 + e, z0 - e), (a1 + e, z1 + e), (a0 - e, z1 + e)]; B = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]; ctr = P(0, (a0 + a1) / 2, (z0 + z1) / 2)
    def add(q, want, m):
        f = np.cross(q[1] - q[0], q[2] - q[0]); poly(q if f @ want > 0 else q[::-1], m)
    for k in range(4):
        u, w, U, W = A[k], A[(k + 1) % 4], B[k], B[(k + 1) % 4]; out = P(0, (u[0] + w[0]) / 2, (u[1] + w[1]) / 2) - ctr
        add([P(i_, *u), P(i_, *w), P(X, *w), P(X, *u)], out, 'paintd'); add([P(i_, *u), P(i_, *w), P(i_, *W), P(i_, *U)], N, 'rubber')
    if cham:                                               # DICE's booth is octagonal: close its corners
        for k in range(4):
            U, L_, R_ = B[k], B[(k - 1) % 4], B[(k + 1) % 4]; t = lambda q: (U[0] + (q[0] - U[0]) / max(abs(q[0] - U[0]) + abs(q[1] - U[1]), 1e-9) * cham, U[1] + (q[1] - U[1]) / max(abs(q[0] - U[0]) + abs(q[1] - U[1]), 1e-9) * cham); add([P(i_, *U), P(i_, *t(R_)), P(i_, *t(L_))], N, 'rubber')
    c = P(i_ - g * .02, (a0 + a1) / 2, z1 + e + .012); sz = V(.07, .07, .045); sz[o] = a1 - a0 + .04; box(c, sz, 'pad', ch=.014)
    if grip:
        for q in (a0 - e - .03, a1 + e + .03): handle(P(i_ + g * .10, q, z0 + .06), P(i_ + g * .10, q, z1 - .06), -(-N) * .05, .009)
    OPEN.append(('port', P((i_ + x_) / 2, (a0 + a1) / 2, (z0 + z1) / 2), max(a1 - a0, z1 - z0) * .62))


def backbench(y0, y1, z, x=0., n=None, d=.40):
    """back-to-back centre bench, both rows facing out at the firing ports"""
    n = n or max(1, round((y1 - y0) / .5)); w = (y1 - y0) / n; f = FLOOR_Z[0]
    for i in range(n):
        y = y0 + w * (i + .5)
        for s in (-1, 1): box((x + s * (.05 + d / 2), y, z), (d, w - .03, .08), 'vinyl', ch=.024); box((x + s * .055, y, z + .28), (.07, w - .04, .42), 'vinyl', rot(0, s * 5, 0), ch=.024); tube([(x + s * .10, y - w * .3, z + .46), (x + s * .15, y - w * .28, z + .20), (x + s * .24, y - .04, z + .055)], .012, 'olive', 4); box((x + s * .25, y - .02, z + .046), (.05, .06, .014), 'steel')
    box((x, (y0 + y1) / 2, (z + f) / 2 - .02), (.30, y1 - y0 - .06, z - f - .04), 'paintd', skip='z-'); box((x, (y0 + y1) / 2, z + .52), (.05, y1 - y0, .03), 'steel')


def net(x, y0, y1, z0, z1, g):
    """stowage straps with kit on a side wall, g = -1 left wall, +1 right"""
    for y in np.linspace(y0, y1, 3): tube([(x, y, z0), (x - g * .10, y, (z0 + z1) / 2), (x, y, z1)], .011, 'olive', 4)
    n = max(1, round((y1 - y0) / .26)); w = (y1 - y0) / n
    for i in range(n): box((x - g * .055, y0 + w * (i + .5), (z0 + z1) / 2), (.10, w - .04, (z1 - z0) * .72), ('olive', 'vinyl')[i % 2], rot(0, 0, (-3, 4)[i % 2]), ch=.024)


def bulkhead(y, x0, x1, z0, z1, facing=1, mat='paint', t=.05, grille=True):
    box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), mat); w = min(.52, (x1 - x0) * .55)
    if grille: label(((x0 + x1) / 2, y + facing * (t / 2 + .002), (z0 + z1) / 2 + .02), (-facing, 0, 0), (0, 0, 1), w, w * .82, 'grille'); box(((x0 + x1) / 2, y + facing * (t / 2 + .004), (z0 + z1) / 2 + .02 + w * .45), (w + .08, .02, .035), 'steel'); box(((x0 + x1) / 2, y + facing * (t / 2 + .004), (z0 + z1) / 2 + .02 - w * .45), (w + .08, .02, .035), 'steel')


def finish():
    t = sum(len(p[2]) - 2 for p in polys); bad = sum(np.linalg.norm(sum(np.cross(p[2][i] - p[2][0], p[2][i + 1] - p[2][0]) for i in range(1, len(p[2]) - 1))) < 1e-9 for p in polys); print('RESULT polys', len(polys), 'tris', t, 'degenerate', bad)
