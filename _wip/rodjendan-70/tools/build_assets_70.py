#!/usr/bin/env python3
# 70th "The Long Lunch": puts the finished art into the product's assets/ folder, in the sizes the page uses
# (same file names as the placeholders of 6 Dec, so the page, the video template and the tests keep working).
# usage: build_assets_70.py ENVDIR FACEDIR SCENE_TALL SCENE_WIDE43 STAMP.png LEAF_A.png LEAF_B.png LEAFSHADOW.webp
#                           BRANCH_LEFT.png BRANCH_RIGHT.png LEMON_OL.png LEMON_FILL.png ASSETS_OUT
#   BRANCH_* = RGBA 1440 x 2016 (the whole card x 3, the branch in its margin); the right one has no leaves where the lemon hangs
#   env: T_EXPO / W_EXPO, T_SAT / W_SAT (scene grade)
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW43, STAMP, LEAFA, LEAFB, LSH, BRANCH, BRANCHR, LOL, LFILL, OUT = sys.argv[1:14]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))

# ---------- the scene: midday sun on pale stone - no vignette, no darkening (the page is LIGHT); only exposure and a hair of colour
def grade(im, expo, sat=1.0):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    a = np.clip(a * expo, 0, 1); g = a @ np.array([0.299, 0.587, 0.114], np.float32); a = g[..., None] + (a - g[..., None]) * sat
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
t = Image.open(ST); assert t.size == (1152, 2048), t.size
w = Image.open(SW43); assert w.size == (1728, 1296), w.size
grade(t, E('T_EXPO', 1.0), E('T_SAT', 1.0)).save(os.path.join(OUT, 'bg.jpg'), quality=86, optimize=True, progressive=True)
grade(w, E('W_EXPO', 1.0), E('W_SAT', 1.0)).save(os.path.join(OUT, 'bg-land.jpg'), quality=86, optimize=True, progressive=True)

# ---------- the stamp tool: the page draws it in a box of 240 : 571 (invite.js), head DOWN on the bottom edge
s = Image.open(STAMP).convert('RGBA'); s = s.crop(s.getbbox())
k = min(240 / s.width, 571 / s.height); s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
cv_ = Image.new('RGBA', (240, 571), (0, 0, 0, 0)); cv_.alpha_composite(s, ((240 - s.width) // 2, 571 - s.height)); cv_.save(os.path.join(OUT, 'stamp.webp'), quality=90, method=6)

# ---------- the two small things lying beside the envelope (first lemon leaves on the stone; since 7 Dec 17:20 two white rose
# petals on the linen - LEAF_A / LEAF_B are then the petal cut-outs): 220 x 132, a soft small sun shadow
def leaf(src, name):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getbbox())
    fw, fh = (float(v) for v in os.environ.get('LEAF_FIT', '206x112').split('x'))        # petals are shown smaller than leaves: LEAF_FIT=132x104
    k = min(fw / im.width, fh / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', (220, 132), (0, 0, 0, 0)); c.alpha_composite(im, ((220 - im.width) // 2, (124 - im.height) // 2))
    a = np.asarray(c).astype(np.float32); al = a[..., 3] / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(al, 5, 0), 3, 1), (0, 0), 2.6) * 0.42 * (1 - al)             # the leaf's own shadow on the stone
    rgb = a[..., :3] * al[..., None] + np.array([52, 46, 50], np.float32) * (sh * (1 - al))[..., None]
    oa = np.clip(al + sh, 0, 1); rgb = rgb / np.maximum(oa[..., None], 1e-3)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), oa * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name), quality=90, method=6)
leaf(LEAFA, 'leaf-a.webp'); leaf(LEAFB, 'leaf-b.webp')
shutil.copy(LSH, os.path.join(OUT, 'leafshadow.webp'))

# ---------- small computed pictures
# a falling drop of molten lemon-yellow wax
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r * 0.35) / (r * 0.22)) ** 2 + ((yy - cy + r * 0.2) / (r * 0.42)) ** 2))
lit = np.clip((cx - xx) / r + 0.4, 0, 1)[..., None]
col = np.array([198, 124, 16], np.float32)[None, None] * (1 - lit) + np.array([244, 198, 52], np.float32)[None, None] * lit + 150 * hl[..., None] * np.array([1, 0.98, 0.86], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
# the glint on the fresh seal: a small soft star of sunlight
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 251.0), np.full((M, M), 232.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)

# ---------- the face: the page lays tiles, digits, branches, the lemon and the words over front-a
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB').resize((300, 420), Image.LANCZOS).save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
for i in (1, 2): Image.open(os.path.join(FACE, 'tile-%d.png' % i)).convert('RGB').resize((360, 360), Image.LANCZOS).save(os.path.join(OUT, 'tile-%d.webp' % i), quality=88, method=6)
b = Image.open(BRANCH).convert('RGBA'); assert b.size == (1440, 2016), b.size
b.save(os.path.join(OUT, 'branch-left.webp'), quality=88, method=6, alpha_quality=92)
b = Image.open(BRANCHR).convert('RGBA'); assert b.size == (1440, 2016), b.size
b.save(os.path.join(OUT, 'branch-right.webp'), quality=88, method=6, alpha_quality=92)
for src, name in ((LOL, 'lemon-outline.webp'), (LFILL, 'lemon-fill.webp')):
    im = Image.open(src).convert('RGBA'); assert im.size == (168, 150), im.size; im.save(os.path.join(OUT, name), quality=92, method=6, alpha_quality=95)
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot)
