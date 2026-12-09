#!/usr/bin/env python3
# Birthday series, 80th "The Family Album" (9 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# A cream ALBUM PAGE (soft cotton, one fine old-gold keyline like the ruled edge of an album leaf). At the top a small
# dark green book-cloth PLAQUE "mounted" with four black photo corners carries the gold 80 (drawn here - the AI never draws
# digits) and, under it, the years (buyer text on the page). Dark green letterpress text, the name in an old pen hand.
# On the guest page the plaque (plaque.webp), the gold number (plaque-80.webp), the years and the words are LAYERS over
# front-a.jpg (= face-bg here). This tool also composes the whole face for the thumbnail, the printed sample and the
# write-in card of the package.
# Card units: 480 x 672 (x 3.125 = print pixels). Zones as in the series: top line 42-94, plaque 100-236 (x 138-342; it
# takes the place of the 70th's tiles AND its "Est." line), years inside the plaque at y 216, details 270-590 (x 78-402).
# Plaque pictures: 684 x 480 px = the card-units box x 126..354, y 90..250 (3 px per unit).
# Type: Old Standard TT (top line, title line, note, number) - Mrs Saint Delafield (the name) - Spectral SC (capitals). SIL OFL.
# usage: build_face_80.py OUT FONTDIR   env: AGE (80), NAME (Eleanor), YEAR (1947), NAME_K (name size in E, 8.1), SUFFIX ('')
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '80'); NAME = os.environ.get('NAME', 'Eleanor'); YEAR = os.environ.get('YEAR', '1947')
NAME_K = float(os.environ.get('NAME_K', 8.1)); SUF = os.environ.get('SUFFIX', '')
W, H = 1500, 2100; K = W / 480.0
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(sig, seed, shape=None):
    n = np.random.default_rng(seed).standard_normal(shape or (H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sig); return n / (n.std() + 1e-6)
def blur(a, s): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def shift(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
OS, OS_I, OS_B = 'old-standard-tt-latin-400-normal.ttf', 'old-standard-tt-latin-400-italic.ttf', 'old-standard-tt-latin-700-normal.ttf'
SCRIPT, CAPS = 'mrs-saint-delafield-latin-400-normal.ttf', 'spectral-sc-latin-500-normal.ttf'
INK = np.array([30, 60, 47], np.float32); GOLD_FLAT = np.array([185, 138, 58], np.float32); YEARS_COL = np.array([217, 181, 106], np.float32)

def text_mask(txt, fnt, cx, cy, track=0.0, KK=2, bbox=False):
    """centred text -> float mask; track = extra space between letters, in em; bbox=True centres the INK box (script)"""
    f = fnt; im = Image.new('L', (W * KK, H * KK), 0); d = ImageDraw.Draw(im)
    tr = track * f.size; ws = [f.getlength(c) for c in txt]; total = sum(ws) + tr * (len(txt) - 1)
    asc, desc = f.getmetrics(); x = cx * KK - total / 2; y = cy * KK - (asc + desc) / 2
    if bbox:
        b = f.getbbox(txt); d.text((cx * KK - (b[0] + b[2]) / 2, cy * KK - (b[1] + b[3]) / 2), txt, fill=255, font=f)
    elif track == 0: d.text((cx * KK - f.getlength(txt) / 2, y), txt, fill=255, font=f)
    else:
        for c, w_ in zip(txt, ws): d.text((x, y), c, fill=255, font=f); x += w_ + tr
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
def T(txt, name, size_u, cx_u, cy_u, track=0.0, bbox=False):   # sizes and positions in CARD UNITS (as in invite.css)
    return text_mask(txt, font(name, round(size_u * K * 2)), cx_u * K, cy_u * K, track, 2, bbox)

def gold_foil(shape, seed, lx=0.55):
    """hot-foil old gold: broad soft bands of light along a diagonal, a fine grain"""
    h, w = shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = (x * lx + y) / (w * lx + h)
    band = 0.52 + 0.30 * np.sin(t * 8.5 + 0.7) + 0.13 * np.sin(t * 27.0 + 1.9)
    g = np.clip(band + 0.045 * noise(1.0, seed, (h, w)), 0, 1)[..., None]
    return np.array([146, 104, 42], np.float32)[None, None] * (1 - g) + np.array([246, 218, 146], np.float32)[None, None] * g

# ---------- paper: a cream album page, soft cotton surface, a breath warmer toward the edges
PAPER = np.array([247, 241, 228], np.float32)
felt = 0.006 * noise(1.2, 1) + 0.007 * noise(0.6, 2) + 0.003 * noise(5, 3) + 0.005 * noise(90, 4)
paper = PAPER[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.030 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.997, 0.988], np.float32)
# one fine old-gold keyline (foil) 0.32 in from the edge, a hair-line inside it - nothing closer than 0.3 in
INSET = 96.0
def frame_d(inset): return np.maximum(np.abs(xx - W / 2) - (W / 2 - inset), np.abs(yy - H / 2) - (H / 2 - inset))
key = np.clip(1.6 - np.abs(frame_d(INSET)), 0, 1); hair = np.clip(0.8 - np.abs(frame_d(INSET + 13)), 0, 1) * 0.75
km = np.maximum(key, hair)
foil = gold_foil((H, W), 3)
lip = np.clip(blur(km, 1.2) - shift(blur(km, 1.2), 2, 2), 0, 1)
paper = paper * (1 - 0.20 * lip * (1 - km))[..., None]
paper = paper * (1 - km[..., None]) + foil * km[..., None]
Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=94, subsampling=0)

# ---------- the plaque: dark green book cloth, a fine gold rule, four black photo corners; drawn at 6 px per unit
PS = 6; BX, BY, BW, BH = 126.0, 90.0, 228.0, 160.0            # the pictures' box in card units
PX0, PY0, PX1, PY1 = 138.0 - BX, 100.0 - BY, 342.0 - BX, 236.0 - BY   # the plaque itself inside the box (12..216, 10..146)
ph, pw = int(BH * PS), int(BW * PS)
py_, px_ = np.mgrid[0:ph, 0:pw].astype(np.float32); pu, pv = px_ / PS, py_ / PS           # box coords in units
def aa(d): return np.clip(0.5 - d * PS, 0, 1)
rect = np.maximum(np.maximum(PX0 - pu, pu - PX1), np.maximum(PY0 - pv, pv - PY1))         # < 0 inside the plaque
pal = aa(rect)
weave = 0.030 * np.sin(px_ * 1.35) * np.sin(py_ * 1.35) + 0.035 * noise(0.8, 11, (ph, pw)) + 0.03 * noise(30, 12, (ph, pw))
lightp = 1.10 - 0.16 * (pv - PY0) / (PY1 - PY0) - 0.07 * (pu - PX0) / (PX1 - PX0)         # afternoon light from the upper left
cloth = np.array([27, 58, 45], np.float32)[None, None] * ((1 + weave) * lightp)[..., None]
bev = np.clip(1 + rect / 0.9, 0, 1) * (rect < 0)                                          # the board's edge: lit on top/left, shaded bottom/right
gxr = cv2.Sobel(rect, cv2.CV_32F, 1, 0, ksize=3); gyr = cv2.Sobel(rect, cv2.CV_32F, 0, 1, ksize=3); nr = np.hypot(gxr, gyr) + 1e-6
cloth *= (1 + 0.22 * bev * (-(gxr / nr) * (-0.5) - (gyr / nr) * (-0.85)) * -1)[..., None]
rule = aa(np.abs(rect + 7.0) - 0.42)                                                      # gold rule 7 units inside the edge
pfoil = gold_foil((ph, pw), 5)
cloth = cloth * (1 - 0.25 * aa(np.abs(rect + 6.4) - 0.5) * (1 - rule))[..., None]         # pressed in: a hair of shade
cloth = cloth * (1 - rule[..., None]) + pfoil * rule[..., None]
# photo corners: black paper triangles over each corner (3 units beyond it), a soft sheen line, their own tiny shadow
corner = np.full((ph, pw), 1e3, np.float32); sheen = np.zeros((ph, pw), np.float32)
CL = 21.0
for (cx, cy, sx, sy) in ((PX0 - 3, PY0 - 3, 1, 1), (PX1 + 3, PY0 - 3, -1, 1), (PX0 - 3, PY1 + 3, 1, -1), (PX1 + 3, PY1 + 3, -1, -1)):
    a_, b_ = (pu - cx) * sx, (pv - cy) * sy
    d_ = np.maximum(np.maximum(-a_, -b_), (a_ + b_ - CL) / np.sqrt(2)); corner = np.minimum(corner, d_)
    sheen = np.maximum(sheen, aa(np.abs((a_ + b_ - CL) / np.sqrt(2) + 2.2) - 0.22) * (a_ > 0.8) * (b_ > 0.8))
cal = aa(corner)
ccol = np.array([26, 24, 22], np.float32)[None, None] * (1 + 0.10 * noise(0.9, 13, (ph, pw)))[..., None] + (38 * sheen)[..., None]
rgb = cloth * (1 - cal[..., None]) + ccol * cal[..., None]
alpha = np.maximum(pal, cal)
def sh_of(m, dx, dy, s, amt): return cv2.GaussianBlur(np.roll(np.roll(m, int(dy * PS), 0), int(dx * PS), 1), (0, 0), s * PS) * amt
shadow = np.clip(sh_of(alpha, 1.2, 2.6, 2.6, 0.42) + sh_of(alpha, 0.4, 0.8, 0.7, 0.30), 0, 1) * (1 - alpha)
shcol = np.array([92, 78, 52], np.float32)                                                # warm shadow on cream paper
out_rgb = rgb * alpha[..., None] + shcol[None, None] * (1 - alpha[..., None]); out_a = np.maximum(alpha, shadow)
plaque_hi = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_a * 255]).astype(np.uint8), 'RGBA')
plaque_hi.resize((684, 480), Image.LANCZOS).save(os.path.join(OUT, 'plaque.png'), optimize=True)

# ---------- the gold number alone (same box): Old Standard TT Bold, lining figures, optical centre at card x 240, y 158
NS_U = 92.0; ncx, ncy = 240.0 - BX, 158.0 - BY
f = font(OS_B, round(NS_U * PS)); im = Image.new('L', (pw, ph), 0); box = f.getbbox(AGE)
ImageDraw.Draw(im).text((ncx * PS - (box[0] + box[2]) / 2, ncy * PS - (box[1] + box[3]) / 2), AGE, fill=255, font=f)
nm = np.asarray(im).astype(np.float32) / 255
nfoil = gold_foil((ph, pw), 7, 0.8)
sb = blur(nm, 1.6); rel = np.clip((sb - shift(sb, 3, 3)) * 2.2, -1, 1)                    # foil pressed into cloth: light lip / dark lip
nfoil = nfoil * (1 + 0.20 * rel)[..., None]
nsh = np.clip(cv2.GaussianBlur(np.roll(np.roll(nm, 3, 0), 2, 1), (0, 0), 2.5) * 0.45, 0, 1) * (1 - nm)
num_rgb = nfoil * nm[..., None] + np.array([10, 24, 17], np.float32)[None, None] * (1 - nm[..., None])
num_hi = Image.fromarray(np.dstack([np.clip(num_rgb, 0, 255), np.maximum(nm, nsh) * 255]).astype(np.uint8), 'RGBA')
num_hi.resize((684, 480), Image.LANCZOS).save(os.path.join(OUT, 'plaque-%s.png' % AGE), optimize=True)

def over(base, rgba, x, y):
    a = np.asarray(rgba.convert('RGBA')).astype(np.float32); h, w = a.shape[:2]
    x, y = int(round(x)), int(round(y)); sub = base[y:y + h, x:x + w]; al = a[..., 3:] / 255
    base[y:y + h, x:x + w] = sub * (1 - al) + a[..., :3] * al; return base
def lay_plaque(base, number=True):
    sz = (round(BW * K), round(BH * K))
    base = over(base, plaque_hi.resize(sz, Image.LANCZOS), BX * K, BY * K)
    if number: base = over(base, num_hi.resize(sz, Image.LANCZOS), BX * K, BY * K)
    return base
full = lay_plaque(paper.copy())
Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-full.jpg'), quality=93, subsampling=0)

def press(base, m, depth=1.0):
    s = blur(m, 1.2); lip_d = np.clip(s - shift(s, 2, 2), 0, 1); lip_l = np.clip(s - shift(s, -2, -2), 0, 1)
    return base * (1 - 0.26 * depth * lip_d * (1 - m))[..., None] + (10 * depth * lip_l * (1 - m))[..., None]
def lay_ink(base, m, col=INK, seed=21, pressed=0.8):
    if pressed: base = press(base, m, pressed)
    ink = col[None, None] * (1 + 0.03 * noise(0.8, seed) + 0.04 * noise(12, seed + 1))[..., None]
    a = np.clip(m * (0.95 + 0.035 * noise(1.5, seed + 2)), 0, 1)[..., None]
    return base * (1 - a) + ink * a

# ---------- sample words, set as the page sets them (fitted font E; the name's size is NAME_K x E)
E = 9.25
def years(base):
    return lay_ink(base, T('%s  —  %d' % (YEAR, int(YEAR) + int(AGE)), CAPS, 13.5, 240, 216, 0.16), YEARS_COL, 31, 0)
def words(name=True):
    m = np.zeros((H, W), np.float32)
    def add(mm):
        nonlocal m; m = np.maximum(m, mm)
    add(T('Please join us to celebrate', OS_I, 17.5, 240, 68, 0.01))
    y = 270.0
    add(T('Eighty Years of', OS, 3.1 * E, 240, y + 3.1 * E * 0.55)); y += 3.1 * E * 1.1 + 0.02 * 5.6 * E
    if name: add(T(NAME, SCRIPT, NAME_K * E, 240, y + 5.6 * E * 0.56, bbox=True))
    y += 5.6 * E * 1.08
    y += 2.05 * E; orn_y = y + 0.3 * E; y += 0.6 * E + 0.8 * E
    return m, y, orn_y
def details(m, y):
    def add(mm):
        nonlocal m; m = np.maximum(m, mm)
    def line(txt, size, track, lh, mt):
        nonlocal y; y += mt; add(T(txt, CAPS, size, 240, y + size * lh / 2, track)); y += size * lh
    line('SATURDAY, MAY 15', 1.55 * E, 0.15, 1.3, 0)
    line('3:00 PM', 1.2 * E, 0.14, 1.35, 0.5 * 1.2 * E)
    line('THE GARDEN ROOM, SAVANNAH', 1.2 * E, 0.12, 1.35, 0.35 * 1.2 * E)
    s = 1.08 * E
    line('AFTERNOON TEA · TOASTS & STORIES · CAKE', s, 0.12, 1.4, 0.65 * s)
    y += 0.6 * 1.9 * E; add(T('Please bring a favorite photograph', OS_I, 1.9 * E, 240, y + 1.9 * E * 0.6)); y += 1.9 * E * 1.2
    line('RSVP TO ANNA BY MAY 1', s, 0.12, 1.4, 1.0 * s); line('HOSTED BY ANNA, PETER & THE GRANDCHILDREN', s, 0.12, 1.4, 0)
    line('+1 555 014 2233', s, 0.08, 1.4, 0.2 * s)
    return m
def ornament(base, orn_y):
    cy = orn_y * K; r = (np.abs(yy - cy) < 1.3) * (np.abs(xx - W / 2) > 0.7 * E * K) * (np.abs(xx - W / 2) < (0.7 + 4.2) * E * K)
    base = lay_ink(base, r.astype(np.float32) * 0.85, GOLD_FLAT, 41)
    d = np.clip(0.42 * E * K - (np.abs(xx - W / 2) + np.abs(yy - cy)) + 0.5, 0, 1)
    return base * (1 - d[..., None]) + GOLD_FLAT[None, None] * d[..., None]
# 9 Dec (phase 2): with LAYOUT=<json from tools/face_layout_80.js> the sample words are set EXACTLY where the page sets them
# (every character at the x the browser gave it, on the line's baseline, same font file and size), so the sample face of the
# listing and the package = the guest page / print / video. Without LAYOUT the older E-based approximation below is used.
FONTFILE = {('Old Standard TT', 'normal', '400'): OS, ('Old Standard TT', 'italic', '400'): OS_I, ('Old Standard TT', 'normal', '700'): OS_B,
            ('Mrs Saint Delafield', 'normal', '400'): SCRIPT, ('Spectral SC', 'normal', '500'): 'spectral-sc-latin-500-normal-lnum.ttf',
            ('Spectral SC Years', 'normal', '500'): CAPS}   # final pass: lining figures in the details (the page's -lnum copy), old-style in the years
def layout_masks(path):
    import json
    L = json.load(open(path)); KK = 2
    ink = Image.new('L', (W * KK, H * KK), 0); gold = Image.new('L', (W * KK, H * KK), 0)
    for ln in L['lines']:
        f = font(FONTFILE[(ln['family'], ln['style'], str(ln['weight']))], round(ln['size'] * K * KK))
        d = ImageDraw.Draw(gold if ln['cls'] == 'iyrs' else ink)
        for ch, x in ln['chars']: d.text((x * K * KK, ln['base'] * K * KK), ch, fill=255, font=f, anchor='ls')
    dm = lambda im: cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
    return dm(ink), dm(gold), L['orn']
def ornament_at(base, orn):
    for o in orn:
        cx, cy, w, h = o['cx'] * K, o['cy'] * K, o['w'] * K, o['h'] * K
        if o['tag'] == 'B':   # the diamond (a square turned 45 deg)
            d = np.clip(w / 2 * 1.4142 - (np.abs(xx - cx) + np.abs(yy - cy)) + 0.5, 0, 1)
            base = base * (1 - d[..., None]) + GOLD_FLAT[None, None] * d[..., None]
        else:
            r = (np.abs(yy - cy) < max(1.3, h / 2)) * (np.abs(xx - cx) < w / 2)
            base = lay_ink(base, r.astype(np.float32) * o['opacity'], GOLD_FLAT, 41)
    return base
if os.environ.get('LAYOUT'):
    m, gm, orn = layout_masks(os.environ['LAYOUT'])
    face = ornament_at(lay_ink(lay_ink(full.copy(), gm, YEARS_COL, 31, 0), m), orn)
else:
    m, y, orn_y = words(True); m = details(m, y)
    face = ornament(lay_ink(years(full.copy()), m), orn_y)
out = np.clip(face, 0, 255).astype(np.uint8)
Image.fromarray(out).save(os.path.join(OUT, 'face-sample%s.jpg' % SUF), quality=93, subsampling=0)
Image.fromarray(out).resize((190, 266), Image.LANCZOS).save(os.path.join(OUT, 'face-thumb%s.jpg' % SUF), quality=90)
Image.fromarray(out).resize((750, 1050), Image.LANCZOS).save(os.path.join(OUT, 'face-sample-half%s.jpg' % SUF), quality=90)
Image.fromarray(out[250:1150, 150:1350]).save(os.path.join(OUT, 'face-crop-1to1%s.jpg' % SUF), quality=92)
print('ok')

# ---------- the WRITE-IN version for the printed files 02-04 (filled in by hand): top line, plaque with 80 and the title
# line printed; fine green rules for the name, date, time, place and RSVP
if not SUF:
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
