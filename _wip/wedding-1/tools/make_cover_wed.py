#!/usr/bin/env python3
# Cover of the listing as a PHOTOGRAPHED mockup: our page is projected onto the blank white screen of a photographed phone
# (the photo is ours: HF Z-Image, _wip/wedding-1/src/T-naslovna-foto-*.webp) and takes the photo's light, softness and grain.
# usage: make_cover_wed.py PHOTO SCREEN.png OUT.jpg [crop x0,y0,x1,y1 of the photo]     -> OUT.jpg 2700 x 2025, plus -190.jpg and -sq190.jpg
import sys, numpy as np, cv2
from PIL import Image
photo, screen, out = sys.argv[1:4]
ph = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB).astype(np.float32)
H, W = ph.shape[:2]
g = ph.min(2); white = (g > 236).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = (lab == k).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
# the four straight sides of the screen (the corners are round, the island cuts in): fit lines to the middle parts of each side
ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
def side(vertical, first):
    pts = []
    if vertical:
        for y in range(int(y0 + .2 * (y1 - y0)), int(y1 - .2 * (y1 - y0)), 4):
            r = np.nonzero(m[y])[0]; pts.append((r[0] if first else r[-1], y))
    else:
        lo, hi = (.13, .87) if first else (.25, .75)      # the top: also beside a wide camera notch
        for x in range(int(x0 + lo * (x1 - x0)), int(x0 + hi * (x1 - x0)), 4):
            c = np.nonzero(m[:, x])[0]
            if not first or True: pts.append((x, c[0] if first else c[-1]))
    pts = np.asarray(pts, np.float32)
    if not vertical and first:                       # the island: keep only the points on the true top edge
        P = pts; best = None                          # the line through the HIGHEST run of points (a notch or island only ever cuts downwards)
        for i in range(0, len(P), 2):
            for j in range(i + 4, len(P), 2):
                k = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
                if abs(k) > .3: continue
                r = P[:, 1] - (P[i, 1] + k * (P[:, 0] - P[i, 0])); n = (np.abs(r) < 1.6).sum() - 3 * (r < -2.5).sum()
                if best is None or n > best[0]: best = (n, np.abs(r) < 1.6)
        pts = P[best[1]]
    vx, vy, px, py = cv2.fitLine(pts, cv2.DIST_HUBER, 0, .01, .01).ravel(); return np.array([px, py]), np.array([vx, vy])
def meet(a, b):
    (p, d), (q, e) = a, b; A = np.array([d, -e]).T; t = np.linalg.solve(A, q - p); return p + d * t[0]
L, R, T, B = side(True, True), side(True, False), side(False, True), side(False, False)
quad = np.float32([meet(L, T), meet(R, T), meet(R, B), meet(L, B)]); quad = quad.mean(0) + (quad - quad.mean(0)) * 1.012
sc = cv2.cvtColor(cv2.imread(screen), cv2.COLOR_BGR2RGB).astype(np.float32); sh, sw = sc.shape[:2]
K = 3                                                 # work at 3x so the screen stays sharp in the big picture
big = cv2.resize(ph, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), quad * K)
warp = cv2.warpPerspective(sc, Mx, (W * K, H * K), flags=cv2.INTER_AREA)
md = cv2.dilate(m, np.ones((5, 5), np.uint8))                       # the grey-white rim of the blank screen belongs to the screen
# 28 Dec 2026 (fresh eye: "jagged stair-steps along the top bezel, the round corners and the camera cutout"): the edge is cut at 3x from a
# smoothed mask, not at 1x and blown up — a threshold of the enlarged, blurred mask follows the curve instead of the photo's pixels
mk = cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(md.astype(np.float32), (0, 0), 1.6), (W * K, H * K), interpolation=cv2.INTER_CUBIC), (0, 0), K * .9)
mk = cv2.GaussianBlur(np.clip((mk - .5) * 9 + .5, 0, 1), (0, 0), K * .45)[..., None]
lum = cv2.resize(cv2.GaussianBlur(g, (0, 0), 25), (W * K, H * K))[..., None] / 255.     # the photo's own light on the glass
yy = np.linspace(0, 1, H * K, dtype=np.float32)[:, None, None]
warp = cv2.GaussianBlur(warp, (0, 0), K * .42)        # a screen in a photograph is never sharper than the phone around it
xx = np.linspace(0, 1, W * K, dtype=np.float32)[None, :, None]
scr = warp * (.88 + .12 * lum) * np.array([1.0, .985, .96], np.float32) + 7
scr = scr + np.clip((xx - .30) * 2.2, 0, 1) * np.array([7, 4, 0], np.float32)       # the candles stand to the right: a little of their warmth on the glass
glare = np.clip(1 - np.abs((np.linspace(0, 1, W * K, dtype=np.float32)[None, :, None] * .6 + yy * .8) - .52) / .13, 0, 1) * 13    # one soft band of sky on the glass
scr = scr + glare
res = big * (1 - mk) + scr * mk
res = cv2.GaussianBlur(res, (0, 0), .7)
res += np.random.default_rng(3).normal(0, 1.6, res.shape[:2])[..., None]
if len(sys.argv) > 4: a, b, c, d = [int(float(v) * K) for v in sys.argv[4].split(',')]; res = res[b:d, a:c]
im = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).resize((2700, 2025), Image.LANCZOS); im.save(out, quality=92)
im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
s = im.crop(((2700 - 2025) // 2, 0, (2700 - 2025) // 2 + 2025, 2025)); s.resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88)
print('quad', quad.round(1).tolist())
