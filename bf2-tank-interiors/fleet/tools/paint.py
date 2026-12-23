"""Hand-painted look: DICE paint and metal laid on every plate, then airbrushed rims, seams, screws, chips and grime runs.
build/faces.npz + build/bake_ao.npy + DICE sheets -> build/paint.npy (sRGB, 0..1) and build/paint_mat.npy"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 2048
D = np.load('build/faces.npz'); mats = [str(m) for m in D['mats']]
ref = {k: np.asarray(Image.open('G:/BF2AbramsInterior/build/dice/ref/%s.png' % k).convert('RGB'), 'f4') / 255 for k in ('lav', 'btr', 'mi17', 'm1a2', 'tung', 'hmmwv', 'uh60', 't90')}
art = np.asarray(Image.open('build/art.png').convert('RGB'), 'f4') / 255
ao = np.load('build/bake_ao.npy').astype('f4')[:, :, 0].clip(0, 1)
rng = np.random.default_rng(11)


def noise(cell, seed):
    """512 px tiling noise, features about `cell` px, 0..1 with even spread."""
    r = np.random.default_rng(seed).random((512, 512)); f = np.fft.fft2(r); k = np.fft.fftfreq(512)
    g = np.exp(-((k[:, None] ** 2 + k[None] ** 2) * (cell * 2.2) ** 2)); a = np.fft.ifft2(f * g).real
    return (np.argsort(np.argsort(a.ravel())).reshape(512, 512) / 262144.).astype('f4')


N = {c: noise(c, c) for c in (2, 5, 14, 40)}
STREAK = (lambda a: a)(noise(3, 99))


def samp(img, u, v, wrap='mirror'):
    h, w = img.shape[:2]
    if wrap == 'mirror':
        u = np.abs((u % (2 * w)) - w); v = np.abs((v % (2 * h)) - h)
    x0 = np.floor(u).astype(int); y0 = np.floor(v).astype(int); fx, fy = (u - x0).astype('f4'), (v - y0).astype('f4')
    c = (lambda i, n: np.clip(i, 0, n - 1)) if wrap == 'mirror' else (lambda i, n: i % n)
    if img.ndim == 3: fx, fy = fx[:, None], fy[:, None]
    a = lambda y, x: img[c(y, h), c(x, w)]
    return (a(y0, x0) * (1 - fx) + a(y0, x0 + 1) * fx) * (1 - fy) + (a(y0 + 1, x0) * (1 - fx) + a(y0 + 1, x0 + 1) * fx) * fy


n2 = lambda c, u, v, m: samp(N[c], u * 512 / m, v * 512 / m, 'tile')      # noise tiling every m metres
crop = lambda k, x0, y0, x1, y1: ref[k][y0:y1, x0:x1]
CREAM = crop('lav', 748, 96, 872, 500); CREAM2 = crop('btr', 262, 90, 318, 480); LEATHER = crop('tung', 100, 120, 690, 215); STEELW = crop('mi17', 8, 690, 240, 850)
BRUSH = crop('tung', 100, 700, 900, 760); HUD = crop('m1a2', 285, 335, 505, 440); TAN = crop('hmmwv', 815, 325, 1000, 540); GREEN = crop('uh60', 520, 705, 592, 780); PANEL = crop('mi17', 372, 350, 630, 455)
#        crop, px per metre, target colour (sRGB), how much of DICE's own hue to keep, contrast, seams, screws, chip colour, chip amount
M = {
    'paint': (CREAM, 260, (.520, .530, .470), .35, .62, 1, 'r', (.30, .28, .24), .8), 'white': (CREAM, 260, (.550, .555, .490), .35, .62, 1, 'r', (.32, .30, .26), .9),
    'gunwhite': (CREAM, 280, (.485, .492, .440), .35, .75, 1, 's', (.34, .33, .31), 1.1), 'paintd': (CREAM2, 300, (.345, .365, .345), .5, .95, 1, 'r', (.50, .50, .47), .7),
    'steel': (STEELW, 300, (.360, .370, .372), .4, .60, 0, '', (.56, .57, .57), .9), 'bright': (BRUSH, 700, (.500, .505, .495), .3, 1.3, 0, '', (.74, .74, .71), .8),
    'dark': (HUD, 620, (.270, .276, .288), .6, .9, 1, 's', (.47, .47, .48), .9), 'olive': (TAN, 300, (.275, .290, .215), .25, 1.0, 1, 'r', (.50, .49, .40), .8),
    'black': (HUD, 600, (.060, .062, .066), .3, 1.0, 0, '', (.16, .16, .16), .3), 'rubber': (LEATHER, 900, (.135, .136, .138), .2, .5, 0, '', (.24, .24, .23), .5),
    'cable': (LEATHER, 900, (.145, .145, .142), .2, .5, 0, '', (.26, .25, .24), .4), 'brass': (TAN, 600, (.500, .400, .225), .2, 1.6, 0, '', (.74, .65, .42), .6),
    'red': (TAN, 460, (.400, .095, .070), .1, 1.5, 0, '', (.52, .47, .42), .9), 'vinyl': (LEATHER, 1150, (.240, .248, .195), .15, .62, 0, '', (.36, .36, .28), .5),
    'pad': (LEATHER, 1300, (.215, .175, .135), .15, .55, 0, '', (.36, .29, .21), .5), 'glass': (HUD, 600, (.150, .240, .235), .1, .8, 0, '', (.4, .5, .5), .2),
    'lamp': (CREAM, 500, (.880, .870, .780), .2, .6, 0, '', (.9, .9, .8), .0), 'mesh': (STEELW, 520, (.290, .295, .292), .4, .7, 0, '', (.52, .52, .50), .8)}
import os, sys; sys.path[:0] = ['G:/BF2AbramsInterior/fleet/tools', 'G:/BF2AbramsInterior/tools']; import model
for k_, c_ in model.PAL.items(): M[k_] = (*M[k_][:2], c_, *M[k_][3:])
LUM = lambda c: c @ np.array([.3, .59, .11], 'f4')
out = np.zeros((S, S, 3), 'f4'); cover = np.zeros((S, S), bool); matmap = np.full((S, S), 255, 'u1')
loop = D['loop']; fid = loop[:, 0].astype(int); start = np.searchsorted(fid, np.arange(len(D['mat']) + 1))
seg, sg = D['seg'][:, 1:].astype('f8'), D['seg'][:, 0].astype(int); order = np.argsort(sg, kind='stable'); seg, sg = seg[order], sg[order]
g0 = np.searchsorted(sg, np.arange(sg.max() + 2)); plate = {}


def plate_info(g, faces):
    """Hard edges of a plate, plus extra panel seams where one flat plate is very large."""
    s = seg[g0[g]:g0[g + 1]]; pts = np.concatenate([loop[start[f]:start[f + 1], 1:4] for f in faces]); nn = D['nrm'][faces]
    virt = np.zeros(len(s), bool); flat = len(nn) and (nn @ nn[0]).min() > .995
    if flat and len(s):
        L = np.linalg.norm(s[:, 3:] - s[:, :3], axis=1); a = (s[L.argmax(), 3:] - s[L.argmax(), :3]) / max(L.max(), 1e-9); b = np.cross(nn[0], a); c = pts.mean(0); ex = []
        for p, q in ((a, b), (b, a)):
            t = (pts - c) @ p; r = (pts - c) @ q
            if t.max() - t.min() > .72:
                k = round((t.max() - t.min()) / .48)
                for i in range(1, k):
                    o = c + p * (t.min() + (t.max() - t.min()) * i / k); ex.append(np.concatenate([o + q * r.min(), o + q * r.max()]))
        if ex: s = np.concatenate([s, ex]); virt = np.r_[virt, np.ones(len(ex), bool)]
    ext = np.linalg.norm(pts.max(0) - pts.min(0)) if len(pts) else 0
    return s, virt, flat, ext


members = {}
for f, g in enumerate(D['group']): members.setdefault(g, []).append(f)
texel = []
for f in range(len(D['mat'])):
    q = loop[start[f]:start[f + 1]]; P, T, A, n = q[:, 1:4], q[:, 4:6].copy(), q[:, 6:8], D['nrm'][f]; T[:, 1] = 1 - T[:, 1]; T *= S; name = mats[D['mat'][f]]
    x0, y0 = np.floor(T.min(0)).astype(int) - 2; x1, y1 = np.ceil(T.max(0)).astype(int) + 3; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S), min(y1, S)
    im = Image.new('L', (x1 - x0, y1 - y0)); ImageDraw.Draw(im).polygon([(a - x0 - .5, b - y0 - .5) for a, b in T], fill=1, outline=1); yy, xx = np.nonzero(np.asarray(im)); X, Y = xx + x0, yy + y0
    if not len(X): continue
    B = np.c_[X + .5, Y + .5, np.ones(len(X))]; H = np.c_[T, np.ones(len(T))]; W, *_ = np.linalg.lstsq(H, P, rcond=None); p = B @ W
    tx = np.linalg.norm(W[0])                                                  # metres per texel here
    cover[Y, X] = True; matmap[Y, X] = D['mat'][f]
    g = D['group'][f]
    if g not in plate: plate[g] = plate_info(g, members[g])
    s, virt, flat, ext = plate[g]; k = np.argmax(np.abs(n) + [0, 0, .001])
    h, v = ((p[:, 1], -p[:, 2]) if k == 0 else (p[:, 0], -p[:, 2]) if k == 1 else (p[:, 0], p[:, 1])); off = (g * 37 % 101) / 13.
    # nearest hard edge, in metres, and how far along it
    d = np.full(len(p), 9., 'f8'); t = np.zeros(len(p)); si = np.zeros(len(p), int)
    for i, e in enumerate(s):
        a, ab = e[:3], e[3:] - e[:3]; L2 = ab @ ab
        if L2 < 1e-10: continue
        tt = ((p - a) @ ab / L2).clip(0, 1); dd = np.linalg.norm(p - a - tt[:, None] * ab, axis=1); m = dd < d; d[m], t[m], si[m] = dd[m], tt[m], i
    rim = min(ext * .16, .075)
    if name == 'art':
        W2, *_ = np.linalg.lstsq(H, A, rcond=None); u = B @ W2; c = samp(art, u[:, 0] * S - .5, (1 - u[:, 1]) * S - .5, 'tile').astype('f4')
        c = c * (1 - .12 * np.exp(-d / max(rim * .5, 1e-4)))[:, None] * (.86 + .28 * n2(14, h + off, v, .5))[:, None]; out[Y, X] = c; continue
    tex, ppm, col, keep, con, seams, bolt, chip, ca = M[name]; col = np.array(col, 'f4'); mean = tex.reshape(-1, 3).mean(0)
    c = samp(tex, (h + off) * ppm, (v + off) * ppm); l = LUM(c) / LUM(mean); hue = c / np.maximum(LUM(c), .02)[:, None]; hue0 = mean / LUM(mean)
    c = col * (1 + (l - 1) * con).clip(.25, 2.0)[:, None] * (1 + (hue / hue0 - 1) * keep)
    big, mid, fine = n2(40, h + off, v, 2.4), n2(14, h, v + off, .9), n2(5, h + off, v + off, .34)
    c = c * (.87 + .24 * big)[:, None] * (.96 + .08 * mid)[:, None]
    # airbrushed rim: DICE's cockpits fall to ~85% over 3-5 cm (tools/edge_profile.py). No tight dark band: that reads as an ink outline
    r = max(rim, .004); c = c * (1 - .20 * np.exp(-(d / (r * .75)) ** 1.5) * (.15 + 1.5 * mid * big))[:, None]
    if flat and seams and ext > .16:
        lit = np.zeros(len(p)); wide = d < .05; up = np.array([0, 0, 1.]) - n * n[2]; up = up / np.linalg.norm(up) if np.linalg.norm(up) > .2 else np.array([-.6, .8, 0])
        a = s[si, :3]; ab = s[si, 3:] - a; L = np.linalg.norm(ab, axis=1); foot = a + ab * t[:, None]; inw = (p - foot) / np.maximum(d, 1e-6)[:, None]; al = ab / np.maximum(L, 1e-9)[:, None]
        big_plate = ext > .30; vs = virt[si]
        ins = np.where(vs, 0., .017 if big_plate else .010)                       # seam: dark groove with a caught-light lip under it
        sw = max(.0022, .7 * tx); g_ = np.exp(-((d - ins) / sw) ** 2) * (.0022 / sw) ** .5; lip = np.exp(-((d - ins - sw * 1.9) / (sw * .9)) ** 2); g_ = g_ * vs; lip = lip * vs; c = c * (1 - .34 * g_ * (.5 + .8 * mid))[:, None]; c = c + (lip * .050 * (.4 + mid) * np.where((inw @ up) < 0, .5, 1.2))[:, None]
        if bolt:
            pitch, R = (.105, .0062) if bolt == 'r' else (.16, .0082); R0, R = R, max(R, 1.7 * tx); inset = np.where(vs, .016, (.032 if big_plate else .019)); cnt = np.maximum(np.round(L / pitch), 1); step = L / cnt; along = t * L
            ds = along - (np.floor(along / step).clip(0, cnt - 1) + .5) * step; dv = d - inset; rr = np.hypot(ds, dv); ok = (L > .09); rel = al * ds[:, None] + inw * dv[:, None]; sh = (rel @ up) / R
            halo = np.exp(-(np.maximum(rr - R, 0) / (R * .55)) ** 2) * ok; c = c * (1 - .26 * (R0 / R) ** 1.5 * halo * (rr > R * .9))[:, None]
            on = (rr <= R) & ok
            if bolt == 's':                                                       # DICE's own cross-head screw
                sc = samp(crop('m1a2', 9, 8, 59, 58), (ds / R * .5 + .5) * 49, (dv / R * .5 + .5) * 49); c[on] = sc[on] * (.62 + .25 * LUM(col)) * (1 + .15 * sh[on])[:, None]
            else:
                c[on] = (c * (1.08 + .52 * sh * (rr / R))[:, None])[on]
            run = np.exp(-np.maximum(-(rel @ up) - R, 0) / .035) * (np.abs(np.einsum('ij,ij->i', rel, np.cross(up, n)[None].repeat(len(p), 0))) < R * .55) * ((rel @ up) < 0) * ok * (n[2] > -.5) * (abs(n[2]) < .6)
            c = c * (1 - .30 * run * (.3 + big))[:, None]
    # chips and rubbed edges
    wear = ((mid - .50) * 3).clip(0, 1) * ((fine - .38) * 4).clip(0, 1); size = min(1., ext / .30) * min(1., rim / .030)
    e = (np.exp(-d / .0035) * wear * ca * (.25 + .55 * size)).clip(0, .75)[:, None]   # rubbed along the edge in stretches, not speckled
    c = c * (1 - e) + np.array(chip, 'f4') * (.8 + .4 * fine)[:, None] * e
    # grime: soft hand smears, runs down upright plates, dirt low in the hull
    grime = np.array([.105, .090, .065], 'f4'); sm = ((n2(14, h * 1.0, v * 2.2 + off, 1.1) - .66) * 2.2).clip(0, 1) * .20
    if abs(n[2]) < .6:
        st = n2(5, h + off + .012 * n2(14, h, v, .7), v * .10, 1.05); top = np.exp(-((p[:, 2].max() if ext < .1 else P[:, 2].max()) - p[:, 2]).clip(0) / .16); sm = sm + ((st - .66) * 2.6).clip(0, 1) * (.06 + .34 * top)
    sm = sm + ((model.GRIME - p[:, 2]) / .55).clip(0, 1) * (.12 + .30 * big)
    if name in ('lamp', 'glass'): sm = sm * .3
    sm = sm.clip(0, .72)[:, None]; c = c * (1 - sm) + (c * .35 + grime * .65) * sm
    out[Y, X] = c

# contact dirt from the occlusion bake, then bleed plates outward so mips stay clean
occ = 1 - ao; paint = out * (1 - .40 * occ)[..., None]; done = cover.copy()
for _ in range(10):
    acc = np.zeros_like(paint); w = np.zeros((S, S), 'f4')
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        m = np.roll(done, (dy, dx), (0, 1)); acc += np.roll(paint, (dy, dx), (0, 1)) * m[..., None]; w += m
    new = ~done & (w > 0); paint[new] = acc[new] / w[new][:, None]; done |= new
np.save('build/paint.npy', paint.clip(0, 1).astype('f2')); np.save('build/paint_mat.npy', matmap)
Image.fromarray((paint.clip(0, 1) * 255).astype('u1')).save('build/paint.png'); print('painted', cover.mean().round(3), 'mean', paint[cover].mean().round(3))
