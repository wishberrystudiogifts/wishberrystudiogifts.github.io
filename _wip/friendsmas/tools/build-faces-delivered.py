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
CREAM, TOM, MINT, GREEN, PINK, YEL = '#F6EEDD', '#E0452E', '#8ED2B4', '#1F5B46', '#F4A6BA', '#F5C242'
def bulbs(path_pts, n, cols, seed):
    r = np.random.default_rng(seed); s = ''
    (x0, y0), (cx, cy), (x1, y1) = path_pts
    for i in range(n):
        t = (i + 0.5) / n
        x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1; y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1
        dx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx); dy = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        ang = math.degrees(math.atan2(dy, dx)) + r.uniform(-16, 16)
        c = cols[i % len(cols)]
        s += '<g transform="translate(%.1f %.1f) rotate(%.1f)"><rect x="-13" y="2" width="26" height="24" rx="5" fill="%s"/><path d="M-27 46 C-27 22 27 22 27 46 C27 78 9 104 0 112 C-9 104 -27 78 -27 46Z" fill="%s"/><ellipse cx="-10" cy="50" rx="6" ry="13" fill="%s" opacity=".55"/></g>' % (x, y, ang, GREEN, c, CREAM)
    return s
def spark(x, y, r, c, rot=0): return '<path transform="translate(%d %d) rotate(%d) scale(%.2f)" d="M0-10 C1.5-3 3-1.5 10 0 C3 1.5 1.5 3 0 10 C-1.5 3 -3 1.5 -10 0 C-3-1.5 -1.5-3 0-10Z" fill="%s"/>' % (x, y, rot, r / 10, c)
svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 1500 2100"><rect width="1500" height="2100" fill="%s"/>' % (PW, PH, CREAM)
# the cord (two swags) and its bulbs
svg += '<path d="M-40 70 Q 380 330 750 120 Q 1120 330 1540 70" fill="none" stroke="%s" stroke-width="9" stroke-linecap="round"/>' % GREEN
svg += bulbs([(-40, 70), (380, 330), (750, 120)], 4, [TOM, YEL, MINT, PINK, TOM], 3) + bulbs([(750, 120), (1120, 330), (1540, 70)], 5, [PINK, MINT, TOM, YEL, MINT], 4)
for (x, y, r, c, ro) in [(118, 480, 40, YEL, 8), (1386, 540, 30, PINK, 0), (84, 1000, 24, PINK, 20), (1414, 1100, 38, YEL, 12), (120, 1470, 28, MINT, 0), (1392, 1380, 22, TOM, 30), (1290, 430, 18, MINT, 0), (226, 660, 16, TOM, 15)]:
    svg += spark(x, y, r, c, ro)
# the floor (a wavy mint band) and what stands on it: presents, the wonky little tree with ONE ornament, a mug
svg += '<path d="M0 1880 C 200 1846 380 1900 620 1872 C 860 1846 1100 1902 1500 1862 L1500 2100 L0 2100Z" fill="%s"/>' % MINT
svg += '<g transform="translate(96 1640) rotate(-5) scale(1.3)"><rect x="0" y="40" width="210" height="150" rx="8" fill="%s"/><rect x="-10" y="20" width="230" height="46" rx="8" fill="%s"/><rect x="88" y="20" width="34" height="170" fill="%s"/><path d="M105 22 C60 -40 10 -6 60 20 Z M105 22 C150 -40 200 -6 150 20Z" fill="%s"/></g>' % (TOM, '#C93A26', PINK, PINK)
svg += '<g transform="translate(410 1716) rotate(4) scale(1.3)"><rect x="0" y="34" width="130" height="100" rx="6" fill="%s"/><rect x="-8" y="18" width="146" height="34" rx="6" fill="#E3AE2C"/><rect x="52" y="18" width="26" height="116" fill="%s"/></g>' % (YEL, TOM)
svg += '<g transform="translate(1310 1436) rotate(5) scale(1.08)"><path d="M0 -20 L-74 110 L-34 104 L-104 226 L-44 216 L-118 330 L118 330 L44 216 L104 226 L34 104 L74 110Z" fill="%s"/><rect x="-24" y="330" width="48" height="40" fill="#7A4A2A"/><path d="M-66 366 L66 366 L52 470 L-52 470Z" fill="%s"/><path d="M-74 352 L74 352 L74 380 L-74 380Z" fill="#EE94AB"/><circle cx="-38" cy="250" r="21" fill="%s"/><rect x="-44" y="222" width="12" height="10" fill="%s"/></g>' % (GREEN, PINK, TOM, YEL)
svg += '<g transform="translate(860 1716) rotate(-3) scale(1.3)"><rect x="0" y="0" width="120" height="126" rx="14" fill="%s"/><path d="M118 28 C176 24 176 100 118 96" fill="none" stroke="%s" stroke-width="18"/><rect x="0" y="0" width="120" height="22" rx="10" fill="#B63822"/><path d="M34 -24 C20 -44 50 -54 36 -78 M78 -22 C64 -42 94 -52 80 -76" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" opacity=".8"/></g>' % (TOM, TOM, GREEN)
svg += '</svg>'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': PW, 'height': PH}); pg.set_content('<html><body style="margin:0">%s</body></html>' % svg)
    a = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(np.float32); b.close()
cream = np.array([0xF6, 0xEE, 0xDD], np.float32)
inkm = np.clip(np.abs(a - cream).sum(2) / 60.0, 0, 1)                     # where there is ink
# off-register: the print as a whole sits a hair to the lower right of a pale pink "first pass"
sh = np.roll(np.roll(inkm, 7, 0), 9, 1); ghost = np.clip(sh - inkm, 0, 1)[..., None]
a = a * (1 - ghost * 0.55) + np.array([0xF4, 0xA6, 0xBA], np.float32) * ghost * 0.55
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
for pts in ([(1262, -20), (1250, 700), (1272, 1400), (1256, 2120)], [(-20, 232), (500, 218), (1000, 240), (1520, 224)]):
    t = twine(pts); paste_shadow(t, 5, 7, 4, 0.4); comp(t)
bx, by = 1258, 230
for cv_ in (curve((bx, by), (bx - 190, by - 170), (bx - 260, by + 40), (bx, by)), curve((bx, by), (bx + 120, by - 190), (bx + 250, by - 10), (bx, by)), curve((bx, by), (bx - 60, by + 90), (bx - 150, by + 120), (bx - 170, by + 210)), curve((bx, by), (bx + 40, by + 100), (bx + 120, by + 110), (bx + 100, by + 230))):
    t = twine(cv_, 12); paste_shadow(t, 6, 9, 5, 0.38); comp(t)
kn = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(kn).ellipse([bx - 20, by - 17, bx + 20, by + 17], fill=(206, 54, 42, 255)); paste_shadow(kn, 3, 4, 3, 0.4); comp(kn)
# the label: a big sheet of off-white paper, a little crooked, red double rule like an old parcel label
LX0, LY0, LX1, LY1 = 118, 372, 1212, 1880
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
stl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); stl.paste(Image.fromarray(np.dstack([np.full((420, 420), 200), np.full((420, 420), 52), np.full((420, 420), 44), sa * 255]).astype(np.uint8), 'RGBA'), (866, 1436))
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
for t in [(168, 420, 330, 96, -38, 'stripe', 1), (1170, 1846, 340, 96, -33, 'stripe', 2), (1190, 436, 300, 92, 41, 'plain', 3), (150, 1832, 300, 92, 36, 'mint', 4), (700, 1946, 420, 96, 3, 'plain', 5), (640, 150, 380, 96, -5, 'stripe', 6), (1420, 1150, 240, 92, 82, 'mint', 7), (60, 1140, 230, 92, 96, 'plain', 8)]:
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
