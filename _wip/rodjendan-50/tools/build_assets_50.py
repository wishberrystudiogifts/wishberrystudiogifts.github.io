#!/usr/bin/env python3
# 50th "Fifty & Fabulous": puts the finished art into the product's assets/ folder, in the sizes the page uses
# (same file names and sizes as the placeholders of 3 Dec, so the page, the video template and the tests keep working).
# usage: build_assets_50.py ENVDIR FACEDIR SCENE_TALL SCENE_WIDE43 STAMP.png CORK.png ASSETS_OUT
#   env: T_EXPO/T_VIG/W_EXPO/W_VIG (scene grade), CORK_ROT (degrees, so the cork lies on a diagonal)
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW43, STAMP, CORK, OUT = sys.argv[1:8]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))

# ---------- the scene: an evening room - the table glows, the edges fall into the dark (the card and the lights need it)
def grade(im, expo, vig, cy=0.55, sat=1.0, gamma=1.08):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255; h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx / w - 0.5) / 0.75, (yy / h - cy) / 0.72)
    v = 1 - vig * np.clip(r - 0.35, 0, 1.2) ** 1.6
    a = a ** gamma * expo * v[..., None]
    g = a @ np.array([0.299, 0.587, 0.114], np.float32); a = g[..., None] + (a - g[..., None]) * sat
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
t = Image.open(ST); assert t.size == (1152, 2048), t.size
w = Image.open(SW43); assert w.size == (1728, 1296), w.size
grade(t, E('T_EXPO', 0.86), E('T_VIG', 0.60), sat=E('T_SAT', 0.96)).save(os.path.join(OUT, 'bg.jpg'), quality=86, optimize=True, progressive=True)
grade(w, E('W_EXPO', 0.90), E('W_VIG', 0.40), cy=0.6, sat=E('W_SAT', 0.96)).save(os.path.join(OUT, 'bg-land.jpg'), quality=86, optimize=True, progressive=True)

# ---------- the stamp tool (240 wide) and the cork (120 x 120), at the size they are shown x2
s = Image.open(STAMP).convert('RGBA'); s = s.resize((240, round(240 * s.height / s.width)), Image.LANCZOS); s.save(os.path.join(OUT, 'stamp.webp'), quality=90, method=6)
c = Image.open(CORK).convert('RGBA'); rot = E('CORK_ROT', 0)
if rot: c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
bb = c.getbbox(); c = c.crop(bb); k = 112 / max(c.size); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
cv = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); cv.alpha_composite(c, ((120 - c.width) // 2, (120 - c.height) // 2)); cv.save(os.path.join(OUT, 'cork.webp'), quality=92, method=6)

# ---------- small computed pictures
# a falling drop of molten rose-gold wax
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
col = np.array([196, 118, 106], np.float32)[None, None] * (0.72 + 0.40 * np.clip((cx - xx) / r + 0.4, 0, 1))[..., None] + 150 * hl[..., None] * np.array([1, 0.92, 0.86], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
# the glint on the fresh seal: a small soft star, a touch rosy
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 238.0), np.full((M, M), 224.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)
# one spot of light thrown by the mirror ball: a soft-edged, slightly SQUARE patch (a mirror tile's reflection), cool white
# in the middle with a faint warm/cool fringe - a patch of light, never a solid dot (it must not read as confetti)
M = 64; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); u, v = (xx - M / 2 + .5) / (M / 2), (yy - M / 2 + .5) / (M / 2)
sq = (np.abs(u) ** 3.2 + np.abs(v) ** 3.2) ** (1 / 3.2)
a_ = np.clip((0.97 - sq) / 0.80, 0, 1) ** 1.7 * 0.95
fr = np.clip((sq - 0.42) / 0.40, 0, 1)
rgb = np.dstack([255 - 6 * (1 - fr) + 0 * fr, 250 - 14 * fr, 246 - 2 * (1 - fr) + 9 * fr * np.sign(u + v)])
rgb[..., 0] -= 16 * fr * (u + v > 0); rgb[..., 2] -= 22 * fr * (u + v <= 0)
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'spot.webp'), quality=92, method=6)
# one bead of champagne foam: a tiny bright droplet with a lit edge
M = 28; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2 + .5, yy - M / 2 + .5) / (M / 2)
a_ = np.clip((0.92 - rr) / 0.22, 0, 1) * (0.55 + 0.45 * np.clip(rr / 0.9, 0, 1) ** 2)
hl = np.exp(-(((xx - M * 0.36) / (M * 0.13)) ** 2 + ((yy - M * 0.34) / (M * 0.13)) ** 2))
rgb = np.dstack([255 * np.ones((M, M)), 236 + 14 * hl, 226 + 24 * hl])
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a_ + 0.5 * hl, 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'spray.webp'), quality=92, method=6)

# ---------- the face: the page lays the words over front-a; print-a is the same at print size; foil.webp = where the foil is
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
fb.resize((300, 420), Image.LANCZOS).save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
fo = np.asarray(Image.open(os.path.join(FACE, 'face-foil.png')).convert('L').resize((720, 1008), Image.LANCZOS))
Image.fromarray(np.dstack([np.full(fo.shape, 255, np.uint8)] * 3 + [fo]), 'RGBA').save(os.path.join(OUT, 'foil.webp'), quality=80, method=6)
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot)
