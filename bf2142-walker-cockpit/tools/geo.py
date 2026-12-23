"""Geometry helpers (axes: x right, y forward, z up, metres; counter-clockwise = front face)."""
import json
import math
import numpy as np
ART = json.load(open('build/art.json'))
V = lambda *a: np.array(a, float)
polys = []       # (part, material, verts Nx3, uvs or None, smooth)
_part = 0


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


