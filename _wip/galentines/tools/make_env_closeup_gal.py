#!/usr/bin/env python3
# Galentine's (23 Dec 2026): the ARTWORK of listing picture 5 without its words (2700 x 2025): the closed envelope (ENV_S=5) lying
# on the gingham of the wide scene, seen at the scene's slant; one satin ribbon (24 Dec: the page's own) comes out from UNDER the wax (layers: envelope without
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
# the ribbon. 24 Dec 2026: THE SAME object as on the page (invite.js "The ribbon (24 Dec 2026"): flat white satin, 8.6 envelope units
# wide like its two tails, taut (almost straight), ONE slow half-turn in its upper half, the duller back above it, tied round the
# balloon's neck. The balloon is farther from the lens than the envelope, so the ribbon narrows a little toward it (TAPER).
BW = 160.0; bx, by = 722.0, 188.0; TAPER = .24                             # balloon width (css px), the knot
p0 = pt(215, 163 - 34); p3 = np.array([bx, by]); ch = p3 - p0
U = np.linalg.norm(pt(225, 150) - pt(205, 150)) / 20                       # css px per envelope unit at the seal
sd = pt(215 - 5, 129 - 58) - p0; sd /= np.linalg.norm(sd)                  # the stub (build_envelope_gal.py STUB) comes up between the heart's lobes; the ribbon goes on in its direction, then bows to the balloon
p1 = p0 + sd * np.linalg.norm(ch) * .13; p2 = p0 + ch * .60 + [-7, -6]
N = 240; t = np.linspace(0, 1, N)[:, None]; P = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); t = t[:, 0]
sm = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
fc = np.cos(np.pi * sm((t - .50) / .24)); hw = 8.6 * U / 2 * np.maximum(np.abs(fc), .24) * (1 - TAPER * t)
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
# the balloon above the table: a faint, wide shadow on the cloth, then the balloon with the knot on the ribbon's end
bl = rd(os.path.join(LY, 'balloon-red.png')); bw = BW * C; f = bw / bl.shape[1]
NK = 36 / 270 * bl.shape[1]                                                # the neck's waist: 36 units (at 270 wide) above the picture's lower edge, as on the page
row = int(bl.shape[0] - NK); xs = np.nonzero(bl[row, :, 3] > 128)[0]; kx, NECK = xs.mean(), (xs.max() - xs.min()) * f / C
Mb = np.float32([[f, 0, bx * C - kx * f], [0, f, by * C - row * f]])
al = bl[..., 3:] / 255; pb = cv2.warpAffine(np.concatenate([bl[..., :3] * al, al], 2), Mb, (W, H), flags=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
im = dark(im, shift(B(pb[..., 3], 20), 62, 96) * (1 - .55 * ea), .20)
im = im * (1 - np.clip(pb[..., 3:], 0, 1)) + pb[..., :3]
m1 = draw(P, hw); alpha = np.clip(cv2.GaussianBlur(m1, (0, 0), .7), 0, 1)
from scipy.spatial import cKDTree
gy, gx = np.nonzero(alpha > .004); pts = np.stack([gx, gy], 1) / C; _, idx = cKDTree(P).query(pts)
uu = -((pts - P[idx]) * n[idx]).sum(1) / hw[idx]; F = fc[idx]; ac = np.abs(F)   # uu: 1 = window side, -1 = far side (as on the page)
def strip(f0, f1, w=.26): return np.clip((f0 - uu) / w + .5, 0, 1) * np.clip((uu - f1) / w + .5, 0, 1)   # the page's strips, their edges softened (3x larger here)
col = np.where(F[:, None] >= 0, np.float32([[250, 241, 237]]), np.float32([[240, 228, 225]])) * (.80 + .20 * ac)[:, None]
def lay(c, al):
    global col; col = col * (1 - al[:, None]) + np.float32([c]) * al[:, None]
fr = F >= 0
lay([255, 253, 251], strip(.80, -.35) * .8 * ac * fr); lay([252, 246, 243], strip(.70, -.30) * .5 * ac * ~fr)
lay([205, 172, 178], strip(-.72, -9) * (.24 * ac + .06) * fr); lay([200, 168, 174], strip(-.72, -9) * (.24 * ac + .06) * ~fr)
col = np.clip(col[:, ::-1], 0, 255)
rib = np.full((H, W, 3), 225, np.float32); rib[gy, gx] = col; rib = np.where((alpha > .004)[..., None], cv2.GaussianBlur(rib, (0, 0), .8), rib)
im = over(im, rib, alpha)
# the tie: a band round the neck, one short free end, the knot (the page's own shapes and colours)
Z = hw[-1] * 2 / 8.6 * .92                                                 # css px per page unit here: the knot is made of this ribbon
def stroke(pts3, w, c, al, dx=0, dy=0):                                    # a quadratic stroke, or (pts3 = centre, w = (rx, ry)) an ellipse
    global im
    m = np.zeros((H * Q, W * Q), np.uint8); o = np.array([bx + dx * Z, by + dy * Z])
    if isinstance(w, tuple): cv2.ellipse(m, tuple(int(v) for v in np.round((o + np.array(pts3) * Z) * C * Q * 16)), tuple(int(round(v * Z * C * Q * 16)) for v in w), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
    else:
        q0, q1, q2 = [np.array(v, float) for v in pts3]; T = np.linspace(0, 1, 40)[:, None]; pl = (1 - T) ** 2 * q0 + 2 * T * (1 - T) * q1 + T * T * q2
        g2 = np.gradient(pl, axis=0); g2 /= np.linalg.norm(g2, axis=1)[:, None]; nn = np.stack([-g2[:, 1], g2[:, 0]], 1) * w / 2
        cv2.fillPoly(m, [np.round((o + np.concatenate([pl - nn, (pl + nn)[::-1]]) * Z) * C * Q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    im = over(im, np.array(c[::-1], np.float32), cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .9) * al)
hn = NECK / Z / 2 + .4
stroke([(-hn, -1.6), (0, 2.2), (hn, -.4)], 6.4, (96, 14, 30), .42, .5, 1.5); stroke([(-hn, -1.6), (0, 2.2), (hn, -.4)], 5.6, (234, 221, 217), 1); stroke([(-hn + .4, -2.6), (0, 1.2), (hn - .4, -1.4)], 2.2, (255, 251, 248), 1)
stroke([(2.4, 2), (9.4, 7), (7.6, 17)], 5.6, (96, 14, 30), .3, 1, 1.6); stroke([(2.4, 2), (9.4, 7), (7.6, 17)], 5.4, (236, 220, 217), 1); stroke([(1.9, 2), (8.9, 7), (7.1, 17)], 2.2, (251, 243, 240), 1)
stroke((.4, 1.2), (4.9, 4.1), (96, 14, 30), .35, .6, 1.2); stroke((.4, 1.2), (4.9, 4.1), (243, 230, 226), 1); stroke((-.8, .1), (2.5, 1.7), (255, 253, 251), 1)
# the stub in the seal's layer is straight and runs 8.5 units beyond the ribbon's start; here the ribbon bends to the balloon, so the
# stub gives way to the ribbon (which lies complete under it) over 3 units: no seam, and no stub edge beside the bend
pj = ((xx / C - p0[0]) * sd[0] + (yy / C - p0[1]) * sd[1]) / U; near0 = np.hypot(xx / C - p0[0], yy / C - p0[1]) < 14 * U
keep = np.where(near0, 1 - np.clip((pj - .5) / 3, 0, 1), 1)[..., None]
im = im * (1 - sa[..., None] * keep) + seal * keep                         # the wax lies over the ribbon's end
g = np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32); im = im + cv2.GaussianBlur(g, (0, 0), .7)[..., None] * 2.2
cv2.imwrite(OUT, np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('ok', OUT, 'balloon scale %.2f' % f, 'unit %.2f px, ribbon %.1f -> %.1f px, neck %.1f px' % (U, hw[0] * 2, hw[-1] * 2, NECK), 'seal', pt(215, 163).round(1))
