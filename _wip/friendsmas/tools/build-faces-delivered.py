# Friendsmas invitation "Delivered" (29 Nov 2026) - the three faces (5 x 7 in), three styles for three kinds of party.
#   python3 build-faces-delivered.py <gen dir> <assets out>
# A "Poster"     - any Friendsmas: a two-colour-print poster on cream paper, a string of big bulbs, a wonky little tree.
#                  Drawn here (SVG -> Chrome), then printed "badly" on purpose: grainy ink, colours slightly off register.
# B "Parcel"     - gift exchange / white elephant: a present wrapped in kraft paper with far too much tape, baker's twine
#                  and a big address label. Computed here (paper, creases, twine, label, tape, rubber stamp).
# C "Ugly Sweater" - our own picture (Z-Image-Turbo, seed 514): a knitted sweater with cross-eyed reindeer and a sewn-on patch.
# The words of the party are set by the page (invite.css); these pictures only leave the room for them.
# Out: front-x.jpg 960x1344, print-x.jpg 1500x2100, thumb-x.jpg 300x420.
import sys, math, io
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
GEN, OUT = sys.argv[1], sys.argv[2]
PW, PH = 1500, 2100
rng = np.random.default_rng(1129)
def noise(shape, sig, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)
def out(arr, key):
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    im.save('%s/print-%s.jpg' % (OUT, key), quality=90)
    im.resize((960, 1344), Image.LANCZOS).save('%s/front-%s.jpg' % (OUT, key), quality=82)
    im.resize((300, 420), Image.LANCZOS).save('%s/thumb-%s.jpg' % (OUT, key), quality=84)
def font(name, size): return ImageFont.truetype('fonts/ttf/%s.ttf' % name, size)

# ------------------------------------------------------------------ A: poster
# v2 (29 Nov, after Nikola's review: the first poster looked "childish" next to the photographed table): a gig poster for
# grown-ups - two inks and mustard on cream, small bulbs on a thin wire, and a dark green band of marker doodles
# (pizza slice, bottle, tree, present, mug, star, bauble) like the lining of the envelope. No pastel, no clip-art.
CREAM, TOM, GREEN, YEL = '#F6EEDD', '#E0452E', '#1F5B46', '#EDB83C'
def bulbs(path_pts, n, cols, seed):
    r = np.random.default_rng(seed); s = ''
    (x0, y0), (cx, cy), (x1, y1) = path_pts
    for i in range(n):
        t = (i + 0.5) / n
        x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1; y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1
        dx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx); dy = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        ang = math.degrees(math.atan2(dy, dx)) + r.uniform(-14, 14)
        c = cols[i % len(cols)]
        s += '<g transform="translate(%.1f %.1f) rotate(%.1f) scale(.56)"><rect x="-12" y="2" width="24" height="22" rx="4" fill="%s"/><path d="M-24 44 C-24 22 24 22 24 44 C24 74 8 98 0 106 C-8 98 -24 74 -24 44Z" fill="%s"/></g>' % (x, y, ang, GREEN, c)
    return s
def aster(x, y, r, c, rot=0):       # a printer's asterisk instead of a sparkle
    return '<g transform="translate(%d %d) rotate(%d)" stroke="%s" stroke-width="%.1f" stroke-linecap="round">' % (x, y, rot, c, r * 0.3) + ''.join('<path d="M0 %d L0 %d" transform="rotate(%d)"/>' % (-r, r, k * 60) for k in range(3)) + '</g>'
DOODLES = [
 '<path d="M-55 -50 Q0 -74 55 -50 L0 72 Z"/><path d="M-45 -30 Q0 -50 45 -30"/><circle cx="-12" cy="-8" r="8"/><circle cx="16" cy="6" r="7"/><circle cx="-2" cy="30" r="6"/>',
 '<path d="M-13 -80 H13 V-42 Q13 -24 29 -10 V70 Q29 80 20 80 H-20 Q-29 80 -29 70 V-10 Q-13 -24 -13 -42 Z"/><path d="M-29 14 H29 M-29 46 H29 M-13 -66 H13"/>',
 '<path d="M0 -80 L-34 -28 H-16 L-48 20 H-22 L-56 66 H56 L22 20 H48 L16 -28 H34 Z"/><path d="M-10 66 V84 H10 V66"/>',
 '<path d="M-52 -16 H52 V72 H-52 Z M-60 -40 H60 V-16 H-60 Z M0 -40 V72"/><path d="M0 -40 C-42 -88 -72 -46 0 -40 C42 -88 72 -46 0 -40"/>',
 '<path d="M-46 -36 H34 V50 Q34 68 16 68 H-28 Q-46 68 -46 50 Z"/><path d="M34 -16 C72 -20 72 36 34 32"/><path d="M-20 -54 C-30 -68 -10 -76 -20 -92 M8 -54 C-2 -68 18 -76 8 -92"/>',
 '<path d="M0 -70 L18 -22 L70 -20 L29 12 L43 62 L0 33 L-43 62 L-29 12 L-70 -20 L-18 -22 Z"/>',
 '<circle cx="0" cy="16" r="46"/><path d="M-12 -44 H12 V-30 H-12 Z"/><path d="M0 -44 C0 -66 20 -64 15 -50"/><path d="M-42 8 L-21 26 L0 8 L21 26 L42 8"/>',
]
svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 1500 2100"><rect width="1500" height="2100" fill="%s"/>' % (PW, PH, CREAM)
# the wire (two swags) and its small bulbs
svg += '<path d="M-40 84 Q 380 300 750 122 Q 1120 300 1540 84" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % GREEN
svg += bulbs([(-40, 84), (380, 300), (750, 122)], 6, [TOM, YEL, GREEN], 3) + bulbs([(750, 122), (1120, 300), (1540, 84)], 6, [YEL, GREEN, TOM], 4)
for (x, y, r, c, ro) in [(112, 520, 26, YEL, 8), (1392, 600, 22, TOM, 0), (1404, 1240, 26, YEL, 12), (104, 1330, 20, TOM, 20)]:
    svg += aster(x, y, r, c, ro)
# the band at the foot: a tomato rule, then dark green with the doodles in cream marker
svg += '<rect x="0" y="1736" width="1500" height="14" fill="%s"/><rect x="0" y="1772" width="1500" height="328" fill="%s"/>' % (TOM, GREEN)
rr = np.random.default_rng(11)
for i, d in enumerate(DOODLES):
    x = 138 + i * 204; y = 1936 + (-14 if i % 2 else 12); ro = rr.uniform(-9, 9)
    svg += '<g transform="translate(%d %d) rotate(%.1f) scale(1.08)" fill="none" stroke="%s" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">%s</g>' % (x, y, ro, CREAM, d)
for i in range(6):                                  # small marks between the doodles
    x = 240 + i * 204; y = 1880 + (70 if i % 2 else -34)
    svg += aster(x, y, 11, YEL if i % 2 else CREAM, int(rr.uniform(0, 60)))
svg += '</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': PW, 'height': PH}); pg.set_content('<html><body style="margin:0">%s</body></html>' % svg)
    a = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(np.float32); b.close()
cream = np.array([0xF6, 0xEE, 0xDD], np.float32)
inkm = np.clip(np.abs(a - cream).sum(2) / 60.0, 0, 1)                     # where there is ink
# off-register: the print as a whole sits a hair to the lower right of a mustard "first pass"
sh = np.roll(np.roll(inkm, 6, 0), 7, 1); ghost = np.clip(sh - inkm, 0, 1)[..., None]
a = a * (1 - ghost * 0.6) + np.array([0xED, 0xB8, 0x3C], np.float32) * ghost * 0.6
g1 = noise((PH, PW), 0.7, 5); g2 = noise((PH, PW), 2.4, 6)
speck = np.clip((g1 * 0.75 + g2 * 0.5) - 0.95, 0, 1) * 1.6                 # pinholes in the ink
a = a + (cream - a) * (np.clip(speck, 0, 0.8) * inkm)[..., None]
a *= (1 + 0.016 * noise((PH, PW), 0.6, 7) + 0.004 * noise((PH, PW), 60, 8))[..., None]      # paper tooth
out(a, 'a')

# ------------------------------------------------------------------ B: parcel
W, H = PW, PH
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
fib = cv2.GaussianBlur(np.random.default_rng(21).standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=5, sigmaY=0.6); fib /= fib.std()
kraft = np.array([196, 158, 112], np.float32)[None, None] * (1 + 0.030 * fib + 0.03 * noise((H, W), 0.7, 22) + 0.018 * noise((H, W), 90, 23))[..., None]
# creases: long soft folds (a light and a dark side each) and a crumple field
hgt = np.zeros((H, W), np.float32)
for (x0, y0, x1, y1, d) in [(-50, 380, 1560, 300, 1.0), (300, -40, 420, 2140, -0.8), (-40, 1700, 1540, 1820, 0.9), (1180, -30, 1100, 2130, 0.7), (-40, 900, 600, 2140, -0.5), (900, -40, 1540, 700, 0.5)]:
    nx, ny = (y1 - y0), -(x1 - x0); L = math.hypot(nx, ny); dd = ((xx - x0) * nx + (yy - y0) * ny) / L
    hgt += d * np.tanh(dd / 9.0) * 6
hgt += 2.2 * noise((H, W), 40, 24) + 0.8 * noise((H, W), 12, 25)
gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=5) / 16; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=5) / 16
kraft *= np.clip(1 - 0.085 * (gx * 0.62 + gy * 0.78), 0.78, 1.2)[..., None]
kraft *= (1.04 - 0.07 * (0.5 * xx / W + 0.5 * yy / H))[..., None]
img = Image.fromarray(np.clip(kraft, 0, 255).astype(np.uint8)).convert('RGBA')
def paste_shadow(layer, dx, dy, sig, k):
    a_ = np.asarray(layer)[..., 3].astype(np.float32) / 255
    s = cv2.GaussianBlur(np.roll(np.roll(a_, dy, 0), dx, 1), (0, 0), sig) * k
    base = np.asarray(img).astype(np.float32); base[..., :3] *= (1 - s[..., None]); img.paste(Image.fromarray(base.astype(np.uint8), 'RGBA'))
def comp(layer): img.alpha_composite(layer)
# baker's twine: red and white twisted, drawn as short alternating pieces along the way, with a messy bow
def twine(pts, wd=13, seed=0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    dense = []
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 3))
        dense += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    dense.append(pts[-1])
    for i in range(len(dense) - 1):
        col = (212, 58, 44, 255) if (i // 4) % 2 == 0 else (246, 240, 228, 255)
        d.line([dense[i], dense[i + 1]], fill=col, width=wd)
    a_ = np.asarray(lay).astype(np.float32)
    al = cv2.GaussianBlur(a_[..., 3], (0, 0), 0.8); edge = cv2.GaussianBlur(a_[..., 3], (0, 0), 3.2) / 255
    a_[..., :3] *= (0.72 + 0.34 * edge[..., None]); a_[..., 3] = al
    return Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8), 'RGBA')
def curve(p0, p1, p2, p3, n=40):
    return [((1 - t) ** 3 * p0[0] + 3 * t * (1 - t) ** 2 * p1[0] + 3 * t * t * (1 - t) * p2[0] + t ** 3 * p3[0], (1 - t) ** 3 * p0[1] + 3 * t * (1 - t) ** 2 * p1[1] + 3 * t * t * (1 - t) * p2[1] + t ** 3 * p3[1]) for t in [i / n for i in range(n + 1)]]
for pts in ([(1388, -20), (1376, 700), (1396, 1400), (1382, 2120)], [(-20, 232), (500, 218), (1000, 240), (1520, 224)]):
    t = twine(pts); paste_shadow(t, 5, 7, 4, 0.4); comp(t)
bx, by = 1384, 230
for cv_ in (curve((bx, by), (bx - 190, by - 170), (bx - 260, by + 40), (bx, by)), curve((bx, by), (bx + 120, by - 190), (bx + 250, by - 10), (bx, by)), curve((bx, by), (bx - 60, by + 90), (bx - 150, by + 120), (bx - 170, by + 210)), curve((bx, by), (bx + 40, by + 100), (bx + 120, by + 110), (bx + 100, by + 230))):
    t = twine(cv_, 12); paste_shadow(t, 6, 9, 5, 0.38); comp(t)
kn = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(kn).ellipse([bx - 20, by - 17, bx + 20, by + 17], fill=(206, 54, 42, 255)); paste_shadow(kn, 3, 4, 3, 0.4); comp(kn)
# the label: a big sheet of off-white paper, a little crooked, red double rule like an old parcel label
LX0, LY0, LX1, LY1 = 70, 372, 1320, 1880
lab = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
d.rounded_rectangle([LX0, LY0, LX1, LY1], 26, fill=(250, 246, 238, 255))
d.rounded_rectangle([LX0 + 30, LY0 + 30, LX1 - 30, LY1 - 30], 14, outline=(206, 60, 46, 255), width=7)
d.rounded_rectangle([LX0 + 46, LY0 + 46, LX1 - 46, LY1 - 46], 8, outline=(206, 60, 46, 255), width=2)
ft = font('courier-prime-700', 30)
d.text(((LX0 + LX1) / 2, LY1 - 78), 'HANDLE WITH CARE  ·  SHAKE GENTLY  ·  NO RETURNS', font=ft, fill=(120, 112, 104, 255), anchor='mm')
la = np.asarray(lab).astype(np.float32)
la[..., :3] *= (1 + 0.012 * noise((H, W), 0.7, 31) + 0.004 * noise((H, W), 70, 32))[..., None] * (1.012 - 0.03 * (yy / H))[..., None]
lab = Image.fromarray(np.clip(la, 0, 255).astype(np.uint8), 'RGBA').rotate(-1.6, resample=Image.BICUBIC, center=((LX0 + LX1) / 2, (LY0 + LY1) / 2))
paste_shadow(lab, 6, 9, 7, 0.34); comp(lab)
# rubber stamp on the label's upper right corner: our own wording
st = Image.new('L', (420, 420), 0); d = ImageDraw.Draw(st)
d.ellipse([14, 14, 406, 406], outline=255, width=10); d.ellipse([40, 40, 380, 380], outline=255, width=3)
fs = font('outfit-800', 74); d.text((210, 168), 'NO', font=fs, fill=255, anchor='mm'); d.text((210, 250), 'PEEKING', font=font('outfit-800', 62), fill=255, anchor='mm')
for i, yv in enumerate((318, 338)): d.line([(110, yv), (310, yv)], fill=255, width=5)
d.text((210, 98), '★  ★  ★', font=font('outfit-800', 30), fill=255, anchor='mm')
st = st.rotate(14, resample=Image.BICUBIC)
sa = np.asarray(st).astype(np.float32) / 255 * np.clip(noise((420, 420), 1.4, 33) * 0.6 + 0.95, 0.25, 1) * 0.82
stl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); stl.paste(Image.fromarray(np.dstack([np.full((420, 420), 200), np.full((420, 420), 52), np.full((420, 420), 44), sa * 255]).astype(np.uint8), 'RGBA'), (950, 1474))
comp(stl)
# far too much tape: crooked strips over the label's corners and on the paper
def tape(cx, cy, L, wd, deg, kind, seed):
    a_ = math.radians(deg); c, s_ = math.cos(a_), math.sin(a_)
    X = (xx - cx) * c + (yy - cy) * s_; Y = -(xx - cx) * s_ + (yy - cy) * c
    zig = np.abs(np.mod(Y + seed, 12.0) / 12.0 - 0.5) * 2 * 10
    dd = np.maximum(np.abs(X) - (L / 2 - zig), np.abs(Y) - wd / 2); al = np.clip(0.5 - dd, 0, 1)
    if kind == 'stripe':
        band = cv2.GaussianBlur((np.mod(X + Y * 0.9, 42.0) < 16).astype(np.float32), (0, 0), 1.2)
        col = np.array([246, 240, 226], np.float32)[None, None] * (1 - band[..., None]) + np.array([214, 62, 46], np.float32) * band[..., None]
    elif kind == 'mint':
        col = np.broadcast_to(np.array([160, 214, 190], np.float32), (H, W, 3)).copy()
    else:
        col = np.broadcast_to(np.array([236, 226, 204], np.float32), (H, W, 3)).copy()
    col = col * (1 + 0.035 * noise((H, W), 0.8, seed + 40) + 0.04 * np.sin(X / 28 + 2 * noise((H, W), 50, seed + 41)))[..., None]
    lay = Image.fromarray(np.dstack([np.clip(col, 0, 255), al * 240]).astype(np.uint8), 'RGBA')
    paste_shadow(lay, 3, 5, 3, 0.3); comp(lay)
for t in [(120, 420, 330, 96, -38, 'stripe', 1), (1280, 1846, 340, 96, -33, 'stripe', 2), (1290, 436, 300, 92, 41, 'plain', 3), (110, 1832, 300, 92, 36, 'mint', 4), (700, 1946, 420, 96, 3, 'plain', 5), (640, 150, 380, 96, -5, 'stripe', 6), (1446, 1150, 240, 92, 82, 'mint', 7), (36, 1140, 230, 92, 96, 'plain', 8)]:
    tape(*t)
out(np.asarray(img.convert('RGB')).astype(np.float32), 'b')

# ------------------------------------------------------------------ C: ugly sweater (our picture, cropped to 5 x 7)
im = Image.open(GEN + '/face-c-sweater-514.webp').convert('RGB')        # 1344 x 1728
cw = round(1728 * 5 / 7); x0 = (1344 - cw) // 2 + 4
im = im.crop((x0, 0, x0 + cw, 1728)).resize((PW, PH), Image.LANCZOS)
c = np.asarray(im).astype(np.float32)
c = c + 0.5 * (c - cv2.GaussianBlur(c, (0, 0), 1.6))                      # the knit stays crisp after enlarging
out(c, 'c')
print('faces done')
