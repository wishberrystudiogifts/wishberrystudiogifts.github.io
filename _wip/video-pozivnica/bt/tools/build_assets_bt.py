#!/usr/bin/env python3
# VIDEO INVITE "Black Tie" (15 Dec 2026): scene, stamp, wax drop, glint, the BLACK card face and its gold-foil star crest
# for the local render rig (a copy of the 40th page; never published).
# usage: build_assets_bt.py ENV SCENE STAMP_SRC ASSETS_DIR
import sys, os, shutil, json, numpy as np, cv2
from PIL import Image
ENV, ST, STAMP, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
SIZES = {'env-flapin.webp': (1362, 594), 'env-dropshadow.png': (1506, 1152)}
for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapin.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'env-dropshadow.png'):
    im = Image.open(os.path.join(ENV, n)); assert im.size == SIZES.get(n, (1290, 936)) and im.mode == 'RGBA', (n, im.size, im.mode)
    shutil.copy(os.path.join(ENV, n), os.path.join(OUT, n))
t = Image.open(ST).convert('RGB'); assert t.size == (1152, 2048), t.size
t.save(os.path.join(OUT, 'bg.jpg'), quality=92, progressive=True)

# ---------- stamp: photographed on green -> cut (green dominance), green spill taken out of the black lacquer and the brass
s = np.asarray(Image.open(STAMP).convert('RGB')); hsv = cv2.cvtColor(s, cv2.COLOR_RGB2HSV).astype(np.float32)
hue, sat, val = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
bgm = ((hue > 105) & (hue < 170) & (val > 105) & (sat > 40)).astype(np.uint8)       # the bright green backdrop (the lacquer is dark, the brass is yellow)
# the backdrop is what is connected to the picture's border; whatever green lies INSIDE the object (reflections) stays
ff = bgm.copy(); hh, ww = ff.shape; mask = np.zeros((hh + 2, ww + 2), np.uint8)
for pt in [(0, 0), (ww - 1, 0), (0, hh - 1), (ww - 1, hh - 1), (ww // 2, 0), (0, hh // 2), (ww - 1, hh // 2), (ww // 2, hh - 1)]:
    if ff[pt[1], pt[0]] == 1: cv2.floodFill(ff, mask, pt, 2)
obj = (ff != 2).astype(np.uint8)
obj = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); obj = cv2.morphologyEx(obj, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
nlab, lab, stats, _ = cv2.connectedComponentsWithStats(obj, 8); big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])); obj = (lab == big).astype(np.uint8)
cnt, _ = cv2.findContours(obj, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); sm = np.zeros_like(obj); cv2.drawContours(sm, cnt, -1, 1, -1)
al = cv2.GaussianBlur(cv2.erode(sm, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.6); al = np.clip((al - 0.5) * 2.2 + 0.5, 0, 1)   # smooth, slightly inside the edge
sf = s.astype(np.float32); r, g, b = sf[..., 0], sf[..., 1], sf[..., 2]
dark = np.clip(1 - (np.maximum(r, b) - 40) / 60, 0, 1)                                  # the lacquer: neutral black (take the green cast out completely)
g2 = np.minimum(g, np.maximum(r, b) * (1 - 0.07 * (1 - dark)) + 2)
rgb = np.dstack([r, g2, b]); gray = rgb.mean(2, keepdims=True); rgb = rgb * (1 - 0.85 * dark[..., None]) + gray * 0.85 * dark[..., None]
im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA'); im = im.crop(im.getbbox())
k = 240 / im.width; im = im.resize((240, round(im.height * k)), Image.LANCZOS)
im.save(os.path.join(OUT, 'stamp.webp'), quality=92, method=6); STAMP_H = im.height

# ---------- a falling drop of molten GOLD wax, 96 x 153
N = 96; yy, xx = np.mgrid[0:int(N * 1.6), 0:N].astype(np.float32); cx, cy, r_ = N / 2, N * 1.6 - N * 0.42, N * 0.36
d = np.hypot(xx - cx, yy - cy) - r_
tail = np.clip(1 - (cy - yy) / (N * 1.05), 0, 1); wdt = r_ * tail ** 1.7
d2 = np.where(yy < cy, np.abs(xx - cx) - wdt, d); al = np.clip(0.5 - np.minimum(d, d2), 0, 1) * (yy > cy - N * 1.05)
hl = np.exp(-(((xx - cx + r_ * 0.35) / (r_ * 0.22)) ** 2 + ((yy - cy + r_ * 0.2) / (r_ * 0.42)) ** 2))
lit = np.clip((cx - xx) / r_ + 0.4, 0, 1)[..., None]
base = np.array([196, 146, 52], np.float32)
col = base[None, None] * 0.55 * (1 - lit) + base[None, None] * 1.22 * lit + 110 * hl[..., None] * np.array([1.0, 0.96, 0.8], np.float32)
Image.fromarray(np.dstack([np.clip(col, 0, 255), cv2.GaussianBlur(al, (0, 0), 0.8) * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'drop.webp'), quality=90, method=6)
M = 192; yy, xx = np.mgrid[0:M, 0:M].astype(np.float32); rr = np.hypot(xx - M / 2, yy - M / 2) / (M / 2)
gl = np.clip(1 - rr, 0, 1) ** 2.4; star = np.exp(-np.abs(yy - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2 + np.exp(-np.abs(xx - M / 2) / 2.2) * np.clip(1 - rr, 0, 1) ** 1.2
a_ = np.clip(gl * 0.9 + star * 0.55, 0, 1)
Image.fromarray(np.dstack([np.full((M, M), 255.0), np.full((M, M), 246.0), np.full((M, M), 222.0), a_ * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'glint.webp'), quality=90, method=6)

def noise(sig, seed, shape):
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), (0, 0), sig); return n / (n.std() + 1e-6)

# ---------- FACE: BLACK cotton card 5 x 7 (480 x 672 units): a deep matte black with a fine tooth, a breath of light from the upper left
W, H = 1500, 2100
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
INK = np.array([22, 21, 25], np.float32)
tooth = 0.05 * noise(1.1, 1, (H, W)) + 0.04 * noise(0.6, 2, (H, W)) + 0.03 * noise(40, 4, (H, W))
paper = INK[None, None] * (1 + tooth)[..., None]
lamp = np.exp(-(((xx - 0.25 * W) * 0.6 + (yy - 0.15 * H) * 0.8) / (0.55 * H)) ** 2)
paper += lamp[..., None] * np.array([13, 12, 14], np.float32)
pim = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))
pim.resize((960, 1344), Image.LANCZOS).save(os.path.join(OUT, 'front-a.jpg'), quality=92, progressive=True)
pim.save(os.path.join(OUT, 'print-a.jpg'), quality=92, subsampling=0)

# ---------- CREST: a gold-foil eight-point star with fine rays, two small stars and deco hairlines (its own layer: flora.webp)
S = 4; FW, FH = 404.0, 168.0
yy, xx = np.mgrid[0:int(FH * S), 0:int(FW * S)].astype(np.float32); X = (xx + .5) / S - FW / 2; Y = (yy + .5) / S - FH / 2
def aa(d): return np.clip(0.5 - d * S, 0, 1)
def star4(x, y, rx, ry, p=0.5): return ((np.abs(x) / rx) ** p + (np.abs(y) / ry) ** p) ** (1 / p) * min(rx, ry) - min(rx, ry)
c, s_ = np.cos(np.pi / 4), np.sin(np.pi / 4)
def star8(x, y, R):
    return np.maximum(aa(star4(x, y, R * 0.80, R, 0.5) * 0.9), aa(star4(x * c + y * s_, -x * s_ + y * c, R * 0.42, R * 0.42, 0.55) * 0.9))
m = star8(X, Y, 62.0)
ang = np.arctan2(Y, X); rad = np.hypot(X, Y)
for k_ in range(24):                                            # fine rays between the points
    a0 = k_ * 2 * np.pi / 24
    if k_ % 3 == 0: continue
    per = np.abs(X * np.sin(a0) - Y * np.cos(a0)); alg = X * np.cos(a0) + Y * np.sin(a0)
    r0, r1 = 30.0, (60.0 if k_ % 2 else 72.0)
    m = np.maximum(m, aa(per - 0.33) * (alg > r0) * (alg < r1) * 0.95)
    m = np.maximum(m, aa(np.hypot(X - np.cos(a0) * (r1 + 3.2), Y - np.sin(a0) * (r1 + 3.2)) - 0.85))
for sx in (-1, 1):
    m = np.maximum(m, star8(X - sx * 112, Y + 2, 15.0))
    m = np.maximum(m, aa(np.abs(Y + 2) - 0.35) * (np.abs(X) > 132) * (np.abs(X) < 190))               # hairline
    m = np.maximum(m, aa(np.abs(X - sx * 194) + np.abs(Y + 2) - 2.6))                                  # diamond end
    m = np.maximum(m, aa(np.hypot(X - sx * 90, Y - 26) - 1.3)); m = np.maximum(m, aa(np.hypot(X - sx * 84, Y + 34) - 1.0))
m = cv2.GaussianBlur(m, (0, 0), 0.5)
sh = m.shape
ph = (xx * 0.62 + yy * 0.78) / (58.0 * S) + 0.5 * noise(30 * S, 11, sh)
sheen = np.clip(0.5 + 0.46 * np.sin(ph * 2.0) + 0.05 * noise(6 * S, 12, sh), 0, 1)[..., None]
gold = (np.array([170, 122, 48], np.float32)[None, None] * (1 - sheen) + np.array([255, 233, 164], np.float32)[None, None] * sheen) * (1 + 0.05 * noise(0.8, 13, sh))[..., None]
lip = np.clip(m - np.roll(np.roll(m, 3, 0), 2, 1), 0, 1)[..., None]                                    # a bright pressed lip on the lamp side
gold = np.clip(gold + lip * 60, 0, 255)
cr = Image.fromarray(np.dstack([gold, m * 255]).astype(np.uint8), 'RGBA').resize((round(FW * 3), round(FH * 3)), Image.LANCZOS)
cr.save(os.path.join(OUT, 'flora.webp'), quality=94, method=6, alpha_quality=96)
FX, FY = (480 - FW) / 2, 44.0
geom = dict(STAMP_H=STAMP_H, flora=dict(x=FX, y=FY, w=FW, h=FH))
json.dump(geom, open(os.path.join(OUT, 'vi-geom.json'), 'w')); print(geom)
full = pim.convert('RGBA'); K = W / 480
full.alpha_composite(cr.resize((round(FW * K), round(FH * K)), Image.LANCZOS), (round(FX * K), round(FY * K)))
full.convert('RGB').save(os.path.join(OUT, '..', 'face-full-check.jpg'), quality=90)
