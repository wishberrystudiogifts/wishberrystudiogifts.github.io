#!/usr/bin/env python3
# Birthday series, 70th "The Long Lunch" (7 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# White COTTON card (soft felt surface, #FBFAF6) with a BLIND-DEBOSSED panel (no colour, only relief: the plate mark of a
# letterpress), two hand-painted blue-and-white TILES at the top with the digits painted in cobalt (drawn here - the AI
# never draws digits), cobalt letterpress text, two cobalt brush-painted BRANCHES in the side margins and ONE yellow lemon.
# On the guest page the tiles, digits, branches, lemon and words are LAYERS over front-a.jpg (= face-bg here): this tool
# also composes the whole face for the buyer's thumbnail, the printed sample and the write-in card of the package.
# Card units: 480 x 672 (x 3.125 = print pixels). Zones as in invite.css: top line 42-94, tiles 100-218, "Est." 228,
# details 270-590 between the branches (x 78-402), branches in the margins, lemon at 390,584 (56 x 50).
# Type: Sorts Mill Goudy (top line, script line, note, digits) - La Belle Aurore (the name) - Marcellus (capitals). SIL OFL.
# Outputs -> OUT: face-bg.jpg (paper + deboss only), face-full.jpg (+ tiles, digits, branches, lemon), face-sample.jpg
#   (+ sample words), face-thumb.jpg, face-writein.jpg/png, face-crop-1to1.jpg, tile-1.png / tile-2.png (360, for the page).
# usage: build_face_70.py OUT FONTDIR   env: AGE (70), NAME (Thomas), YEAR (1957), TILE1, TILE2 (square pictures),
#        BRANCH, BRANCH_R (RGBA 1440 x 2016: the left and the right branch on the whole card), LEMON_OL, LEMON_FILL (RGBA 168 x 150)
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '70'); NAME = os.environ.get('NAME', 'Thomas'); YEAR = os.environ.get('YEAR', '1957')
W, H = 1500, 2100; K = W / 480.0
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(sig, seed, sx=None):
    n = np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=sx or sig, sigmaY=sig); return n / (n.std() + 1e-6)
def blur(a, s): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def shift(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
GOUDY, GOUDY_I, SCRIPT, CAPS = 'goudy-latin.ttf', 'goudy-italic-latin.ttf', 'labelleaurore-latin.ttf', 'marcellus-latin.ttf'
COBALT = np.array([31, 63, 122], np.float32)

def text_mask(txt, fnt, cx, cy, track=0.0, KK=2):
    """centred text -> float mask; track = extra space between letters, in em"""
    f = fnt; im = Image.new('L', (W * KK, H * KK), 0); d = ImageDraw.Draw(im)
    tr = track * f.size; ws = [f.getlength(c) for c in txt]; total = sum(ws) + tr * (len(txt) - 1)
    asc, desc = f.getmetrics(); x = cx * KK - total / 2; y = cy * KK - (asc + desc) / 2
    if track == 0: d.text((cx * KK - f.getlength(txt) / 2, y), txt, fill=255, font=f)
    else:
        for c, w_ in zip(txt, ws): d.text((x, y), c, fill=255, font=f); x += w_ + tr
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
def T(txt, name, size_u, cx_u, cy_u, track=0.0):            # sizes and positions in CARD UNITS (as in invite.css)
    return text_mask(txt, font(name, round(size_u * K * 2)), cx_u * K, cy_u * K, track, 2)

# ---------- paper: white cotton card, soft felt surface (matte, a little tooth), a breath warmer toward the edges
PAPER = np.array([251, 250, 246], np.float32)
felt = 0.006 * noise(1.2, 1) + 0.007 * noise(0.6, 2) + 0.005 * noise(5, 3) + 0.004 * noise(90, 4)
paper = PAPER[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.022 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.998, 0.992], np.float32)

# ---------- blind deboss: the whole inner panel pressed a hair into the sheet (plate mark), rounded corners; light from
# the upper left -> the top and left walls are in shade, the bottom and right walls catch the light. No ink.
INSET, RAD = 96.0, 22.0                                    # 96 px = 0.32 in from the edge (nothing closer than 0.3 in)
qx = np.abs(xx - W / 2) - (W / 2 - INSET - RAD); qy = np.abs(yy - H / 2) - (H / 2 - INSET - RAD)
panel = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - RAD      # < 0 inside the panel
hgt = -np.clip(0.5 - panel / 5.0, 0, 1)                                                                    # the pressed panel is lower, a soft wall 5 px wide
hgt = blur(hgt, 1.4)
gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
rel = (gx * 0.55 + gy * 0.83)                                                                             # light direction (from the upper left)
paper = paper * (1 + np.clip(rel * 0.95, -0.085, 0.05))[..., None]
paper *= (1 - 0.006 * np.clip(0.5 - panel / 30.0, 0, 1))[..., None]                                       # the pressed field is a breath smoother/darker
Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=94, subsampling=0)

def press(base, m, depth=1.0):
    """something pressed into soft paper: a dark inner lip up-left, a light lip down-right"""
    s = blur(m, 1.2)
    lip_d = np.clip(s - shift(s, 2, 2), 0, 1); lip_l = np.clip(s - shift(s, -2, -2), 0, 1)
    return base * (1 - 0.26 * depth * lip_d * (1 - m))[..., None] + (10 * depth * lip_l * (1 - m))[..., None]
def lay_ink(base, m, col=COBALT, seed=21):
    base = press(base, m, 0.8)
    ink = col[None, None] * (1 + 0.03 * noise(0.8, seed) + 0.04 * noise(12, seed + 1))[..., None]
    a = np.clip(m * (0.95 + 0.035 * noise(1.5, seed + 2)), 0, 1)[..., None]
    return base * (1 - a) + ink * a
def over(base, rgba, x, y):
    """alpha-composite an RGBA picture (PIL) with its top-left at x, y (print pixels)"""
    a = np.asarray(rgba.convert('RGBA')).astype(np.float32); h, w = a.shape[:2]
    x, y = int(round(x)), int(round(y)); sub = base[y:y + h, x:x + w]; al = a[..., 3:] / 255
    base[y:y + h, x:x + w] = sub * (1 - al) + a[..., :3] * al; return base

# ---------- the two painted tiles with their digits (cobalt, painted under the glaze: the tile's own light stays on top)
TY, TS, TG, TD = 100.0, 118.0, 12.0, 94.0                  # = TILES in invite.js
def tile_pic(path, digit, seed):
    t = Image.open(path).convert('RGB').resize((360, 360), Image.LANCZOS)
    S_ = 360; a = np.asarray(t).astype(np.float32)
    g_ = np.median(a[120:240, 120:240].reshape(-1, 3), 0); a = np.clip(a * (np.array([246.0, 245.0, 241.0]) / g_), 0, 255)   # the glaze as white as the card's light (the photograph is a little grey)
    f = font(GOUDY, round(TD / TS * S_ * 4)); im = Image.new('L', (S_ * 4, S_ * 4), 0); box = f.getbbox(digit, features=['lnum'])   # LINING figures, as on the page
    ImageDraw.Draw(im).text((S_ * 2 - (box[0] + box[2]) / 2, S_ * 2 - (box[1] + box[3]) / 2 + 0.012 * S_ * 4), digit, fill=255, font=f, features=['lnum'])
    m = cv2.resize(np.asarray(im).astype(np.float32) / 255, (S_, S_), interpolation=cv2.INTER_AREA)
    r = np.random.default_rng(seed); n1 = cv2.GaussianBlur(r.standard_normal((S_, S_)).astype(np.float32), (0, 0), 9); n1 /= n1.std()
    n2 = cv2.GaussianBlur(r.standard_normal((S_, S_)).astype(np.float32), (0, 0), 1.2); n2 /= n2.std()
    edge = np.clip(m - cv2.GaussianBlur(m, (0, 0), 2.2), 0, 1)                         # pigment pools at the edge of a brush stroke
    dens = np.clip(0.86 + 0.07 * n1 + 0.03 * n2 + 0.30 * edge, 0.6, 1.0) * m
    lum = a.mean(2, keepdims=True) / 255.0                                              # the glaze's own highlights and shading
    paint = COBALT[None, None] * (0.72 + 0.36 * lum)
    out = a * (1 - dens[..., None]) + paint * dens[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def lay_tiles(base):
    n = len(AGE); x0 = 240 - (n * TS + (n - 1) * TG) / 2
    for i, dgt in enumerate(AGE):
        src = os.environ.get('TILE%d' % (i % 2 + 1))
        if not src: continue
        pic, plain = tile_pic(src, dgt, 70 + i)
        plain.save(os.path.join(OUT, 'tile-%d.png' % (i % 2 + 1)))
        px = round(TS * K); im = pic.resize((px, px), Image.LANCZOS).convert('RGBA')
        # rounded corners (7 units on the page) and a soft small shadow: the tile lies ON the card
        mk = Image.new('L', (px * 4, px * 4), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, px * 4 - 1, px * 4 - 1), radius=round(7 * K * 4), fill=255)
        im.putalpha(mk.resize((px, px), Image.LANCZOS))
        X, Y = (x0 + i * (TS + TG)) * K, TY * K
        shm = np.zeros((H, W), np.float32); shm[int(Y):int(Y) + px, int(X):int(X) + px] = 1
        sh = blur(shift(shm, 5, 7), 6) * 0.20 + blur(shift(shm, 2, 2), 1.5) * 0.14
        base *= (1 - sh)[..., None]
        base = over(base, im, X, Y)
    return base

# ---------- the branches (left picture, mirrored for the right) and the one lemon
def lay_art(base, lemon='fill'):
    b = os.environ.get('BRANCH')
    if b:
        im = Image.open(b).convert('RGBA').resize((W, H), Image.LANCZOS)
        base = over(base, im, 0, 0)
        br = os.environ.get('BRANCH_R'); base = over(base, Image.open(br).convert('RGBA').resize((W, H), Image.LANCZOS) if br else im.transpose(Image.FLIP_LEFT_RIGHT), 0, 0)
    l = os.environ.get('LEMON_FILL' if lemon == 'fill' else 'LEMON_OL')
    if l:
        im = Image.open(l).convert('RGBA').resize((round(56 * K), round(50 * K)), Image.LANCZOS)
        base = over(base, im, 390 * K, 584 * K)
    return base

full = lay_art(lay_tiles(paper.copy()))
Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-full.jpg'), quality=93, subsampling=0)

# ---------- sample words, set as the page sets them (invite.css .itop / .iest / .iin, fitted font 9.25 px since 7 Dec: the
# ornament sits 2.05 em under the name so script descenders - Margaret, Gregory - never touch it)
E = 9.25
def words(name=True):
    m = np.zeros((H, W), np.float32)
    def add(mm):
        nonlocal m; m = np.maximum(m, mm)
    add(T('Please join us for a long lunch celebrating', GOUDY_I, 17.5, 240, 68, 0.01))
    add(T('EST. ' + YEAR, CAPS, 11, 240, 233.5, 0.34))
    y = 270.0
    add(T('Seventy Years of', GOUDY, 3.1 * E, 240, y + 3.1 * E * 0.55)); y += 3.1 * E * 1.1 + 0.02 * 5.6 * E
    if name: add(T(NAME, SCRIPT, 5.6 * E, 240, y + 5.6 * E * 0.54))
    y += 5.6 * E * 1.08
    y += 2.05 * E; orn_y = y + 0.3 * E; y += 0.6 * E + 0.8 * E
    return m, y, orn_y
def details(m, y):
    def add(mm):
        nonlocal m; m = np.maximum(m, mm)
    def line(txt, size, track, lh, mt):
        nonlocal y; y += mt; add(T(txt, CAPS, size, 240, y + size * lh / 2, track)); y += size * lh
    line('SUNDAY, APRIL 18', 1.55 * E, 0.15, 1.3, 0)
    line('1:00 PM', 1.2 * E, 0.14, 1.35, 0.5 * 1.2 * E)
    line('VILLA ROSA, 18 GARDEN LANE, NAPA', 1.2 * E, 0.14, 1.35, 0.35 * 1.2 * E)
    s = 1.08 * E
    line('1:00 WELCOME DRINKS', s, 0.12, 1.4, 1.0 * s); line('2:00 LUNCH IS SERVED', s, 0.12, 1.4, 0); line('4:00 CAKE & TOASTS', s, 0.12, 1.4, 0)
    y += 0.6 * 1.9 * E; add(T('Your presence is the only gift', GOUDY_I, 1.9 * E, 240, y + 1.9 * E * 0.6)); y += 1.9 * E * 1.2
    line('RSVP TO ANNA BY APRIL 1', s, 0.12, 1.4, 1.0 * s); line('HOSTED BY ANNA, PETER & THE GRANDCHILDREN', s, 0.12, 1.4, 0)
    line('+1 555 014 2233', s, 0.08, 1.4, 0.2 * s)
    return m
def ornament(base, orn_y):
    # a fine cobalt rule either side of a small lemon-yellow diamond (as .orn on the page)
    cy = orn_y * K; r = (np.abs(yy - cy) < 1.3) * (np.abs(xx - W / 2) > 0.7 * E * K) * (np.abs(xx - W / 2) < (0.7 + 4.2) * E * K)
    base = lay_ink(base, r.astype(np.float32) * 0.7)
    d = np.clip(0.42 * E * K - (np.abs(xx - W / 2) + np.abs(yy - cy)) + 0.5, 0, 1)
    return base * (1 - d[..., None]) + np.array([224, 177, 42], np.float32)[None, None] * d[..., None]
m, y, orn_y = words(True); m = details(m, y)
face = ornament(lay_ink(full.copy(), m), orn_y)
out = np.clip(face, 0, 255).astype(np.uint8)
Image.fromarray(out).save(os.path.join(OUT, 'face-sample.jpg'), quality=93, subsampling=0)
Image.fromarray(out).resize((190, 266), Image.LANCZOS).save(os.path.join(OUT, 'face-thumb.jpg'), quality=90)
Image.fromarray(out).resize((750, 1050), Image.LANCZOS).save(os.path.join(OUT, 'face-sample-half.jpg'), quality=90)
Image.fromarray(out[250:1150, 150:1350]).save(os.path.join(OUT, 'face-crop-1to1.jpg'), quality=92)
print('ok')

# ---------- the WRITE-IN version for the printed files 02-04 (filled in by hand): top line, tiles and the script line
# printed; fine cobalt rules for the name, date, time, place and RSVP between the branches
m, y, orn_y = words(False)
def rule_at(y_u, x0_u, x1_u, w=2.2): return np.clip(w / 2 + 0.5 - np.abs(yy - y_u * K), 0, 1) * (xx >= x0_u * K) * (xx <= x1_u * K)
def label_rule(lbl, y_u, x0_u, x1_u, size=8.4):
    global m
    f = font(CAPS, round(size * K * 2)); lw = (f.getlength(lbl) + 0.2 * f.size * (len(lbl) - 1)) / 2 / K
    m = np.maximum(m, T(lbl, CAPS, size, x0_u + lw / 2, y_u - 3.4, 0.2)); m = np.maximum(m, rule_at(y_u + 1.6, x0_u + lw + 5, x1_u))
m = np.maximum(m, rule_at(366, 118, 362, 2.6))                        # the name, by hand, in big letters
label_rule('DATE', 430, 92, 250); label_rule('TIME', 430, 262, 388)
label_rule('PLACE', 474, 92, 388)
m = np.maximum(m, rule_at(512, 92, 388))
label_rule('RSVP', 556, 92, 388)
wface = ornament(lay_ink(full.copy(), m), 392.0)
wo = np.clip(wface, 0, 255).astype(np.uint8)
Image.fromarray(wo).save(os.path.join(OUT, 'face-writein.jpg'), quality=95, subsampling=0)
Image.fromarray(wo).save(os.path.join(OUT, 'face-writein.png'), optimize=True)
Image.fromarray(wo).resize((750, 1050), Image.LANCZOS).save(os.path.join(OUT, 'face-writein-half.jpg'), quality=90)
print('write-in ok')
