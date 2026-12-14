#!/usr/bin/env python3
# VIDEO INVITE "Birthday Dinner" (14 Dec 2026): face + assets for the local render rig (a copy of the 40th page; never published).
# usage: build_assets_vi.py ENV SCENE_U STAMP_CUT FLORA_SRC ASSETS_DIR
import sys, os, shutil, json, numpy as np, cv2
from PIL import Image
ENV, ST, STAMP, FLORA, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
SIZES = {'env-flapin.webp': (1362, 594), 'env-dropshadow.png': (1506, 1152)}
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    im = Image.open(os.path.join(ENV, n)); assert im.size == SIZES.get(n, (1290, 936)) and im.mode == 'RGBA', (n, im.size, im.mode)
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
t = Image.open(ST).convert('RGB'); assert t.size == (1152, 2048), t.size
t.save(os.path.join(OUT, 'bg.jpg'), quality=90, optimize=True, progressive=True)
# stamp: head DOWN on the bottom edge, 240 wide; the tiny pin on the very top is cut off
s = Image.open(STAMP).convert('RGBA'); a = np.asarray(s).copy(); al = a[..., 3]
wid = (al > 128).sum(1); top = int(np.argmax(wid > 30)); a[:top] = 0
s = Image.fromarray(a, 'RGBA'); s = s.crop(s.getbbox()); k = 240 / s.width; s = s.resize((240, round(s.height * k)), Image.LANCZOS)
s.save(os.path.join(OUT, 'stamp.webp'), quality=92, method=6); STAMP_H = s.height
# a falling drop of molten GOLD wax, 96 x 153
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
lit = np.clip((cx - xx) / r + 0.4, 0, 1)[..., None]
base = np.array([196, 146, 52], np.float32)
col = base[None, None] * 0.55 * (1 - lit) + base[None, None] * 1.22 * lit + 110 * hl[..., None] * np.array([1.0, 0.96, 0.8], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 246.0), np.full((M, M), 222.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)

# ---------- FACE: warm ivory cotton card 5 x 7 (480 x 672 units); the watercolor anemones are their own layer (flora.webp)
W, H = 1500, 2100
def noise(sig, seed, shape):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)
CREAM = np.array([248, 243, 232], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
felt = 0.006 * noise(1.2, 1, (H, W)) + 0.007 * noise(0.6, 2, (H, W)) + 0.003 * noise(5, 3, (H, W)) + 0.005 * noise(90, 4, (H, W))
paper = CREAM[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.030 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.996, 0.986], np.float32)
pim = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))
pim.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=90, optimize=True, progressive=True)
pim.save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
# flora: watercolor on white -> colour + alpha (exactly "multiply" on white; on ivory the white petals take the paper's tone)
f = np.asarray(Image.open(FLORA).convert('RGB')).astype(np.float32) / 255
f = np.clip((f - 0.0) / 0.985, 0, 1)                                  # the scan's paper white -> pure white
al = 1 - f.min(2); al = np.clip((al - 0.012) / 0.988, 0, 1)
col = np.clip((f - (1 - al[..., None])) / np.maximum(al[..., None], 1e-3), 0, 1)
# the petals must not vanish on ivory: keep a faint milk-white body inside the flowers (alpha floor where the blossom is)
ys, xs = np.where(al > 0.06); x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
fl = Image.fromarray(np.dstack([col * 255, al * 255]).astype(np.uint8), 'RGBA').crop((x0, y0, x1, y1))
FW = 404.0; k = FW * 3 / fl.width; fl = fl.resize((round(FW * 3), round(fl.height * k)), Image.LANCZOS)
fl.save(os.path.join(OUT, 'flora.webp'), quality=92, method=6, alpha_quality=95)
FH = fl.height / 3; FX = (480 - FW) / 2; FY = 12.0
geom = dict(STAMP_H=STAMP_H, flora=dict(x=FX, y=FY, w=FW, h=round(FH, 2)))
json.dump(geom, open(os.path.join(OUT, 'vi-geom.json'), 'w')); print(geom)
# composed face for checks: paper + flora + gold frame
full = pim.convert('RGBA'); K = W / 480
full.alpha_composite(fl.resize((round(FW * K), round(FH * K)), Image.LANCZOS), (round(FX * K), round(FY * K)))
full.convert('RGB').save(os.path.join(OUT, '..', 'face-full-check.jpg'), quality=90)
