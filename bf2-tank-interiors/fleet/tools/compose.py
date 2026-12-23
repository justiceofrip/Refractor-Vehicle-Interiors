"""Painted plates x light -> final BF2 colour map (DXT1 with mips), as DICE's cockpits carry it."""
import io
import json
import struct
import numpy as np
from PIL import Image, ImageFilter

alb = np.load('build/paint.npy').astype('f4')          # sRGB, painted by paint.py
lit = np.load('build/bake_light.npy').astype('f4')
emi = np.load('build/bake_emit.npy').astype('f4')
S = alb.shape[0]

# light: soften bake grain, upsample, compress the range
def median3(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge')
    return np.median(np.stack([p[1 + i:p.shape[0] - 1 + i, 1 + j:p.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)]), 0)


def smooth(a, guide):
    """3x3 blur that stops at island borders and hard light edges."""
    p, g = (np.pad(q, ((1, 1), (1, 1), (0, 0)), 'edge') for q in (a, guide)); s = w_ = 0
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q, h = (r[1 + i:r.shape[0] - 1 + i, 1 + j:r.shape[1] - 1 + j] for r in (p, g))
            w = np.exp(-np.abs(np.log((h + .01) / (guide + .01))) * 3.5); s = s + q * w; w_ = w_ + w
    return s / w_


lit = median3(median3(lit))
for _ in range(4):
    lit = smooth(lit, lit.mean(2, keepdims=True))
lit = lit.astype('f4')
im = [Image.fromarray(lit[:, :, k]) for k in range(3)]
lit = np.stack([np.asarray(i.resize((S, S), Image.BICUBIC)) for i in im], 2).clip(0)
lum = lit.mean(2, keepdims=True)
key = np.percentile(lum[lum > 1e-4], 62)
x = lum / key
tone = (x * .80) / (1 + x * .52)                          # soft shoulder: no hot lamp pools
hue = (lit / np.maximum(lum, 1e-5)) ** .45                 # DICE light is nearly neutral
light = hue * (tone * .88 + .115)
# 2005 way: multiply the painted map by the light in display space
col = alb * light ** (1 / 2.0) * 1.12
e = emi * .62
col = col + e * (1 - col)
g = col.mean(2, keepdims=True)
col = (g + (col - g) * .80) * np.array([.975, 1.0, .995])
col = (col - .30) * 1.05 + .295                            # firm contrast around the dark middle
out = Image.fromarray((col.clip(0, 1) * 255 + .5).astype('u1'), 'RGB')
out.save('build/color.png')


def dxt1(img):
    b = io.BytesIO(); img.convert('RGB').save(b, 'DDS', pixel_format='DXT1')
    return b.getvalue()


def write_dds(img, path):
    lv, n = [], img.size[0]
    cur = img
    while True:
        lv.append(dxt1(cur if min(cur.size) >= 4 else cur.resize((4, 4)))[128:])
        if cur.size[0] == 1:
            break
        cur = cur.resize((max(cur.size[0] // 2, 1), max(cur.size[1] // 2, 1)), Image.LANCZOS)
        if cur.size[0] >= 256:
            cur = cur.filter(ImageFilter.UnsharpMask(.6, 35, 0))
    ref = open('G:/BF2AbramsInterior/stock/vehicles/air/ahe_ah1z/textures/ahe_ah1z_cockpit_c.dds', 'rb').read(128)
    h = bytearray(ref)                                     # DICE's own header, resized
    struct.pack_into('<5I', h, 12, n, n, len(lv[0]), 0, len(lv))
    open(path, 'wb').write(bytes(h) + b''.join(lv))
    return len(lv)


print('mips', write_dds(out, 'build/interior_c.dds'), 'light key %.3f' % key)
print(Image.open('build/interior_c.dds').size)
