#!/usr/bin/env python3
# Birthday series, 60th "Zdravica / The Toast" (2 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# Heavy ivory cotton card (felt texture, NOT the envelope's laid paper), burgundy letterpress text, the number in gold
# foil inside an open laurel wreath (the wax seal's motif, repeated), a fine double gold frame with scooped corners.
# Type, three levels: Gloock (number, name) - Monsieur La Doulaise (one script line) - Forum (spaced capitals). SIL OFL.
# Outputs -> OUT: face-bg.jpg (paper + frame + number + wreath: the page lays the buyer's text over it),
#   face-foil.png (mask of everything gold: for the light that crosses the foil), face-sample.jpg (with sample text),
#   face-thumb.jpg (190 px wide: does the number read?).
# usage: build_face_toast.py OUT FONTDIR     env: AGE (60), WORD (Sixty)
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '60'); WORD = os.environ.get('WORD', 'Sixty')
W, H = 1500, 2100
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(sig, seed, sx=None):
    n = np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=sx or sig, sigmaY=sig); return n / (n.std() + 1e-6)
def blur(a, s): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def shift(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
GLOOCK, SCRIPT, FORUM = 'gloock-latin.ttf', 'monsieur-la-doulaise-latin.ttf', 'forum-latin.ttf'

def text_mask(txt, fnt, cx, cy, track=0.0, K=2):
    """centred text -> float mask; track = extra space between letters, in em"""
    f = fnt
    im = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(im)
    tr = track * f.size
    ws = [f.getlength(c) for c in txt]; total = sum(ws) + tr * (len(txt) - 1)
    asc, desc = f.getmetrics(); x = cx * K - total / 2; y = cy * K - (asc + desc) / 2
    if track == 0: d.text((cx * K - f.getlength(txt) / 2, y), txt, fill=255, font=f)
    else:
        for c, w_ in zip(txt, ws): d.text((x, y), c, fill=255, font=f); x += w_ + tr
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
def T(txt, name, size, cx, cy, track=0.0, K=2): return text_mask(txt, font(name, round(size * K)), cx, cy, track, K)

# ---------- paper: ivory cotton with a soft felt texture
IV = np.array([243, 235, 219], np.float32)
felt = 0.011 * noise(1.6, 1) + 0.009 * noise(0.7, 2) + 0.004 * noise(5, 3) + 0.005 * noise(80, 4) + 0.006 * noise(0.5, 5, sx=4)
paper = IV[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.035 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.997, 0.99], np.float32)

# ---------- gold foil: broad soft bands of light, fine grain; edges pressed into the paper
n1 = noise(90, 11); n2 = noise(1.0, 12)
band = 0.5 + 0.5 * np.sin((xx * 0.9 + yy * 0.55) / 150.0 + 1.6 * n1)
FOIL = (np.array([148, 104, 44], np.float32)[None, None] * (1 - band[..., None]) + np.array([247, 219, 142], np.float32)[None, None] * band[..., None])
FOIL = FOIL * (1 + 0.035 * n2)[..., None] + (38 * np.clip(band - 0.86, 0, 1) / 0.14)[..., None] * np.array([1, 0.97, 0.85], np.float32)
def press(base, m, depth=1.0):
    """something stamped into soft paper: a dark inner lip up-left, a light lip down-right, the paper swells a little around it"""
    s = blur(m, 1.2)
    lip_d = np.clip(s - shift(s, 2, 2), 0, 1); lip_l = np.clip(s - shift(s, -2, -2), 0, 1)
    out = base * (1 - 0.30 * depth * lip_d * (1 - m))[..., None] + (16 * depth * lip_l * (1 - m))[..., None]
    return out
def lay_foil(base, m):
    base = press(base, m, 1.0); s = blur(m, 0.8)
    edge = np.clip(shift(s, 1, 1) - s, 0, 1) * m; hi = np.clip(shift(s, -1, -1) - s, 0, 1) * m
    f = FOIL * (1 - 0.35 * edge)[..., None] + (60 * hi)[..., None]
    return base * (1 - m[..., None]) + f * m[..., None]
INK = np.array([104, 20, 38], np.float32)
def lay_ink(base, m, col=INK):
    base = press(base, m, 0.8)
    ink = col[None, None] * (1 + 0.025 * noise(0.8, 21) + 0.03 * noise(12, 22))[..., None]
    a = np.clip(m * (0.955 + 0.03 * noise(1.5, 23)), 0, 1)[..., None]
    return base * (1 - a) + ink * a

# ---------- frame: two fine gold lines with scooped (concave) corners
def frame_sdf(inset, r):
    qx = np.abs(xx - W / 2) - (W / 2 - inset); qy = np.abs(yy - H / 2) - (H / 2 - inset)
    rect = np.maximum(qx, qy)
    cxn = np.where(xx < W / 2, inset, W - inset); cyn = np.where(yy < H / 2, inset, H - inset)
    scoop = r - np.hypot(xx - cxn, yy - cyn)                     # > 0 inside the corner circle
    return np.maximum(rect, scoop)                                # inside: rect minus the four corner circles
def line(d, w): return np.clip(w / 2 + 0.5 - np.abs(d), 0, 1)
frame = np.maximum(line(frame_sdf(78, 54), 4.2), line(frame_sdf(96, 54 + 18), 1.7))
cdot = np.zeros((H, W), np.float32)
for cx_ in (78, W - 78):
    for cy_ in (78, H - 78): cdot = np.maximum(cdot, np.clip(6.5 - np.hypot(xx - cx_, yy - cy_), 0, 1))
frame = np.maximum(frame, cdot)

# ---------- the number in an open laurel wreath
CX, CY, RW = 750.0, 618.0, 318.0
num = T(AGE, GLOOCK, 470, CX, CY - 14)
ang = np.arctan2(yy - CY, xx - CX); dc = np.hypot(xx - CX, yy - CY)
wre = np.zeros((H, W), np.float32)
def leaf(cx, cy, th, ln, wd):
    c, s_ = np.cos(th), np.sin(th); X = (xx - cx) * c + (yy - cy) * s_; Y = -(xx - cx) * s_ + (yy - cy) * c
    t = np.clip(X / ln, -1, 1); half = wd * (1 - t * t) ** 0.8 * (1 + 0.18 * t)           # pointed at both ends, fuller toward the stem
    return np.clip(half - np.abs(Y) + 0.5, 0, 1) * (np.abs(X) < ln)
for sgn in (1, -1):
    degs = np.arange(104, 226, 8.6)
    for i, a in enumerate(np.deg2rad(degs)):
        th = np.pi / 2 + sgn * (a - np.pi / 2); cx_, cy_ = CX + RW * np.cos(th), CY + RW * np.sin(th); tang = th + sgn * np.pi / 2
        sc = 1.0 - 0.34 * (i / (len(degs) - 1)) ** 1.6                                     # the leaves get smaller toward the tips
        for out in (1, -1):
            la_ = tang - sgn * out * 0.56
            wre = np.maximum(wre, leaf(cx_ + 27 * sc * np.cos(la_), cy_ + 27 * sc * np.sin(la_), la_, 30 * sc, 8.2 * sc))
    a0_, a1_ = np.pi / 2 + sgn * np.deg2rad(5), np.pi / 2 + sgn * np.deg2rad(134)
    aa_ = np.mod(ang - min(a0_, a1_), 2 * np.pi); wre = np.maximum(wre, line(dc - RW, 3.0) * (aa_ < abs(a1_ - a0_)))
th = np.pi / 2 + np.deg2rad(134 + 5); wre = np.maximum(wre, 0)   # (tips end in a leaf pair)
foil = np.clip(np.maximum(np.maximum(frame, num), wre), 0, 1)
bgim = lay_foil(paper, foil)
Image.fromarray(np.clip(bgim, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=93, subsampling=0)
Image.fromarray((foil * 255).astype(np.uint8)).save(os.path.join(OUT, 'face-foil.png'), optimize=True)

# ---------- sample text (the page sets the buyer's words in the same three fonts)
m = np.zeros((H, W), np.float32)
def add(mm):
    global m; m = np.maximum(m, mm)
add(T('PLEASE JOIN US FOR A DINNER', FORUM, 43, CX, 196, 0.24))
add(T('CELEBRATING', FORUM, 43, CX, 258, 0.24))
add(T(WORD + ' Years of', SCRIPT, 172, CX, 1076))
add(T('MARGARET', GLOOCK, 138, CX, 1274, 0.07))
add(T('SATURDAY, MARCH 14, 2027', FORUM, 50, CX, 1452, 0.17))
add(T('AT SEVEN O’CLOCK IN THE EVENING', FORUM, 37, CX, 1522, 0.17))
add(T('THE OAK ROOM  ·  12 HARBOR STREET, BOSTON', FORUM, 37, CX, 1580, 0.13))
add(T('7:00 COCKTAILS   ·   7:30 DINNER   ·   9:00 TOASTS', FORUM, 33, CX, 1692, 0.14))
add(T('BLACK TIE OPTIONAL', FORUM, 33, CX, 1750, 0.2))
add(T('RSVP BY MARCH 1   ·   HOSTED BY ANNA & DAVID', FORUM, 33, CX, 1880, 0.14))
add(T('EST. 1967', FORUM, 34, CX, CY + 262, 0.34)); est = np.zeros((H, W), np.float32)
rule = np.maximum(np.clip(1.6 - np.abs(yy - 1374), 0, 1) * (np.abs(xx - CX) < 170) * (np.abs(xx - CX) > 22), np.clip(9 - (np.abs(xx - CX) + np.abs(yy - 1374)), 0, 1))
rule2 = np.clip(1.3 - np.abs(yy - 1815), 0, 1) * (np.abs(xx - CX) < 60)
face = lay_foil(lay_foil(paper, foil), np.clip(np.maximum(np.maximum(est, rule), rule2), 0, 1) * (1 - foil))
face = lay_ink(face, m * (1 - foil))
out = np.clip(face, 0, 255).astype(np.uint8)
Image.fromarray(out).save(os.path.join(OUT, 'face-sample.jpg'), quality=93, subsampling=0)
Image.fromarray(out).resize((190, 266), Image.LANCZOS).save(os.path.join(OUT, 'face-thumb.jpg'), quality=90)
Image.fromarray(out).resize((750, 1050), Image.LANCZOS).save(os.path.join(OUT, 'face-sample-half.jpg'), quality=90)
Image.fromarray(out[560:1380, 150:1350]).save(os.path.join(OUT, 'face-crop-1to1.jpg'), quality=92)
print('ok')

# ---------- the WRITE-IN version for the printed files 02-04 (filled in by hand): heading, number and script line
# printed; fine burgundy rules for the name, date, time, place and RSVP
m = np.zeros((H, W), np.float32)
def add(mm):
    global m; m = np.maximum(m, mm)
add(T('PLEASE JOIN US FOR A DINNER', FORUM, 43, CX, 196, 0.24)); add(T('CELEBRATING', FORUM, 43, CX, 258, 0.24))
add(T(WORD + ' Years of', SCRIPT, 172, CX, 1076))
def rule_at(y, x0, x1, w=2.2): return np.clip(w / 2 + 0.5 - np.abs(yy - y), 0, 1) * (xx >= x0) * (xx <= x1)
def label_rule(lbl, y, x0, x1, size=40):
    f = font(FORUM, round(size * 2)); lw = (f.getlength(lbl) + 0.2 * f.size * (len(lbl) - 1)) / 2
    add(T(lbl, FORUM, size, x0 + lw / 2, y - 14, 0.2)); add(rule_at(y + 6, x0 + lw + 18, x1))
add(rule_at(1290, 330, 1170, 2.6))                                   # the name, by hand, in big letters
label_rule('DATE', 1450, 250, 840); label_rule('TIME', 1450, 880, 1250)
label_rule('PLACE', 1560, 250, 1250)
add(rule_at(1660, 250, 1250))
label_rule('RSVP', 1800, 250, 1250)
wface = lay_foil(lay_foil(paper, foil), np.clip(rule, 0, 1) * (1 - foil))
wface = lay_ink(wface, m * (1 - foil))
wo = np.clip(wface, 0, 255).astype(np.uint8)
Image.fromarray(wo).save(os.path.join(OUT, 'face-writein.jpg'), quality=95, subsampling=0)
Image.fromarray(wo).save(os.path.join(OUT, 'face-writein.png'), optimize=True)
Image.fromarray(wo).resize((750, 1050), Image.LANCZOS).save(os.path.join(OUT, 'face-writein-half.jpg'), quality=90)
print('write-in ok')
