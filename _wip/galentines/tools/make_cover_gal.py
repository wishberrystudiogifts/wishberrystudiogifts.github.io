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
#   --hand 1       a hand lies across a screen;   --glare 2   stronger glass glare (cover v5)
#   --shadow 1     a stronger contact shadow under the printed cards (picture 7)
#   --card   ...   the blank card's corners in the photograph: top-left, top-right, bottom-right, bottom-left
import sys, cv2, numpy as np
args = sys.argv[1:]; PHOTO, OUT = args[0], args[1]; W = 2700; SCREENS = []; CARDS = []; HAND = False; GLARE = 1.0; RETOUCH = []; SHADOW = 0.0
i = 2
while i < len(args):
    if args[i] == '--w': W = int(args[i + 1])
    elif args[i] == '--hand': HAND = bool(int(args[i + 1]))        # 1 = a hand lies across a screen (sides by best-supported lines; skin is kept out of the screen's mask)
    elif args[i] == '--retouch': RETOUCH.append(tuple(int(v) for v in args[i + 1].split(',')))   # x,y,r in the FINAL picture: a speck there (much lighter or darker than its surroundings) is filled in from around - a retoucher's spot tool
    elif args[i] == '--glare': GLARE = float(args[i + 1])          # 1 = as on 22 Dec; 2 = the cover of 24 Dec
    elif args[i] == '--shadow': SHADOW = float(args[i + 1])        # 24 Dec (picture 7): a contact shadow under the printed card, down-right; 0 = none, 1 = normal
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
    if SHADOW:   # the card's own outline, moved away from the window: a dark contact line and a short soft step, only OUTSIDE the card
        big0 = big.copy(); sh_col = np.array([44, 22, 92], np.float32) / 255
        for sx, sy, sg, amt in ((2.5, 3.5, 2.2, .55), (8, 11, 8, .34)):
            sm = cv2.GaussianBlur(cv2.warpAffine(am, np.float32([[1, 0, sx * K], [0, 1, sy * K]]), (W * S, H * S)), (0, 0), sg * K) * amt * SHADOW
            big = big * (1 - np.clip(sm, 0, .85)[..., None] * (1 - sh_col))
        big = big * (1 - am[..., None]) + big0 * am[..., None]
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
    if HAND or ap is None:
        # 24 Dec 2026 (cover v5): something lies ACROSS the screen - a finger about to tap it - so a corner and part of two sides
        # are hidden and the white area is no longer four-sided. The four sides are then found as the four best-supported straight
        # lines through those points of the white area's outline that lie on its hull (the finger's own outline is inside the
        # hull; the hull's chord across the finger has no outline points on it).
        cp = c0.reshape(-1, 2).astype(np.float32)
        on = np.array([abs(cv2.pointPolygonTest(hull, (float(x), float(y)), True)) < 1.2 for x, y in cp]); pts_ = cp[on]
        rs = np.random.default_rng(5); found = []
        for _ in range(4):
            best = None
            for _ in range(700):
                i1, i2 = rs.integers(0, len(pts_), 2); p, q = pts_[i1], pts_[i2]; L = np.linalg.norm(q - p)
                if L < 40: continue
                n = np.array([-(q - p)[1], (q - p)[0]]) / L; inl = np.abs((pts_ - p) @ n) < 1.4
                if best is None or inl.sum() > best.sum(): best = inl
            vx, vy, x0, y0 = cv2.fitLine(pts_[best], cv2.DIST_L2, 0, 0.01, 0.01).ravel(); p0, d0 = np.array([x0, y0]), np.array([vx, vy])
            found.append((p0, d0, int(best.sum()))); pts_ = pts_[np.abs((pts_ - p0) @ np.array([-d0[1], d0[0]])) > 4.0]
        ang = [np.arctan2(d[1], d[0]) % np.pi for _, d, _ in found]
        k0 = min(range(1, 4), key=lambda j: min(abs(ang[j] - ang[0]), np.pi - abs(ang[j] - ang[0])))      # the side parallel to the first
        A = [found[0], found[k0]]; B = [found[j] for j in range(1, 4) if j != k0]
        ap = np.float32([cross((a[0], a[1]), (b[0], b[1])) for a in A for b in B])
        cor = ap[np.argsort(np.arctan2(ap[:, 1] - ap[:, 1].mean(), ap[:, 0] - ap[:, 0].mean()))]
        print('  sides found on', [f[2] for f in found], 'outline points')
    else:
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
    if HAND: top_j = min(shorts, key=lambda j: mid(j)[1])                  # with a hand across the screen the largest gap in the white is the finger, not the notch: the top is the short side farther from the lens
    a_, b_, c_, d_ = cor[top_j], cor[(top_j + 1) % 4], cor[(top_j + 2) % 4], cor[(top_j + 3) % 4]
    dx, dy = b_ - a_, c_ - b_
    quad = np.float32([a_, b_, c_, d_]) if dx[0] * dy[1] - dx[1] * dy[0] > 0 else np.float32([b_, a_, d_, c_])   # picture coordinates (y down): clockwise from the top-left
    print('screen', seed, 'corners TL TR BR BL', quad.round(1).tolist())
    shot = cv2.imread(path).astype(np.float32)
    sw = warp(shot, quad * K, cv2.BORDER_REPLICATE)                         # the page's own edge colour runs on under the round corners
    near = cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), (W * S, H * S), interpolation=cv2.INTER_NEAREST) > 0
    if HAND:   # 24 Dec: where the screen's edge is soft (a wide step from white to the bezel) the 4-px margin left a ragged light line inside the bezel: a wider, smooth margin, held inside the screen's own four sides (so the phone's bright metal frame stays out)
        # (24 Dec, second look: at 11 px the margin reached bright spots of the phone's frame and of the bezel's reflection - small
        # coloured dots at two corners, a light patch in a third.) Up to 4 px from the white: any light pixel, as before; from 4 to
        # 7 px: only NEUTRAL light pixels - the soft grey step of the screen's own edge, not the bluish reflections on the bezel.
        n4 = cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), (W * S, H * S), interpolation=cv2.INTER_LINEAR) > 127
        n7 = cv2.resize(cv2.dilate(m, np.ones((15, 15), np.uint8)), (W * S, H * S), interpolation=cv2.INTER_LINEAR) > 127
        near = n4 | (n7 & (big.max(axis=2) - big.min(axis=2) < 16))
        qm = np.zeros((H * S, W * S), np.uint8); cv2.fillConvexPoly(qm, np.round(quad * K).astype(np.int32), 255)
        near &= cv2.dilate(qm, np.ones((2 * round(2.5 * K) + 1,) * 2, np.uint8)) > 0
    ma = ((big.min(axis=2) > 150) & near)                                    # down to the half-lit rim pixels: a brighter threshold left a thin white line round the screen
    fmix = None
    if HAND:   # whatever lies across the screen (the finger) = inside the screen's four sides, not white, not black (the notch and the bezel are black).
        # Colour alone does not find it: the finger's lit side is nearly white (a skin-colour test left white patches on it).
        qp = np.zeros((h0, w0), np.uint8); cv2.fillConvexPoly(qp, np.round(quad).astype(np.int32), 255)
        lum = g.max(axis=2)                                               # the brightest channel: skin in shade has little blue, but it is never black
        occ = ((cv2.erode(qp, np.ones((13, 13), np.uint8)) > 0) & (m == 0) & (lum > 90)).astype(np.uint8)
        occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        nl2, lab2, st2, _ = cv2.connectedComponentsWithStats(occ, connectivity=8)
        occ = np.isin(lab2, [j for j in range(1, nl2) if st2[j, cv2.CC_STAT_AREA] > 1500]).astype(np.uint8)
        occ = ((cv2.dilate(occ, np.ones((17, 17), np.uint8)) > 0) & (cv2.erode(m, np.ones((3, 3), np.uint8)) == 0) & (lum > 90)).astype(np.uint8)
        hand = (cv2.resize(cv2.GaussianBlur(occ * 255, (0, 0), 1.0), (W * S, H * S), interpolation=cv2.INTER_LINEAR) > 127).astype(np.uint8)
        # The finger's edge is a soft mix of skin and the white screen. Each pixel of a band round the hand is read as
        # f x skin + (1 - f) x white (skin = the hand's own colour just inside); only its white part is replaced by our screen -
        # so the edge keeps the photograph's own softness (a hard cut bit into the finger; a wide margin left a white outline).
        core = cv2.erode(hand, np.ones((2 * round(3.2 * K) + 1,) * 2, np.uint8))        # 3 px in: on its shaded side the finger's edge is a step 5-6 px wide (with 1 px a light line was left along it)
        band = (cv2.dilate(hand, np.ones((2 * round(3.5 * K) + 1,) * 2, np.uint8)) > 0) & (core == 0) & near
        cf = core.astype(np.float32); sk = cv2.GaussianBlur(big * cf[..., None], (0, 0), 5 * K) / np.maximum(cv2.GaussianBlur(cf, (0, 0), 5 * K), 1e-3)[..., None]
        wht = np.array([250.0, 250.0, 250.0], np.float32); dws = wht - sk
        fmix = np.clip(cv2.GaussianBlur(((wht - big) * dws).sum(axis=2) / np.maximum((dws * dws).sum(axis=2), 1.0), (0, 0), 0.4 * K) * 1.12, 0, 1)
        fmix = np.where(core > 0, 1.0, np.where(band, fmix, 0.0)).astype(np.float32)
        ma = (ma | band) & (core == 0); hband = band
    ma = ma.astype(np.float32)
    ma = cv2.morphologyEx(ma, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    ma = cv2.dilate(ma, np.ones((2 * round(1.5 * K) + 1,) * 2, np.uint8)); ma = cv2.GaussianBlur(ma, (0, 0), 0.6 * K)
    if HAND: ma = ma * (1 - cv2.GaussianBlur(((hand > 0) & ~hband).astype(np.float32), (0, 0), 0.3 * K))   # the mask's soft margin must not run over the hand where it lies beyond the screen's edge (two light dashes were left there)
    # glass: the window (upper left) lies across the screen as a soft diagonal band of light; the room lifts the blacks a touch
    ax = (quad[1] - quad[0]) * K; ay = (quad[3] - quad[0]) * K; o = quad[0] * K
    u = ((xx - o[0]) * ax[0] + (yy - o[1]) * ax[1]) / (ax @ ax); v = ((xx - o[0]) * ay[0] + (yy - o[1]) * ay[1]) / (ay @ ay)
    # 24 Dec (fresh eye 2/2: "no glass glare on the screens, and they are sharper than the phones' bodies"): GLARE x the given
    # strength - the window's band is brighter and has a soft second one beside it, the far corner falls off a little, the
    # screen is softened like the photograph round it
    band = np.exp(-(((u * 0.9 + v * 1.25) - 0.42) / 0.20) ** 2) * 13 + np.clip(1 - (u + v) * 0.9, 0, 1) ** 2 * 9
    band = band * GLARE + (GLARE - 1) * np.exp(-(((u * 0.9 + v * 1.25) - 0.78) / 0.07) ** 2) * 16
    fall = 1 - (GLARE - 1) * 0.07 * np.clip((u + v) / 2, 0, 1) ** 1.5
    sw = (sw * 0.945 + 9) * fall[..., None] + band[..., None] * np.array([1.0, 0.98, 0.96], np.float32)
    sw = cv2.GaussianBlur(sw, (0, 0), (0.4 + 0.22 * (GLARE - 1)) * K)
    a = ma[..., None]; comp = big * (1 - a) + sw * a
    if fmix is not None:
        bandf = cv2.GaussianBlur(((fmix > 0) & (fmix < 1)).astype(np.float32), (0, 0), 0.3 * K)[..., None] * (fmix > 0)[..., None]
        mixed = np.clip(big + (1 - fmix)[..., None] * (sw - wht), 0, 255)
        comp = np.where(fmix[..., None] >= 1, big, comp * (1 - bandf) + mixed * bandf)
    if fmix is not None:   # a few pixels of the blank white screen can be left where the finger meets the bezel: they are filled in from around
        x0_, y0_, x1_, y1_ = [int(v) for v in (max(0, (quad[:, 0].min() - 12) * K), max(0, (quad[:, 1].min() - 12) * K), min(W * S, (quad[:, 0].max() + 12) * K), min(H * S, (quad[:, 1].max() + 12) * K))]
        reg = np.clip(comp[y0_:y1_, x0_:x1_], 0, 255).astype(np.uint8); orig = big[y0_:y1_, x0_:x1_]
        qd = cv2.dilate(qm[y0_:y1_, x0_:x1_], np.ones((2 * round(6 * K) + 1,) * 2, np.uint8)) > 0
        left = ((orig.min(axis=2) > 205) & (orig.max(axis=2) - orig.min(axis=2) < 26) & (ma[y0_:y1_, x0_:x1_] < 0.35) & (fmix[y0_:y1_, x0_:x1_] == 0) & qd).astype(np.uint8)   # still white, and not replaced
        left = cv2.dilate(left, np.ones((5, 5), np.uint8))
        assert left.sum() < 60000 * S * S, 'too much left over (%d px) - the masks are wrong' % left.sum()
        if left.any(): comp[y0_:y1_, x0_:x1_] = cv2.inpaint(reg, left, 5, cv2.INPAINT_TELEA).astype(np.float32); print('  filled in', int(left.sum()), 'left-over pixels')
    if fmix is not None:   # the skin itself stays the photograph's wherever the finger crosses the screen's edge (two light dashes lay on it along that edge)
        qb = np.zeros((H * S, W * S), np.uint8); cv2.fillConvexPoly(qb, np.round(quad * K).astype(np.int32), 255)
        ker = np.ones((2 * round(5 * K) + 1,) * 2, np.uint8)
        keep = ((cv2.dilate(qb, ker) > 0) & (cv2.erode(qb, ker) == 0) & (cv2.erode(hand, np.ones((2 * round(1.6 * K) + 1,) * 2, np.uint8)) > 0)).astype(np.float32)
        keep = cv2.GaussianBlur(keep, (0, 0), 0.35 * K)[..., None]; comp = comp * (1 - keep) + big * keep
    big = comp

# ---------- down to the final size, fine grain over all of it ----------
out = cv2.resize(np.clip(big, 0, 255), (W, H), interpolation=cv2.INTER_AREA)
for (rx, ry, rr) in RETOUCH:
    x0_, y0_, x1_, y1_ = max(0, rx - 3 * rr), max(0, ry - 3 * rr), min(W, rx + 3 * rr), min(H, ry + 3 * rr)
    reg = out[y0_:y1_, x0_:x1_].astype(np.uint8); lum_ = reg.astype(np.float32).mean(axis=2)
    med = cv2.medianBlur(reg, 2 * rr + 1).astype(np.float32).mean(axis=2)
    yy_, xx_ = np.mgrid[y0_:y1_, x0_:x1_]; inr = (xx_ - rx) ** 2 + (yy_ - ry) ** 2 <= rr * rr
    sp = (((lum_ - med > 14) | (med - lum_ > 26)) & inr).astype(np.uint8); sp = cv2.dilate(sp, np.ones((3, 3), np.uint8))
    if sp.any(): out[y0_:y1_, x0_:x1_] = cv2.inpaint(reg, sp, 3, cv2.INPAINT_TELEA); print('  retouched', int(sp.sum()), 'px at', (rx, ry))
rng = np.random.default_rng(22); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6) * 2.6
out = np.clip(out + n[..., None], 0, 255).astype(np.uint8)
cv2.imwrite(OUT, out, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
print('ok', OUT, out.shape)
