#!/usr/bin/env python3
# WEDDING WEBSITE 1 "A Letter from Tuscany" (27 Dec 2026) - the paper of the letter (the card face without words; the words are live text).
# Ivory handmade cotton paper, torn (deckle) on all four edges, folded once across the middle like a letter; at the top a small
# watercolour of the villa and its cypress road - a piece of the same painting that lines the envelope (one stationery suite).
# usage: build_card_wed.py OUT WATERCOLOUR      -> card-paper.webp (1000 x 1400)
import os, sys, numpy as np, cv2
from PIL import Image
OUT, PAINT = sys.argv[1], sys.argv[2]
W, H = 1000, 1400
def noise(shape, sig, seed):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
SH = (H, W)
IV = np.array([244, 238, 225], np.float32)
felt = .6 * noise(SH, .8, 1) + .4 * noise(SH, 2.2, 2); gy = cv2.Sobel(felt, cv2.CV_32F, 0, 1, ksize=3); gx = cv2.Sobel(felt, cv2.CV_32F, 1, 0, ksize=3)
pp = IV[None, None] * (1 + np.clip((gy - .2 * gx) * .010, -.03, .03))[..., None]
pp = pp * (1 + .010 * noise(SH, .5, 3) + .010 * noise(SH, 30, 4) + .008 * noise(SH, 120, 5))[..., None]
def fibres(seed, n, col, k):
    global pp
    r = np.random.default_rng(seed); cv_ = np.zeros(SH, np.float32)
    for _ in range(n):
        x0, y0 = r.uniform(0, W), r.uniform(0, H); ln = r.uniform(8, 30); a0 = r.uniform(0, np.pi); b = r.normal(0, .7)
        pts = [[x0 + np.cos(a0 + b * (t - .5)) * ln * (t - .5), y0 + np.sin(a0 + b * (t - .5)) * ln * (t - .5)] for t in np.linspace(0, 1, 7)]
        cv2.polylines(cv_, [np.asarray(pts, np.float32).round().astype(np.int32)], False, float(r.uniform(.3, 1.)), 1, cv2.LINE_AA)
    cv_ = cv2.GaussianBlur(cv_, (0, 0), .6)[..., None]; pp = pp * (1 - k * cv_) + np.array(col, np.float32)[None, None] * k * cv_
fibres(11, 900, (255, 252, 244), .25); fibres(12, 260, (196, 178, 150), .22)
# the watercolour at the top: the villa on its hill, the cypress road; the wash ends in a soft, uneven edge
P = cv2.cvtColor(cv2.imread(PAINT), cv2.COLOR_BGR2RGB).astype(np.float32)
sx0, sy0, sw, sh = 560, 285, 800, 345
vw = 700; vh = int(vw * sh / sw); crop = cv2.resize(P[sy0:sy0 + sh, sx0:sx0 + sw], (vw, vh), interpolation=cv2.INTER_AREA)
vx, vy = (W - vw) // 2, 74
u = (xx[vy:vy + vh, vx:vx + vw] - vx) / vw * 2 - 1; v = (yy[vy:vy + vh, vx:vx + vw] - vy) / vh * 2 - 1
rr = np.sqrt((u / .98) ** 2 + (v / .90) ** 2 + .25 * np.clip(v, 0, 1) ** 2) + .07 * noise((vh, vw), 34, 21) + .02 * noise((vh, vw), 6, 22)
m = np.clip((1.0 - rr) / .42, 0, 1); m = m * m * (3 - 2 * m)
m = m * (1 + .25 * np.clip(1 - np.abs(rr - .86) / .06, 0, 1) * 0)       # (no dark rim: it would read as a printed frame)
wash = crop / 255.; wash = wash ** .92
tile = pp[vy:vy + vh, vx:vx + vw]; pp[vy:vy + vh, vx:vx + vw] = tile * (1 - m[..., None]) + tile * (wash * 1.04).clip(0, 1) * m[..., None] * 1.0 + 0
# the fold of the letter: a soft crease, lit from the top
cy = H / 2; d = yy - cy
pp = pp * (1 - .055 * np.exp(-(d - 1.5) ** 2 / 6.0) + .035 * np.exp(-(d + 2.0) ** 2 / 5.0) - .012 * np.exp(-d ** 2 / 900.))[..., None]
# gentle light: the far end is the top
pp = np.clip(pp * (1.012 - .035 * (yy / H))[..., None], 0, 255)
# torn edges
edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
tear = 3.2 * noise(SH, 26, 31) + 1.5 * noise(SH, 7, 32) + .5 * noise(SH, 1.8, 33)
e = edge - 12 + tear
al = np.clip(e / 1.4 + .5, 0, 1)
fib = np.clip(.5 + .9 * noise(SH, .9, 34), 0, 1.4)
al = np.where(e < 6, al * np.clip(e / 6 * .9 + fib * .45, 0, 1), al); al = cv2.GaussianBlur(al, (0, 0), .5)
fr = np.clip(1 - e / 10, 0, 1) ** 1.5
pp = pp * (1 - .30 * fr[..., None]) + np.array([255, 253, 247], np.float32)[None, None] * .30 * fr[..., None]
pp = np.clip(pp * (1 - .05 * np.clip(1 - np.abs(e - 13) / 6, 0, 1))[..., None], 0, 255)
os.makedirs(OUT, exist_ok=True)
Image.fromarray(np.dstack([np.clip(pp, 0, 255), al * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'card-paper.webp'), quality=80, method=6, alpha_quality=90)
bg = np.full((H + 80, W + 80, 3), (70, 74, 56), np.float32); a = al[..., None]; bg[40:40 + H, 40:40 + W] = bg[40:40 + H, 40:40 + W] * (1 - a) + pp * a
Image.fromarray(bg.astype(np.uint8)).resize(((W + 80) // 2, (H + 80) // 2), Image.LANCZOS).save(os.path.join(OUT, 'preview-card.jpg'), quality=90)
print('ok', os.path.getsize(os.path.join(OUT, 'card-paper.webp')))
