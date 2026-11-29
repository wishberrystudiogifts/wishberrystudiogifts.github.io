#!/usr/bin/env python3
# Friendsmas invitation "Delivered" (29 Nov 2026) - the product's OWN envelope, computed layer by layer.
#   python3 build-envelope-delivered.py <assets out> <wishberry-signature.png> <props dir>
# Matt mint paper, portrait 5.25 x 7.25 in (312 x 430 units), a deep STRAIGHT flap on the short top edge, tomato-red
# liner with white marker doodles (stars, little trees, dots, squiggles, mugs), shut the way friends shut things: with
# far too much paper tape (three crooked strips) and a sticker (the little potted tree of our own sticker sheet).
# Nothing is cut from another product's envelope (PRAVILA 5); shared on purpose: the shop signature (blind embossed).
# The light is the scene's: a warm lamp at the upper left, shadows fall to the lower right.
# Layers -> OUT: env-back (inside back + liner), env-flapin (open flap, liner side), env-pocket (front pocket),
# env-flap (closed flap + sticker), env-flapshadow, env-tape1..3 (each strip with its own shadow; peeled off by CSS),
# env-dropshadow (contact shadow inside the box), closed.png (for checks), env-geom.json (tape hinges for the CSS).
import os, sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw
OUT, SIG, PROPS = sys.argv[1], sys.argv[2], sys.argv[3]
S = int(os.environ.get('ENV_S', 3)); W, H = 312, 430
F = 150                      # flap depth (a deep straight flap)
TH = 100.0                   # the pocket's top edge
SOFT = 0.62                  # the box is a soft photograph: razor-sharp paper would look pasted in
os.makedirs(OUT, exist_ok=True)
def grid(w=W, h=H, x0=0.0, y0=0.0):
    yy, xx = np.mgrid[0:int(h * S), 0:int(w * S)].astype(np.float32); return (xx + .5) / S + x0, (yy + .5) / S + y0
def aa(d): return np.clip(0.5 - np.asarray(d, np.float32) * S, 0, 1)
def blur(a, sig): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), sig * S)
def noise(shape, sig, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)
def save(rgb, al, name, q=88):
    rgb = cv2.GaussianBlur(np.asarray(rgb, np.float32), (0, 0), SOFT * S); al = cv2.GaussianBlur(np.asarray(al, np.float32), (0, 0), SOFT * S)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 1) * 255]).astype(np.uint8), 'RGBA')
    im.save(os.path.join(OUT, name), 'WEBP' if name.endswith('.webp') else 'PNG', **(dict(quality=q, method=6, alpha_quality=92) if name.endswith('.webp') else dict(optimize=True)))
    return im
xx, yy = grid()
def rrect(x0, y0, x1, y1, r, X=None, Y=None):
    X = xx if X is None else X; Y = yy if Y is None else Y
    qx = np.abs(X - (x0 + x1) / 2) - ((x1 - x0) / 2 - r); qy = np.abs(Y - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def shift(a, dx, dy): return np.roll(np.roll(a, round(dy * S), 0), round(dx * S), 1)

# ---------- the lamp's light on the envelope: brighter and warmer towards the upper left
u = np.clip(xx / W, 0, 1); v = np.clip(yy / H, 0, 1)
LIGHT = (1.045 - 0.075 * u - 0.05 * v)[..., None] * (np.array([1.0, 1.0, 1.0], np.float32) + (1 - 0.5 * u - 0.5 * v)[..., None] * np.array([0.035, 0.012, -0.03], np.float32))
light = np.array([-0.62, -0.78])
def edge_light(d, width=1.3, amt=0.10):
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    f = (gx / n * light[0] + gy / n * light[1]); rim = np.clip(1 + d / width, 0, 1) * (d < 0)
    return 1 + amt * f * rim

# ---------- matt mint paper: fine fibres, a little cloudiness, a few paler flecks
MINT = np.array([178, 224, 203], np.float32)
def paper(seed, tone=1.0, col=MINT):
    sh = xx.shape
    fib = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(sh).astype(np.float32), (0, 0), sigmaX=2.2 * S / 3, sigmaY=0.45); fib /= fib.std() + 1e-6
    fib2 = cv2.GaussianBlur(np.random.default_rng(seed + 9).standard_normal(sh).astype(np.float32), (0, 0), sigmaX=0.45, sigmaY=1.8 * S / 3); fib2 /= fib2.std() + 1e-6
    t = 0.016 * fib + 0.011 * fib2 + 0.018 * noise(sh, 0.55, seed + 3) + 0.004 * noise(sh, 40, seed + 4) + 0.010 * noise(sh, 5 * S, seed + 6)
    fl = (np.random.default_rng(seed + 5).random(sh) < 0.0012).astype(np.float32); fl = cv2.GaussianBlur(fl, (0, 0), 0.8) * 2.4
    return col[None, None, :] * tone * (1 + t[..., None]) + 16 * fl[..., None]

# ---------- liner: tomato red with white marker doodles (drawn here; a little wobbly on purpose)
def liner(seed):
    r = np.random.default_rng(seed); K = 4
    im = Image.new('L', (W * K, (H + 20) * K), 0); d = ImageDraw.Draw(im); pts = []; tries = 0
    def wob(p, a=0.7): return (p[0] + r.normal(0, a) * K / 4, p[1] + r.normal(0, a) * K / 4)
    while len(pts) < 150 and tries < 9000:
        tries += 1; p = (r.uniform(6, W - 6), r.uniform(2, H + 14))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 21 for q in pts): pts.append(p)
    for i, (cx, cy) in enumerate(pts):
        kind = r.choice(['star', 'tree', 'dot', 'squig', 'mug', 'plus'], p=[.22, .2, .2, .16, .1, .12]); ang = r.uniform(-0.5, 0.5); wd = int(1.25 * K)
        def P(x, y): c, s_ = math.cos(ang), math.sin(ang); return wob(((cx + x * c - y * s_) * K, (cy + x * s_ + y * c) * K))
        if kind == 'star':
            rr = r.uniform(4.5, 6.5); poly = [P(rr * (1 if j % 2 == 0 else 0.45) * math.cos(math.pi * j / 5 - math.pi / 2), rr * (1 if j % 2 == 0 else 0.45) * math.sin(math.pi * j / 5 - math.pi / 2)) for j in range(10)]
            d.line(poly + [poly[0], poly[1]], fill=255, width=wd, joint='curve')
        elif kind == 'tree':
            h = r.uniform(9, 12); w_ = h * 0.7
            d.line([P(0, -h / 2), P(-w_ / 2, h / 4), P(w_ / 2, h / 4), P(0, -h / 2), P(-w_ / 2, h / 4)], fill=255, width=wd, joint='curve'); d.line([P(0, h / 4), P(0, h / 2)], fill=255, width=wd)
        elif kind == 'dot':
            rr = r.uniform(1.3, 2.2); d.ellipse([(cx - rr) * K, (cy - rr) * K, (cx + rr) * K, (cy + rr) * K], fill=255)
        elif kind == 'squig':
            L_ = r.uniform(10, 14); d.line([P(-L_ / 2 + L_ * t / 12, 2.2 * math.sin(t * 1.6)) for t in range(13)], fill=255, width=wd, joint='curve')
        elif kind == 'mug':
            d.line([P(-4, -4), P(-4, 4), P(3, 4), P(3, -4), P(-4, -4), P(-4, 4)], fill=255, width=wd, joint='curve'); d.arc([(cx + 1.5) * K, (cy - 2.6) * K, (cx + 7) * K, (cy + 2.6) * K], -80, 80, fill=255, width=wd)
        else:
            a_ = r.uniform(3, 4.2); d.line([P(-a_, 0), P(a_, 0)], fill=255, width=wd); d.line([P(0, -a_), P(0, a_)], fill=255, width=wd)
    m = np.asarray(im.resize((W * S, (H + 20) * S), Image.LANCZOS)).astype(np.float32)[:H * S] / 255
    m *= 0.86 + 0.14 * np.clip(noise(m.shape, 1.2, seed + 1) + 0.8, 0, 1)              # marker ink is never quite even
    base = paper(seed + 20, 1.0, np.array([214, 66, 48], np.float32))
    return base * (1 - m[..., None]) + np.array([250, 244, 232], np.float32) * m[..., None]

WOB = 0.3 * noise(xx.shape, 60 * S / 3, 61)      # edges are not ruler-straight
BODY = rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.4) + WOB
FLAP = np.maximum(rrect(1.6, -70, W - 1.6, F, 3.2) + 0.3 * noise(xx.shape, 60 * S / 3, 63), BODY)
THROAT = yy - TH + 2.2 * np.exp(-((xx - W / 2) / 60.0) ** 2) * 0                       # the pocket's top edge: straight

# ---------- shop signature, blind embossed
def signature():
    m = np.asarray(Image.open(SIG).convert('L')).astype(np.float32) / 255
    bw, bh = 121 * S, round(25.67 * S); m = cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA)
    full = np.zeros((H * S, W * S), np.float32); x0, y0 = round(95.67 * S), round(389.33 * S); full[y0:y0 + bh, x0:x0 + bw] = m
    hgt = blur(full, 0.2); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    return 1 + np.clip((gx * light[0] + gy * light[1]) * -0.42, -0.15, 0.10) - blur(full, 0.15) * 0.05

# ---------- POCKET (front): a plain square-flap pocket - two side seams and the glued bottom strip
pk = paper(1)
for sx in (24.0, W - 24.0):
    d = np.abs(xx - sx); side = np.sign(xx - sx) * (1 if sx < W / 2 else -1)
    pk *= (1 - 0.07 * np.exp(-(d / 1.1) ** 2) + 0.035 * side * np.exp(-((d - 2.2) / 1.5) ** 2))[..., None]
pk *= signature()[..., None]
from PIL import ImageFont
lab = Image.new('L', (W * S, H * S), 0); dl = ImageDraw.Draw(lab)
dl.text((W * S / 2, 268 * S), 'psst\u2026 you\u2019re invited', font=ImageFont.truetype('fonts/ttf/covered-by-your-grace-400.ttf', 37 * S), fill=255, anchor='mm')
uy = 291 * S; dl.line([(92 * S + t * 4 * S, uy + 2.2 * S * math.sin(t * 0.9)) for t in range(33)], fill=255, width=round(1.5 * S), joint='curve')
lab = lab.rotate(4, resample=Image.BICUBIC, center=(W * S / 2, 270 * S))
la_ = np.asarray(lab).astype(np.float32) / 255 * (0.78 + 0.2 * np.clip(noise(xx.shape, 1.6, 64) + 0.9, 0, 1))
pk = pk * (1 - la_[..., None]) + (pk * np.array([0.16, 0.30, 0.25], np.float32)) * la_[..., None]
pal = aa(BODY) * aa(-THROAT)
pk *= edge_light(np.maximum(BODY, -THROAT), 1.3, 0.08)[..., None]
pk *= LIGHT
vsh = np.clip(blur(aa(-THROAT), 2.2) * 1.05 - 0.06, 0, 0.5) * aa(THROAT) * aa(BODY)      # the pocket's edge shades what lies inside
save(np.where(pal[..., None] > 0.001, pk, 0), np.maximum(pal, vsh), 'env-pocket.webp')

# ---------- BACK (inside back panel, lined)
LN = liner(11)
bk = paper(2, 0.92)
la = aa(np.maximum(BODY + 6.0, -(yy - 0.5)))
bk = bk * (1 - la[..., None]) + LN * la[..., None]
bk *= LIGHT * (0.74 + 0.26 * np.clip(yy / 70, 0, 1))[..., None]
save(bk, aa(BODY) * (yy < TH + 14), 'env-back.webp')

# ---------- FLAP closed (outside) with the sticker stuck on it
fl = paper(3, 1.025)
fl *= edge_light(FLAP, 1.5, 0.13)[..., None]
fl *= (1.015 - 0.03 * yy / F)[..., None] * LIGHT
fal = aa(FLAP)
st = np.asarray(Image.open(PROPS + '/sticker-1.png').convert('RGBA')).astype(np.float32)
sw = 50.0; sh_ = sw * st.shape[0] / st.shape[1]
st = cv2.resize(st, (round(sw * S), round(sh_ * S)), interpolation=cv2.INTER_AREA)
Mr = cv2.getRotationMatrix2D((st.shape[1] / 2, st.shape[0] / 2), 9, 1.0)
st = cv2.warpAffine(st, Mr, (st.shape[1], st.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
sx0, sy0 = round((W / 2 - 62 - sw / 2) * S), round((F - 64 - sh_ / 2) * S)
sta = np.zeros((H * S, W * S), np.float32); srgb = np.zeros((H * S, W * S, 3), np.float32)
sta[sy0:sy0 + st.shape[0], sx0:sx0 + st.shape[1]] = st[..., 3] / 255; srgb[sy0:sy0 + st.shape[0], sx0:sx0 + st.shape[1]] = st[..., :3]
ssh = np.clip(blur(shift(sta, 0.9, 1.1), 0.9) * 0.34, 0, 1) * (1 - sta)
fl = fl * (1 - ssh[..., None]); fl = fl * (1 - sta[..., None]) + srgb * LIGHT * sta[..., None]
save(fl, fal, 'env-flap.webp', q=90)
fs = blur(shift(fal, 1.6, 2.8), 2.4) * 0.36 + blur(shift(fal, 0.5, 0.9), 0.8) * 0.22
save(np.zeros(fs.shape + (3,), np.float32), np.clip(fs * aa(BODY) * (1 - fal), 0, 1), 'env-flapshadow.png')

# ---------- FLAP open, liner side: drawn in closed orientation, then mirrored about the hinge (lip up)
fi = paper(4, 0.97)
fa = aa(np.maximum(FLAP + 7.0, -(yy - 0.5)))
fi = fi * (1 - fa[..., None]) + liner(23) * fa[..., None]
fi *= edge_light(FLAP, 1.2, 0.08)[..., None]
fi *= LIGHT * (0.6 + 0.4 * np.clip(yy / 34, 0, 1) ** 0.8)[..., None]                       # deep shade at the hinge
rows = int(F * S); PX, PY = 12 * S, 16 * S                           # padded: the open flap lies on the box and has its own shadow
frgb = np.zeros((rows + PY, W * S + 2 * PX, 3), np.float32); fal2 = np.zeros((rows + PY, W * S + 2 * PX), np.float32)
frgb[PY:, PX:PX + W * S] = fi[:rows][::-1]; fal2[PY:, PX:PX + W * S] = fal[:rows][::-1]
fsh = np.clip(blur(shift(fal2, 2.4, 3.0), 3.0) * 0.55 + blur(fal2, 1.0) * 0.4, 0, 0.8) * (1 - fal2)
save(frgb * fal2[..., None], np.maximum(fal2, fsh), 'env-flapin.webp')

# ---------- three strips of paper tape across the flap's edge (far too much of it)
# [centre x, centre y, length, width, angle (deg), kind]; torn ends, a little see-through, wrinkles across
TAPES = [(160, F + 2, 190, 26, -4.0, 'stripe'), (56, F - 4, 100, 24, 34.0, 'kraft'), (258, F + 4, 104, 25, -30.0, 'dots'), (118, F + 2, 84, 23, 82.0, 'mint'), (214, F - 2, 92, 24, -68.0, 'kraft')]
geom = {'F': F, 'TH': TH, 'tapes': []}
for k, (cx, cy, L, wd, deg, kind) in enumerate(TAPES):
    a = math.radians(deg); c, s_ = math.cos(a), math.sin(a)
    X = (xx - cx) * c + (yy - cy) * s_; Y = -(xx - cx) * s_ + (yy - cy) * c
    r = np.random.default_rng(70 + k)
    tooth = 2.6; ph = r.uniform(0, tooth)
    zig = np.abs(np.mod(Y + ph, tooth) / tooth - 0.5) * 2 * 2.2 + 0.5 * np.sin(Y * 1.9 + k)                 # torn, toothed ends (a tape dispenser's blade)
    d = np.maximum(np.abs(X) - (L / 2 - zig), np.abs(Y) - wd / 2)
    ta = aa(d)
    if kind == 'stripe':
        base = np.array([246, 240, 226], np.float32); band = (np.mod(X + Y * 0.9, 9.0) < 3.4).astype(np.float32)
        band = cv2.GaussianBlur(band, (0, 0), 0.5); col = base[None, None] * (1 - band[..., None]) + np.array([214, 62, 46], np.float32) * band[..., None]
    elif kind == 'dots':
        base = np.array([248, 214, 220], np.float32); gx_ = np.mod(X + 400, 8.0) - 4; gy_ = np.mod(Y + 400 + 4 * (np.floor((X + 400) / 8.0) % 2), 8.0) - 4
        dot = aa(np.hypot(gx_, gy_) - 1.5); col = base[None, None] * (1 - dot[..., None]) + np.array([252, 250, 244], np.float32) * dot[..., None]
    elif kind == 'mint':
        col = np.broadcast_to(np.array([236, 228, 206], np.float32), xx.shape + (3,)).copy()
    else:
        col = np.broadcast_to(np.array([206, 170, 122], np.float32), xx.shape + (3,)).copy()
    wr = 0.035 * noise(xx.shape, 0.6, 80 + k) + 0.03 * np.sin(X / 6.5 + 2 * noise(xx.shape, 14 * S, 90 + k)) + 0.04 * noise(xx.shape, 9 * S, 95 + k)
    col = col * (1 + wr[..., None]) * (1 + 0.05 * np.clip(-Y / (wd / 2), -1, 1))[..., None] * LIGHT       # crepe paper; the edge nearer the lamp is lighter
    col *= edge_light(d, 0.9, 0.10)[..., None]
    # where the tape steps down from the flap onto the pocket it sags a little: a faint line along the flap's edge
    step = np.exp(-((yy - F) / 0.9) ** 2) * ta; col *= (1 - 0.10 * step)[..., None]
    tsh = np.clip(blur(shift(ta, 0.8, 1.2), 0.9) * 0.36, 0, 1) * (1 - ta) * aa(BODY)
    save(col * ta[..., None], np.maximum(ta * 0.955, tsh), 'env-tape%d.webp' % (k + 1), q=88)
    # the end it is peeled from: the left end for strips leaning one way, the right end for the other
    end = (-1, -1, 1, -1, 1)[k]
    geom['tapes'].append({'cx': cx, 'cy': cy, 'L': L, 'w': wd, 'deg': deg, 'ox': round(cx + end * (L / 2) * c, 2), 'oy': round(cy + end * (L / 2) * s_, 2), 'end': end})

# ---------- contact shadow inside the box (padded 34 units all round): tight at the paper, soft further out, to the lower right
P = 34; xs, ys = grid(W + 2 * P, H + 2 * P, -P, -P)
body_p = aa(rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.4, xs, ys))
sh = blur(shift(body_p, 4.5, 5.5), 6.5) * 0.40 + blur(shift(body_p, 1.0, 1.3), 1.1) * 0.5 + blur(body_p, 2.4) * 0.42      # lamp shadow to the lower right + a soft dark seam all round where paper meets board
save(np.zeros(sh.shape + (3,), np.float32), np.clip(sh, 0, 0.9), 'env-dropshadow.png')

json.dump(geom, open(os.path.join(OUT, '..', 'env-geom.json'), 'w'), indent=1)
def over(dst, name):
    im = np.asarray(Image.open(os.path.join(OUT, name)).convert('RGBA')).astype(np.float32); a = im[..., 3:] / 255
    dst[..., :3] = dst[..., :3] * (1 - a) + im[..., :3] * a; dst[..., 3:] = dst[..., 3:] + a * (1 - dst[..., 3:]); return dst
cl = np.zeros((H * S, W * S, 4), np.float32)
for n in ('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp', 'env-tape2.webp', 'env-tape3.webp', 'env-tape4.webp', 'env-tape5.webp', 'env-tape1.webp'): cl = over(cl, n)
Image.fromarray(np.dstack([np.clip(cl[..., :3], 0, 255), np.clip(cl[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, '..', 'closed.png'))
for f in sorted(os.listdir(OUT)):
    if f.startswith('env-'): print(f, os.path.getsize(os.path.join(OUT, f)))
