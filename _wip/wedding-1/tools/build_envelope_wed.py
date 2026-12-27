#!/usr/bin/env python3
# WEDDING WEBSITE 1 "A Letter from Tuscany" (27 Dec 2026) - this design's OWN envelope, computed layer by layer. Nothing here is taken
# from another product's envelope (PIPELINE §12, register of envelopes): landscape, 430 x 312 units.
# Own: handmade TERRACOTTA cotton paper; a round ARCH flap (one curve, no point - the loggia arch of the villa) with a hand-torn
# DECKLE edge; liner: a PAINTED Tuscan landscape (our watercolour, one sheet over the fold, a wide unlined margin with a gum sheen);
# seal: IVORY wax, blank here - the couple's initials are pressed into it on the page (design.js draws the relief from real text).
# NOT here: a pointed flap, wax poured in front of the guest, a stamp, string, tape, ribbon, anything under the seal.
# Light: dusk, soft, from the far end of the table (top of the picture) and a touch from the right; warm.
# usage: build_envelope_wed.py OUT WATERCOLOUR FONTDIR      env: ENV_S (3)
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, PAINT, FONTS = sys.argv[1], sys.argv[2], sys.argv[3]
S = int(os.environ.get('ENV_S', 3)); W, H = 430, 312
D = 184.0                        # depth of the arch flap
AX, AY = 215.0, 132.0            # where the four flaps meet (bottom of the throat)
SC, SR = (215.0, 176.0), 33.0    # seal: centre, nominal radius
PAPER = np.array([171, 95, 73], np.float32)        # terracotta, baked clay: redder, darker and duller than the 40th's mandarin
INNER = np.array([182, 106, 83], np.float32)        # the inside of the sheet, a touch paler
os.makedirs(OUT, exist_ok=True)
def grid(w=W, h=H, x0=0.0, y0=0.0):
    yy, xx = np.mgrid[0:int(round(h * S)), 0:int(round(w * S))].astype(np.float32); return (xx + .5) / S + x0, (yy + .5) / S + y0
def blur(a, sig): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), max(sig * S, .01))
def noise(shape, sig_px, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig_px); return n / (n.std() + 1e-6)
def aa(d): return np.clip(0.5 - np.asarray(d, np.float32) * S, 0, 1)
def sdf(mask):                   # signed distance in units, < 0 inside
    m = (mask > 0).astype(np.uint8)
    return (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) / S
def save(rgb, al, name, q=88):
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(al, 0, 1)[..., None] * 255 if al.ndim == 2 else np.clip(al, 0, 1) * 255]).astype(np.uint8), 'RGBA')
    im.save(os.path.join(OUT, name), 'WEBP', quality=q, method=6, alpha_quality=95) if name.endswith('.webp') else im.save(os.path.join(OUT, name))
    return im
xx, yy = grid()
SH = xx.shape
light = np.array([0.22, -1.0]); light /= np.hypot(*light)

# ---------- handmade cotton paper: a soft felt tooth, short pale and dark fibres, a few flecks; almost no clouding
def fibres(shape, seed, n, lo=3, hi=11):
    r = np.random.default_rng(seed); cv_ = np.zeros(shape, np.float32); h, w = shape
    for _ in range(n):
        x0, y0 = r.uniform(0, w), r.uniform(0, h); ln = r.uniform(lo, hi) * S; a0 = r.uniform(0, np.pi); bend = r.normal(0, 0.7)
        pts = [[x0 + np.cos(a0 + bend * (t - .5)) * ln * (t - .5), y0 + np.sin(a0 + bend * (t - .5)) * ln * (t - .5)] for t in np.linspace(0, 1, 7)]
        cv2.polylines(cv_, [np.asarray(pts, np.float32).round().astype(np.int32)], False, float(r.uniform(.35, 1.)), 1, cv2.LINE_AA)
    return cv2.GaussianBlur(cv_, (0, 0), .5)
def paper(shape, seed, base=PAPER, tone=1.0):
    felt = .6 * noise(shape, .7 * S / 3, seed + 1) + .4 * noise(shape, 1.9 * S / 3, seed + 2)          # the tooth, lit from the far end
    gx = cv2.Sobel(felt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(felt, cv2.CV_32F, 0, 1, ksize=3)
    out = base[None, None] * tone * (1 + np.clip(-(gx * light[0] + gy * light[1]) * .013, -.04, .04))[..., None]
    out = out * (1 + .016 * noise(shape, .5, seed + 3) + .012 * noise(shape, 7 * S, seed + 4) + .012 * noise(shape, 38 * S, seed + 5))[..., None]
    f1 = fibres(shape, seed + 11, int(1500 * shape[0] * shape[1] / (W * H * S * S)))
    out = out * (1 - .17 * f1[..., None]) + (base * 1.22 + 22)[None, None] * .17 * f1[..., None]              # pale cotton fibres
    f2 = fibres(shape, seed + 12, int(600 * shape[0] * shape[1] / (W * H * S * S)), 2, 7)
    out = out * (1 - .16 * f2[..., None]) + (base * .62)[None, None] * .16 * f2[..., None]                    # darker ones
    fl = (noise(shape, .9 * S / 3, seed + 13) > 3.5).astype(np.float32); fl = cv2.GaussianBlur(fl, (0, 0), .6)
    return out * (1 - .35 * fl[..., None])                                                                     # flecks in the pulp

# ---------- shapes
def poly_mask(pts, shape=SH, x0=0.0, y0=0.0):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.round((np.asarray(pts, np.float32) - [x0, y0]) * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m > 127
def rrect_mask(x0, y0, x1, y1, r):
    qx = np.abs(xx - (x0 + x1) / 2) - ((x1 - x0) / 2 - r); qy = np.abs(yy - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    return (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)
BODY = rrect_mask(1.2, 1.2, W - 1.2, H - 1.2, 2.4)                              # sdf of the folded body
def shape_(t): return .62 * np.sqrt(np.clip(1 - t ** 2.2, 0, 1)) + .38 * np.cos(np.clip(t, 0, 1) * np.pi / 2)
def arch(X, d=D, hw=W / 2 - 1.2): return d * shape_(np.clip(np.abs(X - W / 2) / hw, 0, 1))
ARCH = sdf(((yy < arch(xx)) & (BODY < 0)).astype(np.uint8))                      # the ideal arch flap
# the torn edge: the same tear closed and open (the open flap is this field upside down)
tear = 1.5 * noise(SH, 6.5 * S, 71) + .75 * noise(SH, 2.0 * S, 72) + .22 * noise(SH, .6 * S, 73)
tear = tear * np.clip((yy - 5) / 14, 0, 1)                                       # the fold itself is straight
FLAP = np.maximum(ARCH + tear, BODY)
THROAT = poly_mask([(0, 4), (W, 4), (AX, AY)])                                   # open above the V
BOTTOM = sdf(poly_mask([(0, H), (W, H), (AX, AY - 3)]).astype(np.uint8))         # the bottom flap lies on the side flaps

# ---------- the light on the envelope
v = np.clip(yy / H, 0, 1); u = np.clip(xx / W, 0, 1)
LF = (1.06 - .13 * v ** 1.2) * (1 + .05 * (u - .5))
TINT = (1 - v)[..., None] * np.array([1.02, 1.0, .975], np.float32) + v[..., None] * np.array([.985, .99, 1.01], np.float32)
LIGHT = LF[..., None] * TINT
def rim(d, width=1.1, amt=.13):                                                  # the cut edge of the sheet catches or loses the light
    d = np.asarray(d, np.float32); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy) + 1e-6
    return 1 + amt * (-(gx / n * light[0] + gy / n * light[1])) * np.clip(1 + d / width, 0, 1) * (d < 0)
def drop(alpha, dy, sig, k, dx=0.0):                                             # a thin, directed shadow of a sheet that lies
    a = np.roll(np.roll(alpha, int(round(dy * S)), 0), int(round(dx * S)), 1); return blur(a, sig) * k
SHADOW = np.array([58, 24, 14], np.float32)

# ---------- the painted liner (our watercolour): one sheet over the fold
P = cv2.cvtColor(cv2.imread(PAINT), cv2.COLOR_BGR2RGB).astype(np.float32)
KP, PX0, PYF, LM = 3.0, 196.0, 522.0, 13.0                                       # px per unit, left edge, the row that lies on the fold, side margin
def liner(X, Ysheet, seed):
    mx = (PX0 + (X - LM) * KP).astype(np.float32); my = (PYF + Ysheet * KP).astype(np.float32)
    out = cv2.remap(P, mx, my, cv2.INTER_AREA if KP > S else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    out = out * .93 + np.array([250, 240, 222], np.float32) * .07                 # printed on warm paper
    return out * (1 + .012 * noise(X.shape, .6, seed))[..., None]

# ---------- signature of the shop: a blind stamp at the bottom of the pocket
def signature(cx=W / 2, cy=291.0, wid=92.0):
    f = ImageFont.truetype(os.path.join(FONTS, 'sacramento-latin.ttf'), 220); b = f.getbbox('Wishberry Studio')
    im = Image.new('L', (b[2] - b[0] + 40, b[3] - b[1] + 40), 0); ImageDraw.Draw(im).text((20 - b[0], 20 - b[1]), 'Wishberry Studio', fill=255, font=f)
    k = wid * S / im.size[0]; im = im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS); a = np.zeros(SH, np.float32)
    x0 = int(cx * S - im.size[0] / 2); y0 = int(cy * S - im.size[1] / 2); a[y0:y0 + im.size[1], x0:x0 + im.size[0]] = np.asarray(im, np.float32) / 255
    return a

# ---------- 1. pocket (front): two side flaps, the bottom flap on them
pk = paper(SH, 100) * LIGHT
side = paper(SH, 140, tone=.955) * LIGHT
inb = aa(BOTTOM)[..., None]
pk = side * (1 - inb) + pk * inb
pk = pk * (1 - np.clip(drop(aa(BOTTOM), -1.3, 1.0, .30) - aa(BOTTOM), 0, 1)[..., None]) + SHADOW * np.clip(drop(aa(BOTTOM), -1.3, 1.0, .30) - aa(BOTTOM), 0, 1)[..., None] * 0   # (shadow multiplies only)
pk = pk * rim(BOTTOM, 1.0, .10)[..., None]
sig = blur(signature(), .35); gy = cv2.Sobel(sig, cv2.CV_32F, 0, 1, ksize=3)
pk = pk * (1 - .07 * sig + np.clip(gy * .13, -.11, .11))[..., None]
pk = pk * rim(BODY, 1.2, .10)[..., None]
POCKET_A = aa(BODY) * (1 - THROAT.astype(np.float32)); POCKET_A = np.minimum(blur(POCKET_A, .22) * 1.0, aa(BODY))
thr = sdf((~THROAT).astype(np.uint8) * (BODY < 0))                                # < 0 on the pocket
pk = pk * rim(thr, 1.0, .12)[..., None]
save(pk, POCKET_A, 'env-pocket.webp')

# ---------- 2. back (inside): the liner in the throat, paper around it, the pocket's shadow falling in
bk = paper(SH, 200, base=INNER, tone=.86) * LIGHT
LIN = rrect_mask(LM, -40, W - LM, H - 8, 1.5)
la = aa(LIN)[..., None]
bk = bk * (1 - la) + liner(xx, yy, 5) * (LIGHT * .9) * la
occ = blur(POCKET_A, 5.0); occ2 = blur(POCKET_A, 1.4)
bk = bk * (1 - .34 * np.clip(np.roll(occ, int(-3 * S), 0) * 1.2, 0, 1) * (1 - POCKET_A) - .22 * np.clip(np.roll(occ2, int(-1 * S), 0), 0, 1) * (1 - POCKET_A))[..., None]
bk = bk * (1 - .16 * np.clip(1 - yy / 26, 0, 1) ** 1.5)[..., None]                # the fold keeps a little dark
save(bk, aa(BODY), 'env-back.webp', 86)

# ---------- 3. flap, closed (outside): torn arch + its thin shadow on the pocket
fl = paper(SH, 300, tone=1.035) * LIGHT * (1.03 - .05 * np.clip(yy / D, 0, 1))[..., None]
edge = -FLAP                                                                       # units inside the torn edge
fr = np.clip(1 - edge / 3.2, 0, 1) ** 1.5 * (yy > 8)                              # the feathered fringe of a tear is thinner and paler
pale = PAPER * 1.20 + 26
fl = fl * (1 - .42 * fr[..., None]) + pale[None, None] * .42 * fr[..., None]
fl = fl * (1 + .05 * np.clip(1 - np.abs(edge - 3.2) / 1.6, 0, 1) * (yy > 8))[..., None]   # the sheet swells a little before the tear
fa = aa(FLAP); fib = np.clip(.5 + .9 * noise(SH, .8 * S / 3, 77), 0, 1.4)
fa = np.where((edge < 2.0) & (yy > 8), fa * np.clip(edge / 2.0 * .9 + fib * .45, 0, 1), fa)
fa = blur(fa, .18)
fa = np.minimum(fa, aa(BODY))
sh = np.clip(drop(fa, 2.1, 1.25, .50) + drop(fa, 4.2, 3.4, .16), 0, .62) * aa(BODY)
al = fa + (1 - fa) * sh
rgb = (fl * fa[..., None] + SHADOW[None, None] * ((1 - fa) * sh)[..., None]) / np.maximum(al, 1e-4)[..., None]
rgb = rgb * (1 + .06 * np.clip(1 - yy / 2.2, 0, 1))[..., None]                    # the fold at the top catches the sky
save(rgb, al, 'env-flap.webp')

# ---------- 4. flap, open (inside), standing above the envelope: canvas W x (D + 6), the fold on its bottom row
FH = D + 8
fx, fy = grid(W, FH)
Yc = FH - fy                                                                       # the same point in closed-flap coordinates
def at_closed(a): return cv2.remap(np.asarray(a, np.float32), (fx * S - .5).astype(np.float32), (Yc * S - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
edge_o = -at_closed(FLAP); fa_o = at_closed(fa)
fi = paper(fx.shape, 400, base=INNER, tone=.97)
vv = np.clip(fy / FH, 0, 1); fi = fi * ((1.07 - .10 * vv)[..., None] * (vv[..., None] * np.array([1.0, 1.0, 1.0]) + (1 - vv[..., None]) * np.array([1.03, 1.0, .97])))
fr_o = np.clip(1 - edge_o / 3.2, 0, 1) ** 1.5 * (Yc > 8)
fi = fi * (1 - .42 * fr_o[..., None]) + (INNER * 1.18 + 26)[None, None] * .42 * fr_o[..., None]
gum = np.clip(1 - np.abs(edge_o - 7.0) / 3.6, 0, 1) * (Yc > 10)                   # dried gum: smoother, a breath lighter
fi = fi * (1 + .045 * gum)[..., None]
lin_in = (Yc < arch(fx, D - 15.0, W / 2 - LM - 3.0)) & (np.abs(fx - W / 2) < W / 2 - LM)
lsd = sdf(lin_in.astype(np.uint8)); la = aa(lsd)
lp = liner(fx, -Yc, 6) * (1.05 - .09 * vv)[..., None]
lp = lp * rim(lsd, .9, .10)[..., None]
shl = np.clip(drop(la, 1.0, .7, .30), 0, 1) * (1 - la)                             # the liner sheet has a thickness
fi = fi * (1 - shl[..., None] * .8)
fi = fi * (1 - la[..., None]) + lp * la[..., None]
fi = fi * (1 - .16 * np.clip(1 - Yc / 14, 0, 1) ** 1.4)[..., None]                # toward the fold
save(fi, fa_o, 'env-flapin.webp', 88)

# ---------- 5. the seal, blank: ivory wax, a raised rim pushed out by the die, a flat field with one fine ring
SW = 96.0; sx, sy = grid(SW, SW, -SW / 2, -SW / 2); rr = np.hypot(sx, sy); ang = np.arctan2(sy, sx)
rng = np.random.default_rng(9)
lobes = sum(a * np.cos(k * ang + p) for k, a, p in [(2, 1.3, .4), (3, 1.1, 2.1), (5, .8, 4.0), (7, .55, 1.0), (11, .3, 3.3)])
RO = SR + 3.4 + lobes + 3.2 * np.exp(-((ang - 2.3) / .32) ** 2) + 2.2 * np.exp(-((ang + 0.6) / .26) ** 2)   # the wax ran a little at two places
RD = SR - 6.2                                                                      # the die
hgt = np.clip((RO - rr) / 3.0, 0, 1) ** .55 * 2.6                                  # the dome of the blob
rimh = np.exp(-((rr - (RD + 3.4)) / 2.6) ** 2) * 1.5                               # wax pushed up around the die
field = np.clip((RD - rr) / 1.2, 0, 1)
hgt = hgt + rimh * (1 - field) - .9 * field + .55 * np.exp(-((rr - (RD - 3.2)) / .75) ** 2) * field
hgt = hgt + .018 * noise(sx.shape, 12 * S / 3, 31) + .004 * noise(sx.shape, 1.2, 32)
hb = cv2.GaussianBlur(hgt.astype(np.float32), (0, 0), .9 * S / 3)
nx = -cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3) * S / 2.2; ny = -cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3) * S / 2.2; nz = np.ones_like(nx); nn = np.sqrt(nx * nx + ny * ny + nz * nz)
nx, ny, nz = nx / nn, ny / nn, nz / nn
L3 = np.array([0.20, -0.62, 0.76]); L3 /= np.linalg.norm(L3)
dif = np.clip(nx * L3[0] + ny * L3[1] + nz * L3[2], 0, 1)
hv = L3 + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv); spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 30
wax_hi, wax_lo = np.array([246, 237, 217], np.float32), np.array([190, 160, 124], np.float32)
t = np.clip((dif - .40) / .42, 0, 1)[..., None] ** .85
wx = wax_lo * (1 - t) + wax_hi * t
wx = wx * (1 + .03 * noise(sx.shape, 10 * S / 3, 33))[..., None] + spec[..., None] * np.array([255, 250, 238], np.float32) * .30
wa = np.clip((RO - rr) * S * .9 + .5, 0, 1)
shs = np.clip(cv2.GaussianBlur(np.roll(np.roll(wa, int(2.0 * S), 0), int(-.4 * S), 1), (0, 0), 1.5 * S) * .55, 0, 1)   # its shadow on the paper
al = wa + (1 - wa) * shs
rgb = (wx * wa[..., None] + SHADOW[None, None] * ((1 - wa) * shs)[..., None]) / np.maximum(al, 1e-4)[..., None]
save(rgb, al, 'env-seal.webp', 92)

# ---------- previews (not for the page)
def over(base, top): a = top[..., 3:] / 255.; return np.dstack([base[..., :3] * (1 - a) + top[..., :3] * a, np.maximum(base[..., 3:], top[..., 3:])])
ld = lambda n: np.asarray(Image.open(os.path.join(OUT, n)).convert('RGBA'), np.float32)
bg = np.zeros((int((H + 60) * S), int((W + 60) * S), 4), np.float32); bg[..., :3] = (214, 205, 188); bg[..., 3] = 255
def put(c, l, x, y):
    h, w = l.shape[:2]; x, y = int(x * S), int(y * S); c[y:y + h, x:x + w] = over(c[y:y + h, x:x + w], l); return c
c = bg.copy()
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp'): put(c, ld(n), 30, 30)
put(c, ld('env-seal.webp'), 30 + SC[0] - SW / 2, 30 + SC[1] - SW / 2)
Image.fromarray(c[..., :3].astype(np.uint8)).save(os.path.join(OUT, 'preview-closed.jpg'), quality=92)
c = np.zeros((int((H + FH + 60) * S), int((W + 60) * S), 4), np.float32); c[..., :3] = (214, 205, 188); c[..., 3] = 255
put(c, ld('env-flapin.webp'), 30, 30); put(c, ld('env-back.webp'), 30, 30 + FH - .0); put(c, ld('env-pocket.webp'), 30, 30 + FH)
Image.fromarray(c[..., :3].astype(np.uint8)).save(os.path.join(OUT, 'preview-open.jpg'), quality=92)
print('ok', {n: os.path.getsize(os.path.join(OUT, n)) for n in sorted(os.listdir(OUT))})
