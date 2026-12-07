#!/usr/bin/env python3
# 70th "The Long Lunch": ONE tile of leaf shadow (512 x 512, wraps without a seam), grey on transparent.
# Two sparse sprays of olive leaves, the shadow of a branch overhead: soft penumbra (the branch is high above the stone),
# most of the tile stays in full sun - the page shows it large (one tile about as wide as the phone), multiply, ~.22,
# so the words on the card are never under a dense shade (review 6 Dec: the first, dense tile made the card look dirty).
# usage: make_leafshadow_70.py OUT.webp [preview.png]
import sys, numpy as np, cv2
from PIL import Image
N = 512; SS = 2; M = N * SS
acc = np.zeros((M, M), np.float32)
def leaf(cx, cy, ang, ln, wd, dens):
    """one lanceolate leaf; drawn nine times so that it wraps"""
    t = np.linspace(0, 1, 40); half = wd / 2 * np.sin(np.pi * np.clip(t, 0.02, 1)) ** 0.7 * (1 - 0.30 * t)
    ca, sa = np.cos(ang), np.sin(ang); bend = 0.035 * ln * np.sin(np.pi * t)
    px = cx + ca * ln * t - sa * bend; py = cy + sa * ln * t + ca * bend
    L = np.stack([px - sa * half, py + ca * half], 1); R = np.stack([px + sa * half, py - ca * half], 1)[::-1]
    poly = np.concatenate([L, R]) * SS
    for ox in (-M, 0, M):
        for oy in (-M, 0, M):
            lay = np.zeros((M, M), np.float32); cv2.fillPoly(lay, [(poly + [ox, oy]).round().astype(np.int32)], dens, cv2.LINE_AA)
            np.maximum(acc, lay, out=acc)
def twig(p0, p1, bow, n, seed, ln=(96, 136), wd=(25, 33)):
    r = np.random.default_rng(seed); p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32); d = p1 - p0; L = np.hypot(*d); u = d / L; nrm = np.array([-u[1], u[0]])
    pts = []
    for i in range(41):
        t = i / 40; pts.append(p0 + d * t + nrm * bow * np.sin(np.pi * t))
    pts = np.array(pts)
    for ox in (-M, 0, M):
        for oy in (-M, 0, M):
            lay = np.zeros((M, M), np.float32); cv2.polylines(lay, [(pts * SS + [ox, oy]).round().astype(np.int32)], False, 0.6, 5 * SS // 2, cv2.LINE_AA); np.maximum(acc, lay, out=acc)
    base = np.arctan2(u[1], u[0])
    for i in range(n):
        t = (i + 0.6) / (n + 0.4); c = p0 + d * t + nrm * bow * np.sin(np.pi * t); side = 1 if i % 2 else -1
        a = base + side * r.uniform(0.45, 0.85) + r.normal(0, 0.08)
        leaf(c[0], c[1], a, r.uniform(*ln) * (1 - 0.25 * t), r.uniform(*wd), r.uniform(0.72, 1.0))
    leaf(p1[0], p1[1], base + r.normal(0, 0.15), ln[0] * 0.8, wd[0], 0.9)       # the tip leaf
twig((20, 0), (300, 215), 26, 6, 3)             # the main spray: in from the upper left
twig((330, 330), (512, 470), -18, 4, 8, ln=(80, 110), wd=(21, 28))   # a smaller one lower right (wraps over the corner)
a = cv2.GaussianBlur(acc, (0, 0), 4.2 * SS)                                    # penumbra
a = np.clip(a * 1.08, 0, 1)
a = cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
print('coverage %.1f%%  max %.2f' % (100 * (a > 0.3).mean(), a.max()))
rgb = np.zeros((N, N, 3), np.float32) + np.array([70, 76, 92], np.float32)     # a cool grey: shade under a blue sky
Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA').save(sys.argv[1], quality=82, method=6, alpha_quality=90)
if len(sys.argv) > 2:
    pv = np.full((N * 2, N * 2, 3), 236, np.float32); al = np.tile(a, (2, 2))[..., None] * 0.30
    Image.fromarray((pv * (1 - al) + np.tile(rgb, (2, 2, 1)) * al).astype(np.uint8)).resize((512, 512)).save(sys.argv[2])
