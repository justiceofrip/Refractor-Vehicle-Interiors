"""Instrument sheets for the Russian and Chinese vehicles: same slots as the Abrams sheet, cut from DICE's own Russian / Chinese cockpit textures.
Writes fleet/art/<set>.png and <set>_emit.png; the US set is the Abrams sheet."""
import sys, os, zipfile, io, shutil
os.chdir('G:/BF2AbramsInterior'); os.makedirs('fleet/art', exist_ok=True)
src_ = open('tools/make_art.py', encoding='utf8').read(); ns = {}; exec(compile(src_[:src_.index("CREAM = (752")], 'make_art', 'exec'), ns)
Image, ImageDraw, ImageFilter, np = ns['Image'], ns['ImageDraw'], ns['ImageFilter'], ns['np']; S = ns['S']
Z = zipfile.ZipFile('G:/Battlefield 2/mods/bf2/Objects_client.zip'); N = {n.lower(): n for n in Z.namelist()}
for k, p in dict(havoc='air/ahe_havoc/textures/ahe_havoc_cockpit_c', z10='air/ahe_z10/textures/ahe_z10_cockpit_c', j10='air/air_j10/textures/air_j10_cockpit_c', t98='land/tnk_type98/textures/tnk_type98_hud_c', vod='land/jep_vodnik/textures/jep_vodnik_cockpit_c', wz='land/apc_wz551/textures/apc_wz551_hud_c').items():
    ns['src'][k] = Image.open(io.BytesIO(Z.read(N['vehicles/%s.dds' % p]))).convert('RGB')
cut, disc, plate, inset, text, put, tile = (ns[k] for k in ('cut', 'disc', 'plate', 'inset', 'text', 'put', 'tile'))
tread_src = src_[src_.index('def tread(w, h):'):src_.index("put('tread', tread)")]; exec(compile(tread_src, 'tread', 'exec'), ns)
def begin(): ns['sheet'] = Image.new('RGB', (S, S), (28, 29, 29)); ns['emit'] = Image.new('RGB', (S, S))
def end(k):
    ns['sheet'].save('fleet/art/%s.png' % k); ns['emit'].filter(ImageFilter.GaussianBlur(1.0)).save('fleet/art/%s_emit.png' % k); i = ns['sheet'].crop((0, 0, 2048, 1300)); i.thumbnail((1500, 1500)); i.save('build/tmp/art_%s.png' % k); print(k, 'done')
def rnd(p, k, cx, cy, r, x, y, d, g=1.0):
    q = Image.new('L', p.size); ImageDraw.Draw(q).ellipse((x - 5, y - 4, x + d + 5, y + d + 7), fill=235); p.paste((5, 5, 5), (0, 0), q.filter(ImageFilter.GaussianBlur(4))); i, m = disc(k, cx, cy, r, d, g); p.paste(i, (x, y), m)
def words(lines, tint, font, base):
    def f(w, h):
        a = np.asarray(cut(*base[:2], (w, h), base[2], .55), 'f4'); a = a / a.mean((0, 1)) * np.array(tint) * .5 + np.array(tint) * .5; p = Image.fromarray(a.clip(0, 255).astype('u1'))
        for i, (t, s) in enumerate(lines): text(p, (w / 2, h * (i + .62) / (len(lines) + .2)), t, s, (44, 42, 38), i, font)
        return p
    return f
def shell_base(label):
    def f(w, h):
        p = cut('mi17', (268, 8, 357, 97), (w, h), .92); a = np.asarray(p, 'f4') * np.array([1.0, .93, .78]); p = Image.fromarray(a.clip(0, 255).astype('u1')); i, m = disc('mi17', 312, 52, 20, 64, .75)
        p.paste(Image.fromarray((np.asarray(i, 'f4') * [1.05, .86, .52]).clip(0, 255).astype('u1')), (w // 2 - 32, h // 2 - 32), m); text(p, (w // 2, 66), label, 17, (38, 36, 32), 3); return p
    return f
def common(cal):
    put('case', shell_base(cal)); put('tread', ns['tread']); put('hazard', lambda w, h: PL(w, h, screws=False))
    put('teeth', lambda w, h: Image.fromarray(np.tile(np.asarray(cut('mi17', (536, 747, 620, 868), (128, h), .75)), (1, 5, 1))[:, :w])); put('grille', tile('hmmwv', (20, 808, 100, 838), 1, 2, .8))
# ---- Russian
B_ = ('mi17', (380, 30, 560, 100), 1.0)
begin(); PL = lambda w, h, screws=True, gain=1.0: plate(w, h, 't90', (150, 20, 250, 90), gain, screws)
def cid(w, h):
    p = PL(w, h); inset(p, cut('havoc', (612, 2, 754, 160), (372, 330), 1.5), (30, 38)); inset(p, cut('havoc', (271, 139, 343, 197), (140, 112), 1.3), (436, 44)); inset(p, cut('havoc', (693, 547, 791, 607), (140, 84), 1.2), (436, 186)); rnd(p, 'havoc', 379, 166, 30, 452, 296, 108, 1.2); return p
def gcdp(w, h):
    p = PL(w, h); rnd(p, 'havoc', 379, 166, 30, 28, 26, 116, 1.25); rnd(p, 'havoc', 379, 240, 30, 28, 158, 112, 1.25); inset(p, cut('havoc', (466, 4, 604, 160), None, 1.4).rotate(90, expand=True).resize((190, 170), Image.BICUBIC), (170, 58)); inset(p, cut('havoc', (271, 192, 343, 252), (150, 118), 1.3), (386, 30)); inset(p, cut('havoc', (693, 547, 791, 607), (150, 88), 1.2), (386, 172)); return p
def did(w, h):
    p = PL(w, h)
    for k, cx, cy, r, x, y, d in (('vod', 740, 625, 70, 36, 34, 214), ('vod', 890, 545, 68, 276, 40, 112), ('vod', 876, 678, 52, 276, 170, 108), ('vod', 800, 784, 52, 404, 40, 112), ('vod', 922, 786, 52, 404, 170, 108)): rnd(p, k, cx, cy, r, x, y, d, .95)
    inset(p, cut('btr', (404, 165, 452, 312), (44, 134), .9), (538, 82)); return p
put('cid', cid, 1); put('gcdp', gcdp, 1); put('did', did, .5); common('125MM')
put('conn', lambda w, h: [p := PL(w, h, gain=.8), [inset(p, cut('mi17', (313, 583, 401, 677), (56, 58), 1.1), (24 + i % 3 * 78, 32 + i // 3 * 80)) for i in range(6)]][0])
put('tis', lambda w, h: cut('havoc', (24, 783, 472, 953), (w, h), 1.5)); put('radio', lambda w, h: cut('btr', (776, 334, 964, 434), (w, h), 1.15), .6); put('icom', lambda w, h: cut('havoc', (701, 822, 774, 929), (w, h), 1.6))
put('swA', lambda w, h: cut('mi17', (384, 130, 640, 340), (w, h), 1.15), .6); put('swB', lambda w, h: cut('havoc', (113, 216, 192, 315), (w, h), 1.3)); put('loader', lambda w, h: cut('tung', (298, 782, 458, 892), (w, h), 1.1), .5)
def master(w, h):
    p = PL(w, h); inset(p, cut('tung', (298, 792, 618, 886), (w - 60, 96), 1.1), (30, 34))
    for i, cy in enumerate((189, 240, 291)): rnd(p, 'btr', 425, cy, 21, 44 + i * 92, 152, 72, 1.0)
    return p
put('master', master, .6); put('brk', lambda w, h: cut('havoc', (496, 819, 693, 917), (w, h), 1.6)); put('plate', lambda w, h: words([('ЗАВОД № 9', 32), ('№ 0417   1996', 22)], (128, 124, 108), 'arialbd.ttf', B_)(w, h)); put('ext', lambda w, h: cut('hmmwv', (224, 664, 262, 706), (w, h), 1.15))
put('warn_recoil', words([('НЕ СТОЯТЬ', 30), ('ЗА ОРУДИЕМ', 26)], (170, 60, 46), 'arialbd.ttf', B_)); put('warn_door', words([('ЗАКРЫТЬ', 34), ('ЛЮК', 34)], (150, 150, 138), 'arialbd.ttf', B_))
put('ready', words([('БОЕКОМПЛЕКТ', 34), ('125 ММ  22 ВЫСТР.', 20)], (133, 138, 126), 'arialbd.ttf', B_)); put('semi', words([('ПАТРОНЫ', 36), ('7,62 ММ  250', 22)], (133, 138, 126), 'arialbd.ttf', B_))
put('gps', lambda w, h: cut('m1a2', (272, 446, 420, 490), (w, h), .80, .45)); put('kbd', tile('tung', (612, 912, 736, 984), 2, 1, 1.1)); end('ru')
# ---- Chinese
begin(); PL = lambda w, h, screws=True, gain=1.0: plate(w, h, 't98', (18, 322, 62, 400) if False else (70, 330, 125, 440), gain * .72, screws)
def cid(w, h):
    p = PL(w, h); inset(p, cut('z10', (55, 63, 268, 228), (380, 316), 2.1), (30, 42)); inset(p, cut('z10', (47, 740, 158, 816), (140, 104), 1.2), (440, 44)); rnd(p, 'z10', 954, 74, 52, 446, 172, 126, 1.1); inset(p, cut('z10', (465, 625, 523, 709), (76, 100), 1.2), (470, 316)); return p
def gcdp(w, h):
    p = PL(w, h); inset(p, cut('z10', (756, 16, 874, 134), (210, 214), 1.5), (32, 40)); rnd(p, 'z10', 421, 686, 42, 272, 28, 116, 1.4); rnd(p, 'z10', 820, 334, 38, 272, 160, 110, 1.4); inset(p, cut('z10', (268, 383, 331, 488), (128, 200), 1.4), (412, 44)); return p
def did(w, h):
    p = PL(w, h)
    for k, cx, cy, r, x, y, d in (('z10', 421, 686, 42, 36, 34, 214), ('z10', 820, 334, 38, 276, 40, 112), ('z10', 720, 244, 48, 276, 170, 108), ('j10', 284, 171, 23, 404, 40, 112), ('j10', 442, 171, 23, 404, 170, 108)): rnd(p, k, cx, cy, r, x, y, d, 1.35)
    inset(p, cut('z10', (501, 744, 591, 912), (44, 150), 1.5), (538, 74)); return p
put('cid', cid, 1); put('gcdp', gcdp, 1); put('did', did, .5); common('125MM')
put('conn', lambda w, h: [p := PL(w, h, gain=.9), [inset(p, cut('t98', (2, 322, 62, 380), (56, 58), .8), (24 + i % 3 * 78, 32 + i // 3 * 80)) for i in range(6)]][0])
put('tis', lambda w, h: cut('j10', (248, 301, 330, 340), (w, h), 1.7)); put('radio', lambda w, h: cut('j10', (400, 306, 492, 348), (w, h), 1.7), .6); put('icom', lambda w, h: cut('z10', (16, 280, 160, 430), (w, h), 1.7))
put('swA', lambda w, h: cut('z8', (240, 300, 580, 540), (w, h), 1.15), .6); put('swB', lambda w, h: cut('z10', (268, 383, 331, 488), (w, h), 1.4)); put('loader', lambda w, h: cut('z10', (31, 898, 150, 1008), (w, h), 1.4), 1)
def master(w, h):
    p = PL(w, h); b = [(890, 4, 1016, 102), (890, 103, 1016, 203), (890, 205, 1016, 305), (890, 306, 1016, 405)]; q = (w - 60) // 4
    for i, c in enumerate(b): inset(p, cut('wz', c, (q, h - 70), .85), (18 + i * (q + 8), 35))
    return p
put('master', master, .5); put('brk', lambda w, h: cut('j10', (352, 306, 400, 346), (w, h), 1.6)); put('plate', lambda w, h: cut('wz', (606, 61, 877, 158), (w, h), 1.0)); put('ext', lambda w, h: cut('hmmwv', (224, 664, 262, 706), (w, h), 1.15)); CJ = 'msyhbd.ttc' if os.path.exists('C:/Windows/Fonts/msyhbd.ttc') else 'simhei.ttf'; B_ = ('t98', (70, 330, 125, 440), .8)
put('warn_recoil', words([('危险  后坐', 40)], (170, 60, 46), CJ, B_)); put('warn_door', words([('关好舱门', 44)], (150, 150, 138), CJ, B_)); put('ready', words([('弹药', 44), ('125 毫米', 26)], (128, 136, 122), CJ, B_)); put('semi', words([('机枪弹', 44), ('7.62 毫米', 26)], (128, 136, 122), CJ, B_))
put('gps', lambda w, h: cut('m1a2', (272, 446, 420, 490), (w, h), .80, .45)); put('kbd', tile('z10', (47, 740, 158, 816), 2, 1, 1.1)); end('cn')
shutil.copy('build/art.png', 'fleet/art/us.png'); shutil.copy('build/art_emit.png', 'fleet/art/us_emit.png')
