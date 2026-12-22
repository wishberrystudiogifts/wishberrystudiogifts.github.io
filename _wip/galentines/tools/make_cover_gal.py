#!/usr/bin/env python3
# Galentine's "Love Is in the Air" (22 Dec 2026): the COVER picture (etsy-listing-1), NO text.
# A photographed mock-up instead of pasted layers (the Surprise 40th cover, built from flat objects with CSS shadows, scored
# 7/6/7 with the fresh eye - "reads as pasted"): Z-Image-Turbo made ONE photograph of the same table as the page's scene - pink
# gingham, heart balloons, rose, macarons, ranunculus - with a BLANK white 5x7 card on a cherry envelope and a phone with a BLANK
# white screen. Our card face and our guest page are projected onto those two blanks and take the photograph's own light:
#   card  : face (1500 x 2100, with the sample words exactly as the page sets them) -> the card's four corners (homography);
#           multiplied by the photograph's shading of the blank card (soft light fall-off, paper grain, the shadow of the glass),
#           the photograph's own paper edge is kept (the projection stops ~1.5 px inside)
#   phone : the guest's screen (1170 x 2532) -> the screen's four corners (lines fitted to the straight parts of the white
#           screen's outline); only where the photograph's screen is white (so the notch and the round corners stay); a screen
#           gives light, so it is not multiplied - a faint glass sheen and the photograph's own softness instead
# Everything is done at 2x the final size and brought down (no jagged edges), then fine grain over the whole picture.
# usage: make_cover_gal.py PHOTO FACE.png PHONE.png OUT.jpg [W=2700]
import sys, cv2, numpy as np
PHOTO, FACE, PHONE, OUT = sys.argv[1:5]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 2700
CARD = np.float32([[289, 468], [806, 387], [1018, 1016], [429, 1132]])   # TL, TR, BR, BL of the blank card in the photograph (read on a x5 grid)
SCREEN_SEED = (1180, 700)

ph = cv2.imread(PHOTO).astype(np.float32)
h0, w0 = ph.shape[:2]; H = round(W * h0 / w0); k = W / w0; S = 2            # work at S x the final size
big = cv2.resize(ph, (W * S, H * S), interpolation=cv2.INTER_LANCZOS4)
K = k * S

def warp(src, quad, size, border=cv2.BORDER_CONSTANT):
    hh, ww = src.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), np.float32(quad))
    return cv2.warpPerspective(src, M, size, flags=cv2.INTER_AREA if max(ww, hh) > 2 * max(size) else cv2.INTER_CUBIC, borderMode=border, borderValue=0)

# ---------- the card ----------
face = cv2.imread(FACE).astype(np.float32)
quad = CARD * K
one = np.full(face.shape[:2], 255, np.float32)
fw = warp(face, quad, (W * S, H * S)); am = warp(one, quad, (W * S, H * S)) / 255.0
inner = cv2.erode(am, np.ones((2 * round(1.6 * K) + 1,) * 2, np.uint8))    # stop inside the photograph's own paper edge
inner = cv2.GaussianBlur(inner, (0, 0), 0.8 * K)
# the blank card's shading: its colour relative to its own brightest clean paper (per channel, so the light's warmth stays)
core = cv2.erode(am, np.ones((2 * round(8 * K) + 1,) * 2, np.uint8)) > 0.5
ref = np.array([np.percentile(big[..., c][core], 97) for c in range(3)], np.float32)
shade = np.clip(big / ref, 0.0, 1.06)
shade = cv2.GaussianBlur(shade, (0, 0), 1.1 * K) * 0.85 + shade * 0.15       # keep a little of the paper's own grain
card = fw * shade
card = cv2.GaussianBlur(card, (0, 0), 0.45 * K)                             # the photograph is a little soft; print as sharp as a vector would give it away
a = inner[..., None]
big = big * (1 - a) + card * a

# ---------- the phone's screen ----------
g = cv2.GaussianBlur(ph.astype(np.uint8), (0, 0), 1.2)
mask = np.zeros((h0 + 2, w0 + 2), np.uint8)
cv2.floodFill(g.copy(), mask, SCREEN_SEED, 0, (6,) * 3, (6,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
m = cv2.morphologyEx(mask[1:-1, 1:-1], cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
hull = cv2.convexHull(c.astype(np.int32)).reshape(-1, 2).astype(np.float32)
# the outline for the line fit is the HULL, walked densely: the notch dips into the top side and would pull its line down
c = np.concatenate([np.linspace(hull[i], hull[(i + 1) % len(hull)], max(2, int(np.linalg.norm(hull[(i + 1) % len(hull)] - hull[i]))), endpoint=False) for i in range(len(hull))]).astype(np.float32)
hull = hull.astype(np.int32).reshape(-1, 1, 2); ap = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True).reshape(-1, 2).astype(np.float32)
assert len(ap) == 4, ap
ap = ap[np.argsort(np.arctan2(ap[:, 1] - ap[:, 1].mean(), ap[:, 0] - ap[:, 0].mean()))]   # around the centre
lines = []
for i in range(4):                                                         # a line through the straight middle of each side
    p, q = ap[i], ap[(i + 1) % 4]; d = q - p; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]])
    t = (c - p) @ d; e = np.abs((c - p) @ n)
    pts = c[(t > 0.3 * L) & (t < 0.7 * L) & (e < 16)]
    vx, vy, x0, y0 = cv2.fitLine(pts, cv2.DIST_L2, 0, 0.01, 0.01).ravel(); lines.append((np.array([x0, y0]), np.array([vx, vy])))
def cross(l1, l2):
    (p1, d1), (p2, d2) = l1, l2; A = np.array([d1, -d2]).T; s = np.linalg.solve(A, p2 - p1); return p1 + s[0] * d1
cor = np.float32([cross(lines[i - 1], lines[i]) for i in range(4)])
# name the corners: the top side is the SHORT one that is higher up
order = np.argsort(cor[:, 1]); top = cor[order[:2]]; bot = cor[order[2:]]
TL, TR = top[np.argsort(top[:, 0])]; BL, BR = bot[np.argsort(bot[:, 0])]
scr_quad = np.float32([TL, TR, BR, BL])
print('screen corners', scr_quad.round(1).tolist())
shot = cv2.imread(PHONE).astype(np.float32)
sw = warp(shot, scr_quad * K, (W * S, H * S), cv2.BORDER_REPLICATE)        # the page's own edge colour runs on under the round corners
# where the photograph's screen is white - found on the ENLARGED photograph (a small mask blown up gave a dotted white rim),
# only near the small mask, then a little wider than the white so no white rim is left against the black bezel
near = cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), (W * S, H * S), interpolation=cv2.INTER_NEAREST) > 0
ma = ((big.min(axis=2) > 228) & near).astype(np.float32)
ma = cv2.morphologyEx(ma, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
ma = cv2.dilate(ma, np.ones((2 * round(1.1 * K) + 1,) * 2, np.uint8)); ma = cv2.GaussianBlur(ma, (0, 0), 0.6 * K)
yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
u = ((xx - scr_quad[0][0] * K) * 0.6 + (yy - scr_quad[0][1] * K) * 0.8) / (600 * K)          # a faint sheen from the window (upper left)
sheen = np.clip(1 - u, 0, 1) ** 3 * 16
sw = sw * 0.955 + 7 + sheen[..., None]
sw = cv2.GaussianBlur(sw, (0, 0), 0.4 * K)
a = ma[..., None]
big = big * (1 - a) + sw * a

# ---------- down to the final size, fine grain over all of it ----------
out = cv2.resize(np.clip(big, 0, 255), (W, H), interpolation=cv2.INTER_AREA)
rng = np.random.default_rng(22); n = rng.normal(0, 1, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), 0.6) * 2.6
out = np.clip(out + n[..., None], 0, 255).astype(np.uint8)
cv2.imwrite(OUT, out, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
print('ok', OUT, out.shape)
