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
SC, SR = (215.0, 168.0), 33.0   # seal centre and nominal radius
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
def laid(seed, tone=1.0, vertical=False):
    sh = xx.shape
    t = 0.016 * noise(sh, 0.6, seed + 3) + 0.012 * noise(sh, 1.6, seed + 5) + 0.014 * noise(sh, 34 * S / 3, seed + 4) + 0.010 * noise(sh, 7 * S, seed + 6)
    out = IVORY[None, None, :] * tone * (1 + t[..., None])
    # matte cotton cover stock: a fine tooth that catches the lamp, soft clouding, pale cotton fibres pressed into the sheet
    g_ = 0.7 * noise(sh, 0.55 * S / 3, seed + 9) + 0.3 * noise(sh, 1.2 * S / 3, seed + 19)
    gx_ = cv2.Sobel(g_, cv2.CV_32F, 1, 0, ksize=3); gy_ = cv2.Sobel(g_, cv2.CV_32F, 0, 1, ksize=3)
    out = out * (1 + np.clip(-(gx_ * light[0] + gy_ * light[1]) * 0.018, -0.05, 0.05))[..., None]
    out = out * (1 + 0.016 * noise(sh, 22 * S, seed + 2) + 0.012 * noise(sh, 70 * S, seed + 7))[..., None]   # fresh eye: the paper read flat
    fb = fibres(seed + 31, 900)
    out = out * (1 - 0.16 * fb[..., None]) + np.array([206, 190, 160], np.float32)[None, None] * 0.16 * fb[..., None]
    # VIDEO INVITE (14 Dec): handmade ivory cotton with sparse GOLD-LEAF flecks pressed into the sheet
    r = np.random.default_rng(seed + 77); fm = np.zeros(sh, np.float32)
    for _ in range(int(os.environ.get('FLECKS', 150))):
        cx_, cy_ = r.uniform(0, W * S), r.uniform(0, H * S); rad = r.uniform(0.45, 1.6) * S; k_ = r.integers(4, 7)
        an = np.sort(r.uniform(0, 2 * np.pi, k_)); rr_ = rad * r.uniform(0.45, 1.0, k_)
        pts = np.stack([cx_ + np.cos(an) * rr_, cy_ + np.sin(an) * rr_ * r.uniform(0.5, 1.0)], 1)
        cv2.fillPoly(fm, [pts.round().astype(np.int32)], float(r.uniform(0.55, 1.0)), cv2.LINE_AA)
    fm = cv2.GaussianBlur(fm, (0, 0), 0.5)
    shn = np.clip(0.5 + 0.9 * noise(sh, 1.6 * S, seed + 78), 0, 1)[..., None]
    gold = np.array([196, 150, 66], np.float32)[None, None] * (1 - shn) + np.array([250, 222, 150], np.float32)[None, None] * shn
    out = out * (1 - 0.9 * fm[..., None]) + gold * 0.9 * fm[..., None]
    return out

# ---------- liner: gilt trellis on forest green (computed; a different part of the pattern on each panel)
def _liner(w=1500, h=1200, seed=14):
    # VIDEO INVITE: GOLD anemone outlines scattered on MIDNIGHT NAVY (computed): six rounded petals, a full centre with a ring of
    # stamens; small leaf pairs between the flowers; the gold catches the candles unevenly
    K2 = 2; Wp, Hp = w * K2, h * K2
    rng = np.random.default_rng(seed)
    m = np.zeros((Hp, Wp), np.float32)
    def poly(pts, th, v=1.0, closed=False): cv2.polylines(m, [np.asarray(pts, np.float32).round().astype(np.int32)], closed, v, int(th), cv2.LINE_AA)
    step = 250 * K2; row = 0; y = -40.0 * K2
    while y < Hp + 80 * K2:
        x = (-60.0 if row % 2 == 0 else 65.0) * K2
        while x < Wp + 80 * K2:
            cx = x + rng.uniform(-28, 28) * K2; cy = y + rng.uniform(-24, 24) * K2; R = rng.uniform(78, 104) * K2; ph = rng.uniform(0, 6.28)
            t = np.linspace(0, 2 * np.pi, 400)
            rho = R * (0.63 + 0.37 * np.abs(np.cos(3 * (t - ph))) ** 0.55)
            poly(np.stack([cx + np.cos(t) * rho, cy + np.sin(t) * rho], 1), 3 * K2 // 2 + 1, 1.0, True)
            for k_ in range(6):
                a_ = ph + np.pi / 6 + k_ * np.pi / 3
                poly([[cx + np.cos(a_) * R * 0.30, cy + np.sin(a_) * R * 0.30], [cx + np.cos(a_) * R * 0.63, cy + np.sin(a_) * R * 0.63]], 2 * K2 // 2 + 1, 0.9)
                a2 = ph + k_ * np.pi / 3
                poly([[cx + np.cos(a2) * R * 0.42, cy + np.sin(a2) * R * 0.42], [cx + np.cos(a2) * R * 0.74, cy + np.sin(a2) * R * 0.74]], K2, 0.55)
            cv2.circle(m, (int(cx), int(cy)), int(R * 0.15), 1.0, -1, cv2.LINE_AA)
            for k_ in range(16):
                a_ = ph + k_ * 2 * np.pi / 16
                cv2.circle(m, (int(cx + np.cos(a_) * R * 0.24), int(cy + np.sin(a_) * R * 0.24)), max(2, int(R * 0.022)), 1.0, -1, cv2.LINE_AA)
            # a leaf pair between this flower and the next
            lx, ly = cx + step * 0.5 + rng.uniform(-14, 14) * K2, cy + step * 0.22 + rng.uniform(-14, 14) * K2; la = rng.uniform(0, 3.14); Ll = rng.uniform(46, 62) * K2
            for sgn in (-1, 1):
                tt = np.linspace(0, 1, 40); ax = lx + np.cos(la) * Ll * (tt - 0.5) * 2 * 0.5; ay = ly + np.sin(la) * Ll * (tt - 0.5) * 2 * 0.5
                bulge = np.sin(tt * np.pi) * Ll * 0.20 * sgn
                poly(np.stack([ax - np.sin(la) * bulge, ay + np.cos(la) * bulge], 1), K2 + 1, 0.85)
            poly([[lx - np.cos(la) * Ll * 0.5, ly - np.sin(la) * Ll * 0.5], [lx + np.cos(la) * Ll * 0.5, ly + np.sin(la) * Ll * 0.5]], K2, 0.5)
            x += step
        y += step * 0.80; row += 1
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 0.8), (w, h), interpolation=cv2.INTER_AREA); m = np.clip(m * 1.15, 0, 1)
    ground = np.array([19, 29, 64], np.float32)[None, None] * (1 + 0.05 * noise((h, w), 1.0, seed + 1) + 0.06 * noise((h, w), 40, seed + 2))[..., None]
    sheen = np.clip(0.5 + 0.55 * noise((h, w), 60, seed + 5), 0, 1)[..., None]
    gold = (np.array([150, 108, 46], np.float32)[None, None] * (1 - sheen) + np.array([244, 208, 132], np.float32)[None, None] * sheen) * (1 + 0.05 * noise((h, w), 0.8, seed + 3))[..., None]
    return ground * (1 - m[..., None]) + gold * m[..., None]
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
pk *= (1 - 0.20 * np.exp(-np.maximum(bfd, 0) / 2.4) * (bfd > 0))[..., None]
pk *= (1 + 0.055 * np.exp(-((bfd + 1.1) / 1.1) ** 2))[..., None]
pk *= (1 + 0.02 * np.clip(-bfd / 50, 0, 1))[..., None]
sg = signature()
sgold = np.array([22, 66, 72], np.float32)[None, None] * (0.97 + 0.04 * noise(xx.shape, 1.0 * S, 77))[..., None]
if os.environ.get('SIGN'): pk = pk * (1 - 0.80 * sg[..., None]) + sgold * 0.80 * sg[..., None]
pal = aa(BODY) * aa(-THROAT)
pk *= edge_light(np.maximum(BODY, -THROAT), 1.3, 0.07)[..., None]
pk *= LIGHT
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
fl *= edge_light(FLAP, 1.6, 0.13)[..., None]
fl *= (1.015 - 0.03 * yy / TIP)[..., None] * LIGHT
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
fsh = np.clip(blur(shift(fal2, -3.0 * LX, 2.4), 3.2) * 0.6 + blur(fal2, 1.0) * 0.45, 0, 0.85) * (1 - fal2)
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
# VIDEO INVITE: a pressed ANEMONE (six rounded petals, a domed centre with a ring of stamens) inside one fine ring
PHI = 0.30; RFL = RF * 0.80
rho = RFL * (0.63 + 0.37 * np.abs(np.cos(3 * (ang - PHI))) ** 0.55)
D = aa(dc - rho) * 0.42                                              # the petals stand a little proud of the field
D = np.maximum(D, aa(np.abs(dc - rho) - 0.34))                      # their outline
ux, uy = xx - SC[0], yy - SC[1]
for k_ in range(6):
    a_ = PHI + np.pi / 6 + k_ * np.pi / 3; al_ = ux * np.cos(a_) + uy * np.sin(a_); pe_ = np.abs(ux * np.sin(a_) - uy * np.cos(a_))
    D = np.maximum(D, aa(pe_ - 0.26) * (al_ > RFL * 0.30) * (al_ < RFL * 0.64))                    # between the petals
    a2 = PHI + k_ * np.pi / 3; al2 = ux * np.cos(a2) + uy * np.sin(a2); pe2 = np.abs(ux * np.sin(a2) - uy * np.cos(a2))
    D = np.maximum(D, aa(pe2 - 0.14) * (al2 > RFL * 0.44) * (al2 < RFL * 0.80) * 0.7)              # a vein down each petal
D = np.maximum(D, aa(dc - RFL * 0.17))                                                           # the centre
for k_ in range(14):
    a_ = PHI + k_ * 2 * np.pi / 14
    D = np.maximum(D, aa(np.hypot(ux - np.cos(a_) * RFL * 0.27, uy - np.sin(a_) * RFL * 0.27) - 0.52))
D = np.maximum(D, aa(np.abs(dc - (RF - 1.5)) - 0.30) * 0.85)
NUM = D
D *= (dc < RF + 0.6)
hs += 0.95 * blur(D, 0.30) * (0.9 + 0.1 * noise(xx.shape, 1.5 * S, 53))
hs = blur(hs, 0.22)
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
save(np.zeros(sh.shape + (3,), np.float32) + np.array([3, 6, 16], np.float32), np.clip(sh, 0, 0.86), 'env-dropshadow.png')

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
