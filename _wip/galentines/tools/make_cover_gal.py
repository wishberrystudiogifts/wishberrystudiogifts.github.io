#!/usr/bin/env python3
# Galentine's "Love Is in the Air" (22 Dec 2026): pictures built as a PHOTOGRAPHED MOCK-UP - the cover (etsy-listing-1, NO text)
# and any other picture that shows our card or our page lying on the table.
# Why: the Surprise 40th cover was built from flat objects with CSS shadows and scored 7 / 6 / 7 with the fresh eye ("reads as
# pasted"). Here Z-Image-Turbo makes ONE photograph of the same table as the page's scene - pink gingham, heart balloons, rose,
# macarons, ranunculus - with BLANK white things in it (phones with white screens, a blank white card); our guest page and our
# card face are projected onto the blanks and take the photograph's own light, softness and grain.
#   screen : the guest's screen (1170 x 2532) -> the screen's four corners (lines fitted to the straight parts of the white
#            screen's outline, on its hull - the notch would pull the top line down); shown only where the photograph's screen is
#            white (found on the enlarged photograph, a little wider than the white, so no white rim is left), so the notch and
#            the round corners stay. A screen gives light, so it is not multiplied: the photograph's softness, a faint sheen of
#            the window across the glass, a touch of the room's light instead.
#   card   : the face (1500 x 2100, sample words exactly as the page sets them) -> the card's four corners; multiplied by the
#            photograph's shading of the blank card (light fall-off, paper grain, shadows that cross it).
# Everything is done at 2x the final size and brought down (no jagged edges), then fine grain over the whole picture.
# usage: make_cover_gal.py PHOTO OUT.jpg [--w 2700] [--screen X,Y=SHOT.png]... [--card x1,y1,x2,y2,x3,y3,x4,y4=FACE.png]
#   --screen X,Y   a point INSIDE that phone's white screen in the photograph (photograph pixels)
#   --card   ...   the blank card's corners in the photograph: top-left, top-right, bottom-right, bottom-left
import sys, cv2, numpy as np
args = sys.argv[1:]; PHOTO, OUT = args[0], args[1]; W = 2700; SCREENS = []; CARDS = []
i = 2
while i < len(args):
    if args[i] == '--w': W = int(args[i + 1])
    elif args[i] == '--screen': a, b = args[i + 1].split('='); SCREENS.append((tuple(int(v) for v in a.split(',')), b))
    elif args[i] == '--card': a, b = args[i + 1].split('='); CARDS.append((np.float32([float(v) for v in a.split(',')]).reshape(4, 2), b))
    i += 2

ph = cv2.imread(PHOTO).astype(np.float32)
h0, w0 = ph.shape[:2]; H = round(W * h0 / w0); k = W / w0; S = 2            # work at S x the final size
big = cv2.resize(ph, (W * S, H * S), interpolation=cv2.INTER_LANCZOS4)
K = k * S
yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)

def warp(src, quad, border=cv2.BORDER_CONSTANT):
    hh, ww = src.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), np.float32(quad))
    return cv2.warpPerspective(src, M, (W * S, H * S), flags=cv2.INTER_AREA, borderMode=border, borderValue=0)

# ---------- cards ----------
for quad0, path in CARDS:
    face = cv2.imread(path).astype(np.float32); quad = quad0 * K
    fw = warp(face, quad); am = warp(np.full(face.shape[:2], 255, np.float32), quad) / 255.0
    inner = cv2.GaussianBlur(cv2.erode(am, np.ones((2 * round(0.5 * K) + 1,) * 2, np.uint8)), (0, 0), 0.7 * K)   # right to the paper's edge (a kept white rim read as a cut-out's outline)
    core = cv2.erode(am, np.ones((2 * round(8 * K) + 1,) * 2, np.uint8)) > 0.5
    ref = np.array([np.percentile(big[..., c][core], 97) for c in range(3)], np.float32)
    shade = np.clip(big / ref, 0.0, 1.06)
    shade = cv2.GaussianBlur(shade, (0, 0), 1.1 * K) * 0.85 + shade * 0.15       # keep a little of the paper's own grain
    card = cv2.GaussianBlur(fw * shade, (0, 0), 0.45 * K)                       # the photograph is a little soft; print as sharp as a vector would give it away
    a = inner[..., None]; big = big * (1 - a) + card * a

# ---------- phone screens ----------
g = cv2.GaussianBlur(ph.astype(np.uint8), (0, 0), 1.2)
def cross(l1, l2):
    (p1, d1), (p2, d2) = l1, l2; s = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1); return p1 + s[0] * d1
for seed, path in SCREENS:
    # the white screen = the bright, connected area round the given point (a flood fill with a fixed tolerance stopped half-way
    # on a screen that is a touch pinker toward the window)
    bright = cv2.morphologyEx((g.min(axis=2) > 232).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    nl, lab = cv2.connectedComponents(bright, connectivity=4)
    assert lab[seed[1], seed[0]] > 0, 'the point %s is not on a white screen' % (seed,)
    m = cv2.morphologyEx((lab == lab[seed[1], seed[0]]).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c0 = max(cs, key=cv2.contourArea)
    hull = cv2.convexHull(c0).reshape(-1, 2).astype(np.float32)
    c = np.concatenate([np.linspace(hull[j], hull[(j + 1) % len(hull)], max(2, int(np.linalg.norm(hull[(j + 1) % len(hull)] - hull[j]))), endpoint=False) for j in range(len(hull))]).astype(np.float32)
    hp = hull.astype(np.int32).reshape(-1, 1, 2); ap = None
    for eps in (0.02, 0.03, 0.04, 0.015):
        t = cv2.approxPolyDP(hp, eps * cv2.arcLength(hp, True), True).reshape(-1, 2).astype(np.float32)
        if len(t) == 4: ap = t; break
    assert ap is not None, 'the screen at %s is not a four-sided shape' % (seed,)
    ap = ap[np.argsort(np.arctan2(ap[:, 1] - ap[:, 1].mean(), ap[:, 0] - ap[:, 0].mean()))]
    lines = []
    for j in range(4):                                                      # a line through the straight middle of each side
        p, q = ap[j], ap[(j + 1) % 4]; d = q - p; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]])
        t = (c - p) @ d; e = np.abs((c - p) @ n); pts = c[(t > 0.3 * L) & (t < 0.7 * L) & (e < 16)]
        vx, vy, x0, y0 = cv2.fitLine(pts, cv2.DIST_L2, 0, 0.01, 0.01).ravel(); lines.append((np.array([x0, y0]), np.array([vx, vy])))
    cor = np.float32([cross(lines[j - 1], lines[j]) for j in range(4)])     # in order round the screen
    # the top is the short side with the NOTCH: the hull is larger than the white area there
    hm = np.zeros((h0, w0), np.uint8); cv2.fillConvexPoly(hm, hull.astype(np.int32), 255); gap = (hm > 0) & (m == 0)
    def mid(j): return (cor[j] + cor[(j + 1) % 4]) / 2
    shorts = [s[1] for s in sorted((np.linalg.norm(cor[(j + 1) % 4] - cor[j]), j) for j in range(4))[:2]]
    gy, gx = np.nonzero(gap); gp = np.stack([gx, gy], 1).astype(np.float32)
    top_j = min(shorts, key=lambda j: np.median(np.linalg.norm(gp - mid(j), axis=1)) if len(gp) else mid(j)[1])
    a_, b_, c_, d_ = cor[top_j], cor[(top_j + 1) % 4], cor[(top_j + 2) % 4], cor[(top_j + 3) % 4]
    dx, dy = b_ - a_, c_ - b_
    quad = np.float32([a_, b_, c_, d_]) if dx[0] * dy[1] - dx[1] * dy[0] > 0 else np.float32([b_, a_, d_, c_])   # picture coordinates (y down): clockwise from the top-left
    print('screen', seed, 'corners TL TR BR BL', quad.round(1).tolist())
    shot = cv2.imread(path).astype(np.float32)
    sw = warp(shot, quad * K, cv2.BORDER_REPLICATE)                         # the page's own edge colour runs on under the round corners
    near = cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), (W * S, H * S), interpolation=cv2.INTER_NEAREST) > 0
    ma = ((big.min(axis=2) > 150) & near).astype(np.float32)                # down to the half-lit rim pixels: a brighter threshold left a thin white line round the screen
    ma = cv2.morphologyEx(ma, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    ma = cv2.dilate(ma, np.ones((2 * round(1.5 * K) + 1,) * 2, np.uint8)); ma = cv2.GaussianBlur(ma, (0, 0), 0.6 * K)
    # glass: the window (upper left) lies across the screen as a soft diagonal band of light; the room lifts the blacks a touch
    ax = (quad[1] - quad[0]) * K; ay = (quad[3] - quad[0]) * K; o = quad[0] * K
    u = ((xx - o[0]) * ax[0] + (yy - o[1]) * ax[1]) / (ax @ ax); v = ((xx - o[0]) * ay[0] + (yy - o[1]) * ay[1]) / (ay @ ay)
    band = np.exp(-(((u * 0.9 + v * 1.25) - 0.42) / 0.20) ** 2) * 13 + np.clip(1 - (u + v) * 0.9, 0, 1) ** 2 * 9
    sw = sw * 0.945 + 9 + band[..., None] * np.array([1.0, 0.98, 0.96], np.float32)
    sw = cv2.GaussianBlur(sw, (0, 0), 0.4 * K)
    a = ma[..., None]; big = big * (1 - a) + sw * a

# ---------- down to the final size, fine grain over all of it ----------
out = cv2.resize(np.clip(big, 0, 255), (W, H), interpolation=cv2.INTER_AREA)
rng = np.random.default_rng(22); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6) * 2.6
out = np.clip(out + n[..., None], 0, 255).astype(np.uint8)
cv2.imwrite(OUT, out, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
print('ok', OUT, out.shape)
