# 80th "The Family Album" - PLACEHOLDER pictures (9 Dec 2026, code part; made from make_placeholders_70.py).
# Every file has its FINAL name, pixel size and alpha type; the art replaces them (build_assets_80.py, ART-MANIFEST.md).
# The envelope layers are copied from the REAL envelope folder (build_envelope_80.py output) when it is given.
# usage: python3 make_placeholders_80.py <assets folder of the 80th> <fonts-ttf folder> [ENV folder of build_envelope_80.py] [FACE_OUT]
#   FACE_OUT (optional): also writes a stand-in FACE folder (face-bg.jpg 1500x2100, plaque.png / plaque-80.png 684x480 RGBA,
#   face-full.jpg) in the form build_assets_80.py expects - for testing that tool before the real face exists.
import sys, math, random, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, FT = sys.argv[1], sys.argv[2]
ENV = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
FACE_OUT = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(OUT, exist_ok=True)
random.seed(80); np.random.seed(80)
LEATHER = (28, 52, 38); PAPER = (247, 241, 228); INK = (30, 60, 47); GOLD = (185, 138, 58); CLOTH = (31, 66, 49)
WAX = (34, 92, 64)
OSTT_B = os.path.join(FT, 'old-standard-tt-latin-700-normal.ttf')
OSTT = os.path.join(FT, 'old-standard-tt-latin-400-normal.ttf')

def save(im, name, q=88, folder=None):
    p = os.path.join(folder or OUT, name)
    if name.endswith('.webp'): im.save(p, 'WEBP', quality=q, method=6)
    elif name.endswith('.png'): im.save(p, 'PNG', optimize=True)
    else: im.convert('RGB').save(p, 'JPEG', quality=q, optimize=True, progressive=True)

def noise(w, h, scale, amp):
    small = np.random.rand(max(2, h // scale), max(2, w // scale))
    n = np.array(Image.fromarray((small * 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(float) / 255
    return (n - 0.5) * amp

def leather(w, h):
    a = np.zeros((h, w, 3)); n = noise(w, h, 30, 14) + noise(w, h, 5, 8) + np.random.randn(h, w) * 2.5
    for c in range(3): a[..., c] = LEATHER[c] + n
    yy = np.linspace(0, 1, h)[:, None]; a *= (0.75 + 0.3 * yy)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

def label(im, text, xy, size=40, fill=(150, 160, 140)):
    ImageDraw.Draw(im).text(xy, text, font=ImageFont.truetype(OSTT, size), fill=fill)

def props(im, box):   # stand-ins in the top part: a cake on a stand, two gifts, flowers (placeholder only)
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; W = x1 - x0; H = y1 - y0
    d.rectangle([x0 + .1 * W, y0 + .35 * H, x0 + .3 * W, y0 + .75 * H], fill=(236, 228, 210))
    d.rectangle([x0 + .55 * W, y0 + .45 * H, x0 + .72 * W, y0 + .8 * H], fill=(232, 222, 200)); d.rectangle([x0 + .62 * W, y0 + .45 * H, x0 + .65 * W, y0 + .8 * H], fill=(40, 80, 58))
    d.rectangle([x0 + .78 * W, y0 + .3 * H, x0 + .95 * W, y0 + .55 * H], fill=(88, 56, 36))
    for k in range(5): X, Y = x0 + (.35 + .04 * k) * W, y0 + (.25 + .05 * (k % 2)) * H; d.ellipse([X - 30, Y - 30, X + 30, Y + 30], fill=(240, 232, 214))
    return im

# ---- scenes (portrait 1152 x 2048, landscape 1728 x 1296): empty leather where the envelope lands
bg = props(leather(1152, 2048), (0, 0, 1152, 560)); label(bg, 'PLACEHOLDER - scene (art)', (40, 1960)); save(bg, 'bg.jpg', 86)
bl = props(leather(1728, 1296), (0, 0, 1728, 380)); label(bl, 'PLACEHOLDER - scene (art)', (40, 1230)); save(bl, 'bg-land.jpg', 86)

# ---- envelope: the real layers if given (same names and sizes as the series), otherwise flat stand-ins
NAMES = ['env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png']
SIZES = {'env-flapin.webp': (1362, 594), 'env-dropshadow.png': (1506, 1152)}
for n in NAMES:
    want = SIZES.get(n, (1290, 936))
    if ENV and os.path.exists(os.path.join(ENV, n)):
        im = Image.open(os.path.join(ENV, n)); assert im.size == want and im.mode == 'RGBA', (n, im.size, im.mode)
        shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n)); continue
    im = Image.new('RGBA', want, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if n in ('env-back.webp', 'env-pocket.webp'): d.rectangle([0, 0, 1289, 935], fill=(132, 88, 58, 255))
    elif n == 'env-flap.webp': d.polygon([(0, 0), (1289, 0), (645, 528)], fill=(120, 80, 52, 255))
    elif n == 'env-flapin.webp': d.polygon([(36, 594), (1326, 594), (681, 48)], fill=CLOTH + (255,))
    elif n in ('env-wax0.webp', 'env-seal.webp'):
        d.ellipse([645 - 100, 504 - 100, 645 + 100, 504 + 100], fill=WAX + (255,))
        if n == 'env-seal.webp': d.text((645, 504), '80', font=ImageFont.truetype(OSTT_B, 100), fill=(200, 170, 90, 255), anchor='mm')
    elif n == 'env-dropshadow.png': d.rectangle([108, 108, 1398, 1044], fill=(0, 0, 0, 90)); im = im.filter(ImageFilter.GaussianBlur(26))
    save(im, n)

# wax drop (forest green), stamp (brass head + tall ebony handle, 240 x 772, head DOWN), glint
dr = Image.new('RGBA', (96, 153), (0, 0, 0, 0)); d = ImageDraw.Draw(dr)
d.ellipse([18, 60, 78, 148], fill=WAX + (255,)); d.polygon([(48, 12), (24, 90), (72, 90)], fill=WAX + (255,)); save(dr, 'drop.webp')
st = Image.new('RGBA', (240, 772), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
d.rounded_rectangle([82, 8, 158, 640], 34, fill=(36, 26, 20, 255)); d.rounded_rectangle([60, 600, 180, 660], 12, fill=(170, 130, 60, 255))
d.rounded_rectangle([20, 652, 220, 768], 18, fill=(190, 150, 74, 255)); save(st, 'stamp.webp')
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
a_ = np.clip(np.clip(1 - rr, 0, 1) ** 2.4 * .9, 0, 1)
save(Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 248.0), np.full((M, M), 225.0), a_ * 255]).astype(np.uint8), 'RGBA'), 'glint.webp')

# ---- face: cream album page (screen 960 x 1344, print 1500 x 2100)
def paper(w, h):
    a = np.zeros((h, w, 3)); n = noise(w, h, 6, 5) + np.random.randn(h, w) * 1.4
    for c in range(3): a[..., c] = PAPER[c] + n
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); k = w / 480
    ImageDraw.Draw(im).rectangle([30 * k, 30 * k, w - 30 * k, h - 30 * k], outline=(226, 216, 194), width=max(1, int(1.2 * k)))
    return im

# ---- the plaque (684 x 480 = card box 126..354 x 90..250 at x3): green cloth 204 x 136 at 138..342 / 100..236, black photo
#      corners, a soft shadow of its own. The gold 80: Old Standard TT 700, 92 units = 276 px, INK centre at card (240, 158) =
#      (342, 204) in this picture.
K = 3; PX, PY = 126, 90
def plaque():
    im = Image.new('RGBA', (684, 480), (0, 0, 0, 0))
    sh = Image.new('L', (684, 480), 0); ImageDraw.Draw(sh).rectangle([(138 - PX) * K + 6, (100 - PY) * K + 10, (342 - PX) * K + 6, (236 - PY) * K + 10], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, 10)] * 3 + [sh]))
    c = np.zeros((480, 684, 4), np.uint8); x0, y0, x1, y1 = (138 - PX) * K, (100 - PY) * K, (342 - PX) * K, (236 - PY) * K
    n = noise(x1 - x0, y1 - y0, 3, 10) + np.random.randn(y1 - y0, x1 - x0) * 3
    for ch in range(3): c[y0:y1, x0:x1, ch] = np.clip(CLOTH[ch] + n, 0, 255)
    c[y0:y1, x0:x1, 3] = 255; im.alpha_composite(Image.fromarray(c, 'RGBA'))
    d = ImageDraw.Draw(im); L = 54
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.polygon([(cx - 6 * sx, cy - 6 * sy), (cx + L * sx, cy - 6 * sy), (cx - 6 * sx, cy + L * sy)], fill=(14, 14, 14, 255))
    return im
def plaque80():
    im = Image.new('RGBA', (684, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(OSTT_B, 92 * K)
    bb = d.textbbox((0, 0), '80', font=f, anchor='ls')
    x = (240 - PX) * K - (bb[0] + bb[2]) / 2; y = (158 - PY) * K - (bb[1] + bb[3]) / 2
    d.text((x, y), '80', font=f, fill=(214, 172, 92, 255), anchor='ls')
    return im
P, P80 = plaque(), plaque80()
save(P, 'plaque.webp', 90); save(P80, 'plaque-80.webp', 92)
fs, fp = paper(960, 1344), paper(1500, 2100)
save(fs, 'front-a.jpg', 88); save(fp, 'print-a.jpg', 90)
th = paper(300, 420).convert('RGBA'); k = 300 / 480
for layer in (P, P80): th.alpha_composite(layer.resize((round(228 * k), round(160 * k)), Image.LANCZOS), (round(126 * k), round(90 * k)))
save(th, 'thumb-a.jpg', 88)
pv = leather(1200, 630); label(pv, 'PLACEHOLDER - preview.jpg (preview_jpg.js after the art)', (40, 560), 30); save(pv, 'preview.jpg', 86)
if FACE_OUT:
    os.makedirs(FACE_OUT, exist_ok=True); save(fp, 'face-bg.jpg', 92, FACE_OUT); save(P, 'plaque.png', 0, FACE_OUT); save(P80, 'plaque-80.png', 0, FACE_OUT)
    full = fp.convert('RGBA')
    for layer in (P, P80): full.alpha_composite(layer.resize((round(228 * 3.125), round(160 * 3.125)), Image.LANCZOS), (round(126 * 3.125), round(90 * 3.125)))
    save(full, 'face-full.jpg', 90, FACE_OUT)
print('placeholders written to', OUT)
