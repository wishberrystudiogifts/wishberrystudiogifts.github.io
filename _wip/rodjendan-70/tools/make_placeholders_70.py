# 70th "The Long Lunch" - PLACEHOLDER pictures (6 Dec 2026, preparation without art).
# Every file has its FINAL name and pixel size; the art pass replaces them one by one (ART-MANIFEST.md).
# The envelope layers are the 50th's own layers recoloured (same geometry: 430 x 312 units at x3), everything else is drawn.
# The branch pictures follow the stroke paths in invite.js (STROKES), so the finale can be checked before the art exists.
# usage: python3 make_placeholders_70.py <assets folder of the 70th> <assets folder of the 50th> <fonts-ttf folder>
import sys, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

OUT, SRC50, FT = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(70); np.random.seed(70)
LIME = (237, 230, 216); CARD = (251, 250, 246); COBALT = (31, 63, 122); LEMON = (242, 194, 48)
FBLUE = (143, 169, 201); GREEN = (128, 142, 112)
GOUDY = os.path.join(FT, 'goudy-latin.ttf')

def save(im, name, q=88):
    p = os.path.join(OUT, name)
    if name.endswith('.webp'): im.save(p, 'WEBP', quality=q, method=6)
    elif name.endswith('.png'): im.save(p, 'PNG', optimize=True)
    else: im.convert('RGB').save(p, 'JPEG', quality=q, optimize=True, progressive=True)

def noise(w, h, scale, amp):
    small = np.random.rand(max(2, h // scale), max(2, w // scale))
    n = np.array(Image.fromarray((small * 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(float) / 255
    return (n - 0.5) * amp

def limestone(w, h):
    a = np.zeros((h, w, 3)); base = np.array(LIME, float)
    n = noise(w, h, 40, 16) + noise(w, h, 9, 7) + np.random.randn(h, w) * 2.2
    for c in range(3): a[..., c] = base[c] + n
    yy = np.linspace(0, 1, h)[:, None]; a *= (0.94 + 0.08 * yy)[..., None]   # far edge a touch darker
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

def props(im, box):   # a few stand-in props in the top part: blue-and-white plates, lemons, olives (placeholder only)
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; W = x1 - x0
    for i, (cx, cy, r) in enumerate([(0.2, 0.45, 0.16), (0.72, 0.3, 0.13)]):
        X, Y, R = x0 + cx * W, y0 + cy * (y1 - y0), r * W
        d.ellipse([X - R, Y - R * .8, X + R, Y + R * .8], fill=(250, 250, 248), outline=COBALT, width=max(3, int(R * .08)))
        d.ellipse([X - R * .62, Y - R * .5, X + R * .62, Y + R * .5], outline=FBLUE, width=max(2, int(R * .05)))
    for cx, cy in [(0.45, 0.6), (0.52, 0.66), (0.9, 0.7)]:
        X, Y, R = x0 + cx * W, y0 + cy * (y1 - y0), 0.05 * W
        d.ellipse([X - R, Y - R * .72, X + R, Y + R * .72], fill=LEMON, outline=(200, 150, 20), width=3)
    for k in range(9):
        X, Y = x0 + (0.33 + 0.03 * k) * W, y0 + (0.25 + 0.02 * (k % 3)) * (y1 - y0)
        d.ellipse([X - 9, Y - 6, X + 9, Y + 6], fill=(92, 100, 60))
    return im

def label(im, text, xy, size=40, fill=(160, 150, 130)):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype(GOUDY, size)
    except Exception: f = ImageFont.load_default()
    d.text(xy, text, font=f, fill=fill)

# ---- scenes (portrait 1152 x 2048, landscape 1728 x 1296): empty limestone in the middle for the envelope
bg = props(limestone(1152, 2048), (0, 0, 1152, 520)); label(bg, 'PLACEHOLDER - scene (art pass)', (40, 1960)); save(bg, 'bg.jpg', 86)
bl = props(limestone(1728, 1296), (0, 0, 1728, 360)); label(bl, 'PLACEHOLDER - scene (art pass)', (40, 1230)); save(bl, 'bg-land.jpg', 86)

# ---- envelope: the 50th layers recoloured to French blue paper, cobalt liner, lemon wax (geometry unchanged)
def recolour(name, tint, keep=0.35):
    im = Image.open(os.path.join(SRC50, name)).convert('RGBA'); a = np.array(im).astype(float)
    lum = (a[..., :3] @ np.array([.299, .587, .114]))[..., None] / 255
    col = np.array(tint, float)[None, None, :] * (0.55 + 0.6 * lum)
    a[..., :3] = np.clip(col * (1 - keep) + a[..., :3] * keep * (np.array(tint) / 255.0), 0, 255)
    return Image.fromarray(a.astype('uint8'), 'RGBA')
save(recolour('env-pocket.webp', FBLUE, .2), 'env-pocket.webp')
save(recolour('env-flap.webp', FBLUE, .2), 'env-flap.webp')
save(recolour('env-back.webp', COBALT, .2), 'env-back.webp')
save(recolour('env-flapin.webp', COBALT, .2), 'env-flapin.webp')
for n in ['env-dropshadow.png', 'env-flapshadow.png']:
    Image.open(os.path.join(SRC50, n)).save(os.path.join(OUT, n))
S = 3; SX, SY = 215 * S, 168 * S
def seal(pressed):
    im = Image.new('RGBA', (1290, 936), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for k in range(72):   # the wavy rim of the wax
        t = k / 72 * 2 * math.pi; r = 112 + 7 * math.sin(t * 9) + random.uniform(-3, 3)
        pts.append((SX + r * math.cos(t), SY + r * math.sin(t)))
    d.polygon(pts, fill=LEMON + (255,))
    d.ellipse([SX - 82, SY - 82, SX + 82, SY + 82], outline=(214, 160, 26, 255), width=6)
    if pressed:
        f = ImageFont.truetype(GOUDY, 104); d.text((SX, SY + 4), '70', font=f, fill=(196, 140, 18, 255), anchor='mm')
    return im.filter(ImageFilter.GaussianBlur(0.8))
save(seal(True), 'env-seal.webp'); save(seal(False).resize((1290, 936)), 'env-wax0.webp')
sp = Image.new('RGBA', (1290, 936), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
for ang, ln in [(-150, 190), (-120, 170)]:   # two lemon leaves and a white blossom under the seal (stand-ins)
    t = math.radians(ang); ex, ey = SX + ln * math.cos(t), SY + ln * math.sin(t)
    d.line([SX, SY, ex, ey], fill=(96, 110, 80, 255), width=6)
    mx, my = (SX + ex) / 2, (SY + ey) / 2
    d.ellipse([mx - 60, my - 26, mx + 60, my + 26], fill=GREEN + (255,))
d.ellipse([SX - 190, SY - 40, SX - 130, SY + 20], fill=(252, 252, 248, 255), outline=(220, 215, 200, 255), width=3)
save(sp, 'env-sprig.webp')
# wax drop, stamp (white ceramic handle with a blue band), glint
dr = Image.new('RGBA', (96, 153), (0, 0, 0, 0)); d = ImageDraw.Draw(dr)
d.ellipse([18, 60, 78, 148], fill=LEMON + (255,)); d.polygon([(48, 12), (24, 90), (72, 90)], fill=LEMON + (255,)); save(dr, 'drop.webp')
st = Image.new('RGBA', (240, 599), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
d.rounded_rectangle([60, 10, 180, 470], 50, fill=(246, 246, 242, 255), outline=(200, 205, 214, 255), width=4)
d.rectangle([60, 300, 180, 340], fill=COBALT + (255,)); d.rounded_rectangle([20, 470, 220, 590], 20, fill=(170, 160, 140, 255))
save(st, 'stamp.webp')
Image.open(os.path.join(SRC50, 'glint.webp')).save(os.path.join(OUT, 'glint.webp'))

# ---- two lemon leaves for the table (220 x 132, the page draws them 62-84 px wide)
for name, tone in [('leaf-a.webp', GREEN), ('leaf-b.webp', (118, 134, 100))]:
    lf = Image.new('RGBA', (220, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(lf)
    d.polygon([(8, 66), (60, 22), (150, 18), (212, 66), (150, 112), (60, 108)], fill=tone + (255,))
    d.line([(8, 66), (212, 66)], fill=(200, 206, 180, 255), width=3)
    save(lf.filter(ImageFilter.GaussianBlur(0.6)), name)

# ---- leaf shadow: ONE small tile that repeats without seams (512 x 512, grey on transparent; the page multiplies it)
T = 512; sh = Image.new('L', (T, T), 0); d = ImageDraw.Draw(sh)
for k in range(26):
    x, y, a, L = random.uniform(0, T), random.uniform(0, T), random.uniform(0, math.pi), random.uniform(50, 110)
    for ox in (-T, 0, T):
        for oy in (-T, 0, T):
            cx, cy = x + ox, y + oy; dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
            px, py = -math.sin(a) * L * .2, math.cos(a) * L * .2
            d.polygon([(cx - dx, cy - dy), (cx + px, cy + py), (cx + dx, cy + dy), (cx - px, cy - py)], fill=255)
sh = sh.filter(ImageFilter.GaussianBlur(9))
rgba = Image.merge('RGBA', [Image.new('L', (T, T), 70), Image.new('L', (T, T), 78), Image.new('L', (T, T), 64), sh])
save(rgba, 'leafshadow.webp', 80)

# ---- face: white cotton card with a blind-embossed frame (screen 960 x 1344, print 1500 x 2100, thumb 300 x 420)
def paper(w, h):
    a = np.zeros((h, w, 3)); n = noise(w, h, 6, 5) + np.random.randn(h, w) * 1.6
    for c in range(3): a[..., c] = CARD[c] + n
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); k = w / 480
    d = ImageDraw.Draw(im)
    for off, col in [(0, (232, 230, 222)), (1.2, (255, 255, 255))]:   # the embossed frame: a shadow line and a light line
        i = 30 * k + off * k
        d.rounded_rectangle([i, i, w - i, h - i], int(10 * k), outline=col, width=max(1, int(1.6 * k)))
    return im
save(paper(960, 1344), 'front-a.jpg', 88); save(paper(1500, 2100), 'print-a.jpg', 90)

# ---- the two painted tiles (WITHOUT digits; the page draws the digits): 360 x 360 each (118 px on the card, print x3)
for i in (1, 2):
    t = Image.new('RGBA', (360, 360), (250, 250, 247, 255)); d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 350, 350], outline=COBALT + (255,), width=12)
    d.rectangle([30, 30, 330, 330], outline=FBLUE + (255,), width=5)
    for cx, cy in [(30, 30), (330, 30), (30, 330), (330, 330)]:
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=COBALT + (255,) if i == 1 else FBLUE + (255,))
    save(t, 'tile-%d.webp' % i)

# ---- the two branches (full card canvas 1440 x 2016 = 480 x 672 at x3), drawn along the stroke paths of invite.js
LEFT = [[62, 636], [50, 580], [44, 520], [45, 460], [50, 400], [58, 345], [70, 296]]
def branch(path):
    K = 3; im = Image.new('RGBA', (480 * K, 672 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(x * K, y * K) for x, y in path]
    d.line(pts, fill=COBALT + (255,), width=4 * K, joint='curve')
    for j in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[j], pts[j + 1]
        for s in (0.3, 0.75):
            x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            side = 1 if (j + (s > .5)) % 2 else -1
            lx, ly = x + side * 20 * K, y - 8 * K
            d.polygon([(x, y), ((x + lx) / 2, (y + ly) / 2 - 7 * K), (lx, ly), ((x + lx) / 2, (y + ly) / 2 + 7 * K)], fill=COBALT + (235,))
    return im.filter(ImageFilter.GaussianBlur(1.2))
save(branch(LEFT), 'branch-left.webp'); save(branch([[480 - x, y] for x, y in LEFT]), 'branch-right.webp')

# ---- the lemon (168 x 150 = 56 x 50 on the card at x3): blue outline, then yellow fill
for name, filled in [('lemon-outline.webp', False), ('lemon-fill.webp', True)]:
    lm = Image.new('RGBA', (168, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(lm)
    box = [14, 22, 154, 128]
    if filled: d.ellipse(box, fill=LEMON + (255,), outline=(214, 160, 26, 255), width=4)
    else: d.ellipse(box, outline=COBALT + (255,), width=7)
    d.polygon([(150, 75), (164, 66), (164, 84)], fill=(LEMON if filled else COBALT) + (255,))
    save(lm.filter(ImageFilter.GaussianBlur(0.7)), name)

# ---- thumb (300 x 420): the composed face at small size, for the buyer page
th = paper(300, 420).convert('RGBA'); k = 300 / 480
for i, ch in enumerate('70'):
    t = Image.open(os.path.join(OUT, 'tile-%d.webp' % (i + 1))).convert('RGBA').resize((int(118 * k), int(118 * k)))
    x = int((240 - 124 + i * 130) * k); th.alpha_composite(t, (x, int(100 * k)))
    ImageDraw.Draw(th).text((x + 118 * k / 2, (100 + 59) * k), ch, font=ImageFont.truetype(GOUDY, int(94 * k)), fill=COBALT, anchor='mm')
for n in ['branch-left.webp', 'branch-right.webp']: th.alpha_composite(Image.open(os.path.join(OUT, n)).convert('RGBA').resize((300, 420)))
save(th, 'thumb-a.jpg', 88)
print('placeholders written to', OUT)
