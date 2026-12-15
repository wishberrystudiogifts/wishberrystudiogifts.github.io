#!/usr/bin/env python3
# Birthday series, 40th "The Greatest Hits" (11 Dec 2026) - this variant's OWN envelope, computed layer by layer.
# Same landscape A7 shape as the series (430 x 312 units, deep pointed flap on the long edge). Own: TANGERINE matte cotton
# cover paper with soft pale fibres (no laid lines 60th, no pearl 50th, no blue 70th, no leather grain 80th); liner: COPPER
# RECORD GROOVES on PETROL TEAL (computed - overlapping sets of fine concentric rings, like records spread on a table);
# PETROL-TEAL wax with a raised "40" (Righteous, OFL) inside a ring of fine GROOVES like a record label (no laurel 60th,
# no rays 50th, no scallops 70th, no beads 80th), copper rubbed into the relief; shop signature printed in teal ink.
# Under the seal: SPRIG (env) = a fresh orange-peel twist from the cocktails (photographed, cut) or nothing.
# Light: warm tungsten lamp from the upper left, night.
# usage: build_envelope_40.py OUT FONTDIR      env: ENV_S (3), AGE (40), LX (-0.35), PAPER ("r,g,b"), SPRIG (png)
import os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
S = int(os.environ.get('ENV_S', 3)); W, H = 430, 312
AGE = os.environ.get('AGE', '40'); LX = float(os.environ.get('LX', -0.35))
TIP = 176.0                     # top flap: depth of the point
BT = 125.0                      # bottom flap: its point (= the bottom of the V throat)
SC, SR = (215.0, 168.0), 39.0   # seal centre and nominal radius
os.makedirs(OUT, exist_ok=True)
def grid(w=W, h=H, x0=0.0, y0=0.0):
    yy, xx = np.mgrid[0:int(h * S), 0:int(w * S)].astype(np.float32); return (xx + .5) / S + x0, (yy + .5) / S + y0
def aa(d): return np.clip(0.5 - np.asarray(d, np.float32) * S, 0, 1)
def blur(a, sig): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), sig * S)
def noise(shape, sig, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)
def shift(a, dx, dy): return np.roll(np.roll(a, round(dy * S), 0), round(dx * S), 1)
def save(rgb, al, name, q=86):
    rgb = cv2.GaussianBlur(np.asarray(rgb, np.float32), (0, 0), 0.3 * S); al = cv2.GaussianBlur(np.asarray(al, np.float32), (0, 0), 0.3 * S)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 1) * 255]).astype(np.uint8), 'RGBA')
    im.save(os.path.join(OUT, name), 'WEBP' if name.endswith('.webp') else 'PNG', **(dict(quality=q, method=6, alpha_quality=92) if name.endswith('.webp') else dict(optimize=True)))
    return im
xx, yy = grid()
def rrect(x0, y0, x1, y1, r, X=None, Y=None):
    X = xx if X is None else X; Y = yy if Y is None else Y
    qx = np.abs(X - (x0 + x1) / 2) - ((x1 - x0) / 2 - r); qy = np.abs(Y - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def smax(a, b, k): return np.log(np.exp(np.clip(a * k, -60, 60)) + np.exp(np.clip(b * k, -60, 60))) / k
def seg_d(X, Y, p, q):
    px, py = X - p[0], Y - p[1]; dx, dy = q[0] - p[0], q[1] - p[1]
    t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(px - t * dx, py - t * dy)

# ---------- shapes (signed distances, < 0 inside)
BODY = rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.6)
def tri_down(X, Y, tip, top=0.0, k=0.16):
    # a flap hanging from the top edge with its point at (W/2, tip); the point is rounded (smooth max)
    n = np.hypot(1, (tip - top) / (W / 2))
    a = (Y - top - (tip - top) * X / (W / 2)) / n; b = (Y - top - (tip - top) * (W - X) / (W / 2)) / n
    return np.maximum(smax(a, b, k), top - Y)
FLAP = np.maximum(tri_down(xx, yy, TIP, 0.0), BODY)
_n = np.hypot(1, TIP / (W / 2)); TDIAG = smax((yy - TIP * xx / (W / 2)) / _n, (yy - TIP * (W - xx) / (W / 2)) / _n, 0.16)   # the flap's two slanted edges only
# the pocket's top edge: a deep V (the side flaps' edges), rounded at the bottom, down to BT in the middle
THROAT = np.minimum(tri_down(xx, yy, BT, 5.0, 0.12), yy - 5.0)   # < 0 above the edge (open throat) ... > 0 on the pocket
# bottom flap: rises from the bottom corners to (W/2, BT)
nb = np.hypot(1, (H - BT) / (W / 2))
BFLAP = smax(((H - yy) - (H - BT) * xx / (W / 2)) / nb, ((H - yy) - (H - BT) * (W - xx) / (W / 2)) / nb, 0.2)   # < 0 inside the bottom flap

# ---------- the scene's light on the envelope: midday sun from the upper left, a breath of cool sky in the lower part
v = np.clip(yy / H, 0, 1); u = np.clip(xx / W, 0, 1)
LF = (1.075 - 0.17 * v ** 1.15) * (1.0 + LX * 0.36 * (u - 0.5))        # low afternoon sun: clearly brighter toward the upper left
TINT = (1 - v)[..., None] * np.array([1.05, 1.0, 0.92], np.float32) + v[..., None] * np.array([0.965, 0.985, 0.985], np.float32)
LIGHT = LF[..., None] * TINT
light = np.array([LX, -1.0]); light /= np.hypot(*light)
def edge_light(d, width=1.3, amt=0.10):
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    f = -(gx / n * light[0] + gy / n * light[1]); rim = np.clip(1 + d / width, 0, 1) * (d < 0)
    return 1 + amt * f * rim

# ---------- French-blue cotton paper: matte, soft clouding like a handmade sheet, pale cotton fibres pressed into it
IVORY = np.array([float(c) for c in os.environ.get('PAPER', '236,227,208').split(',')], np.float32)          # (name kept from the series tool) the paper's colour: soft French blue
def fibres(seed, n=1500):
    r = np.random.default_rng(seed); cv_ = np.zeros(xx.shape, np.float32)
    for _ in range(n):
        x0, y0 = r.uniform(0, W * S), r.uniform(0, H * S); ln = r.uniform(4, 15) * S; a0 = r.uniform(0, np.pi); bend = r.normal(0, 0.5)
        pts = []
        for t in np.linspace(0, 1, 7): a_ = a0 + bend * (t - 0.5); pts.append([x0 + np.cos(a_) * ln * (t - 0.5), y0 + np.sin(a_) * ln * (t - 0.5)])
        cv2.polylines(cv_, [np.asarray(pts, np.float32).round().astype(np.int32)], False, float(r.uniform(0.35, 1.0)), 1, cv2.LINE_AA)
    return cv2.GaussianBlur(cv_, (0, 0), 0.45)
def goldfoil(shape, seed, lo=(150, 106, 40), hi=(255, 232, 160)):
    # stamped gold foil: broad uneven sheen (the lamp), a fine metallic grain
    sheen = np.clip(0.5 + 0.60 * noise(shape, 22 * S, seed) + 0.25 * noise(shape, 6 * S, seed + 1), 0, 1)[..., None]
    g = np.array(lo, np.float32)[None, None] * (1 - sheen) + np.array(hi, np.float32)[None, None] * sheen
    return g * (1 + 0.05 * noise(shape, 0.7, seed + 2))[..., None]
def laid(seed, tone=1.0, vertical=False):
    # BLACK TIE (15 Dec): BLACK COTTON VELVET - a deep black pile; the lamp lifts it only where the nap is brushed the other way
    sh = xx.shape
    out = np.zeros(sh + (3,), np.float32) + np.array([21, 20, 24], np.float32) * tone
    # the lamp on the pile: one broad soft band across the sheet (upper left to lower right), barely uneven - no blotches
    band = np.exp(-(((xx - 0.30 * W) * 0.55 + (yy - 0.34 * H) * 0.84) / (0.46 * H)) ** 2)
    brushed = np.clip(0.80 * band + 0.10 * noise(sh, 90 * S, seed + 2) + 0.05 * noise(sh, 28 * S, seed + 7), 0, 1)
    out += brushed[..., None] * np.array([17, 16, 20], np.float32) * tone
    nap = 0.6 * noise(sh, 0.5 * S / 3, seed + 9) + 0.4 * noise(sh, 1.3 * S / 3, seed + 19)   # the pile itself
    out *= (1 + 0.13 * nap)[..., None]
    spk = np.clip(noise(sh, 0.45, seed + 5) - 2.2, 0, 1.5)                                   # single fibres that catch the light
    out += (spk * 26)[..., None] * (0.4 + 0.6 * brushed)[..., None]
    return out
def gold_lines(dist, seed, a=6.0, w=0.85, b=9.6, w2=0.28):
    # a stamped gold-foil double line following a shape's edge (dist < 0 inside): a strong line a units in, a hairline b units in
    return np.clip(aa(np.abs(dist + a) - w) + 0.9 * aa(np.abs(dist + b) - w2), 0, 1)
def gild(rgb, mask, seed):
    g = goldfoil(mask.shape, seed); return rgb * (1 - mask[..., None]) + g * mask[..., None]

# ---------- liner: gilt trellis on forest green (computed; a different part of the pattern on each panel)
def _liner(w=1500, h=1200, seed=14):
    # BLACK TIE: a GOLD-FOIL lining embossed with ART-DECO FANS (computed): rows of overlapping scallops, each with radiating ribs
    # and two inner arcs; the foil catches the lamp in broad bands, the lines are pressed in (dark bronze)
    K2 = 2; Wp, Hp = w * K2, h * K2
    m = np.zeros((Hp, Wp), np.float32)
    R = 118 * K2; row = 0; y = Hp + R
    while y > -R:
        x = (0 if row % 2 == 0 else R) - R
        while x < Wp + R:
            c = (int(x), int(y))
            # each fan hides the ones behind it (drawn from the bottom row up, so upper rows overlap): clear, then draw
            cv2.ellipse(m, c, (R, R), 0, 180, 360, 0.0, -1, cv2.LINE_AA)
            cv2.ellipse(m, c, (R, R), 0, 180, 360, 1.0, 3 * K2, cv2.LINE_AA)
            cv2.ellipse(m, c, (int(R * 0.68), int(R * 0.68)), 0, 180, 360, 0.85, 2 * K2, cv2.LINE_AA)
            cv2.ellipse(m, c, (int(R * 0.34), int(R * 0.34)), 0, 180, 360, 0.85, 2 * K2, cv2.LINE_AA)
            for k_ in range(1, 12):
                a_ = np.pi + k_ * np.pi / 12
                cv2.line(m, (int(x + np.cos(a_) * R * 0.34), int(y + np.sin(a_) * R * 0.34)), (int(x + np.cos(a_) * R * 0.98), int(y + np.sin(a_) * R * 0.98)), 0.7, K2 + (1 if k_ % 2 == 0 else 0), cv2.LINE_AA)
            x += 2 * R
        y -= R * 0.62; row += 1
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 0.8), (w, h), interpolation=cv2.INTER_AREA); m = np.clip(m * 1.1, 0, 1)
    yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32)
    ph_ = (xx_ * 0.62 + yy_ * 0.78) / 250.0 + 0.55 * noise((h, w), 140, seed + 5)
    sheen = np.clip(0.5 + 0.42 * np.sin(ph_ * 2.2) + 0.06 * noise((h, w), 30, seed + 6), 0, 1)[..., None]
    gold = (np.array([176, 126, 50], np.float32)[None, None] * (1 - sheen) + np.array([255, 230, 156], np.float32)[None, None] * sheen) * (1 + 0.05 * noise((h, w), 0.8, seed + 3))[..., None]
    # pressed lines: dark bronze, with a bright lip on the lamp side (embossing)
    lip = np.clip(np.roll(np.roll(m, 2, 0), 1, 1) - m, 0, 1)[..., None]
    out = gold * (1 - 0.72 * m[..., None]) + np.array([70, 44, 14], np.float32)[None, None] * 0.72 * m[..., None]
    return np.clip(out + lip * 70, 0, 255)
_LIN = _liner()
def marble(X, Y, seed):
    h, w = _LIN.shape[:2]; k = w / (W + 40.0)
    ox, oy = (0.0, 0.0) if seed < 20 else (18.0, 60.0)
    mx = ((X + 20 - ox) * k).astype(np.float32); my = ((Y + 6 + oy) * k).astype(np.float32)
    if seed >= 20: mx = (w - 1) - mx
    out = cv2.remap(_LIN, np.clip(mx, 0, w - 1), np.clip(my, 0, h - 1), cv2.INTER_AREA if k > S else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out * (1 + 0.012 * noise(X.shape, 0.6, seed + 3))[..., None]

# ---------- shop signature: a small OLD-GOLD stamp (Sacramento, only ever used for this). Blind embossing read as a smudge
# on the brown paper (two independent reviews, 9 Dec) - gold reads as a maker's mark, like the tooled line on the flap.
def signature(cx=W / 2, cy=294.0, wid=104.0):
    f = ImageFont.truetype(os.path.join(FONTS, 'sacramento-latin.ttf'), 220)
    box = f.getbbox('Wishberry Studio'); im = Image.new('L', (box[2] - box[0] + 40, box[3] - box[1] + 40), 0)
    ImageDraw.Draw(im).text((20 - box[0], 20 - box[1]), 'Wishberry Studio', fill=255, font=f)
    m = np.asarray(im).astype(np.float32) / 255; bw = round(wid * S); bh = round(bw * m.shape[0] / m.shape[1]); m = cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA)
    full = np.zeros((H * S, W * S), np.float32); x0, y0 = round(cx * S - bw / 2), round(cy * S - bh / 2); full[y0:y0 + bh, x0:x0 + bw] = m
    return np.clip(blur(full, 0.10) * 1.25, 0, 1)

# ---------- POCKET (front): two side flaps, the bottom flap on top of them
pk = laid(1)
side = np.clip((xx - W / 2) / 6.0, -1, 1)
pk *= (1 + 0.012 * side * (BFLAP > 0))[..., None]                                # the two side flaps catch the light a little differently
bfd = BFLAP                                                                        # bottom flap edge: its thickness shades the side flaps just above it
pk *= (1 - 0.45 * np.exp(-np.maximum(bfd, 0) / 2.4) * (bfd > 0))[..., None]
pk *= (1 + 0.85 * np.exp(-((bfd + 1.0) / 0.9) ** 2))[..., None]
pk *= (1 + 0.02 * np.clip(-bfd / 50, 0, 1))[..., None]
pal = aa(BODY) * aa(-THROAT)
pk *= edge_light(np.maximum(BODY, -THROAT), 1.3, 0.55)[..., None]
pk *= LIGHT
pk = gild(pk, gold_lines(BODY, 301), 302) * 1.0
# BLACK TIE v3 (15 Dec): gold-foil ornaments stamped on the pocket - quarter FANS in the two lower corners (the lining's motif),
# a small eight-point STAR with hairlines at the bottom (the card's crest in small)
def _fan(cx, cy, sx):
    X = (xx - cx) * sx; Y = cy - yy; r = np.hypot(X, Y); q = ((X > -0.3) & (Y > -0.3)).astype(np.float32)
    m = np.zeros(xx.shape, np.float32)
    for R_, w_ in ((15, 0.34), (26, 0.44), (37, 0.55)): m = np.maximum(m, aa(np.abs(r - R_) - w_))
    for k_ in range(1, 6):
        a0 = k_ * (np.pi / 2) / 6; per = np.abs(X * np.sin(a0) - Y * np.cos(a0))
        m = np.maximum(m, aa(per - 0.28) * (r > 15) * (r < 37) * 0.9)
    return m * q
def _s4(X, Y, R, p=0.5): return (np.abs(X) ** p + np.abs(Y) ** p) ** (1 / p) - R
ORN = np.maximum(_fan(9.6, H - 9.6, 1), _fan(W - 9.6, H - 9.6, -1))
_ox, _oy = xx - W / 2, yy - (H - 31.0)
_c, _s = np.cos(np.pi / 4), np.sin(np.pi / 4)
ORN = np.maximum(ORN, aa(_s4(_ox, _oy, 9.5) * 0.8)); ORN = np.maximum(ORN, aa(_s4(_ox * _c + _oy * _s, -_ox * _s + _oy * _c, 4.6, 0.55) * 0.8))
ORN = np.maximum(ORN, aa(np.abs(_oy) - 0.32) * (np.abs(_ox) > 16) * (np.abs(_ox) < 58))
for _k in (-1, 1): ORN = np.maximum(ORN, aa(np.abs(_ox - _k * 61) + np.abs(_oy) - 2.2))
pk = gild(pk, np.clip(ORN, 0, 1), 305)
vsh = np.clip(blur(aa(-THROAT), 2.6) * 1.1 - 0.06, 0, 0.5) * aa(THROAT) * aa(BODY)      # the pocket's edge shades what lies inside
save(np.where(pal[..., None] > 0.001, pk, 0), np.maximum(pal, vsh), 'env-pocket.webp')

# ---------- BACK (inside back panel, lined)
bk = laid(2, 0.92)
la = aa(np.maximum(BODY + 7.0, -(yy - 0.5)))
bk = bk * (1 - la[..., None]) + marble(xx, yy, 11) * la[..., None]
bk *= LIGHT * (0.80 + 0.20 * np.clip(yy / 70, 0, 1))[..., None]
save(bk, aa(BODY) * (yy < BT + 12), 'env-back.webp')

# ---------- FLAP closed (outside)
fl = laid(3, 1.025)
fl *= edge_light(FLAP, 1.6, 0.75)[..., None]
fl *= (1.015 - 0.03 * yy / TIP)[..., None] * LIGHT
fl = gild(fl, gold_lines(np.maximum(TDIAG, BODY), 311) * (yy > 1.0), 312)
fal = aa(FLAP)
save(fl, fal, 'env-flap.webp')
fs = blur(shift(fal, -0.6 * LX * 5, 2.4), 1.7) * 0.40 + blur(shift(fal, 0, 0.8), 0.7) * 0.22
fs *= np.clip(np.minimum(xx, W - xx) / 26.0, 0, 1) ** 1.5                        # at the corners the flap lies tight on the pocket: no wedge of shadow there
save(np.zeros(fs.shape + (3,), np.float32), np.clip(fs * aa(BODY) * (1 - fal), 0, 1), 'env-flapshadow.png')

# ---------- FLAP open, liner side: drawn in closed orientation, then mirrored about the hinge (point up)
fi = laid(4, 0.97)
fa = aa(np.maximum(FLAP + 8.0, -(yy - 0.5)))
fi = fi * (1 - fa[..., None]) + marble(xx, yy, 23) * fa[..., None]
fi *= edge_light(FLAP, 1.2, 0.08)[..., None]
fi *= LIGHT[0:1] * (0.74 + 0.26 * np.clip(yy / 40, 0, 1) ** 0.8)[..., None] * (1 + 0.06 * np.clip(yy / TIP, 0, 1))[..., None]   # deep shade at the hinge, the point catches the candles
rows = int((TIP + 6) * S); PX, PY = 12 * S, 16 * S
frgb = np.zeros((rows + PY, W * S + 2 * PX, 3), np.float32); fal2 = np.zeros((rows + PY, W * S + 2 * PX), np.float32)
frgb[PY:, PX:PX + W * S] = fi[:rows][::-1]; fal2[PY:, PX:PX + W * S] = fal[:rows][::-1]
_sh = shift(fal2, -3.0 * LX, 2.4); _sh[:round(2.4 * S) + 1] = 0                      # np.roll wraps: the hinge rows came round to the TOP and drew a hairline shadow across the table above the open flap (15 Dec, Nikola)
fsh = np.clip(blur(_sh, 3.2) * 0.6 + blur(fal2, 1.0) * 0.45, 0, 0.85) * (1 - fal2)
save(frgb * fal2[..., None], np.maximum(fal2, fsh), 'env-flapin.webp')

# ---------- under the seal: a fresh orange-peel twist from the cocktails (cut photograph), lit by the lamp; or nothing
SPRIG = os.environ.get('SPRIG')
srgb = np.zeros(xx.shape + (3,), np.float32); sga = np.zeros(xx.shape, np.float32)
if SPRIG:
    sp_ = Image.open(SPRIG).convert('RGBA'); FLEN = float(os.environ.get('FLEN', 120)); FDEG = float(os.environ.get('FDEG', -18))
    sp_ = sp_.rotate(FDEG, resample=Image.BICUBIC, expand=True); bb = sp_.getbbox(); sp_ = sp_.crop(bb)
    k_ = FLEN * S / max(sp_.size); sp_ = sp_.resize((max(1, round(sp_.size[0] * k_)), max(1, round(sp_.size[1] * k_))), Image.LANCZOS)
    a_ = np.asarray(sp_).astype(np.float32); hh, ww = a_.shape[:2]
    ox = round((SC[0] + float(os.environ.get('FDX', 14))) * S - ww / 2); oy = round((SC[1] + float(os.environ.get('FDY', 6))) * S - hh / 2)
    y0, x0 = max(oy, 0), max(ox, 0); y1, x1 = min(oy + hh, H * S), min(ox + ww, W * S)
    srgb[y0:y1, x0:x1] = a_[y0 - oy:y1 - oy, x0 - ox:x1 - ox, :3]; sga[y0:y1, x0:x1] = a_[y0 - oy:y1 - oy, x0 - ox:x1 - ox, 3] / 255
    srgb = np.clip(srgb * LF[..., None] * TINT, 0, 255)
ssh_ = np.clip(blur(shift(sga, -1.6 * LX * 3, 2.1), 1.3) * 0.42 + blur(shift(sga, 0, 0.6), 0.5) * 0.22, 0, 1) * (1 - sga) * aa(BODY)
save(srgb * sga[..., None], np.maximum(sga, ssh_), 'env-sprig.webp', q=90)

# ---------- WAX: height map -> normals -> shading
dc = np.hypot(xx - SC[0], yy - SC[1]); ang = np.arctan2(yy - SC[1], xx - SC[0])
L3 = np.array([LX * 0.9, -0.80, 0.62], np.float32); L3 /= np.linalg.norm(L3)
Hv = L3 + np.array([0, 0, 1], np.float32); Hv /= np.linalg.norm(Hv)
WAX = np.array([196, 146, 52], np.float32)           # petrol-teal sealing wax (opaque, glossy)
AMBER = np.array([88, 54, 12], np.float32)          # (name kept) the wax's shadow tone: deep ink teal
def shade(hgt, base, spec=0.95, gloss=46, amb=0.42):
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) * S / 8; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) * S / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    dif = np.clip(n @ L3, 0, 1); sp = np.clip(n @ Hv, 0, 1)
    k = np.clip((dif - 0.25) / 0.55, 0, 1)[..., None]
    col = (AMBER * (0.62 + 0.5 * dif[..., None])) * (1 - k) + (base * (0.80 + 0.26 * dif[..., None])) * k
    col += (spec * 200 * sp ** gloss + 0.22 * 200 * sp ** 6)[..., None] * np.array([1.0, 0.97, 0.86], np.float32)
    return col, dif, sp
def edge_r(R, seed, lob=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 5)
    return R * (1 + lob * (0.040 * np.sin(2 * ang + ph[0]) + 0.034 * np.sin(3 * ang + ph[1]) + 0.026 * np.sin(5 * ang + ph[2]) + 0.014 * np.sin(8 * ang + ph[3]) + 0.008 * np.sin(13 * ang + ph[4])))
def cast(al, amt=0.5):                                                          # the wax's small crisp shadow on the paper, away from the sun
    return np.clip(blur(shift(al, -2.4 * LX * 3, 2.3), 1.3) * amt + blur(shift(al, 0, 0.7), 0.6) * 0.30, 0, 1) * (1 - al) * aa(BODY)

# the molten drop before the stamp: a small glossy dome
R0 = edge_r(21.5, 5, 1.3); q0 = np.clip(1 - (dc / R0) ** 2, 0, 1)
h0 = 5.2 * q0 ** 0.62 + 0.10 * noise(xx.shape, 3 * S, 51) * q0
c0, _, _ = shade(blur(h0, 0.5), WAX * 1.03, spec=1.15, gloss=70)
a0 = aa(dc - R0)
save(c0 * a0[..., None], np.maximum(a0, cast(a0, 0.42)), 'env-wax0.webp', q=90)

# the stamped seal
RO = edge_r(SR, 7); RF = 0.705 * SR                                              # outer edge (irregular); the pressed field (a true circle: the stamp's face)
tr = dc / RO
rimh = 3.3 * (1 + 0.10 * np.sin(3 * ang + 1.1) + 0.06 * np.sin(7 * ang + 0.3))    # squeezed-out wax: an uneven rounded rim
prof = np.where(tr > 0.88, np.sqrt(np.clip(1 - ((tr - 0.88) / 0.12) ** 2, 0, 1)), 1.0) * rimh
field = 1.25
k = np.clip((dc - RF) / (0.88 * RO - RF + 1e-6), 0, 1); k = k * k * (3 - 2 * k)
hs = np.where(dc < RF, field, field + (prof - field) * k)
hs = np.where(tr > 0.88, prof, hs)
hs += 0.05 * noise(xx.shape, 2.5 * S, 52)
# the raised design: thin ring, laurel wreath, the number
def text_mask(txt, font, size_u, cx, cy):
    K = 4; f = ImageFont.truetype(os.path.join(FONTS, font), round(size_u * S * K)); box = f.getbbox(txt, features=['lnum'])   # lining figures
    im = Image.new('L', (W * S * K, H * S * K), 0)
    ImageDraw.Draw(im).text((cx * S * K - (box[0] + box[2]) / 2, cy * S * K - (box[1] + box[3]) / 2), txt, fill=255, font=f, features=['lnum'])
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W * S, H * S), interpolation=cv2.INTER_AREA)
# BLACK TIE: a pressed EIGHT-POINT STAR (four long points, four short between them), a domed centre, inside two fine rings
ux, uy = xx - SC[0], yy - SC[1]
def star4(X, Y, R, p=0.52): return (np.abs(X) ** p + np.abs(Y) ** p) ** (1 / p) - R
c45, s45 = np.cos(np.pi / 4), np.sin(np.pi / 4)
st_long = star4(ux, uy, RF * 0.80); st_short = star4(ux * c45 + uy * s45, -ux * s45 + uy * c45, RF * 0.50)
D = np.maximum(aa(st_long * 0.8), aa(st_short * 0.8) * 0.85)
D = np.maximum(D, aa(dc - RF * 0.105))
D = np.maximum(D, aa(np.abs(dc - (RF - 1.4)) - 0.34) * 0.9)
D = np.maximum(D, aa(np.abs(dc - (RF - 3.6)) - 0.16) * 0.7)
for k_ in range(8):
    a_ = np.pi / 8 + k_ * np.pi / 4
    D = np.maximum(D, aa(np.hypot(ux - np.cos(a_) * RF * 0.66, uy - np.sin(a_) * RF * 0.66) - 0.62) * 0.9)
NUM = D
D *= (dc < RF + 0.6)
hs += 1.35 * blur(D, 0.20) * (0.9 + 0.1 * noise(xx.shape, 1.5 * S, 53))
hs = blur(hs, 0.16)
cs, dif, sp = shade(hs, WAX)
cs *= (0.93 + 0.07 * np.clip(dc / SR, 0, 1) + 0.03 * noise(xx.shape, 6 * S, 54))[..., None]                # the pressed field is a touch deeper
# old gold rubbed over the raised design (worn, uneven) so the number reads from far away
G = np.clip(blur(D, 0.16) * 1.3 - 0.14, 0, 1) * np.clip(0.86 + 0.26 * noise(xx.shape, 1.2 * S, 55), 0.45, 1)
cob = np.array([255, 224, 146], np.float32)[None, None] * (0.72 + 0.55 * dif)[..., None] + (150 * sp ** 24)[..., None] * np.array([1.0, 0.95, 0.8], np.float32)
cs = cs * (1 - 0.50 * G[..., None]) + cob * 0.50 * G[..., None]
sa = aa(dc - RO)
save(cs * sa[..., None], np.maximum(sa, cast(sa, 0.55)), 'env-seal.webp', q=92)

# ---------- contact shadow on the leather (padded): low afternoon sun from the upper left -> a longer soft shadow down-right
P = 36; xs, ys = grid(W + 2 * P, H + 2 * P, -P, -P)
body_p = aa(rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.6, xs, ys))
sh = blur(shift(body_p, -7.0 * LX * 2.9, 7.4), 5.2) * 0.60 + blur(shift(body_p, -1.2 * LX, 1.3), 0.9) * 0.72 + blur(shift(body_p, 2.0, 4.0), 13.0) * 0.14
sh = blur(sh, 2.8)                                                              # soft everywhere: no hard box while it falls
save(np.zeros(sh.shape + (3,), np.float32) + np.array([38, 22, 8], np.float32), np.clip(sh, 0, 0.86), 'env-dropshadow.png')

# ---------- checks
def over(dst, name):
    im = np.asarray(Image.open(os.path.join(OUT, name)).convert('RGBA')).astype(np.float32); a = im[..., 3:] / 255
    dst[..., :3] = dst[..., :3] * (1 - a) + im[..., :3] * a; dst[..., 3:] = dst[..., 3:] + a * (1 - dst[..., 3:]); return dst
def comp(names, out):
    cl = np.zeros((H * S, W * S, 4), np.float32)
    for n in names: cl = over(cl, n)
    Image.fromarray(np.dstack([np.clip(cl[..., :3], 0, 255), np.clip(cl[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, out))
SP = ('env-sprig.webp',)
comp(('env-back.webp', 'env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP, 'closed-nowax.png')
comp(('env-back.webp', 'env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP + ('env-wax0.webp',), 'closed-wax0.png')
comp(('env-back.webp', 'env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP + ('env-seal.webp',), 'closed.png')
# open: back, (card would be here), pocket; the open flap above
op = np.zeros(((H + int(TIP) + 6 + 16) * S, (W + 24) * S, 4), np.float32)
fin = np.asarray(Image.open(os.path.join(OUT, 'env-flapin.webp')).convert('RGBA')).astype(np.float32); op[:fin.shape[0], :fin.shape[1]] = fin / np.array([1, 1, 1, 255], np.float32)
y0 = fin.shape[0]; sub = op[y0:y0 + H * S, 12 * S:12 * S + W * S]
for n in ('env-back.webp', 'env-pocket.webp'): sub = over(sub, n)
op[y0:y0 + H * S, 12 * S:12 * S + W * S] = sub
Image.fromarray(np.dstack([np.clip(op[..., :3], 0, 255), np.clip(op[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'open.png'))
json.dump(dict(W=W, H=H, S=S, TIP=TIP, BT=BT, seal=dict(cx=SC[0], cy=SC[1], r=SR), flapin=dict(padX=12, padY=16, rows=TIP + 6), shadowPad=P, age=AGE, LX=LX), open(os.path.join(OUT, 'geom.json'), 'w'), indent=1)
for f in sorted(os.listdir(OUT)):
    if f.startswith('env-') or f.endswith('.png'): print(f, os.path.getsize(os.path.join(OUT, f)))
