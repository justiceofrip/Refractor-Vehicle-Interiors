"""The gun-camera screen's texture: glass (rows 0..512, see-through) and the bezel (rows 512..), built from DICE's own cockpit monitor."""
import io, struct, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = 'G:/BF2AbramsInterior/'; S = 1024; rng = np.random.default_rng(5)
LANG = sys.argv[1]
T = dict(us=("TV", 'GUN CAM', 'STAB', "GUNNER'S TV SIGHT", 'BRT CON FOV DAY TI STAB LRF PWR', 'lucon.ttf', 'arialbd.ttf'),
         ru=('ТВ', 'ПРИЦЕЛ', 'СТАБ', 'ТЕЛЕВИЗИОННЫЙ ПРИЦЕЛ', 'ЯРК КОН ПОЛЕ ДЕНЬ ТЕПЛ СТАБ ДАЛН СЕТЬ', 'lucon.ttf', 'arialbd.ttf'),
         cn=('电视', '炮长镜', '稳定', '炮长电视瞄准镜', '亮度 对比 视场 白天 热像 稳定 测距 电源', 'msyh.ttc', 'msyhbd.ttc'))[LANG]
art = Image.open(R + 'build/art.png').convert('RGB')
# ---- glass
W, H = S * 2, 512 * 2; y, x = np.mgrid[0:H, 0:W].astype('f4'); u, v = (x + .5) / W * 2 - 1, (y + .5) / H * 2 - 1
def rbox(m, r):                                            # signed distance in half-heights to a rounded rectangle m inside the edge
    a = W / H; qx, qy = abs(u) * a - (a - m - r), abs(v) - (1 - m - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
d = rbox(.035, .16); sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
rgb = np.zeros((H, W, 3), 'f4'); al = np.zeros((H, W), 'f4')
def over(col, a):
    """lay colour col with opacity a over what is there"""
    global rgb, al
    a = np.clip(a, 0, 1); n = a + al * (1 - a); c = np.asarray(col, 'f4') / 255
    rgb = np.where(n[..., None] > 1e-5, (c * a[..., None] + rgb * (al * (1 - a))[..., None]) / np.maximum(n, 1e-5)[..., None], c); al = n
over((74, 104, 92), np.full((H, W), .15, 'f4'))                                      # phosphor haze: blacks never go black on a tube
over((150, 185, 170), .10 * np.exp(-((u * .9 + v * .55 + .62) / .16) ** 2) + .05 * np.exp(-((u * .9 + v * .55 + .25) / .07) ** 2))      # room light on the glass
line = .5 + .5 * np.cos(2 * np.pi * (y + .5) / 8); over((4, 9, 8), .25 * line ** 1.5)   # 128 scan lines
over((8, 14, 12), .10 * np.exp(-((v - .38) / .10) ** 2))                               # a slow rolling band, standing still
g = np.asarray(Image.fromarray((rng.random((H // 4, W // 4)) * 255).astype('u1')).resize((W, H), Image.BILINEAR), 'f4') / 255; over((160, 190, 175), .07 * np.maximum(g - .5, 0) * 2)
# markings keep to the edges, the game's own crosshair owns the middle
ov = Image.new('L', (W, H), 0); D = ImageDraw.Draw(ov); f = ImageFont.truetype('C:/Windows/Fonts/' + T[5], 44)
for sx in (0, 1):
    for sy in (0, 1):
        X, Y = (150, W - 150)[sx], (120, H - 120)[sy]; dx, dy = (1, -1)[sx], (1, -1)[sy]; D.line([(X + dx * 110, Y), (X, Y), (X, Y + dy * 80)], fill=255, width=7)
for i in range(9): yy = H / 2 + (i - 4) * 64; D.line([(W - 150, yy), (W - 150 - (58 if i % 4 == 0 else 30), yy)], fill=255, width=6)
D.text((180, H - 200), T[1], font=f, fill=255); D.text((180, 150), T[0], font=f, fill=255); D.text((W - 180, H - 200), T[2], font=f, fill=255, anchor='ra')
halo = np.asarray(ov.filter(ImageFilter.GaussianBlur(7)), 'f4') / 255; o_ = np.asarray(ov.filter(ImageFilter.GaussianBlur(1.6)), 'f4') / 255
over((3, 10, 6), .55 * np.clip(halo * 1.6, 0, 1)); over((92, 214, 120), .80 * o_ * (.72 + .28 * (1 - line)))
over((4, 7, 6), .62 * sm(-.34, 0, d) ** 1.6); over((90, 130, 112), .16 * np.exp(-((d + .035) / .022) ** 2)); over((5, 6, 6), sm(-.018, .004, d))
glass = np.dstack([rgb, al]); pm = glass.copy(); pm[..., :3] *= al[..., None]
pm = pm.reshape(512, 2, S, 2, 4).mean((1, 3)); glass = np.dstack([pm[..., :3] / np.maximum(pm[..., 3:], 1e-4), pm[..., 3]])
# ---- bezel: DICE's monitor surround, stretched in nine pieces
BW, BH, BI, BJ = 1024, 400, 85, 45                          # panel, and its margins round the glass
src = art.crop((28, 40, 422, 356)); sw, sh = src.size; m = 34     # ring of the monitor on the sheet
def nine(w, h, a, b):
    o = Image.new('RGB', (w, h))
    xs, ys, xd, yd = (0, m, sw - m, sw), (0, m, sh - m, sh), (0, a, w - a, w), (0, b, h - b, h)
    for i in range(3):
        for j in range(3): o.paste(src.crop((xs[i], ys[j], xs[i + 1], ys[j + 1])).resize((xd[i + 1] - xd[i], yd[j + 1] - yd[j]), Image.LANCZOS), (xd[i], yd[j]))
    return o
bez = np.asarray(nine(BW, BH, BI, BJ), 'f4'); print('bezel mean', bez[:BJ].mean((0, 1)))
gy, gx = np.mgrid[0:BH, 0:BW]; e = np.minimum(np.minimum(gx, BW - 1 - gx), np.minimum(gy, BH - 1 - gy)); n1 = np.asarray(Image.fromarray((rng.random((50, 128)) * 255).astype('u1')).resize((BW, BH), Image.BICUBIC), 'f4') / 255 - .5
metal = np.array((62, 65, 66), 'f4') * (1 + .16 * n1[..., None]) + rng.normal(0, 2.2, (BH, BW, 1)); lum = bez.mean(2, keepdims=True); bez = metal * (.55 + .45 * np.clip(lum / max(np.median(lum[:BJ]), 1), .4, 1.8)); bez *= np.clip(.62 + e / 14, 0, 1)[..., None]
inn = np.maximum(abs(gx - BW / 2 + .5) - (BW / 2 - BI), abs(gy - BH / 2 + .5) - (BH / 2 - BJ)); bez *= np.clip(.30 + inn / 13, .30, 1)[..., None]
bz = Image.fromarray(bez.clip(0, 255).astype('u1')); D = ImageDraw.Draw(bz)
for cx in (16, BW - 16):
    for cy in (13, BH - 13): D.ellipse((cx - 8, cy - 6, cx + 8, cy + 6), fill=(34, 35, 35)); D.ellipse((cx - 6, cy - 5, cx + 6, cy + 4), fill=(98, 100, 98)); D.line((cx - 4, cy + 2, cx + 4, cy - 3), fill=(36, 37, 37), width=2)
f2 = ImageFont.truetype('C:/Windows/Fonts/' + T[6], 15); t_ = Image.new('L', (360, 28), 0); ImageDraw.Draw(t_).text((180, 14), T[3], font=f2, fill=255, anchor='mm'); t_ = t_.resize((360, 21), Image.LANCZOS); bz.paste((158, 160, 152), (BW // 2 - 180, 12), t_)   # the panel is stored 3/4 of its height
keys = list(zip(T[4].split(), (0, 0, 0, 1, 0, 1, 0, 1)))
strip = Image.fromarray((np.array((52, 55, 56), 'f4') * (1 + .14 * np.asarray(Image.fromarray((rng.random((12, 128)) * 255).astype('u1')).resize((BW, 96), Image.BICUBIC), 'f4')[..., None] / 255) + rng.normal(0, 2, (96, BW, 1))).clip(0, 255).astype('u1')); Q = ImageDraw.Draw(strip)
for i, (k, on) in enumerate(keys): X = 148 + i * 104; Q.text((X, 82), k, font=f2, fill=(156, 158, 150), anchor='mm'); Q.rectangle((X - 36, 6, X + 36, 70), fill=(22, 23, 24))
for cx in (18, BW - 18): Q.ellipse((cx - 8, 40, cx + 8, 56), fill=(34, 35, 35)); Q.ellipse((cx - 6, 41, cx + 6, 53), fill=(96, 98, 96))
for X, c in ((66, (214, 132, 30)), (958, (92, 200, 96))): Q.ellipse((X - 12, 34, X + 12, 58), fill=(18, 18, 18)); Q.ellipse((X - 8, 38, X + 8, 54), fill=c); Q.ellipse((X - 4, 41, X + 1, 46), fill=(255, 240, 200))
full = np.zeros((S, S, 4), 'f4'); full[:512] = glass; full[512:, :, 3] = 1; full[512:512 + BH, :, :3] = np.asarray(bz, 'f4') / 255; full[912:1008, :, :3] = np.asarray(strip, 'f4') / 255; full[1008:, :, :3] = .10
# spare room inside the bezel picture: key faces (off, lit), side of the box
def patch(x, y, w, h, base, lit=0):
    q = np.ones((h, w, 3), 'f4') * np.array(base) / 255; yy, xx = np.mgrid[0:h, 0:w]; ee = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); q *= np.clip(.55 + ee / 9, 0, 1)[..., None]; q[ee == 3] *= 1.35
    if lit: q[int(h * .22):int(h * .34), int(w * .28):int(w * .72)] = np.array((120, 214, 130)) / 255
    full[y:y + h, x:x + w, :3] = q
patch(200, 640, 80, 80, (84, 87, 86)); patch(320, 640, 80, 80, (84, 87, 86), 1); patch(440, 640, 80, 80, (40, 42, 43))
# the picture has no blended glass any more (it dropped out in game): solid colours and label plates for the lines and marks of screen_mesh.py
full[:512, :, :3] = np.array((18, 27, 24)) / 255; full[:512, :, 3] = 1
full[0:100, 120:220, :3] = np.array((100, 226, 130)) / 255; full[0:100, 240:340, :3] = np.array((6, 9, 8)) / 255
for i, k in enumerate((T[0], T[1], T[2])):
    pl = Image.new('RGB', (320, 64), (10, 17, 13)); ImageDraw.Draw(pl).text((160, 32), k, font=ImageFont.truetype('C:/Windows/Fonts/' + T[6], 58 if len(k) < 7 else 52), fill=(100, 226, 130), anchor='mm'); full[200 + 80 * i:264 + 80 * i, 0:320, :3] = np.asarray(pl, 'f4') / 255
full = full.clip(0, 1); im = Image.fromarray((full * 255 + .5).astype('u1'), 'RGBA'); im.save(R + 'screen/out/screen_%s.png' % LANG)
def level(i):
    b = io.BytesIO(); i.save(b, 'DDS', pixel_format='DXT5'); return b.getvalue()
lv = []; cur = full.copy(); cur[..., :3] *= cur[..., 3:]; n = S
while True:
    c = np.dstack([cur[..., :3] / np.maximum(cur[..., 3:], 1e-4), cur[..., 3]]).clip(0, 1); i = Image.fromarray((c * 255 + .5).astype('u1'), 'RGBA'); lv.append(level(i if n >= 4 else i.resize((4, 4)))[128:])
    if n == 1: break
    cur = cur.reshape(n // 2, 2, n // 2, 2, 4).mean((1, 3)); n //= 2
ref = open(R + 'fleet/tex/objects__vehicles__common__textures__blur_cockpit.dds', 'rb').read(128); print('stock header', ref[84:88], struct.unpack_from('<5I', ref, 12)); assert ref[84:88] == b'DXT5'
h = bytearray(ref); struct.pack_into('<5I', h, 12, S, S, len(lv[0]), 0, len(lv)); open(R + 'screen/out/crew_screen_%s_c.dds' % LANG, 'wb').write(bytes(h) + b''.join(lv)); print(len(lv), 'mips', sum(map(len, lv)) // 1024, 'KB', Image.open(R + 'screen/out/crew_screen_%s_c.dds' % LANG).size)
bg = Image.new('RGBA', (S, 512), (150, 165, 180, 255)); ImageDraw.Draw(bg).rectangle((0, 250, S, 512), fill=(178, 152, 112, 255)); bg.alpha_composite(im.crop((0, 0, S, 512))); o = Image.new('RGB', (S, 1024)); o.paste(bg.convert('RGB'), (0, 0)); o.paste(im.convert('RGB').crop((0, 512, S, S)), (0, 512)); o.save(R + 'screen/out/preview_%s.png' % LANG)
