#!/usr/bin/env python3
# Birthday series, SURPRISE 40th "Top Secret" (20 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# A CREAM file card, printed like the cover sheet of a classified file: a fine RED rule frame (0.31 in from the edge) broken by
# the words CLASSIFIED (top) and EYES ONLY (bottom); at the top a round NAVY "agency" emblem - two rings, the words
# "BUREAU OF SURPRISE PARTIES" curved over the top, "KEEP IT QUIET" under, two little stars - with a big red 40 in
# the middle (Alfa Slab One, OFL - the AI never draws digits; ring words Stardos Stencil, OFL); two typed lines in the corners (Cutive Mono, OFL).
# The red rubber stamp TOP SECRET that overlaps the emblem's lower right is its OWN picture (fstamp.webp): the page thumps
# it on in the finale. The words of the buyer are set by the page in the zone y 270..590, x 78..402 (the series' zone).
# Card units 480 x 672 (x 3.125 = print px).  fstamp.webp: box x 296..446, y 180..255 (150 x 75 units) at 3 px per unit.
# usage: build_face_s40.py OUT FONTDIR   env: AGE (40)
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '40')
W, H = 1500, 2100; K = W / 480.0; Q = 2                    # everything printed is drawn at Q x and reduced
os.makedirs(OUT, exist_ok=True)
def noise(sig, seed, shape):
    n = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sig); return n / (n.std() + 1e-6)
def font(name, size_u): return ImageFont.truetype(os.path.join(FONTS, name), round(size_u * K * Q))
STEN, MONO = 'StardosStencil-Bold.ttf', 'CutiveMono-Regular.ttf'
CREAM = np.array([243, 236, 219], np.float32); RED = np.array([176, 38, 30], np.float32); NAVY = np.array([30, 42, 82], np.float32); TYPE = np.array([42, 36, 34], np.float32)
U = lambda v: v * K * Q

# ---------- paper: a cream file card - fine tooth, a few pale and brown fibres, a breath darker toward the edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
felt = 0.007 * noise(1.2, 1, (H, W)) + 0.008 * noise(0.6, 2, (H, W)) + 0.004 * noise(5, 3, (H, W)) + 0.006 * noise(90, 4, (H, W))
paper = CREAM[None, None] * (1 + felt)[..., None]
rng = np.random.default_rng(9); fb = np.zeros((H, W), np.float32)
for _ in range(900):
    x0, y0 = rng.uniform(0, W), rng.uniform(0, H); ln = rng.uniform(10, 34); a0 = rng.uniform(0, np.pi)
    cv2.line(fb, (int(x0), int(y0)), (int(x0 + math.cos(a0) * ln), int(y0 + math.sin(a0) * ln)), float(rng.uniform(0.3, 1.0)), 1, cv2.LINE_AA)
fb = cv2.GaussianBlur(fb, (0, 0), 0.6)
paper = paper * (1 - 0.10 * fb[..., None]) + np.array([170, 140, 100], np.float32) * 0.10 * fb[..., None]
paper *= (1.0 - 0.035 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.996, 0.985], np.float32)

# ---------- printed layers as masks (L, at Q x)
def layer(): return Image.new('L', (W * Q, H * Q), 0)
def text_c(d, txt, f, cx, cy, track=0.0):
    wds = [f.getlength(c) + track * f.size for c in txt]; tw = sum(wds) - track * f.size; asc, desc = f.getmetrics()
    x = U(cx) - tw / 2; b = f.getbbox('H'); y = U(cy) - (b[1] + b[3]) / 2
    for c, w_ in zip(txt, wds): d.text((x, y), c, font=f, fill=255); x += w_
    return tw / (K * Q)
def text_l(d, txt, f, x0, cy, track=0.0, right=False):
    wds = [f.getlength(c) + track * f.size for c in txt]; tw = sum(wds) - track * f.size
    x = U(x0) - (tw if right else 0); b = f.getbbox('H'); y = U(cy) - (b[1] + b[3]) / 2
    for c, w_ in zip(txt, wds): d.text((x, y), c, font=f, fill=255); x += w_
def curved(im, txt, f, cx, cy, radius, centre_ang, bottom=False, track=0.12):
    widths = [f.getlength(c) + track * f.size for c in txt]; total = sum(widths) - track * f.size
    R = U(radius); span = total / R; a = centre_ang + (span / 2 if bottom else -span / 2)
    for c, w_ in zip(txt, widths):
        da = (w_ / 2) / R; a_c = a - da if bottom else a + da
        g = Image.new('L', (int(f.size * 2.4), int(f.size * 2.4)), 0); gd = ImageDraw.Draw(g)
        b = f.getbbox(c); gd.text((g.size[0] / 2 - (b[0] + b[2]) / 2, g.size[1] / 2 - (f.getbbox('H')[1] + f.getbbox('H')[3]) / 2), c, font=f, fill=255)
        rot = math.degrees(a_c) - 90 if bottom else math.degrees(a_c) + 90
        g = g.rotate(-rot, resample=Image.BICUBIC)
        px, py = U(cx) + math.cos(a_c) * R, U(cy) + math.sin(a_c) * R
        im.paste(255, (int(px - g.size[0] / 2), int(py - g.size[1] / 2)), g)
        a = a - 2 * da if bottom else a + 2 * da
def star(d, cx, cy, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.42
        pts.append((U(cx) + math.cos(a) * U(rr), U(cy) + math.sin(a) * U(rr)))
    d.polygon(pts, fill=255)
def to_mask(im): return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)

# red: the rule frame, broken by two words
FR = 30.0; red = layer(); d = ImageDraw.Draw(red)
d.rectangle([U(FR), U(FR), U(480 - FR), U(672 - FR)], outline=255, width=round(U(1.15)))
d.rectangle([U(FR + 3.6), U(FR + 3.6), U(480 - FR - 3.6), U(672 - FR - 3.6)], outline=255, width=max(1, round(U(0.32))))
fL = font(STEN, 10.5)
for txt, cy in (('CLASSIFIED', FR + 1.6), ('EYES ONLY', 672 - FR - 1.6)):
    tmp = layer(); tw = text_c(ImageDraw.Draw(tmp), txt, fL, 240, cy, 0.30)
    d.rectangle([U(240 - tw / 2 - 9), U(cy - 8), U(240 + tw / 2 + 9), U(cy + 8)], fill=0)
    text_c(d, txt, fL, 240, cy, 0.30)
# navy: the emblem
EC, ER = (240.0, 152.0), 80.0
navy = layer(); d = ImageDraw.Draw(navy)
def ring(r, w): d.ellipse([U(EC[0] - r), U(EC[1] - r), U(EC[0] + r), U(EC[1] + r)], outline=255, width=max(1, round(U(w))))
ring(ER, 1.5); ring(ER - 3.6, 0.42); ring(ER - 24.0, 0.42); ring(ER - 26.6, 1.0)
fR = font(STEN, 10.2)
curved(navy, 'BUREAU OF SURPRISE PARTIES', fR, EC[0], EC[1], ER - 13.8, -math.pi / 2, False, 0.16)
curved(navy, 'KEEP IT QUIET', fR, EC[0], EC[1], ER - 13.8, math.pi / 2, True, 0.22)
d = ImageDraw.Draw(navy)
for sgn in (-1, 1): star(d, EC[0] + sgn * (ER - 13.8) * math.cos(math.radians(14)), EC[1] + (ER - 13.8) * math.sin(math.radians(14)), 4.2)
# the number: red, big, optical centre of its ink on the emblem's centre
num = layer(); fN = font('AlfaSlabOne-Regular.ttf', 58.0); b = fN.getbbox(AGE)        # NOT the stencil: the bridge of its 4 read as a hyphen (4-0)
ImageDraw.Draw(num).text((U(EC[0]) - (b[0] + b[2]) / 2, U(EC[1] + 0.5) - (b[1] + b[3]) / 2), AGE, font=fN, fill=255)
# typed lines in the corners
typ = layer(); d = ImageDraw.Draw(typ); fT = font(MONO, 9.4)
text_l(d, 'CASE FILE N\u00ba ' + AGE, fT, FR + 12, FR + 20, 0.04)
text_l(d, 'COPY 1 OF 1', fT, 480 - FR - 12, FR + 20, 0.04, right=True)

def printed(base, mask, ink, amt=0.93, seed=0, worn=0.0):
    m = to_mask(mask)
    if worn: m = m * np.clip(1 - worn + 2 * worn * (0.5 + 0.5 * noise(2.2, 70 + seed, (H, W))), 0, 1)
    m = m * (0.95 + 0.05 * noise(0.8, 60 + seed, (H, W)))
    return base * (1 - amt * m[..., None]) + ink[None, None] * amt * m[..., None]
face = printed(paper, red, RED, 0.90, 1)
face = printed(face, navy, NAVY, 0.92, 2)
face = printed(face, num, RED, 0.92, 3)
face = printed(face, typ, TYPE, 0.95, 4, worn=0.08)
Image.fromarray(np.clip(face, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=94, subsampling=0)

# ---------- the rubber stamp TOP SECRET: its own picture, box x 248..440, y 166..262 (192 x 96 units), 3 px per unit
BX, BY, BW, BH, PS = 296.0, 180.0, 150.0, 75.0, 3      # 20 Dec (fresh eye): smaller and to the right - it no longer covers KEEP IT QUIET (was 248,166,192,96)
SQ = 4; sw, sh = int(BW * PS * SQ), int(BH * PS * SQ); uu = PS * SQ
SK = BW / 192.0
fS = ImageFont.truetype(os.path.join(FONTS, STEN), round(27.0 * SK * uu))
st = Image.new('L', (sw, sh), 0); d = ImageDraw.Draw(st)
txt = 'TOP SECRET'; wds = [fS.getlength(c) + 0.05 * fS.size for c in txt]; tw = sum(wds) - 0.05 * fS.size
x = sw / 2 - tw / 2; b = fS.getbbox('H'); y = sh / 2 - (b[1] + b[3]) / 2 + 0.6 * SK * uu
for c, w_ in zip(txt, wds): d.text((x, y), c, font=fS, fill=255); x += w_
bw_, bh_ = tw / 2 + 9.5 * SK * uu, 18.5 * SK * uu
d.rounded_rectangle([sw / 2 - bw_, sh / 2 - bh_, sw / 2 + bw_, sh / 2 + bh_], radius=2.4 * SK * uu, outline=255, width=round(2.3 * SK * uu))
d.rounded_rectangle([sw / 2 - bw_ + 4.4 * SK * uu, sh / 2 - bh_ + 4.4 * SK * uu, sw / 2 + bw_ - 4.4 * SK * uu, sh / 2 + bh_ - 4.4 * SK * uu], radius=1.2 * SK * uu, outline=255, width=max(1, round(0.6 * SK * uu)))
st = st.rotate(9.0, resample=Image.BICUBIC)
m = cv2.resize(np.asarray(st).astype(np.float32) / 255, (int(BW * PS), int(BH * PS)), interpolation=cv2.INTER_AREA)
shp = m.shape
wear = np.clip(0.82 + 0.32 * noise(1.6, 91, shp) + 0.22 * noise(7.0, 92, shp), 0, 1) * np.clip((noise(1.0, 93, shp) + 1.9) / 0.5, 0, 1)
al = np.clip(m * wear * 0.92, 0, 1)
rgb = np.zeros(shp + (3,), np.float32) + np.array([184, 36, 30], np.float32) * (0.95 + 0.06 * noise(3.0, 94, shp))[..., None]
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'fstamp.webp'), quality=92, method=6, alpha_quality=95)

# ---------- composed face without words (thumbnail / checks)
full = Image.open(os.path.join(OUT, 'face-bg.jpg')).convert('RGBA')
fs = Image.open(os.path.join(OUT, 'fstamp.webp')).resize((round(BW * K), round(BH * K)), Image.LANCZOS)
ov = Image.new('RGBA', full.size, (0, 0, 0, 0)); ov.alpha_composite(fs, (round(BX * K), round(BY * K)))
a_ = np.asarray(ov).astype(np.float32); f_ = np.asarray(full).astype(np.float32); al_ = a_[..., 3:] / 255
f_[..., :3] = f_[..., :3] * (1 - al_) + (f_[..., :3] * a_[..., :3] / 255 * 0.35 + a_[..., :3] * 0.65) * al_          # ink sinks into what is printed under it
Image.fromarray(f_.astype(np.uint8), 'RGBA').convert('RGB').save(os.path.join(OUT, 'face-full.jpg'), quality=93, subsampling=0)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)))
