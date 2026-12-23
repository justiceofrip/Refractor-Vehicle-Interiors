"""Instrument and placard sheet built from DICE's own cockpit artwork (read from the installed game).
Keeps the panel layout in build/art.json, so the model's art UVs do not move."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

S = 2048
R = json.load(open('build/art.json'))
src = {k: Image.open('build/dice/ref/%s.png' % k).convert('RGB') for k in ('uh60', 'mi17', 'ah1z', 'z8', 'lav', 'm1a2', 'tung', 'btr', 'hmmwv', 'm6', 't90')}
sheet = Image.new('RGB', (S, S), (28, 29, 29)); emit = Image.new('RGB', (S, S))
rng = np.random.default_rng(5)


def cut(k, box, size=None, gain=1.0, sat=1.0):
    i = src[k].crop(box)
    if gain != 1: i = i.point(lambda v: min(255, int(v * gain)))
    if sat != 1: i = ImageEnhance.Color(i).enhance(sat)
    return i.resize(size, Image.BICUBIC) if size else i


def disc(k, cx, cy, r, d, gain=1.0):
    i = cut(k, (cx - r, cy - r, cx + r, cy + r), (d, d), gain); m = Image.new('L', (d * 4, d * 4)); ImageDraw.Draw(m).ellipse((4, 4, d * 4 - 4, d * 4 - 4), fill=255)
    return i, m.resize((d, d), Image.LANCZOS)


def plate(w, h, k='m1a2', box=(285, 335, 500, 440), gain=1.0, screws=True, sc=22):
    """DICE plate metal, mirrored to size, airbrushed dark at the rim, their cross screws in the corners."""
    t = np.asarray(cut(k, box), 'f4'); yy, xx = np.mgrid[0:h, 0:w]
    mir = lambda a, n: np.where((a // n) % 2 == 0, a % n, n - 1 - a % n)
    a = t[mir((yy * .75).astype(int), t.shape[0]), mir((xx * .75).astype(int), t.shape[1])] * gain
    e = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype('f4')
    a = a * (1 - .55 * np.exp(-e / 13))[..., None]
    a = a + (28 * np.exp(-((e - 5) / 1.5) ** 2) * (yy < h / 2))[..., None]
    i = Image.fromarray(a.clip(0, 255).astype('u1'))
    if screws:
        s, m = disc('m1a2', 34, 33, 25, sc, .8)
        for x in (9, w - sc - 9):
            for y in (9, h - sc - 9): i.paste(s, (x, y), m)
    return i


def inset(p, i, xy):
    """Drop a piece into a plate with the soft black recess DICE paints around instruments."""
    x, y = xy; w, h = i.size; m = Image.new('L', p.size); ImageDraw.Draw(m).rectangle((x - 4, y - 3, x + w + 3, y + h + 5), fill=235)
    p.paste((6, 6, 7), (0, 0), m.filter(ImageFilter.GaussianBlur(4))); p.paste(i, xy)


def worn(p, thresh=.30, amount=.8, seed=0):
    """Lift painted lettering off in patches."""
    n = Image.fromarray((np.random.default_rng(seed).random((p.size[1] // 3 + 1, p.size[0] // 3 + 1)) * 255).astype('u1')).resize(p.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(n, 'f4') / 255
    return Image.fromarray(((a > thresh) * 255 * amount + (a <= thresh) * 60).astype('u1'))


def text(p, xy, t, size, col, seed=0, f='arialbd.ttf'):
    m = Image.new('L', p.size); ImageDraw.Draw(m).text(xy, t, 255, ImageFont.truetype('C:/Windows/Fonts/' + f, size), 'mm')
    w = worn(p, seed=seed); m = Image.fromarray((np.asarray(m, 'f4') * np.asarray(w, 'f4') / 255).astype('u1')).filter(ImageFilter.GaussianBlur(.7))
    p.paste(col, (0, 0), m)


def put(name, make, glow=0.0):
    x0, y0, x1, y1 = R[name]; X, Y = round(x0 * S) - 1, round((1 - y1) * S) - 1; w, h = round((x1 - x0) * S) + 2, round((y1 - y0) * S) + 2
    i = make(w, h); i = i if i.size == (w, h) else i.resize((w, h), Image.BICUBIC)
    sheet.paste(i, (X, Y))
    if glow:                                           # only lit greens and ambers glow, softly
        a = np.asarray(i, 'f4') / 255; g = (a[..., 1] - a[..., 0] * .5 - a[..., 2] * .55).clip(0, 1) * 2.4 * glow
        b = ((a[..., 0] - a[..., 2] * 1.6 - .25).clip(0, 1) * (a[..., 1] > .25)) * 1.5 * glow
        emit.paste(Image.fromarray((a * np.maximum(g, b).clip(0, 1)[..., None] * 255).astype('u1')), (X, Y))


def cid(w, h):
    p = plate(w, h); inset(p, cut('ah1z', (2, 242, 194, 396), (392, 316), 1.55), (28, 40)); inset(p, cut('lav', (92, 98, 307, 308), (128, 126), .62), (446, 52))
    inset(p, cut('m1a2', (388, 0, 510, 55), (128, 66), .75), (446, 206)); inset(p, cut('m1a2', (132, 2, 342, 54), (206, 48)), (28, 374)); inset(p, cut('uh60', (252, 268, 354, 292), (128, 32), 1.4), (446, 296))
    return p


def gcdp(w, h):
    p = plate(w, h); inset(p, cut('uh60', (2, 386, 120, 508), (258, 240), 1.7), (34, 28)); inset(p, cut('uh60', (252, 165, 356, 212), (212, 92), 1.05), (314, 30))
    inset(p, cut('m1a2', (132, 2, 342, 54), (212, 50)), (314, 140)); inset(p, cut('uh60', (252, 268, 354, 292), (212, 46), 1.5), (314, 208)); return p


def did(w, h):
    p = plate(w, h)
    for cx, cy, r, x, y, d in ((255, 778, 44, 40, 34, 210), (300, 707, 31, 266, 40, 118), (322, 828, 31, 266, 172, 104), (190, 728, 31, 392, 40, 118), (190, 830, 31, 392, 172, 104)):
        q = Image.new('L', p.size); ImageDraw.Draw(q).ellipse((x - 5, y - 4, x + d + 5, y + d + 7), fill=235); p.paste((5, 5, 5), (0, 0), q.filter(ImageFilter.GaussianBlur(4)))
        i, m = disc('hmmwv', cx, cy, r, d, .85); p.paste(i, (x, y), m)
    inset(p, cut('btr', (404, 165, 452, 312), (44, 134), .9), (532, 82)); return p


def conn(w, h):
    p = plate(w, h, 'mi17', (380, 30, 560, 100), .8)
    for i in range(6): inset(p, cut('mi17', (313, 583, 401, 677), (56, 58), 1.1), (24 + i % 3 * 78, 32 + i // 3 * 80))
    return p


def case(w, h):
    p = cut('mi17', (268, 8, 357, 97), (w, h), .92); a = np.asarray(p, 'f4') * np.array([1.0, .93, .78]); p = Image.fromarray(a.clip(0, 255).astype('u1'))
    i, m = disc('mi17', 312, 52, 20, 64, .75); p.paste(Image.fromarray((np.asarray(i, 'f4') * [1.05, .86, .52]).clip(0, 255).astype('u1')), (w // 2 - 32, h // 2 - 32), m); text(p, (w // 2, 66), '120MM  M829', 17, (38, 36, 32), 3); return p


def stencil(lines, sizes, col, k, box, gain):
    def f(w, h):
        p = plate(w, h, k, box, gain, False)
        a = np.asarray(cut(k, box, (w, h), gain, .55), 'f4'); a = a / a.mean((0, 1)) * np.array([133, 135, 121]) * .5 + np.array([133, 135, 121]) * .5; p = Image.fromarray(a.astype('u1'))
        for i, (t, s) in enumerate(zip(lines, sizes)): text(p, (w / 2, h * (i + .62) / (len(lines) + .2)), t, s, col, i)
        return p
    return f


def dataplate(box, gain=1.0):
    return lambda w, h: cut('hmmwv', box, (w, h), gain)


def tile(k, box, nx, ny, gain):
    def f(w, h):
        a = np.asarray(cut(k, box, (round(w / nx), round(h / ny)), gain)); return Image.fromarray(np.tile(a, (ny + 1, nx + 1, 1))[:h, :w])
    return f


CREAM = (752, 100, 868, 300)
put('cid', cid, 1); put('gcdp', gcdp, 1); put('did', did, .7); put('conn', conn); put('case', case)
put('tis', lambda w, h: cut('ah1z', (385, 690, 486, 768), (w, h), 1.15))
put('radio', lambda w, h: cut('uh60', (494, 612, 612, 670), (w, h), 1.75), 1)
put('icom', lambda w, h: cut('ah1z', (186, 921, 274, 1012), (w, h), .95))
put('swA', lambda w, h: cut('uh60', (122, 386, 240, 508), (w, h), 1.8), 1)
put('swB', lambda w, h: cut('ah1z', (2, 560, 70, 650), (w, h), 1.2))
put('loader', lambda w, h: cut('ah1z', (492, 696, 572, 768), (w, h), 1.2))
put('master', lambda w, h: cut('uh60', (4, 306, 118, 380), (w, h), 2.2), 1)
put('brk', lambda w, h: cut('uh60', (2, 200, 170, 296), (w, h), 1.7))
put('plate', dataplate((57, 523, 119, 550), 1.0)); put('ext', dataplate((224, 664, 262, 706), 1.15))
put('warn_recoil', lambda w, h: cut('mi17', (632, 720, 684, 734), (w, h), .95)); put('warn_door', dataplate((302, 569, 374, 599), 1.1))
put('ready', stencil(('READY', '120MM  17 RDS'), (42, 18), (44, 42, 38), 'lav', CREAM, .80)); put('semi', stencil(('SEMI-READY', '120MM  17 RDS'), (36, 18), (44, 42, 38), 'lav', CREAM, .80))
put('gps', lambda w, h: cut('m1a2', (272, 446, 420, 490), (w, h), .80, .45))
put('kbd', tile('tung', (612, 912, 736, 984), 2, 1, 1.1)); put('grille', tile('hmmwv', (20, 808, 100, 838), 1, 2, .8))
def tread(w, h):                                       # diamond plate with its painted shading levelled out, so it repeats cleanly
    i = src['mi17'].crop((40, 905, 210, 1000)); a = np.asarray(i, 'f4'); b = np.asarray(i.filter(ImageFilter.GaussianBlur(16)), 'f4'); a = a / np.maximum(b, 8) * b.mean((0, 1)) * 1.25
    i = Image.fromarray(a.clip(0, 255).astype('u1')).resize((w // 2, h // 3), Image.BICUBIC); a = np.asarray(i); a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1], a], 0); return Image.fromarray(a)


put('tread', tread); put('teeth', lambda w, h: Image.fromarray(np.tile(np.asarray(cut('mi17', (536, 747, 620, 868), (128, h), .75)), (1, 5, 1))[:, :w])); put('hazard', lambda w, h: plate(w, h, screws=False))
sheet.save('build/art.png'); emit.filter(ImageFilter.GaussianBlur(1.0)).save('build/art_emit.png'); i = sheet.crop((0, 0, 2048, 1830)); i.thumbnail((1500, 1500)); i.save('build/dice/art_small.png'); print('art done')
