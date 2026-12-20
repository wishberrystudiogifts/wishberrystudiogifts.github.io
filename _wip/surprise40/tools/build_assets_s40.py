#!/usr/bin/env python3
# Surprise 40th "Top Secret" (20 Dec 2026): puts the finished art into the product's assets/ folder, in the sizes the page uses.
# Made from build_assets_40.py (envelope, scenes, stamp, drop, glint as there). Changes against the 40th:
#   - one more envelope layer: env-mark.webp (the red rubber stamp TOP SECRET on the front pocket, 1290 x 936 RGBA);
#   - NO record layers (disc / disc-blur / vsheen / num-40): the face is paper + emblem in the picture, and the TOP SECRET
#     stamp on the card is its own layer fstamp.webp (576 x 288 RGBA = card box x 248..440, y 166..262 at x3);
#   - the drop of wax is red (186, 30, 28) like the seal;
#   - STAMP_H is computed from the stamp tool's own picture (head = its widest part = 240 px, as in the series) and printed:
#     invite.js STAMP_H must say the same number.
# usage: build_assets_s40.py ENV FACE SCENE_U SCENE_S STAMP ASSETS_DIR
#   ENV   = _wip/surprise40/out/env   FACE = _wip/surprise40/out/face   STAMP = _wip/surprise40/out/layers/stamp.png
#   SCENE_U = 1152 x 2048 (webp ok), SCENE_S = 1728 x 1296
#   env: T_EXPO / W_EXPO, T_SAT / W_SAT (scene grade, default 1 = unchanged)
# Repeat (from the repo root):
#   python3 _wip/surprise40/tools/build_assets_s40.py _wip/surprise40/out/env _wip/surprise40/out/face \
#     _wip/surprise40/src/B2-navy-u-201221.webp _wip/surprise40/src/B2-navy-s-201222.webp \
#     _wip/surprise40/out/layers/stamp.png product/surprise-40-invitation-1-2026-12-20/assets
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW, STAMP, OUT = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
SIZES = {'env-flapin.webp': (1362, 594), 'env-dropshadow.png': (1506, 1152)}
for n in ('env-back.webp', 'env-pocket.webp', 'env-mark.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    im = Image.open(os.path.join(ENV, n)); assert im.size == SIZES.get(n, (1290, 936)) and im.mode == 'RGBA', (n, im.size, im.mode)
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
# the contact shadow must be SOFT (series fix of 7 Dec): a hard edge is blurred here (Gaussian 26 px on the alpha)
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

# ---------- the stamp tool (black handle, chrome head, head DOWN): a box of 240 : STAMP_H (invite.js sh = sw * STAMP_H / 240).
# The head is the widest part of the picture, so the picture's width = 240 keeps the series' head width on the page (sw);
# STAMP_H follows from the picture's aspect.
s = Image.open(STAMP).convert('RGBA'); s = s.crop(s.getbbox())
SH = int(round(240 * s.height / s.width))
k = min(240 / s.width, SH / s.height); s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
cv_ = Image.new('RGBA', (240, SH), (0, 0, 0, 0)); cv_.alpha_composite(s, ((240 - s.width) // 2, SH - s.height))
cv_.save(os.path.join(OUT, 'stamp.webp'), quality=90, method=6)
print('STAMP_H =', SH, '(set the same in invite.js)')

# ---------- a falling drop of molten RED wax (186, 30, 28), 96 x 153
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
lit = np.clip((cx - xx) / r + 0.4, 0, 1)[..., None]
base = np.array([186, 30, 28], np.float32)
col = base[None, None] * 0.55 * (1 - lit) + base[None, None] * 1.15 * lit + 110 * hl[..., None] * np.array([1, 0.9, 0.86], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
# the glint on the fresh seal: a small soft star of warm light, 192 x 192
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 246.0), np.full((M, M), 222.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)

# ---------- the face: paper + frame + emblem (front-a, print-a); the TOP SECRET stamp is its own layer (fstamp.webp)
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
assert abs(fb.width / fb.height - 5 / 7) < 0.002, fb.size
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.resize((1500, 2100), Image.LANCZOS).save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
im = Image.open(os.path.join(FACE, 'fstamp.webp')); assert im.size == (576, 288) and im.mode == 'RGBA', (im.size, im.mode)
shutil.copy(os.path.join(FACE, 'fstamp.webp'), os.path.join(OUT, 'fstamp.webp'))
Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB').resize((300, 420), Image.LANCZOS).save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
for n in ('disc.webp', 'disc-blur.webp', 'vsheen.webp', 'num-40.webp'):
    assert not os.path.exists(os.path.join(OUT, n)), n + ' is a 40th record layer - not used by this product'
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot, '(preview.jpg: run tools/preview_s40.js after this)')
