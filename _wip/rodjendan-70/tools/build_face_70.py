#!/usr/bin/env python3
# Birthday series, 50th "Fifty & Fabulous" (5 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# Smooth warm-white champagne cotton card (eggshell, matte - NOT the envelope's pearl paper), deep-rose letterpress text,
# the number in ROSE-GOLD foil in front of an art-deco SUNBURST that rises from a horizon line (the seal's rays, grown
# large), a fine double rose-gold frame with STEPPED corners. Same text zones as the series (heading 150-306, number,
# "EST." at 859-893, text from 994) so the page, the video template and the printed files keep their geometry.
# Type, three levels: Bodoni Moda (number 700, name 600) - Parisienne (one script line) - Tenor Sans (spaced capitals). SIL OFL.
# Outputs -> OUT: face-bg.jpg, face-foil.png, face-sample.jpg, face-thumb.jpg, face-writein.jpg/png.
# usage: build_face_50.py OUT FONTDIR     env: AGE (50), WORD (Fifty)
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '50'); WORD = os.environ.get('WORD', 'Fifty')
W, H = 1500, 2100
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(sig, seed, sx=None):
    n = np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=sx or sig, sigmaY=sig); return n / (n.std() + 1e-6)
def blur(a, s): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def shift(a, dx, dy): return np.roll(np.roll(a, dy, 0), dx, 1)
def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
GLOOCK, SCRIPT, FORUM, NUMF = 'bodoni-600-latin.ttf', 'parisienne-latin.ttf', 'tenor-latin.ttf', 'bodoni-700-latin.ttf'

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

# ---------- paper: warm-white champagne cotton, smooth eggshell surface
IV = np.array([248, 240, 228], np.float32)
felt = 0.007 * noise(1.1, 1) + 0.008 * noise(0.6, 2) + 0.004 * noise(4, 3) + 0.005 * noise(80, 4)
paper = IV[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.03 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.996, 0.99], np.float32)

# ---------- gold foil: broad soft bands of light, fine grain; edges pressed into the paper
n1 = noise(90, 11); n2 = noise(1.0, 12)
band = 0.5 + 0.5 * np.sin((xx * 0.9 + yy * 0.55) / 150.0 + 1.6 * n1)
FOIL = (np.array([158, 88, 78], np.float32)[None, None] * (1 - band[..., None]) + np.array([238, 174, 154], np.float32)[None, None] * band[..., None])   # rose gold
FOIL = FOIL * (1 + 0.035 * n2)[..., None] + (38 * np.clip(band - 0.86, 0, 1) / 0.14)[..., None] * np.array([1, 0.95, 0.90], np.float32)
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
INK = np.array([107, 42, 68], np.float32)
def lay_ink(base, m, col=INK):
    base = press(base, m, 0.8)
    ink = col[None, None] * (1 + 0.025 * noise(0.8, 21) + 0.03 * noise(12, 22))[..., None]
    a = np.clip(m * (0.955 + 0.03 * noise(1.5, 23)), 0, 1)[..., None]
    return base * (1 - a) + ink * a

# ---------- frame: two fine rose-gold lines with STEPPED (notched) corners, a small diamond in each notch
def frame_sdf(inset, r):
    qx = np.abs(xx - W / 2) - (W / 2 - inset); qy = np.abs(yy - H / 2) - (H / 2 - inset)
    rect = np.maximum(qx, qy)
    cxn = np.where(xx < W / 2, inset, W - inset); cyn = np.where(yy < H / 2, inset, H - inset)
    notch = r - np.maximum(np.abs(xx - cxn), np.abs(yy - cyn))   # > 0 inside the corner square
    return np.maximum(rect, notch)
def line(d, w): return np.clip(w / 2 + 0.5 - np.abs(d), 0, 1)
frame = np.maximum(line(frame_sdf(92, 46), 4.2), line(frame_sdf(112, 46 + 20), 1.7))
cdot = np.zeros((H, W), np.float32)
for cx_ in (92, W - 92):
    for cy_ in (92, H - 92): cdot = np.maximum(cdot, np.clip(13 - (np.abs(xx - cx_) + np.abs(yy - cy_)), 0, 1))
frame = np.maximum(frame, cdot)

# ---------- the number in front of a rising sunburst
CX, CY = 750.0, 618.0
OY = 836.0                                                       # the horizon the rays rise from (the "EST." line sits under it)
num = T(AGE, NUMF, 470, CX, CY - 14)
_cnt, _ = cv2.findContours((num > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
_solid = np.zeros((H, W), np.uint8); cv2.drawContours(_solid, _cnt, -1, 1, -1)       # the digits with their counters filled
halo = blur(_solid.astype(np.float32), 9.0) > 0.03               # a clear margin round the digits (nothing shows through the 0)
dx, dy = xx - CX, OY - yy; rr = np.hypot(dx, dy); an = np.arctan2(dy, dx)          # 0..pi above the horizon
STEP = np.pi / 30; kk = np.round(an / STEP); da = an - kk * STEP
rout = np.where(np.mod(kk, 2) == 0, 520.0, 432.0)                # long and short rays in turn
half = 1.1 + 0.0042 * rr                                         # each ray widens a little as it goes
ray = np.clip(half - np.abs(np.sin(da)) * rr + 0.5, 0, 1) * (rr > 74) * (rr < rout) * (dy > 3)
tipf = np.clip((rout - rr) / 10.0, 0, 1)                         # pointed, not cut off
ray *= tipf
sun = np.maximum(np.clip(46 - rr + 0.5, 0, 1), line(rr - 62, 2.6)) * (dy > 0)                     # a small half sun and one arc
hor = line(yy - OY, 3.0) * (np.abs(dx) < 530) * np.clip((530 - np.abs(dx)) / 40.0, 0, 1)
burst = np.clip(np.maximum(np.maximum(ray, sun), hor), 0, 1) * (1 - halo)
foil = np.clip(np.maximum(np.maximum(frame, num), burst), 0, 1)
bgim = lay_foil(paper, foil)
Image.fromarray(np.clip(bgim, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=93, subsampling=0)
Image.fromarray((foil * 255).astype(np.uint8)).save(os.path.join(OUT, 'face-foil.png'), optimize=True)

# ---------- sample text (the page sets the buyer's words in the same three fonts)
m = np.zeros((H, W), np.float32)
def add(mm):
    global m; m = np.maximum(m, mm)
add(T('GRAB A GLASS AND JOIN US', FORUM, 41, CX, 198, 0.24))
add(T('TO CELEBRATE', FORUM, 41, CX, 258, 0.24))
add(T(WORD + ' & Fabulous', SCRIPT, 150, CX, 1070))
add(T('JENNIFER', GLOOCK, 132, CX, 1262, 0.07))
# sample details = the same party as the phone shots and videos (fresh eye 5 Dec: the cover showed two different parties)
add(T('SATURDAY, APRIL 17, 2027', FORUM, 46, CX, 1452, 0.17))
add(T('AT SEVEN O’CLOCK IN THE EVENING', FORUM, 34, CX, 1522, 0.17))
add(T('THE ROOFTOP  ·  210 OCEAN DRIVE, MIAMI', FORUM, 34, CX, 1580, 0.13))
add(T('7:00 COCKTAILS   ·   8:00 DINNER   ·   9:30 DANCING', FORUM, 30, CX, 1692, 0.14))
add(T('DRESS TO SPARKLE', FORUM, 30, CX, 1750, 0.2))
add(T('RSVP TO MIKE BY APRIL 1   ·   HOSTED BY MIKE & THE KIDS', FORUM, 30, CX, 1880, 0.14))
add(T('EST. 1977', FORUM, 32, CX, 876, 0.34)); est = np.zeros((H, W), np.float32)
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
# printed; fine deep-rose rules for the name, date, time, place and RSVP
m = np.zeros((H, W), np.float32)
def add(mm):
    global m; m = np.maximum(m, mm)
add(T('GRAB A GLASS AND JOIN US', FORUM, 41, CX, 198, 0.24)); add(T('TO CELEBRATE', FORUM, 41, CX, 258, 0.24))
add(T(WORD + ' & Fabulous', SCRIPT, 150, CX, 1070))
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
