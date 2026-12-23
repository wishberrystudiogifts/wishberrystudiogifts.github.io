#!/usr/bin/env python3
# Galentine's (23 Dec 2026): the ARTWORK of listing picture 5 without its words (2700 x 2025): the closed envelope (ENV_S=5) lying
# on the gingham of the wide scene, seen at the scene's slant; one satin ribbon comes out from UNDER the wax (layers: envelope without
# seal -> ribbon -> env-seal.webp) and rises to the red balloon. One light, from the window at the upper left: contact shadow + cast
# shadow of the envelope, the ribbon's shadow leaves the ribbon as it rises, a faint shadow of the balloon on the cloth.
# usage: make_env_closeup_gal.py ENV5DIR LAYERS SCENE.webp OUT.jpg
import sys, os, cv2, numpy as np
E5, LY, SCN, OUT = sys.argv[1:5]; W, H = 2700, 2025; C = 3.0      # C = final px per css px of the 900 x 675 slide
rd = lambda p: cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
B = lambda m, s: cv2.GaussianBlur(m, (0, 0), s * C)
def shift(m, dx, dy): return cv2.warpAffine(m, np.float32([[1, 0, dx * C], [0, 1, dy * C]]), (W, H))
def over(im, rgb, a): a = a[..., None]; return im * (1 - a) + rgb * a
SH = np.array([44, 22, 92], np.float32)                                  # shadow colour (BGR): deep wine, never grey
def dark(im, m, amt): return im * (1 - (amt * m)[..., None] * (1 - SH / 255))
# the cloth: the front of the wide scene, a little soft (the lens is close to the envelope)
s = rd(SCN)[..., :3]; k = 1560 * C / s.shape[1]
im = cv2.warpAffine(s, np.float32([[k, 0, (450 - 780) * C], [0, k, H - s.shape[0] * k + 26 * C]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); im = B(im, .9)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx / C - 270) / 460) ** 2 + ((yy / C - 70) / 215) ** 2); v = np.clip((1.12 - r) / .5, 0, 1); v = .95 * v * v * (3 - 2 * v)
im = over(im, np.array([242, 247, 253], np.float32), v)                   # the veil for the words, on the cloth only
# the envelope: a slight perspective (far edge shorter), a touch turned
eh, ew = 1560, 2150; cx, top, bot, wt, wb = 482, 238, 238 + 452, 668, 716
q = np.float32([[cx - wt / 2, top], [cx + wt / 2, top], [cx + wb / 2, bot], [cx - wb / 2, bot]])
a = np.deg2rad(-1.6); R = np.float32([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); c0 = np.float32([cx, (top + bot) / 2])
q = ((q - c0) @ R.T + c0) * C
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ew, 0], [ew, eh], [0, eh]]), q)
def wp(l):                                                                # premultiplied warp of an RGBA layer
    al = l[..., 3:] / 255; p = np.concatenate([l[..., :3] * al, al], 2); p = cv2.warpPerspective(p, M, (W, H), flags=cv2.INTER_AREA)
    return p[..., :3], p[..., 3]
pt = lambda ux, uy: cv2.perspectiveTransform(np.float32([[[ux * 5, uy * 5]]]), M)[0, 0] / C
env, ea = wp(rd(os.path.join(E5, 'closed-noseal.png'))); seal, sa = wp(rd(os.path.join(E5, 'env-seal.webp')))
im = dark(im, shift(B(ea, 17), 24, 30), .60); im = dark(im, shift(B(ea, 3.5), 5, 7), .72)   # 23 Dec: deeper, longer cast + contact shadow (the envelope read as laid on the picture)
im = im * (1 - ea[..., None]) + env
# the ribbon
bx, by = 748.0, 220.0; p0 = pt(215, 147); p3 = np.array([bx, by]); p1 = p0 + [26, -112]; p2 = p3 + [-40, 118]
N = 240; t = np.linspace(0, 1, N)[:, None]; P = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); t = t[:, 0]
# a FLAT satin ribbon, as wide as its two tails, that turns over twice on its way up: its seen width narrows at each turn and the
# reverse is a shade deeper (with even width and round shading it read as a cord)
ph = np.pi * (.10 + 1.95 * t); fc = np.cos(ph)
hw = 4.5 * np.sqrt(fc ** 2 + .07) / np.sqrt(1.07) * (1 - .10 * t)
Q = 2                                                                      # drawn at 2x, brought down: clean edges
def draw(path, half):
    m = np.zeros((H * Q, W * Q), np.uint8)
    for i in range(N - 1):
        poly = np.float32([path[i] - n[i] * half[i], path[i + 1] - n[i + 1] * half[i + 1], path[i + 1] + n[i + 1] * half[i + 1], path[i] + n[i] * half[i]]) * C * Q
        cv2.fillConvexPoly(m, np.round(poly * 16).astype(np.int32), 255, 8, 4)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
lift = np.stack([26 * t + 1.5, 40 * t + 2], 1)                             # the higher the ribbon, the further its shadow falls
near = draw(P + lift, hw * .95)
ramp = np.clip((P[0][1] - yy / C) / (P[0][1] - by), 0, 1)
im = dark(im, B(near, 1.4) * (1 - ramp) ** 1.5 + B(near, 5) * ramp * .8, .50)
m1 = draw(P, hw); alpha = np.clip(cv2.GaussianBlur(m1, (0, 0), .7), 0, 1)
from scipy.spatial import cKDTree
gy, gx = np.nonzero(alpha > .004); pts = np.stack([gx, gy], 1) / C; _, idx = cKDTree(P).query(pts)
uu = ((pts - P[idx]) * n[idx]).sum(1) / hw[idx]; F = fc[idx]
front = np.clip(F * 4, -1, 1) * .5 + .5                                    # 1 = the face of the satin, 0 = its reverse
gloss = np.exp(-((np.abs(F) - .62 - .22 * uu * np.sign(F)) / .20) ** 2)     # the sheen lies where the satin tilts toward the window
lum = .845 + .085 * front + .085 * gloss - .10 * np.exp(-(F / .16) ** 2) - .045 * np.clip(np.abs(uu) - .8, 0, 1) / .2
col = np.clip(lum, 0, 1)[:, None] * np.array([246, 249, 255], np.float32) * (1 - (1 - front)[:, None] * np.array([.03, .045, 0], np.float32))
rib = np.full((H, W, 3), 225, np.float32); rib[gy, gx] = col; rib = np.where((alpha > .004)[..., None], cv2.GaussianBlur(rib, (0, 0), .8), rib)
im = over(im, rib, alpha)
im = im * (1 - sa[..., None]) + seal                                       # the wax lies over the ribbon's end
# the balloon above the table: a faint, wide shadow on the cloth, then the balloon with the knot on the ribbon's end
bl = rd(os.path.join(LY, 'balloon-red.png')); bw = 188 * C; f = bw / bl.shape[1]
rows = np.nonzero(bl[..., 3].max(1) > 60)[0]; last = rows.max(); kx = np.nonzero(bl[last - 6, :, 3] > 60)[0].mean()
Mb = np.float32([[f, 0, bx * C - kx * f], [0, f, by * C - last * f + 3 * C]])
al = bl[..., 3:] / 255; pb = cv2.warpAffine(np.concatenate([bl[..., :3] * al, al], 2), Mb, (W, H), flags=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
im = dark(im, shift(B(pb[..., 3], 20), 62, 96) * (1 - .55 * ea), .20)
im = im * (1 - np.clip(pb[..., 3:], 0, 1)) + pb[..., :3]
g = np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32); im = im + cv2.GaussianBlur(g, (0, 0), .7)[..., None] * 2.2
cv2.imwrite(OUT, np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('ok', OUT, 'balloon scale %.2f' % f, 'seal', pt(215, 163).round(1))
