#!/usr/bin/env python3
# GALENTINE'S invitation "Love Is in the Air" (21 Dec 2026) - this product's OWN envelope, computed layer by layer
# (the layer tool of the series - build_envelope_s40.py - rewritten; landscape A7, 430 x 312 units, so the page's geometry holds).
# Own: matte CHERRY-RED cotton paper; a HEART-BOTTOM flap (its two edges are convex curves that meet in a point - not the
# series' straight V) with one fine blush hairline along the edge; liner: blush pink with small paper HEARTS (cherry, hot pink,
# white - the paper hearts scattered on the table of the scene); a HEART-SHAPED seal of pearl-blush wax with a raised "xo"
# rubbed with cherry; "You're invited" in white gel pen (Oooh Baby) on the pocket; shop signature in blush ink.
# NOT here (they belong to other products): wax poured and pressed in front of the guest (birthday series), a rubber stamp
# (Surprise 40th), string and buttons (Christmas party), tape (Friendsmas), anything under the seal.
# Light: soft morning daylight from a window on the upper LEFT (LX < 0).
# usage: build_envelope_gal.py OUT FONTDIR      env: ENV_S (3), LX (-0.35), PAPER ("r,g,b")
import os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
S = int(os.environ.get('ENV_S', 3)); W, H = 430, 312
LX = float(os.environ.get('LX', -0.35))
TIP = 176.0                     # top flap: depth of the point
BT = 125.0                      # bottom flap: its point (= the bottom of the V throat)
QF = 0.70                       # the flap's edge: y = TIP * (1 - t) ** QF  (t = distance from the middle, 0..1): convex cheeks, a point
SC, SR = (215.0, 163.0), 37.0   # seal centre and nominal half-width of the heart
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

# ---------- shapes (signed distances, < 0 inside)
BODY = rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.6)
def tri_down(X, Y, tip, top=0.0, k=0.16):
    n = np.hypot(1, (tip - top) / (W / 2))
    a = (Y - top - (tip - top) * X / (W / 2)) / n; b = (Y - top - (tip - top) * (W - X) / (W / 2)) / n
    return np.maximum(smax(a, b, k), top - Y)
def heart_flap(X, Y):
    # the flap hangs from the top edge; its edge is y = TIP * (1 - t) ** QF. Distance ~ (y - f) / |grad|, the point a touch rounded
    t = np.clip(np.abs(X - W / 2) / (W / 2), 0, 0.9995); f = TIP * (1 - t) ** QF
    df = TIP * QF * (1 - t) ** (QF - 1) / (W / 2)
    d = (Y - f) / np.hypot(1, df)
    tipr = np.hypot(X - W / 2, Y - (TIP - 5.0)) - 5.0                       # a small round at the point
    d = np.where((Y > TIP - 5.0) & (np.abs(X - W / 2) < 5.2), np.maximum(d, tipr), d)
    return np.maximum(d, -Y), d
FLAPD, CURVE = heart_flap(xx, yy)                 # CURVE: distance to the curved edge alone (for the hairline)
FLAP = np.maximum(FLAPD, BODY)
THROAT = np.minimum(tri_down(xx, yy, BT, 5.0, 0.12), yy - 5.0)   # < 0 above the edge (open throat) ... > 0 on the pocket
nb = np.hypot(1, (H - BT) / (W / 2))
BFLAP = smax(((H - yy) - (H - BT) * xx / (W / 2)) / nb, ((H - yy) - (H - BT) * (W - xx) / (W / 2)) / nb, 0.2)   # < 0 inside the bottom flap

# ---------- the scene's light on the envelope: soft window daylight from the upper left; cooler toward the lower right
v = np.clip(yy / H, 0, 1); u = np.clip(xx / W, 0, 1)
LF = (1.07 - 0.17 * v ** 1.1) * (1.0 + LX * 0.42 * (u - 0.5))
TINT = (1 - v)[..., None] * np.array([1.03, 1.0, 0.985], np.float32) + v[..., None] * np.array([0.975, 0.985, 1.0], np.float32)
LIGHT = LF[..., None] * TINT
light = np.array([LX, -1.0]); light /= np.hypot(*light)
def edge_light(d, width=1.3, amt=0.10):
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    f = -(gx / n * light[0] + gy / n * light[1]); rim = np.clip(1 + d / width, 0, 1) * (d < 0)
    return 1 + amt * f * rim

# ---------- cherry-red cotton paper: matte, a fine tooth, soft clouding, a few darker and paler fibres pressed into the sheet
PAPER = np.array([float(c) for c in os.environ.get('PAPER', '200,34,50').split(',')], np.float32)
def fibres(seed, n=1500):
    r = np.random.default_rng(seed); cv_ = np.zeros(xx.shape, np.float32)
    for _ in range(n):
        x0, y0 = r.uniform(0, W * S), r.uniform(0, H * S); ln = r.uniform(4, 15) * S; a0 = r.uniform(0, np.pi); bend = r.normal(0, 0.5)
        pts = []
        for t in np.linspace(0, 1, 7): a_ = a0 + bend * (t - 0.5); pts.append([x0 + np.cos(a_) * ln * (t - 0.5), y0 + np.sin(a_) * ln * (t - 0.5)])
        cv2.polylines(cv_, [np.asarray(pts, np.float32).round().astype(np.int32)], False, float(r.uniform(0.35, 1.0)), 1, cv2.LINE_AA)
    return cv2.GaussianBlur(cv_, (0, 0), 0.45)
def laid(seed, tone=1.0):
    sh = xx.shape
    t = 0.026 * noise(sh, 0.6, seed + 3) + 0.016 * noise(sh, 1.6, seed + 5) + 0.005 * noise(sh, 34 * S / 3, seed + 4) + 0.004 * noise(sh, 7 * S, seed + 6)   # 22 Dec (fresh eye: "cloudy red blotches"): the tooth carries the paper, the clouding is only a breath
    out = PAPER[None, None, :] * tone * (1 + t[..., None])
    g_ = 0.7 * noise(sh, 0.55 * S / 3, seed + 9) + 0.3 * noise(sh, 1.2 * S / 3, seed + 19)
    gx_ = cv2.Sobel(g_, cv2.CV_32F, 1, 0, ksize=3); gy_ = cv2.Sobel(g_, cv2.CV_32F, 0, 1, ksize=3)
    out = out * (1 + np.clip(-(gx_ * light[0] + gy_ * light[1]) * 0.022, -0.06, 0.06))[..., None]
    out = out * (1 + 0.007 * noise(sh, 22 * S, seed + 2) + 0.008 * noise(sh, 70 * S, seed + 7))[..., None]
    fb = fibres(seed + 31, 900)
    out = out * (1 - 0.20 * fb[..., None]) + np.array([126, 12, 30], np.float32)[None, None] * 0.20 * fb[..., None]
    fb2 = fibres(seed + 57, 420)
    out = out * (1 - 0.16 * fb2[..., None]) + np.array([240, 128, 140], np.float32)[None, None] * 0.16 * fb2[..., None]
    return out

# ---------- the heart: r(angle) of a classic heart curve about its own centre (star-shaped), point DOWN in picture coordinates
_t = np.linspace(0, 2 * np.pi, 20000)
_hx = 16 * np.sin(_t) ** 3; _hy = -(13 * np.cos(_t) - 5 * np.cos(2 * _t) - 2 * np.cos(3 * _t) - np.cos(4 * _t)) - 2.5   # y down; centre moved to the visual middle
_ha = np.arctan2(_hy, _hx); _hr = np.hypot(_hx, _hy); _o = np.argsort(_ha)
_HA, _HR = _ha[_o], _hr[_o] / 16.0                                                # half-width = 1
def heart_r(ang): return np.interp(ang, _HA, _HR, period=2 * np.pi).astype(np.float32)

# ---------- liner: blush pink with small paper hearts (cherry, hot pink, white), a different part of the pattern on each panel
def _liner(w=1500, h=1200, seed=14):
    rng = np.random.default_rng(seed)
    ground = np.array([249, 216, 224], np.float32)[None, None] * (1 + 0.018 * noise((h, w), 30, seed + 4) + 0.012 * noise((h, w), 0.8, seed + 6))[..., None]
    out = ground.copy()
    gy_, gx_ = np.mgrid[0:h, 0:w].astype(np.float32)
    cols = [(200, 34, 52), (236, 92, 136), (255, 250, 248), (224, 60, 96)]; pw = [0.40, 0.30, 0.18, 0.12]
    placed = []
    for _ in range(900):
        if len(placed) >= 150: break
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(15, 30)
        if any((cx - a) ** 2 + (cy - b) ** 2 < (r + c + 16) ** 2 for a, b, c in placed): continue
        placed.append((cx, cy, r)); rot = rng.uniform(-0.6, 0.6); c = np.array(cols[rng.choice(len(cols), p=pw)], np.float32)
        x0, x1, y0, y1 = int(max(cx - r * 1.3 - 3, 0)), int(min(cx + r * 1.3 + 3, w)), int(max(cy - r * 1.3 - 3, 0)), int(min(cy + r * 1.3 + 3, h))
        if x1 <= x0 or y1 <= y0: continue
        dx, dy = gx_[y0:y1, x0:x1] - cx, gy_[y0:y1, x0:x1] - cy
        ca, sa = np.cos(rot), np.sin(rot); ux, uy = dx * ca + dy * sa, -dx * sa + dy * ca
        d = np.hypot(ux, uy) - r * heart_r(np.arctan2(uy, ux))
        al = np.clip(0.5 - d, 0, 1)[..., None]
        sheen = (1 + 0.05 * ux / r - 0.06 * uy / r)[..., None]
        shd = np.clip(0.5 - (np.hypot(ux - 1.6, uy - 2.2) - r * heart_r(np.arctan2(uy - 2.2, ux - 1.6))) / 3.0, 0, 1)[..., None] * 0.10   # paper hearts: a breath of shadow
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - shd) * (1 - al) + c[None, None] * sheen * al
    return out
_LIN = _liner()
def lining(X, Y, seed):
    h, w = _LIN.shape[:2]; k = w / (W + 40.0)
    ox, oy = (0.0, 0.0) if seed < 20 else (18.0, 60.0)
    mx = ((X + 20 - ox) * k).astype(np.float32); my = ((Y + 6 + oy) * k).astype(np.float32)
    if seed >= 20: mx = (w - 1) - mx
    out = cv2.remap(_LIN, np.clip(mx, 0, w - 1), np.clip(my, 0, h - 1), cv2.INTER_AREA if k > S else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out * (1 + 0.012 * noise(X.shape, 0.6, seed + 3))[..., None]

# ---------- shop signature (Sacramento, only ever used for this): a small mark in blush ink, like a maker's mark
def signature(cx=W / 2, cy=294.0, wid=96.0):
    f = ImageFont.truetype(os.path.join(FONTS, 'sacramento-latin.ttf'), 220)
    box = f.getbbox('Wishberry Studio'); im = Image.new('L', (box[2] - box[0] + 40, box[3] - box[1] + 40), 0)
    ImageDraw.Draw(im).text((20 - box[0], 20 - box[1]), 'Wishberry Studio', fill=255, font=f)
    m = np.asarray(im).astype(np.float32) / 255; bw = round(wid * S); bh = round(bw * m.shape[0] / m.shape[1]); m = cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA)
    full = np.zeros((H * S, W * S), np.float32); x0, y0 = round(cx * S - bw / 2), round(cy * S - bh / 2); full[y0:y0 + bh, x0:x0 + bw] = m
    return np.clip(blur(full, 0.10) * 1.25, 0, 1)
def text_rot(txt, font, size_u, cx, cy, deg, track=0.0):
    K = 4; f = ImageFont.truetype(os.path.join(FONTS, font), round(size_u * S * K))
    tw = f.getlength(txt); asc, desc = f.getmetrics()
    im = Image.new('L', (int(tw + 80), int(asc + desc + 80)), 0); ImageDraw.Draw(im).text((40, 40), txt, fill=255, font=f)
    im = im.rotate(deg, resample=Image.BICUBIC, expand=True)
    full = Image.new('L', (W * S * K, H * S * K), 0); full.paste(im, (round(cx * S * K - im.size[0] / 2), round(cy * S * K - im.size[1] / 2)))
    return cv2.resize(np.asarray(full).astype(np.float32) / 255, (W * S, H * S), interpolation=cv2.INTER_AREA), tw / (S * K)

# ---------- POCKET (front): two side flaps, the bottom flap on top of them
pk = laid(1)
side = np.clip((xx - W / 2) / 6.0, -1, 1)
pk *= (1 + 0.012 * side * (BFLAP > 0))[..., None]
bfd = BFLAP
pk *= (1 - 0.20 * np.exp(-np.maximum(bfd, 0) / 2.4) * (bfd > 0))[..., None]
pk *= (1 + 0.055 * np.exp(-((bfd + 1.1) / 1.1) ** 2))[..., None]
pk *= (1 + 0.02 * np.clip(-bfd / 50, 0, 1))[..., None]
sg = signature()
sink = np.array([244, 160, 172], np.float32)[None, None] * (0.97 + 0.04 * noise(xx.shape, 1.0 * S, 77))[..., None]
pk = pk * (1 - 0.62 * sg[..., None]) + sink * 0.62 * sg[..., None]
# "You're invited": white gel pen, a hand's slight rise; the ink is a touch uneven and sits ON the red paper (opaque)
ty, _ = text_rot('You\u2019re invited', 'OoohBaby-Regular.ttf', 40.0, 215.0, 246.0, 3.0)
ty = np.clip(blur(ty, 0.22) * 2.3 - 0.10, 0, 1) * np.clip(0.90 + 0.14 * noise(xx.shape, 1.3 * S, 81), 0.6, 1)
gel = np.array([255, 238, 240], np.float32)
pk_lit = pk.copy()
pal = aa(BODY) * aa(-THROAT)
pk *= edge_light(np.maximum(BODY, -THROAT), 1.3, 0.07)[..., None]
pk *= LIGHT
pk = pk * (1 - 0.93 * ty[..., None]) + (gel[None, None] * LF[..., None] * 0.985) * 0.93 * ty[..., None]
vsh = np.clip(blur(aa(-THROAT), 2.6) * 1.1 - 0.06, 0, 0.5) * aa(THROAT) * aa(BODY)
save(np.where(pal[..., None] > 0.001, pk, 0), np.maximum(pal, vsh), 'env-pocket.webp')

# ---------- BACK (inside back panel, lined)
bk = laid(2, 0.92)
# 24 Dec (fresh eye 2/2: "at the hinge a hard red band, then a pale line"): the liner is ONE sheet that runs from the back panel
# over the fold into the flap - so there is no red margin along the top edge; the fold itself is a soft valley of shade
la = aa(np.maximum(rrect(1.6 + 7.0, -40.0, W - 1.6 - 7.0, H - 1.6 - 7.0, 2.0), -(yy + 1.0)))
bk = bk * (1 - la[..., None]) + lining(xx, yy, 11) * la[..., None]
bk *= LIGHT * (0.80 + 0.20 * np.clip(yy / 70, 0, 1))[..., None]
bk *= (1 - 0.20 * np.exp(-(yy / 2.4) ** 2) - 0.07 * np.exp(-(yy / 9.0) ** 2))[..., None]      # the fold: a valley
save(bk, aa(BODY) * (yy < BT + 12), 'env-back.webp')

# ---------- FLAP closed (outside): one fine blush hairline along the curved edge
fl = laid(3, 1.03)
hair = aa(np.abs(CURVE + 6.0) - 0.42) * np.clip((yy - 7.0) / 10.0, 0, 1) * np.clip(0.86 + 0.18 * noise(xx.shape, 1.0 * S, 83), 0.5, 1)
BLUSH = np.array([250, 196, 206], np.float32)
# 22 Dec (fresh eye: "a uniform pale line along the flap" read as drawn): the hairline is gone - the heart-bottom edge is told by
# its relief alone: the cut paper edge catches the light, and the flap's shadow on the pocket is deeper (below)
fl *= edge_light(FLAP, 1.6, 0.15)[..., None]
fl *= (1 + 0.10 * aa(np.abs(FLAPD + 0.55) - 0.30) * np.clip((yy - 4.0) / 8.0, 0, 1))[..., None]      # the cut edge: a thin lighter line of paper thickness
fl *= (1.02 - 0.035 * yy / TIP)[..., None] * LIGHT
fal = aa(FLAP)
save(fl, fal, 'env-flap.webp')
fs = blur(shift(fal, -0.6 * LX * 5, 2.6), 1.6) * 0.50 + blur(shift(fal, 0.3, 0.9), 0.6) * 0.34
fs *= np.clip(np.minimum(xx, W - xx) / 26.0, 0, 1) ** 1.5
save(np.zeros(fs.shape + (3,), np.float32) + np.array([70, 6, 16], np.float32), np.clip(fs * aa(BODY) * (1 - fal), 0, 1), 'env-flapshadow.png')

# ---------- FLAP open, liner side: drawn in closed orientation, then mirrored about the hinge (point up)
# 24 Dec (fresh eye 2/2: "a flat triangle with an even red border; a double line at the fold"): ONE sheet with a fold.
# The liner runs right over the fold (no red line there); the red margin is the gummed strip - it has the gum's dull sheen,
# uneven along its length; the liner's cut edge throws a hair of shade on it; the sheet is in shade at the fold and comes
# into the light toward its point (the balloon holds the point up off the cloth), and its cut edge has a paper's thickness.
fi = laid(4, 0.97)
LM = 17.0                                                                     # the unlined margin along the flap's edge: a real liner stops 7-8 mm short of it (8 units read as a drawn outline)
fa = aa(np.maximum(np.maximum(CURVE + LM, rrect(1.6 + 7.0, -40.0, W - 1.6 - 7.0, H + 40.0, 2.0)), -(yy + 1.0)))
gum = aa(np.abs(FLAPD + 7.5) - 5.5) * (1 - fa) * np.clip(yy / 14.0, 0, 1)
fi *= (1 + 0.05 * gum * (0.9 + 0.1 * noise(xx.shape, 30 * S, 62)) + 0.006 * gum * noise(xx.shape, 0.5 * S, 61))[..., None]   # a smooth dull sheen (blotches read as painted clouds)
fi *= (1 - 0.16 * aa(np.abs(CURVE + LM - 0.55) - 0.5) * (1 - fa) * (yy > 6))[..., None]                  # the liner's cut edge: a hair of shade on the red
fi = fi * (1 - fa[..., None]) + lining(xx, yy, 23) * fa[..., None]
_lo = np.array([LX, 1.0]); _lo /= np.hypot(*_lo)                                         # this picture is mirrored about the fold: the light comes from BELOW here
def edge_light_open(d, width=1.3, amt=0.10):
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    f = -(gx / n * _lo[0] + gy / n * _lo[1]); rim = np.clip(1 + d / width, 0, 1) * (d < 0)
    return 1 + amt * f * rim
fi *= edge_light_open(FLAP, 1.5, 0.20)[..., None]
_up = np.clip(yy / TIP, 0, 1)
fi *= LIGHT[0:1] * (0.80 + 0.26 * _up ** 0.75)[..., None] * (1.0 + LX * 0.10 * (u - 0.5) * 2 * _up)[..., None]   # shade at the fold -> light at the point; the window side a breath lighter
fi *= (1 - 0.22 * np.exp(-(yy / 2.4) ** 2) - 0.07 * np.exp(-(yy / 9.0) ** 2))[..., None]                         # the fold: the same valley as on the back panel
ROWS_U = 228.0                                                                # 22 Dec: was TIP + 6 - room for the seal's lower part and the tails beyond the point
rows = int(ROWS_U * S); PX, PY = 12 * S, 16 * S
FLAPIN = dict(fi=fi, fal=fal)                                                  # finished below, when the seal and the tails exist

# ---------- WAX: height map -> normals -> shading. A HEART of pearl-blush wax, pressed with a heart stamp: raised "xo"
dc = np.hypot(xx - SC[0], yy - SC[1]); ang = np.arctan2(yy - SC[1], xx - SC[0]); HR = heart_r(ang)
L3 = np.array([LX * 0.9, -0.80, 0.62], np.float32); L3 /= np.linalg.norm(L3)
Hv = L3 + np.array([0, 0, 1], np.float32); Hv /= np.linalg.norm(Hv)
WAX = np.array([246, 182, 196], np.float32)          # pearl blush sealing wax
DEEP = np.array([168, 70, 98], np.float32)           # its shadow tone: deep rose
def shade(hgt, base, spec=0.80, gloss=42, amb=0.42):
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) * S / 8; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) * S / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    dif = np.clip(n @ L3, 0, 1); sp = np.clip(n @ Hv, 0, 1)
    k = np.clip((dif - 0.22) / 0.50, 0, 1)[..., None]
    col = (DEEP * (0.70 + 0.5 * dif[..., None])) * (1 - k) + (base * (0.84 + 0.20 * dif[..., None])) * k
    col += (spec * 150 * sp ** gloss + 0.16 * 150 * sp ** 6)[..., None] * np.array([1.0, 0.98, 0.97], np.float32)
    return col, dif, sp
def wob(seed, lob=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 5)
    return 1 + lob * (0.030 * np.sin(2 * ang + ph[0]) + 0.026 * np.sin(3 * ang + ph[1]) + 0.020 * np.sin(5 * ang + ph[2]) + 0.012 * np.sin(8 * ang + ph[3]) + 0.007 * np.sin(13 * ang + ph[4]))
def cast(al, amt=0.5):
    return np.clip(blur(shift(al, -2.4 * LX * 3, 2.3), 1.3) * amt + blur(shift(al, 0, 0.7), 0.6) * 0.30, 0, 1) * (1 - al) * aa(BODY)
RO = SR * HR * wob(7, 1.7) * (1 + 0.05 * np.exp(-((ang - 2.2) / 0.35) ** 2) + 0.04 * np.exp(-((ang + 0.6) / 0.3) ** 2))   # outer edge: the heart, irregular (squeezed-out wax, two small bulges)
RF = 0.74 * SR * HR                                     # the pressed field: a true heart (the stamp's face)
tr = dc / RO
rimh = 3.0 * (1 + 0.10 * np.sin(3 * ang + 1.1) + 0.06 * np.sin(7 * ang + 0.3))
prof = np.where(tr > 0.88, np.sqrt(np.clip(1 - ((tr - 0.88) / 0.12) ** 2, 0, 1)), 1.0) * rimh
field = 1.2
k = np.clip((dc - RF) / (0.88 * RO - RF + 1e-6), 0, 1); k = k * k * (3 - 2 * k)
hs = np.where(dc < RF, field, field + (prof - field) * k)
hs = np.where(tr > 0.88, prof, hs)
hs += 0.05 * noise(xx.shape, 2.5 * S, 52)
hs += 0.42 * np.exp(-((xx - SC[0] - 0.6) / 4.4) ** 2) * np.clip((RO * 0.97 - dc) / 3.0, 0, 1) * np.clip((dc - RF) / 2.0, 0, 1)   # the ribbon lies UNDER the wax: a soft ridge from the notch down to the tails
def text_mask(txt, font, size_u, cx, cy):
    K = 4; f = ImageFont.truetype(os.path.join(FONTS, font), round(size_u * S * K)); box = f.getbbox(txt)
    im = Image.new('L', (W * S * K, H * S * K), 0)
    ImageDraw.Draw(im).text((cx * S * K - (box[0] + box[2]) / 2, cy * S * K - (box[1] + box[3]) / 2), txt, fill=255, font=f)
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W * S, H * S), interpolation=cv2.INTER_AREA)
XO = text_mask('xo', 'Shrikhand-Regular.ttf', 27.5, SC[0] + 0.4, SC[1] - 5.4)
XO = np.clip(blur(XO, 0.22) * 1.7 - 0.25, 0, 1)
RING = aa(np.abs(dc - (RF - 2.6 * HR)) - 0.38) * 0.85            # a fine heart line inside the field
D = np.maximum(XO, RING) * (dc < RF + 0.6)
hs -= 1.25 * blur(D, 0.34) * (0.9 + 0.1 * noise(xx.shape, 1.5 * S, 53))   # 22 Dec (fresh eye: "XO printed rather than pressed"): the stamp presses the letters and the line INTO the wax
hs = blur(hs, 0.22)
cs, dif, sp = shade(hs, WAX)
cs *= (0.95 + 0.05 * np.clip(tr, 0, 1) + 0.02 * noise(xx.shape, 6 * S, 54))[..., None]
# cherry rubbed over the raised "xo" and the line (a paint pen on the relief), so it reads from far away
G = np.clip(blur(D, 0.16) * 1.3 - 0.14, 0, 1) * np.clip(0.90 + 0.20 * noise(xx.shape, 1.2 * S, 55), 0.5, 1)
rub = np.array([198, 36, 60], np.float32)[None, None] * (0.80 + 0.40 * dif)[..., None] + (120 * sp ** 24)[..., None] * np.array([1.0, 0.95, 0.95], np.float32)
# no paint any more: in the pressed letters the wax is thinner over the red paper and lies in shade - a deeper rose, nothing printed
deep = DEEP[None, None] * (0.86 + 0.34 * dif)[..., None] + (90 * sp ** 30)[..., None]
cs = cs * (1 - 0.60 * G[..., None]) + deep * 0.60 * G[..., None]
sa = aa(dc - RO)
# The balloon's ribbon is TIED UNDER THE SEAL (Nikola, 21 Dec: a ribbon that is fastened to nothing looks unserious): the wax was
# poured over a white satin ribbon, so two short tails peek out under the heart (same layer, under the wax) - a ribbon-and-seal
# closure. The live ribbon that runs up to the balloon starts at the heart's notch (the page draws it).
def seg_d(X, Y, p, q):
    px_, py_ = X - p[0], Y - p[1]; dx, dy = q[0] - p[0], q[1] - p[1]
    t = np.clip((px_ * dx + py_ * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(px_ - t * dx, py_ - t * dy), t, (px_ * dy - py_ * dx) / np.hypot(dx, dy)
RIB = np.array([255, 247, 243], np.float32)
trgb = np.zeros(xx.shape + (3,), np.float32); tal = np.zeros(xx.shape, np.float32)
# 22 Dec (fresh eye: "the ribbon simply ends on the seal's face ... the tails are wider and flatter, like a different ribbon"):
# ONE ribbon, 5 units wide everywhere - the two tails, and a short STUB that comes out from under the wax at the heart's notch
# along the live ribbon's own first direction (the page's ribbon starts ON this stub, 3 units above the wax, so there is no seam);
# the wax lies over the stub and shades its first millimetres.
RW = 4.3      # 24 Dec (fresh eye 2/2: "a charging cable"): a real 3-4 mm satin ribbon on an A7 envelope is 8-9 units wide; the page's live ribbon is the same
# 24 Dec (seen in the first videos of the day): at 8.6 units the ribbon is wider than the heart's notch, and the page's live ribbon
# - a sheet ABOVE the seal - began in the notch, so its square end lay ON the wax. The stub now runs on up between the heart's
# two lobes to a little above their tops (the wax covers its sides there, as it would), and the live ribbon begins up there.
_td = np.array([-5.0, -58.0]); _td /= np.hypot(*_td); _p0 = np.array([SC[0], SC[1] - 34.0])
STUB = (tuple(_p0 - 30.0 * _td), tuple(_p0 + 8.5 * _td))     # 8.5 units beyond the live ribbon's start: the live ribbon fades in over them (no step)
for (sx_, sy_, ex, ey, wdt, swallow) in ((SC[0] - 1.5, SC[1] + 6.0, SC[0] - 25.0, SC[1] + 60.0, RW, True), (SC[0] + 1.5, SC[1] + 6.0, SC[0] + 20.5, SC[1] + 64.0, RW - 0.15, True), (STUB[0][0], STUB[0][1], STUB[1][0], STUB[1][1], RW, False)):
    d_, t_, side_ = seg_d(xx, yy, (sx_, sy_), (ex, ey))
    L_ = np.hypot(ex - sx_, ey - sy_)
    notch = ((t_ * L_) > (L_ - 6.0 + np.abs(side_) * 1.35)) if swallow else np.zeros(xx.shape, bool)   # a swallow-tail end (the stub has none: the live ribbon goes on from it)
    a_ = aa(np.abs(side_) - wdt) * (t_ > 0) * (t_ < 1) * (1 - notch)
    if not swallow: a_ = a_ * np.clip((1 - t_) * L_ / 4.5, 0, 1)                          # the stub has no end of its own: it thins out under the live ribbon (its square end showed as a faint line across the ribbon)
    sheen = 0.915 + 0.085 * np.cos((side_ / wdt + 0.18) * 1.45) + 0.012 * noise(xx.shape, 0.5 * S, 71) + 0.02 * noise(xx.shape, 5 * S, 72)     # satin: a soft band of light a little to the window side, darker at the edges
    sheen = sheen - 0.035 * aa(np.abs(np.abs(side_) - wdt + 0.35) - 0.3)                           # the woven edge
    col = RIB[None, None] * sheen[..., None] * LF[..., None]
    tsh = np.clip(blur(shift(a_, -1.3 * LX * 3, 1.7), 0.9) * 0.55, 0, 1) * (1 - a_)
    trgb = trgb * (1 - a_[..., None]) + col * a_[..., None]; tal = np.maximum(np.maximum(tal, a_), tsh * (1 - np.clip(tal, 0, 1)))
    trgb = np.where((a_ < 0.02)[..., None] & (tsh > 0.01)[..., None] & (tal[..., None] <= tsh[..., None] + 1e-3), np.array([70, 6, 16], np.float32), trgb)
wsh = cast(sa, 0.55)
trgb *= (1 - 0.30 * np.clip(blur(sa, 1.1) * 1.6, 0, 1) * (1 - sa))[..., None]      # the wax shades the ribbon where it goes under it (all round, strongest at the edge)
out_rgb = trgb * (1 - sa[..., None]) + cs * sa[..., None]
out_al = np.maximum(sa, np.maximum(tal * (1 - sa), wsh))
out_rgb = np.where((wsh > tal)[..., None] & (sa < 0.02)[..., None], out_rgb * (1 - 0.5 * wsh[..., None]), out_rgb)   # the wax's shadow falls on the tails too
save(out_rgb, out_al, 'env-seal.webp', q=92)

# ---------- FLAP open, finished (22 Dec; fresh eye: with the flap open "no seal or tail peeks out, so it seems to have evaporated"):
# the seal stays on the flap. It straddled the flap's point, so with the flap turned over its lower part and the two tails stick
# out beyond the point - seen from the BACK: flat matte wax (it lay on the pocket), the ribbon's tails on it. Drawn in the closed
# orientation and mirrored about the hinge with the flap.
fi, fal = FLAPIN['fi'], FLAPIN['fal']
# 24 Dec (fresh eye 2/2: "a grey blob behind the point, tails sticking up like ears"): the balloon holds the flap's point up off
# the cloth, so the ribbon's two free tails hang down BEHIND the point - out of sight; what shows beyond the point is the
# heart's own tip seen from the back: the same pearl-blush wax, flat and matte where it lay on the paper, a rounded rim that
# catches the window, a hair of shade from the paper's edge on it.
beyond = (1 - fal)
ROB = SR * HR * wob(7, 0.45)                                                    # seen from the back the squeezed-out rim is a calmer line
wb = aa(dc - ROB) * beyond                                                     # the wax beyond the flap's edge
_rim = np.clip(1 + (dc - ROB) / 2.6, 0, 1)                                      # 0 inside ... 1 at the wax's edge
wback = WAX[None, None] * (0.97 + 0.02 * noise(xx.shape, 3 * S, 91) + 0.01 * noise(xx.shape, 0.7 * S, 92))[..., None] * LIGHT[0:1]
wback = wback * (1 - 0.30 * _rim ** 1.5)[..., None] + DEEP[None, None] * (0.30 * _rim ** 1.5)[..., None]     # the rim turns away
wback *= edge_light_open(dc - ROB, 2.2, 0.30)[..., None]                                                       # ... and its window side catches the light
wback *= (1 - 0.34 * np.clip(blur(fal, 0.9) * 1.5, 0, 1))[..., None]                                          # shade from the paper's edge lying on it
fi2 = fi * fal[..., None] + wback * (wb * (1 - fal))[..., None]
fal_all = np.clip(np.maximum(fal, wb), 0, 1)
frgb = np.zeros((rows + PY, W * S + 2 * PX, 3), np.float32); fal2 = np.zeros((rows + PY, W * S + 2 * PX), np.float32); fonly = fal2.copy()
frgb[PY:, PX:PX + W * S] = fi2[:rows][::-1]; fal2[PY:, PX:PX + W * S] = fal_all[:rows][::-1]; fonly[PY:, PX:PX + W * S] = fal[:rows][::-1]
# The shadow on the cloth: the sheet touches the table at the fold and is held UP at its point, so its shadow slides out from
# under it toward the lower right (window on the upper left) - nothing at the fold, widest and softest at the point; none on
# the window side. (It was an even dark outline all round.)
yy2, xx2 = np.mgrid[0:fal2.shape[0], 0:fal2.shape[1]].astype(np.float32)
hy = float(fal2.shape[0] - 1); KX, KY = 0.085, 0.060                           # shadow offset per unit of distance from the fold
ysrc = (yy2 - KY * hy) / (1 - KY); dsrc = (hy - ysrc)
cast_ = cv2.remap(fal2, (xx2 - KX * dsrc).astype(np.float32), ysrc.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
wgt = np.clip((hy - yy2) / (TIP * S), 0, 1)                                    # 0 at the fold ... 1 at the point
fsh = (blur(cast_, 0.7) * (1 - wgt) + blur(cast_, 2.4) * wgt) * (0.50 - 0.14 * wgt) + blur(shift(fal2, 0.7, 0.9), 0.5) * 0.30 * (1 - wgt) ** 2
fsh = np.clip(fsh, 0, 0.7) * (1 - fal2)
fsh *= np.clip((yy2 - 10.0 * S) / (4.0 * S), 0, 1) * np.clip(xx2 / (4.0 * S), 0, 1) * np.clip((fsh.shape[1] - 1 - xx2) / (3.0 * S), 0, 1)   # the top 10 units stay clear (22 Dec: a faint line across the cloth above the open flap)
frgb = np.where(fal2[..., None] > 0.004, frgb / np.maximum(fal2[..., None], 0.004), np.array([84, 30, 44], np.float32))
save(frgb, np.maximum(fal2, fsh), 'env-flapin.webp')

# ---------- contact shadow on the cloth (padded): window light from the upper left -> a soft shadow down-right, rose-brown
P = 36; xs, ys = grid(W + 2 * P, H + 2 * P, -P, -P)
body_p = aa(rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.6, xs, ys))
# 22 Dec (fresh eye: "an even glow-like shadow"): a flat envelope lying on cloth throws a THIN shadow away from the window
# (down-right): a tight dark contact line, a short soft step, only a breath of ambient shade around
# 24 Dec (fresh eye 2/2: "a halo above it and at its sides"): ONE shadow, down-right only - a tight contact line and a short soft
# step; nothing above, nothing on the window side, no ambient haze
sh = blur(shift(body_p, 1.6, 2.0), 0.7) * 0.62 + blur(shift(body_p, 3.6, 4.4), 1.9) * 0.36 + blur(shift(body_p, 5.4, 6.6), 3.4) * 0.16
sh = sh * (1 - body_p * 0.0)
save(np.zeros(sh.shape + (3,), np.float32) + np.array([112, 52, 70], np.float32), np.clip(sh, 0, 0.80), 'env-dropshadow.png')

# ---------- checks
def over(dst, name):
    im = np.asarray(Image.open(os.path.join(OUT, name)).convert('RGBA')).astype(np.float32); a = im[..., 3:] / 255
    dst[..., :3] = dst[..., :3] * (1 - a) + im[..., :3] * a; dst[..., 3:] = dst[..., 3:] + a * (1 - dst[..., 3:]); return dst
def comp(names, out):
    cl = np.zeros((H * S, W * S, 4), np.float32)
    for n in names: cl = over(cl, n)
    Image.fromarray(np.dstack([np.clip(cl[..., :3], 0, 255), np.clip(cl[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, out))
comp(('env-back.webp', 'env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp'), 'closed-noseal.png')
comp(('env-back.webp', 'env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp', 'env-seal.webp'), 'closed.png')
op = np.zeros(((H + int(ROWS_U) + 16) * S, (W + 24) * S, 4), np.float32)
fin = np.asarray(Image.open(os.path.join(OUT, 'env-flapin.webp')).convert('RGBA')).astype(np.float32); op[:fin.shape[0], :fin.shape[1]] = fin / np.array([1, 1, 1, 255], np.float32)
y0 = fin.shape[0]; sub = op[y0:y0 + H * S, 12 * S:12 * S + W * S]
for n in ('env-back.webp', 'env-pocket.webp'): sub = over(sub, n)
op[y0:y0 + H * S, 12 * S:12 * S + W * S] = sub
Image.fromarray(np.dstack([np.clip(op[..., :3], 0, 255), np.clip(op[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'open.png'))
json.dump(dict(W=W, H=H, S=S, TIP=TIP, BT=BT, QF=QF, seal=dict(cx=SC[0], cy=SC[1], r=SR), flapin=dict(padX=12, padY=16, rows=ROWS_U), shadowPad=P, LX=LX), open(os.path.join(OUT, 'geom.json'), 'w'), indent=1)
for f in sorted(os.listdir(OUT)):
    if f.startswith('env-') or f.endswith('.png'): print(f, os.path.getsize(os.path.join(OUT, f)))
