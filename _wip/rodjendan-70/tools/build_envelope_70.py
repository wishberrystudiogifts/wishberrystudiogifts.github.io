#!/usr/bin/env python3
# Birthday series, 50th "Fifty & Fabulous" (5 Dec 2026) - this variant's OWN envelope, computed layer by layer.
# Same landscape A7 shape as the series (430 x 312 units, deep pointed flap on the long edge) - the paper, liner, wax and
# seal design are new: PEARL CHAMPAGNE paper (a soft metallic sheen and a fine sparkle, no laid lines - those are the 60th),
# liner: blush paper with gold ART-DECO FANS (computed), closed by ROSE-GOLD wax with a raised "50" inside a sunburst
# of short rays (the laurel wreath is the 60th). The number is Bodoni Moda 700 (SIL OFL).
# Under the seal: one blush ostrich feather from the table (our own ComfyUI photograph, cut out) - env-sprig.webp.
# usage: build_envelope_50.py OUT FONTDIR      env: ENV_S (3), AGE (50), LX (-0.25), SPRIG (cut-out feather png, quill end at the BOTTOM)
import os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
S = int(os.environ.get('ENV_S', 3)); W, H = 430, 312
AGE = os.environ.get('AGE', '50'); LX = float(os.environ.get('LX', -0.25))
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

# ---------- the scene's light on the envelope: candles at the top of the frame, a little from the left
v = np.clip(yy / H, 0, 1); u = np.clip(xx / W, 0, 1)
LF = (1.03 - 0.19 * v ** 1.2) * (1.0 + LX * 0.20 * (u - 0.5))
TINT = (1 - v)[..., None] * np.array([1.035, 0.985, 0.91], np.float32) + v[..., None] * np.array([0.99, 0.955, 0.925], np.float32)   # lamplight + the blush cloth's bounce
SHEEN = 0.075 * np.exp(-(((yy + 0.35 * xx) - 150) / 62.0) ** 2) + 0.03 * np.exp(-(((yy + 0.35 * xx) - 330) / 40.0) ** 2)   # pearl paper: a broad soft metallic sheen
LIGHT = (LF + SHEEN)[..., None] * TINT
light = np.array([LX, -1.0]); light /= np.hypot(*light)
def edge_light(d, width=1.3, amt=0.10):
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    f = -(gx / n * light[0] + gy / n * light[1]); rim = np.clip(1 + d / width, 0, 1) * (d < 0)
    return 1 + amt * f * rim

# ---------- pearl champagne paper: smooth, a fine metallic grain, sparse tiny sparkles, soft mottling (no laid lines)
IVORY = np.array([246, 231, 206], np.float32)
def laid(seed, tone=1.0, vertical=False):
    sh = xx.shape
    g = noise(sh, 0.55, seed + 3); g2 = noise(sh, 1.3, seed + 5)
    t = 0.020 * g + 0.012 * g2 + 0.012 * noise(sh, 40 * S / 3, seed + 4) + 0.008 * noise(sh, 6 * S, seed + 6)
    out = IVORY[None, None, :] * tone * (1 + t[..., None])
    sp = np.clip((g - 2.35) * 2.2, 0, 1) * np.clip(0.6 + 0.5 * noise(sh, 30 * S, seed + 7), 0, 1)        # mica flecks catch the light
    out += (34 * sp)[..., None] * np.array([1.0, 0.96, 0.88], np.float32)
    return out

# ---------- liner: blush paper with gold art-deco fans (rows of overlapping fans, each with its rays and two arcs)
def marble(X, Y, seed):
    sh = X.shape; R = 31.0
    base = np.array([226, 172, 170], np.float32)[None, None] * (1 + 0.022 * noise(sh, 0.6, seed + 3) + 0.03 * noise(sh, 30 * S, seed + 1))[..., None]
    out = base.copy(); gl = np.zeros(sh, np.float32)
    sp = noise(sh, 0.5, seed + 7)
    for j in range(-2, int((Y.max() + 2 * R) / (R / 2)) + 2):
        yc = j * R / 2 + 9.0; off = (j % 2) * R + 3.0
        cx = np.round((X - off) / (2 * R)) * 2 * R + off
        dx, dy = X - cx, Y - yc; d = np.hypot(dx, dy); inside = aa(d - R)
        a = np.arctan2(-dy, dx)                                                    # 0..pi above the centre
        st = np.pi / 10; da = a - np.round(a / st) * st
        rays = aa(np.abs(np.sin(da)) * d - 0.36) * (d > 0.20 * R) * (d < 0.80 * R)
        arcs = np.maximum(aa(np.abs(d - 0.80 * R) - 0.40), aa(np.abs(d - (R - 0.9)) - 0.62))
        hub = aa(d - 0.20 * R)
        g = np.clip(np.maximum(np.maximum(rays, arcs), hub), 0, 1) * (dy < 0.5)
        tone = 1.0 - 0.07 * np.clip(d / R, 0, 1)                                    # each fan a breath darker toward its edge
        gl = gl * (1 - inside) + g * inside
        out = out * (1 - inside[..., None]) + base * tone[..., None] * inside[..., None]
    gold = np.array([226, 184, 118], np.float32)[None, None] * (0.93 + 0.09 * np.clip(sp, -1, 2))[..., None]
    gold += 30 * (sp > 2.1)[..., None] * np.array([1, 0.93, 0.72], np.float32)
    gl = np.clip(gl, 0, 1)[..., None]
    return out * (1 - gl) + gold * gl

# ---------- shop signature, blind embossed (Sacramento, only ever used for this)
def signature(cx=W / 2, cy=296.0, wid=88.0):
    f = ImageFont.truetype(os.path.join(FONTS, 'sacramento-latin.ttf'), 160)
    box = f.getbbox('Wishberry Studio'); im = Image.new('L', (box[2] - box[0] + 40, box[3] - box[1] + 40), 0)
    ImageDraw.Draw(im).text((20 - box[0], 20 - box[1]), 'Wishberry Studio', fill=255, font=f)
    m = np.asarray(im).astype(np.float32) / 255; bw = round(wid * S); bh = round(bw * m.shape[0] / m.shape[1]); m = cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA)
    full = np.zeros((H * S, W * S), np.float32); x0, y0 = round(cx * S - bw / 2), round(cy * S - bh / 2); full[y0:y0 + bh, x0:x0 + bw] = m
    hgt = blur(full, 0.2); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    return 1 + np.clip((gx * light[0] + gy * light[1]) * 0.42, -0.15, 0.10) - blur(full, 0.15) * 0.05

# ---------- POCKET (front): two side flaps, the bottom flap on top of them
pk = laid(1)
side = np.clip((xx - W / 2) / 6.0, -1, 1)
pk *= (1 + 0.012 * side * (BFLAP > 0))[..., None]                                # the two side flaps catch the light a little differently
bfd = BFLAP                                                                        # bottom flap edge: its thickness shades the side flaps just above it
pk *= (1 - 0.20 * np.exp(-np.maximum(bfd, 0) / 2.4) * (bfd > 0))[..., None]
pk *= (1 + 0.055 * np.exp(-((bfd + 1.1) / 1.1) ** 2))[..., None]
pk *= (1 + 0.02 * np.clip(-bfd / 50, 0, 1))[..., None]
pk *= signature()[..., None]
pal = aa(BODY) * aa(-THROAT)
pk *= edge_light(np.maximum(BODY, -THROAT), 1.3, 0.07)[..., None]
pk *= LIGHT
vsh = np.clip(blur(aa(-THROAT), 2.6) * 1.1 - 0.06, 0, 0.5) * aa(THROAT) * aa(BODY)      # the pocket's edge shades what lies inside
save(np.where(pal[..., None] > 0.001, pk, 0), np.maximum(pal, vsh), 'env-pocket.webp')

# ---------- BACK (inside back panel, lined)
bk = laid(2, 0.92)
la = aa(np.maximum(BODY + 7.0, -(yy - 0.5)))
bk = bk * (1 - la[..., None]) + marble(xx, yy, 11) * la[..., None]
bk *= LIGHT * (0.74 + 0.26 * np.clip(yy / 70, 0, 1))[..., None]
save(bk, aa(BODY) * (yy < BT + 12), 'env-back.webp')

# ---------- FLAP closed (outside)
fl = laid(3, 1.025)
fl *= edge_light(FLAP, 1.6, 0.13)[..., None]
fl *= (1.015 - 0.03 * yy / TIP)[..., None] * LIGHT
fal = aa(FLAP)
save(fl, fal, 'env-flap.webp')
fs = blur(shift(fal, -0.6 * LX * 3, 2.8), 2.6) * 0.42 + blur(shift(fal, 0, 0.9), 0.8) * 0.24
fs *= np.clip(np.minimum(xx, W - xx) / 26.0, 0, 1) ** 1.5                        # at the corners the flap lies tight on the pocket: no wedge of shadow there
save(np.zeros(fs.shape + (3,), np.float32), np.clip(fs * aa(BODY) * (1 - fal), 0, 1), 'env-flapshadow.png')

# ---------- FLAP open, liner side: drawn in closed orientation, then mirrored about the hinge (point up)
fi = laid(4, 0.97)
fa = aa(np.maximum(FLAP + 8.0, -(yy - 0.5)))
fi = fi * (1 - fa[..., None]) + marble(xx, yy, 23) * fa[..., None]
fi *= edge_light(FLAP, 1.2, 0.08)[..., None]
fi *= LIGHT[0:1] * (0.58 + 0.42 * np.clip(yy / 40, 0, 1) ** 0.8)[..., None] * (1 + 0.06 * np.clip(yy / TIP, 0, 1))[..., None]   # deep shade at the hinge, the point catches the candles
rows = int((TIP + 6) * S); PX, PY = 12 * S, 16 * S
frgb = np.zeros((rows + PY, W * S + 2 * PX, 3), np.float32); fal2 = np.zeros((rows + PY, W * S + 2 * PX), np.float32)
frgb[PY:, PX:PX + W * S] = fi[:rows][::-1]; fal2[PY:, PX:PX + W * S] = fal[:rows][::-1]
fsh = np.clip(blur(shift(fal2, -3.0 * LX, 2.4), 3.2) * 0.6 + blur(fal2, 1.0) * 0.45, 0, 0.85) * (1 - fal2)
save(frgb * fal2[..., None], np.maximum(fal2, fsh), 'env-flapin.webp')

# ---------- one blush ostrich feather tucked under the seal (our own photograph, cut out; it lies on the table in the scene)
SPRIG = os.environ.get('SPRIG')
if SPRIG:
    sp0 = Image.open(SPRIG).convert('RGBA')
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    for ln, deg, flip, ax, ay in ((float(os.environ.get('FLEN', 165.0)), float(os.environ.get('FDEG', 47.0)), False, SC[0] + 8, SC[1] + 9),):
        im = sp0.transpose(Image.FLIP_LEFT_RIGHT) if flip else sp0
        k = ln * S / im.height; im = im.resize((max(1, round(im.width * k)), round(ln * S)), Image.LANCZOS)
        d = 2 * im.height + 8; pad = Image.new('RGBA', (d, d), (0, 0, 0, 0)); pad.paste(im, (d // 2 - im.width // 2, d // 2 - im.height))   # quill end at the centre
        pad = pad.rotate(deg, resample=Image.BICUBIC, center=(d / 2, d / 2))
        lay.alpha_composite(pad, (round(ax * S - d / 2), round(ay * S - d / 2)))
    sg = np.asarray(lay).astype(np.float32); sga = sg[..., 3] / 255 * aa(BODY + 1.0)
    srgb = np.clip(sg[..., :3] * np.array([1.07, 1.04, 1.03], np.float32) * LF[..., None] * TINT, 0, 255)
    ssh_ = np.clip(blur(shift(sga, -1.4 * LX, 2.0), 1.8) * 0.34 + blur(shift(sga, 0, 0.7), 0.6) * 0.16, 0, 1) * (1 - sga) * aa(BODY)
    save(srgb * sga[..., None], np.maximum(sga, ssh_), 'env-sprig.webp', q=90)

# ---------- WAX: height map -> normals -> shading
dc = np.hypot(xx - SC[0], yy - SC[1]); ang = np.arctan2(yy - SC[1], xx - SC[0])
L3 = np.array([LX * 0.9, -0.80, 0.62], np.float32); L3 /= np.linalg.norm(L3)
Hv = L3 + np.array([0, 0, 1], np.float32); Hv /= np.linalg.norm(Hv)
WAX = np.array([186, 112, 100], np.float32)        # rose-gold wax (metallic: a wide warm sheen under the sharp highlight)
def shade(hgt, base, spec=0.95, gloss=46, amb=0.42):
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) * S / 8; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) * S / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    dif = np.clip(n @ L3, 0, 1); sp = np.clip(n @ Hv, 0, 1)
    col = base * (amb + 0.80 * dif)[..., None]
    col += (spec * 235 * sp ** gloss + 0.30 * 235 * sp ** 6)[..., None] * np.array([1.0, 0.88, 0.80], np.float32)
    return col, dif, sp
def edge_r(R, seed, lob=1.0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 5)
    return R * (1 + lob * (0.040 * np.sin(2 * ang + ph[0]) + 0.034 * np.sin(3 * ang + ph[1]) + 0.026 * np.sin(5 * ang + ph[2]) + 0.014 * np.sin(8 * ang + ph[3]) + 0.008 * np.sin(13 * ang + ph[4])))
def cast(al, amt=0.5):                                                          # the wax's small shadow on the paper, away from the candles
    return np.clip(blur(shift(al, -2.2 * LX, 2.6), 2.2) * amt + blur(shift(al, 0, 0.8), 0.7) * 0.32, 0, 1) * (1 - al) * aa(BODY)

# the molten drop before the stamp: a small glossy dome
R0 = edge_r(21.5, 5, 1.3); q0 = np.clip(1 - (dc / R0) ** 2, 0, 1)
h0 = 5.2 * q0 ** 0.62 + 0.10 * noise(xx.shape, 3 * S, 51) * q0
c0, _, _ = shade(blur(h0, 0.5), WAX * 1.08, spec=1.15, gloss=70)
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
    K = 4; f = ImageFont.truetype(os.path.join(FONTS, font), round(size_u * S * K)); box = f.getbbox(txt)
    im = Image.new('L', (W * S * K, H * S * K), 0)
    ImageDraw.Draw(im).text((cx * S * K - (box[0] + box[2]) / 2, cy * S * K - (box[1] + box[3]) / 2), txt, fill=255, font=f)
    return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W * S, H * S), interpolation=cv2.INTER_AREA)
D = text_mask(AGE, 'bodoni-700-latin.ttf', 21.5, SC[0], SC[1] - 0.2)
D = np.maximum(D, aa(np.abs(dc - (RF - 1.7)) - 0.42))
# art-deco sunburst: short rays between the number and the ring, long and short in turn
NR = 44; k_ = np.round(ang / (2 * np.pi / NR)); da = ang - k_ * (2 * np.pi / NR)
perp = np.abs(np.sin(da)) * dc
rin = np.where(np.mod(k_, 2) == 0, RF - 8.6, RF - 5.6)
numclear = blur(text_mask(AGE, 'bodoni-700-latin.ttf', 21.5, SC[0], SC[1] - 0.2), 1.3) < 0.02     # keep a clear halo round the digits
D = np.maximum(D, aa(perp - 0.33) * (dc > rin) * (dc < RF - 2.7) * numclear)
D *= (dc < RF - 0.9)
hs += 0.95 * blur(D, 0.30) * (0.9 + 0.1 * noise(xx.shape, 1.5 * S, 53))
hs = blur(hs, 0.22)
cs, dif, sp = shade(hs, WAX)
cs *= (0.90 + 0.10 * np.clip(dc / SR, 0, 1) + 0.04 * noise(xx.shape, 6 * S, 54))[..., None]                # the pressed field is a touch darker
# a breath of gold rubbed over the raised design (worn, uneven) so the number reads from far away
G = np.clip(blur(D, 0.18) * 1.25 - 0.12, 0, 1) * np.clip(0.80 + 0.30 * noise(xx.shape, 1.2 * S, 55), 0.35, 1)
gold = np.array([246, 214, 170], np.float32)[None, None] * (0.50 + 0.72 * dif)[..., None] + (260 * sp ** 26)[..., None] * np.array([1.0, 0.94, 0.82], np.float32)   # pale champagne gilding
cs = cs * (1 - 0.86 * G[..., None]) + gold * 0.86 * G[..., None]
sa = aa(dc - RO)
save(cs * sa[..., None], np.maximum(sa, cast(sa, 0.55)), 'env-seal.webp', q=92)

# ---------- contact shadow on the table (padded): candles behind -> it falls toward the camera
P = 36; xs, ys = grid(W + 2 * P, H + 2 * P, -P, -P)
body_p = aa(rrect(1.6, 1.6, W - 1.6, H - 1.6, 2.6, xs, ys))
sh = blur(shift(body_p, -7.0 * LX, 7.5), 9.0) * 0.62 + blur(shift(body_p, -1.2 * LX, 1.5), 1.2) * 0.85
save(np.zeros(sh.shape + (3,), np.float32), np.clip(sh, 0, 0.94), 'env-dropshadow.png')

# ---------- checks
def over(dst, name):
    im = np.asarray(Image.open(os.path.join(OUT, name)).convert('RGBA')).astype(np.float32); a = im[..., 3:] / 255
    dst[..., :3] = dst[..., :3] * (1 - a) + im[..., :3] * a; dst[..., 3:] = dst[..., 3:] + a * (1 - dst[..., 3:]); return dst
def comp(names, out):
    cl = np.zeros((H * S, W * S, 4), np.float32)
    for n in names: cl = over(cl, n)
    Image.fromarray(np.dstack([np.clip(cl[..., :3], 0, 255), np.clip(cl[..., 3], 0, 1) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, out))
SP = ('env-sprig.webp',) if SPRIG else ()
comp(('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP, 'closed-nowax.png')
comp(('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP + ('env-wax0.webp',), 'closed-wax0.png')
comp(('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp') + SP + ('env-seal.webp',), 'closed.png')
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
