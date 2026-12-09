#!/usr/bin/env python3
# 80th "The Family Album": puts the finished art into the product's assets/ folder, in the sizes the page uses (same file
# names, sizes and alpha types as the placeholders of 9 Dec - make_placeholders_80.py - so the page, the video template
# and the tests keep working). Made from build_assets_70.py.
# usage: build_assets_80.py ENV FACE SCENE_U SCENE_S STAMP ASSETS_DIR
#   ENV     = folder made by build_envelope_80.py (env-back/pocket/flap/flapin/flapshadow/sprig/wax0/seal/dropshadow)
#   FACE    = folder with face-bg.jpg (paper only, 1500 x 2100 or larger 5:7), plaque.png and plaque-80.png (684 x 480 RGBA,
#             the card box 126..354 x 90..250 at x3), optional face-full.jpg (paper + plaque + gold 80, no words) for the thumb
#   SCENE_U = 1152 x 2048, SCENE_S = 1728 x 1296, STAMP = RGBA cut-out of the stamp tool (head DOWN)
#   env: T_EXPO / W_EXPO, T_SAT / W_SAT (scene grade, default 1 = unchanged)
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW, STAMP, OUT = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
SIZES = {'env-flapin.webp': (1362, 594), 'env-dropshadow.png': (1506, 1152)}
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    im = Image.open(os.path.join(ENV, n)); assert im.size == SIZES.get(n, (1290, 936)) and im.mode == 'RGBA', (n, im.size, im.mode)
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
# the contact shadow must be SOFT (series fix of 7 Dec: in the fall a hard-edged grey box showed under the envelope). If the
# envelope tool delivers a hard edge (a jump of more than 20 alpha steps between neighbouring pixels), it is blurred here
# (Gaussian 26 px on the alpha, as the 70th); an already soft shadow is copied as it is.
ds = Image.open(os.path.join(ENV, 'env-dropshadow.png')).convert('RGBA'); al = np.asarray(ds)[..., 3].astype(np.float32)
if np.abs(np.diff(al[al.shape[0] // 2])).max() > 20 or np.abs(np.diff(al[:, al.shape[1] // 2])).max() > 20:
    a2 = np.asarray(ds).copy(); a2[..., 3] = np.clip(cv2.GaussianBlur(al, (0, 0), 26), 0, 255).astype(np.uint8)
    Image.fromarray(a2, 'RGBA').save(os.path.join(OUT, 'env-dropshadow.png'), optimize=True)
    print('env-dropshadow.png: hard edge -> softened (Gaussian 26 px)')

# ---------- the scenes: only exposure and a hair of colour if asked (no vignette: the page has its own edge)
def grade(im, expo, sat=1.0):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    a = np.clip(a * expo, 0, 1); g = a @ np.array([0.299, 0.587, 0.114], np.float32); a = g[..., None] + (a - g[..., None]) * sat
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
t = Image.open(ST); assert t.size == (1152, 2048), t.size
w = Image.open(SW); assert w.size == (1728, 1296), w.size
grade(t, E('T_EXPO', 1.0), E('T_SAT', 1.0)).save(os.path.join(OUT, 'bg.jpg'), quality=86, optimize=True, progressive=True)
grade(w, E('W_EXPO', 1.0), E('W_SAT', 1.0)).save(os.path.join(OUT, 'bg-land.jpg'), quality=86, optimize=True, progressive=True)

# ---------- the stamp tool (80th: brass head + tall ebony handle): a box of 240 : 772 (invite.js sh = sw * 772 / 240),
# head DOWN on the bottom edge, centred; the head width on the page stays the series' (sw)
s = Image.open(STAMP).convert('RGBA'); s = s.crop(s.getbbox())
k = min(240 / s.width, 772 / s.height); s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
cv_ = Image.new('RGBA', (240, 772), (0, 0, 0, 0)); cv_.alpha_composite(s, ((240 - s.width) // 2, 772 - s.height))
cv_.save(os.path.join(OUT, 'stamp.webp'), quality=90, method=6)

# ---------- a falling drop of molten forest-green wax (34, 92, 64), 96 x 153
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
lit = np.clip((cx - xx) / r + 0.4, 0, 1)[..., None]
base = np.array([34, 92, 64], np.float32)
col = base[None, None] * 0.55 * (1 - lit) + base[None, None] * 1.25 * lit + 120 * hl[..., None] * np.array([0.9, 1, 0.92], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
# the glint on the fresh seal: a small soft star of warm light, 192 x 192
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 246.0), np.full((M, M), 222.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)

# ---------- the face: paper only (front-a, print-a); the plaque and the gold 80 are their own layers (the page lays them over)
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
assert abs(fb.width / fb.height - 5 / 7) < 0.002, fb.size
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.resize((1500, 2100), Image.LANCZOS).save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
P = Image.open(os.path.join(FACE, 'plaque.png')); assert P.size == (684, 480) and P.mode == 'RGBA', (P.size, P.mode)
P80 = Image.open(os.path.join(FACE, 'plaque-80.png')); assert P80.size == (684, 480) and P80.mode == 'RGBA', (P80.size, P80.mode)
P.save(os.path.join(OUT, 'plaque.webp'), quality=90, method=6, alpha_quality=95)
P80.save(os.path.join(OUT, 'plaque-80.webp'), quality=92, method=6, alpha_quality=100)   # also the MASK of the sweep of light
# the buyer-page thumbnail (300 x 420): paper + plaque + gold 80, no words (face-full.jpg if the face tool made one)
ff = os.path.join(FACE, 'face-full.jpg')
if os.path.exists(ff): th = Image.open(ff).convert('RGB').resize((300, 420), Image.LANCZOS)
else:
    th = fb.resize((300, 420), Image.LANCZOS).convert('RGBA'); k = 300 / 480
    for L in (P, P80): th.alpha_composite(L.resize((round(228 * k), round(160 * k)), Image.LANCZOS), (round(126 * k), round(90 * k)))
    th = th.convert('RGB')
th.save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot, '(preview.jpg: run tools/preview_jpg.js after this)')
