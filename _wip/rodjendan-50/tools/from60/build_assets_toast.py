#!/usr/bin/env python3
# 60th "Zdravica": puts the finished art into the product's assets/ folder, in the sizes the page uses.
# usage: build_assets_toast.py ENVDIR FACEDIR SCENE_TALL SCENE_WIDE43 STAMP.png GLASS.png ASSETS_OUT
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW43, STAMP, GLASS, OUT = sys.argv[1:8]; os.makedirs(OUT, exist_ok=True)
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
def grade(im, expo, warm, vig, cy=0.55):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255; h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx / w - 0.5) / 0.75, (yy / h - cy) / 0.72)
    v = 1 - vig * np.clip(r - 0.35, 0, 1.2) ** 1.6
    a = a ** 1.06 * expo * v[..., None] * np.array([1 + warm, 1 + warm * 0.25, 1 - warm * 1.1], np.float32)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
grade(Image.open(ST), 0.90, 0.045, 0.62).save(os.path.join(OUT, 'bg.jpg'), quality=86, optimize=True, progressive=True)
grade(Image.open(SW43), 0.97, 0.0, 0.34, cy=0.6).save(os.path.join(OUT, 'bg-land.jpg'), quality=86, optimize=True, progressive=True)
# the stamp tool and the glass, at the size they are shown (x2 for sharp phones)
s = Image.open(STAMP).convert('RGBA'); s = s.resize((240, round(240 * s.height / s.width)), Image.LANCZOS); s.save(os.path.join(OUT, 'stamp.webp'), quality=90, method=6)
g = np.asarray(Image.open(GLASS).convert('RGBA')).astype(np.float32); ys, xs = np.where(g[..., 3] > 30); g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
g[..., :3] *= np.array([1.0, 0.95, 0.86], np.float32)                                   # candle light on the glass
gi = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA'); gi = gi.resize((300, round(300 * gi.height / gi.width)), Image.LANCZOS); gi.save(os.path.join(OUT, 'glass.webp'), quality=88, method=6)
# a falling drop of wax, and the warm glint of a candle on something shiny (small computed pictures)
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
col = np.array([128, 18, 36], np.float32)[None, None] * (0.75 + 0.35 * np.clip((cx - xx) / r + 0.4, 0, 1))[..., None] + 150 * hl[..., None]
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 236.0), np.full((M, M), 198.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)
# the face: the page lays the words over front-a; print-a is the same at print size; foil.webp = where the gold is (alpha)
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
fb.resize((300, 420), Image.LANCZOS).save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
fo = np.asarray(Image.open(os.path.join(FACE, 'face-foil.png')).convert('L').resize((720, 1008), Image.LANCZOS))
Image.fromarray(np.dstack([np.full(fo.shape, 255, np.uint8)] * 3 + [fo]), 'RGBA').save(os.path.join(OUT, 'foil.webp'), quality=80, method=6)
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot)
