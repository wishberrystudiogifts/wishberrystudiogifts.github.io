#!/usr/bin/env python3
# Galentine's "Love Is in the Air" (21 Dec 2026): puts the finished art into the product's assets/ folder, in the sizes the page uses.
# (From build_assets_s40.py.) This product has NO wax drop, stamp tool, glint, rubber-stamp mark, sprig or face stamp - those
# files are removed from assets/ if a copy of another product left them there. New here: three heart balloons (cut-outs).
# usage: build_assets_gal.py ENV FACE SCENE_U SCENE_S LAYERS ASSETS_DIR
#   ENV = _wip/galentines/out/env   FACE = _wip/galentines/out/face   LAYERS = _wip/galentines/out/layers (balloon-*.png)
#   SCENE_U = 1152 x 2048 (24 Dec: the RETOUCHED one, A-gingham-u-211201-retouch.webp - retouch_scene_gal.py), SCENE_S = 1728 x 1296      env: T_EXPO / W_EXPO, T_SAT / W_SAT (scene grade, default 1 = unchanged)
# Repeat (from the repo root):
#   python3 _wip/galentines/tools/build_assets_gal.py _wip/galentines/out/env _wip/galentines/out/face \
#     _wip/galentines/src/A-gingham-u-211201.webp _wip/galentines/src/A-gingham-s-211212.webp \
#     _wip/galentines/out/layers product/galentines-invitation-1-2026-12-21/assets
import sys, os, shutil, numpy as np, cv2
from PIL import Image
ENV, FACE, ST, SW, LAYERS, OUT = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
SIZES = {'env-flapin.webp': (1362, 732), 'env-dropshadow.png': (1506, 1152)}   # 22 Dec: the open flap's picture is 244 units high (was 198)
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-seal.webp', 'env-dropshadow.png'):
    im = Image.open(os.path.join(ENV, n)); assert im.size == SIZES.get(n, (1290, 936)) and im.mode == 'RGBA', (n, im.size, im.mode)
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
# 24 Dec: the contact shadow is copied AS BUILT. Until now a step taken over from the series blurred it here by 26 px whenever
# it had a crisp edge - that blur was the "halo above the envelope and at its sides" both fresh eyes saw. The soft shadow the
# envelope throws while it is still in the air is the same picture blurred by the page (.eair, CSS).
def grade(im, expo, sat=1.0):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    a = np.clip(a * expo, 0, 1); g = a @ np.array([0.299, 0.587, 0.114], np.float32); a = g[..., None] + (a - g[..., None]) * sat
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
t = Image.open(ST); assert t.size == (1152, 2048), t.size
w = Image.open(SW); assert w.size == (1728, 1296), w.size
grade(t, E('T_EXPO', 1.0), E('T_SAT', 1.0)).save(os.path.join(OUT, 'bg.jpg'), quality=86, optimize=True, progressive=True)
grade(w, E('W_EXPO', 1.0), E('W_SAT', 1.0)).save(os.path.join(OUT, 'bg-land.jpg'), quality=86, optimize=True, progressive=True)
# the heart balloons: red = the one that delivers the envelope and lifts the card (large); pink and blush float up in the finale
# 22 Dec: the blush one is no longer used (on the shaded table it read as beige) - red and pink only; each cut-out is softened a
# breath (fresh eye: "the balloon is sharper than the background")
from PIL import ImageFilter
if os.path.exists(os.path.join(OUT, 'balloon-blush.webp')): os.remove(os.path.join(OUT, 'balloon-blush.webp'))
for name, wpx in (('red', 480), ('pink', 380)):
    b = Image.open(os.path.join(LAYERS, 'balloon-' + name + '.png')).convert('RGBA'); k = wpx / b.width
    b = b.resize((wpx, round(b.height * k)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.55)); b.save(os.path.join(OUT, 'balloon-' + name + '.webp'), quality=88, method=6, alpha_quality=90)
    print('balloon-' + name + '.webp', b.size)
fb = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB')
assert abs(fb.width / fb.height - 5 / 7) < 0.002, fb.size
fb.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=88, optimize=True, progressive=True)
fb.resize((1500, 2100), Image.LANCZOS).save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)
Image.open(os.path.join(FACE, 'face-back.jpg')).convert('RGB').resize((720, 1008), Image.LANCZOS).save(os.path.join(OUT, 'back-a.jpg'), quality=84, optimize=True, progressive=True)   # 24 Dec: the card's back (it lies face down in the envelope)
Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB').resize((300, 420), Image.LANCZOS).save(os.path.join(OUT, 'thumb-a.jpg'), quality=86)
for n in ('env-mark.webp', 'env-sprig.webp', 'env-wax0.webp', 'drop.webp', 'stamp.webp', 'glint.webp', 'fstamp.webp'):
    p = os.path.join(OUT, n)
    if os.path.exists(p): os.remove(p); print('removed', n, '(another product\'s layer)')
tot = 0
for f in sorted(os.listdir(OUT)): sz = os.path.getsize(os.path.join(OUT, f)); tot += sz; print(f'{f:24s}{sz:9d}')
print('total', tot, '(preview.jpg: made from the page, later)')
