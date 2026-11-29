# Friendsmas invitation "Delivered" (29 Nov 2026) - scene and pizza box.
#   python3 build-scene-delivered.py <gen dir> <assets out dir> [slice.png]
# The upright picture (Z-Image-Turbo, seed 20261203) shows a pizza box lying OPEN on a white coffee table: one tray
# above (y 500..1090), one below (y 1140..1790). Here the upper tray is the BASE (the envelope lies in it) and the
# lower tray is the LID: it is cut out as a layer, the table under it is repaired, and a plain outer face with our
# one-colour print is made for the closed state. The page turns the lid about the base's lower edge (the hinge).
# Wide picture (seed 20261204, a table without a box): the same base is pasted in at 0.62 with its own shadow.
# Everything is computed from our own two pictures; nothing is taken from another product.
import sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GEN, OUT = sys.argv[1], sys.argv[2]
SLICE = sys.argv[3] if len(sys.argv) > 3 else None
rng = np.random.default_rng(1129)

src = cv2.imread(GEN + '/scene-box-20261203.webp').astype(np.float32)
H, W = src.shape[:2]
hsv = cv2.cvtColor(src.astype(np.uint8), cv2.COLOR_BGR2HSV)
card = ((hsv[..., 0] > 6) & (hsv[..., 0] < 26) & (hsv[..., 1] > 62) & (hsv[..., 2] > 60)).astype(np.uint8) * 255

def tray_mask(roi, quad):
    x0, y0, x1, y1 = roi
    m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = card[y0:y1, x0:x1]
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.array(quad, np.int32)], 255)      # keeps the warm shadow at the right out of the mask
    m = cv2.bitwise_and(m, q)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea); mm = np.zeros((H, W), np.uint8); cv2.drawContours(mm, [c], -1, 255, -1)
    return mm

# outlines read off the picture (a little generous; the colour mask does the fine edge)
BASE_Q = [(252, 496), (862, 496), (878, 1098), (228, 1098)]
LID_Q = [(230, 1136), (869, 1136), (889, 1776), (210, 1776)]
mb = tray_mask((215, 485, 895, 1120), BASE_Q)
ml = tray_mask((195, 1125, 905, 1805), LID_Q)

def repair(img, mask, grow=46, extra=None):
    """the table without the tray: the tray and its shadow are replaced by a smooth surface fitted to the bare
    table around them (a plain laminate top: a second-order surface per channel), plus the table's own grain"""
    big = cv2.dilate(mask, np.ones((grow, grow), np.uint8))
    far = cv2.dilate(mask, np.ones((30, 30), np.uint8))
    Mt = np.float32([[1, 0, 62], [0, 1, 50]])                                         # the shadow lies to the lower right: reach further there
    big = cv2.bitwise_or(big, cv2.dilate(cv2.warpAffine(far, Mt, (W, H)), np.ones((40, 40), np.uint8)))
    big[1844:, :] = 0                                                                 # never past the table's lower edge (the floor is not table)
    if extra is not None: big = cv2.bitwise_or(big, extra)                            # the sock and the playing card go too
    if extra is None: big[1150:1580, 931:] = 0                                                          # the playing card and the sock stay as they are
    hs0 = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    if extra is None and big[1500, 900]:                                                                # (lid only) the sliver of its shadow left beside the sock
        strip = np.zeros_like(big); strip[1150:1200, 925:940] = 255; strip[1362:1580, 925:962] = 255
        big = cv2.bitwise_or(big, cv2.bitwise_and(strip, ((hs0[..., 1] < 70) * 255).astype(np.uint8)))
    # a membrane stretched over the hole (Laplace equation at quarter size): it meets the table exactly at the rim;
    # coloured things at the rim (sock, card, caps) are not used as boundary values
    q = 4; hh, ww = H // q, W // q
    sm = cv2.resize(img, (ww, hh), interpolation=cv2.INTER_AREA)
    hole = cv2.resize(big, (ww, hh), interpolation=cv2.INTER_NEAREST) > 0
    hs = cv2.cvtColor(np.clip(sm, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    tbl = (hs[..., 1] < 36) & (hs[..., 2] > 150) & ~hole
    idx = -np.ones((hh, ww), np.int64); ys, xs = np.nonzero(hole); idx[ys, xs] = np.arange(len(ys))
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    rows, cols, vals = [], [], []; rhs = np.zeros((len(ys), 3), np.float64); diag = np.zeros(len(ys))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < hh) & (nx >= 0) & (nx < ww)
        nyc, nxc = np.clip(ny, 0, hh - 1), np.clip(nx, 0, ww - 1)
        inh = ok & hole[nyc, nxc]; kn = ok & tbl[nyc, nxc]
        diag += inh + kn
        rows.append(np.nonzero(inh)[0]); cols.append(idx[nyc[inh], nxc[inh]]); vals.append(-np.ones(inh.sum()))
        rhs[kn] += sm[nyc[kn], nxc[kn]]
    diag = np.maximum(diag, 1e-6)
    Amat = sp.csr_matrix((np.concatenate(vals + [diag]), (np.concatenate(rows + [np.arange(len(ys))]), np.concatenate(cols + [np.arange(len(ys))]))), shape=(len(ys), len(ys)))
    lu = spl.splu(Amat.tocsc())
    fs = sm.copy()
    for c in range(3): fs[ys, xs, c] = lu.solve(rhs[:, c])
    fill = cv2.resize(fs, (W, H), interpolation=cv2.INTER_CUBIC)
    grain = img - cv2.GaussianBlur(img, (0, 0), 2.0)                                  # the table's own grain, taken from a clear patch
    patch = grain[1820:1850, 300:800]
    tile = np.tile(patch, (H // patch.shape[0] + 1, W // patch.shape[1] + 1, 1))[:H, :W]
    a = cv2.GaussianBlur(cv2.erode(big, np.ones((9, 9), np.uint8)), (0, 0), 3).astype(np.float32)[..., None] / 255
    return img * (1 - a) + (fill + tile) * a

# the photographer's feet at the lower edge go: tall phones see a little of the floor below the table
for (fx0_, fx1_) in ((222, 414), (700, 894)):          # each foot: every row is bridged from the floor on its left to the floor on its right
    for y in range(1862, H):
        l = src[y, fx0_ - 14:fx0_].mean(0); r_ = src[y, fx1_:fx1_ + 14].mean(0); t = np.linspace(0, 1, fx1_ - fx0_)[:, None]
        src[y, fx0_:fx1_] = l * (1 - t) + r_ * t
src[1858:] = cv2.GaussianBlur(src, (0, 0), 3)[1858:]
sock = np.zeros((H, W), np.uint8); sock[1176:1600, 918:1122] = 255
hs_ = cv2.cvtColor(np.clip(src, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
table_no_lid = repair(src, ml, extra=sock)
src_nosock = repair(src, np.zeros((H, W), np.uint8), grow=1, extra=sock)
table_bare = repair(table_no_lid, mb)

def shadow_of(mask, img, bare):
    """what the tray darkens on the table, as black with alpha (outside the tray only)"""
    lum = img.mean(2); lb = bare.mean(2)
    sh = np.clip((lb - lum) / np.maximum(lb, 1), 0, 1)
    near = cv2.GaussianBlur(cv2.dilate(mask, np.ones((90, 90), np.uint8)), (0, 0), 22).astype(np.float32) / 255    # fades out, never ends on a line
    sh = sh * near * (cv2.erode(mask, np.ones((5, 5), np.uint8)) == 0)
    sh = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), 3)
    return np.clip(sh * 1.05 - 0.012, 0, 0.8)

def cut(img, mask, box, feather=1.2):
    x, y, w, h = box
    a = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (0, 0), feather)
    rgba = np.dstack([img[y:y + h, x:x + w], a[y:y + h, x:x + w]])
    return rgba

def save_rgba(arr_bgra, path, q=90):
    im = Image.fromarray(cv2.cvtColor(np.clip(arr_bgra, 0, 255).astype(np.uint8), cv2.COLOR_BGRA2RGBA))
    im.save(path, quality=q, method=6) if path.endswith('.webp') else im.save(path)
    return im

HINGE = 1094                                   # the base's lower outer edge
lx, ly, lw, lh = cv2.boundingRect(ml)          # the lid tray in the picture (open, lying on the table)
PAD = 6
LB = (lx - PAD, ly - PAD, lw + 2 * PAD, lh + 2 * PAD)       # the lid's box in the picture
print('lid box (open, as photographed):', LB, ' base bbox:', cv2.boundingRect(mb))

# ---- lid, inner face (the photograph)
lid_in = cut(src, ml, LB)
save_rgba(lid_in, OUT + '/../lid-in-plain.png')
# somebody wrote on the inside of the lid with a marker (our own wording): the joke of the whole product in five words
def marker_note(rgba, cx, cy, size, rot=-4, arrow=True):
    Wl, Hl = rgba.shape[1], rgba.shape[0]
    lay = Image.new('L', (Wl, Hl), 0); d = ImageDraw.Draw(lay)
    f1 = ImageFont.truetype('fonts/ttf/covered-by-your-grace-400.ttf', size); f2 = ImageFont.truetype('fonts/ttf/covered-by-your-grace-400.ttf', int(size * 0.6))
    d.text((cx, cy - size * 0.55), 'sorry,', font=f1, fill=255, anchor='mm')
    d.text((cx, cy + size * 0.42), "it's not pizza.", font=f1, fill=255, anchor='mm')
    d.text((cx + size * 0.5, cy + size * 1.42), "(it's better)", font=f2, fill=255, anchor='mm')
    if arrow:                                                  # a quick arrow up towards the envelope
        pts = [(cx + size * 2.9 + 26 * math.sin(t * 2.6), cy + size * 0.5 - t * size * 2.3) for t in [i / 24 for i in range(25)]]
        d.line(pts, fill=255, width=max(5, size // 12), joint='curve')
        ex, ey = pts[-1]; d.line([(ex - size * 0.32, ey + size * 0.2), (ex, ey), (ex + size * 0.22, ey + size * 0.34)], fill=255, width=max(5, size // 12), joint='curve')
    lay = lay.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
    a = np.asarray(lay).astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 0.7) * (0.80 + 0.2 * np.clip(cv2.GaussianBlur(rng.random(a.shape).astype(np.float32), (0, 0), 1.5) * 4 - 1.5, 0, 1))    # a marker on board: a little dry in places
    ink = np.array([52, 50, 40], np.float32)                   # BGR, a dark green-black marker
    out_ = rgba.copy(); out_[..., :3] = out_[..., :3] * (1 - a[..., None] * 0.9) + (out_[..., :3] * ink / 255 * 0.5 + ink * 0.5) * a[..., None] * 0.9
    return out_
lid_in = marker_note(lid_in, LB[2] * 0.47, LB[3] * 0.56, 82)
save_rgba(lid_in, OUT + '/lid-in.webp', 88)
# ---- its shadow on the table when it lies open
sh = shadow_of(ml, src_nosock, table_no_lid)
M = 110
shb = (LB[0] - M, LB[1] - M, LB[2] + 2 * M, LB[3] + 2 * M)
sa = sh[shb[1]:shb[1] + shb[3], shb[0]:shb[0] + shb[2]]
Image.fromarray(np.dstack([np.zeros(sa.shape + (3,), np.uint8), (sa * 255).astype(np.uint8)]), 'RGBA').save(OUT + '/lid-shadow.png', optimize=True)

# ---- lid, outer face (closed state): the base's outline a little larger, plain kraft board from the tray's own floor,
#      light from the upper left, our one-colour print. Its box is the lid's box turned up about the hinge.
OPEN_TOP = HINGE - 2                            # where the lid's box begins when it lies open (its tabs touch the base)
CB = (LB[0], OPEN_TOP - LB[3], LB[2], LB[3])     # the same box in the closed state (scene px)
shape = cv2.dilate(mb, np.ones((9, 9), np.uint8))
shape[HINGE + 3:, :] = 0
floor = src[1215:1715, 290:820]                 # clean board of the lid's inner floor
tex = cv2.resize(floor, (CB[2] + 40, CB[3] + 40), interpolation=cv2.INTER_CUBIC)
tex = cv2.flip(tex, 0)
canvas = np.zeros((H, W, 3), np.float32)
canvas[CB[1] - 20:CB[1] - 20 + tex.shape[0], CB[0] - 20:CB[0] - 20 + tex.shape[1]] = tex
dist = cv2.distanceTransform(shape, cv2.DIST_L2, 5)
edge = np.clip(dist / 16.0, 0, 1)                # a rounded edge: the board folds down at the rim
gy, gx = np.gradient(cv2.GaussianBlur(edge, (0, 0), 2.5))
lit = 1 + 0.9 * (gx + gy) * 6                    # facets turned to the upper left are lighter
canvas *= (0.94 + 0.06 * edge)[..., None] * np.clip(lit, 0.8, 1.14)[..., None]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
canvas *= (1.035 - 0.07 * ((xx - CB[0]) / CB[2] * 0.5 + (yy - CB[1]) / CB[3] * 0.5))[..., None]   # warm lamp at the upper left
for fy in (0.335, 0.665):                        # two faint crease lines across the lid, as on a real box
    y = int(CB[1] + CB[3] * fy); canvas[y - 1:y + 1] *= 0.972; canvas[y + 1:y + 2] *= 1.02

# print: one colour (tomato), a round "delivery" stamp drawn here - our own drawing and wording
def font(name, size): return ImageFont.truetype('fonts/ttf/%s.ttf' % name, size)
S = 2
pw, ph = CB[2] * S, CB[3] * S
ink = Image.new('L', (pw, ph), 0); d = ImageDraw.Draw(ink)
cx, cy, R = pw // 2, int(ph * 0.5), int(pw * 0.335)
d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=7 * S)
d.ellipse([cx - R + 22 * S, cy - R + 22 * S, cx + R - 22 * S, cy + R - 22 * S], outline=255, width=2 * S)
def arc_text(txt, f, radius, start_deg, spacing, flip=False):
    widths = [f.getlength(c) + spacing for c in txt]; total = sum(widths)
    ang = math.radians(start_deg) - (total / 2) / radius * (1 if not flip else -1)
    for c, wdt in zip(txt, widths):
        a = ang + (wdt / 2) / radius * (1 if not flip else -1)
        g = Image.new('L', (int(f.size * 1.6), int(f.size * 1.6)), 0)
        ImageDraw.Draw(g).text((g.width / 2, g.height / 2), c, font=f, fill=255, anchor='mm')
        rot = -math.degrees(a) - 90 if not flip else -math.degrees(a) + 90
        g = g.rotate(rot, resample=Image.BICUBIC, expand=True)
        px, py = cx + radius * math.cos(a), cy + radius * math.sin(a)
        ink.paste(255, (int(px - g.width / 2), int(py - g.height / 2)), g)
        ang += wdt / radius * (1 if not flip else -1)
fo = font('outfit-800', 21 * S)
RT = R - 47 * S
arc_text('HOT  \u2022  FRESH  \u2022  SLIGHTLY CHAOTIC', fo, RT, -90, 4.5 * S)
arc_text('OPEN BEFORE IT GETS COLD', fo, RT, 90, 5.5 * S, flip=True)
fc = font('caprasimo-400', 96 * S)
d.text((cx, cy - 14 * S), 'Pizza', font=fc, fill=255, anchor='mm')
d.text((cx, cy + 58 * S), '(PROBABLY)', font=font('outfit-800', 24 * S), fill=255, anchor='mm')
# a slice above the word: crust, three pieces of pepperoni
sx0, sy0 = cx, cy - 104 * S
d.polygon([(sx0 - 34 * S, sy0 - 16 * S), (sx0 + 34 * S, sy0 - 16 * S), (sx0, sy0 + 34 * S)], outline=255, width=4 * S)
d.line([(sx0 - 38 * S, sy0 - 17 * S), (sx0 + 38 * S, sy0 - 17 * S)], fill=255, width=9 * S)
for (px_, py_, r_) in ((-12, -2, 5), (10, 0, 5), (0, 16, 4)): d.ellipse([sx0 + (px_ - r_) * S, sy0 + (py_ - r_) * S, sx0 + (px_ + r_) * S, sy0 + (py_ + r_) * S], fill=255)
for sx_ in (-1, 1):                               # two little stars between the two lines of the ring
    px, py, r1 = cx + sx_ * RT, cy + 4 * S, 11 * S
    pts = [(px + (r1 if i % 2 == 0 else r1 * 0.42) * math.cos(math.pi * i / 5 - math.pi / 2), py + (r1 if i % 2 == 0 else r1 * 0.42) * math.sin(math.pi * i / 5 - math.pi / 2)) for i in range(10)]
    d.polygon(pts, fill=255)
ink = ink.rotate(-4, resample=Image.BICUBIC).resize((CB[2], CB[3]), Image.LANCZOS)
inka = np.asarray(ink).astype(np.float32) / 255
worn = cv2.GaussianBlur(rng.random((CB[3], CB[2])).astype(np.float32), (0, 0), 1.2)
worn = np.clip((worn - 0.44) * 9, 0, 1)                         # flexo print on board is never solid
flutes = 0.9 + 0.1 * np.sin(np.arange(CB[2]) / 3.1)[None, :]     # the board's flutes show through the ink
inka = inka * (0.72 + 0.28 * worn) * flutes * 0.88
ink_full = np.zeros((H, W), np.float32); ink_full[CB[1]:CB[1] + CB[3], CB[0]:CB[0] + CB[2]] = inka
tomato = np.array([52, 62, 196], np.float32)                     # BGR
canvas = canvas * (1 - ink_full[..., None]) + (canvas * tomato / 255 * 1.12) * ink_full[..., None]
lid_out = cut(canvas, shape, CB)
save_rgba(lid_out, OUT + '/lid-out.webp', 90)

# ---- the base: crumbs, two grease marks and (when there is a picture of it) the last slice
bg = table_no_lid.copy()
fx0, fy0, fx1, fy1 = 290, 548, 838, 1058          # the base's inner floor
def blot(cx, cy, rx, ry, k, ang=0):
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (cx, cy), (rx, ry), ang, 0, 360, 1.0, -1)
    n = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 2); n = cv2.resize(n, (W, H))
    m = cv2.GaussianBlur(m * (0.55 + 0.9 * n), (0, 0), 7)
    return np.clip(m, 0, 1) * k
g = blot(700, 690, 70, 52, 0.20, 20) + blot(655, 760, 34, 26, 0.16) + blot(430, 990, 28, 22, 0.12)
bg *= (1 - g[..., None] * np.array([0.9, 0.62, 0.42], np.float32))        # grease darkens board and warms it
if SLICE:
    sl = cv2.imread(SLICE, cv2.IMREAD_UNCHANGED).astype(np.float32)        # BGRA cut-out, light from the upper left
    sw = 250; sl = cv2.resize(sl, (sw, int(sl.shape[0] * sw / sl.shape[1])), interpolation=cv2.INTER_AREA)
    Mr = cv2.getRotationMatrix2D((sl.shape[1] / 2, sl.shape[0] / 2), 0, 1.0)
    px, py = 598, 560
    a = sl[..., 3:4] / 255
    shd = cv2.GaussianBlur(np.pad(a[..., 0], 24), (0, 0), 7)[24 - 5:-24 - 5, 24 - 6:-24 - 6] if False else cv2.GaussianBlur(a[..., 0], (0, 0), 6)
    reg = bg[py + 6:py + 6 + sl.shape[0], px + 7:px + 7 + sl.shape[1]]; reg *= (1 - 0.42 * shd[..., None])
    reg = bg[py:py + sl.shape[0], px:px + sl.shape[1]]; reg[:] = reg * (1 - a) + sl[..., :3] * a
crumbs = [(672, 820, 5), (700, 842, 3), (735, 800, 4), (640, 870, 3), (760, 870, 2), (410, 1010, 3), (455, 1030, 2), (360, 600, 3), (505, 585, 2), (780, 1010, 4), (742, 1032, 2), (330, 880, 2)]
for (x, y, r) in crumbs:
    col = np.array([70 + rng.integers(0, 40), 140 + rng.integers(0, 40), 200 + rng.integers(0, 30)], np.float32)
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (x + 2, y + 2), (r + 1, r), 30, 0, 360, 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 1.6)
    bg *= (1 - 0.45 * m[..., None])
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (x, y), (r, max(1, r - 1)), int(rng.integers(0, 180)), 0, 360, 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 0.7)
    bg = bg * (1 - m[..., None]) + col * m[..., None]
# ---- v2 (29 Nov, Nikola: "the whole mood should be relaxed - empty bottles, glasses"): props from ComfyUI, kept as
# multiply layers (tools/cut-props2-delivered.py), laid on the white table beside the box. The same props go onto the
# bare table too, so the patch under the arriving box matches.
PROPS = OUT + '/../props2/'
def lay(img, name, cx, cy, k, rot=0):
    p = cv2.imread(PROPS + name + '.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
    p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if rot:
        h, w = p.shape[:2]; d = int(math.hypot(w, h)) + 4
        pad = np.zeros((d, d, 4), np.float32); pad[..., :3] = 255; y = (d - h) // 2; x = (d - w) // 2; pad[y:y + h, x:x + w] = p
        p = cv2.warpAffine(pad, cv2.getRotationMatrix2D((d / 2, d / 2), rot, 1), (d, d), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255, 0))
    h, w = p.shape[:2]; x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    X0, Y0 = max(x0, 0), max(y0, 0); X1, Y1 = min(x0 + w, img.shape[1]), min(y0 + h, img.shape[0])
    q = p[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = q[..., 3:] / 255; r = q[..., :3] / 255
    reg = img[Y0:Y1, X0:X1]; reg[:] = reg * (1 - a + a * r)
def props_tall(img):
    lay(img, 'boca-braon', 146, 1470, 0.6, 6)
    lay(img, 'pivo', 1004, 1360, 0.70)
    lay(img, 'viski', 196, 1742, 0.50)
    lay(img, 'grancica', 986, 1700, 0.50, -28)
props_tall(bg); props_tall(table_bare)
cv2.imwrite(OUT + '/bg.jpg', np.clip(bg, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])

# ---- wide picture: the base (with what lies in it) and its shadow pasted at 0.62 onto the table without a box
wide = cv2.imread(GEN + '/scene-wide-20261204.webp').astype(np.float32)
# v2: the striped sock, the card and the coin leave the wide table (smooth fill from the table around them) - in their
# place a paper plate with the last two slices and a pine twig; bottles and glasses beside the box
hsvw = cv2.cvtColor(wide.astype(np.uint8), cv2.COLOR_BGR2HSV)
tw = ((hsvw[..., 2] > 150) & (hsvw[..., 1] < 45)).astype(np.float32); tw[690:1150, 1350:1728] = 0
fillw = cv2.GaussianBlur(wide * tw[..., None], (0, 0), 130) / (cv2.GaussianBlur(tw, (0, 0), 130)[..., None] + 1e-6)
mw = np.zeros(wide.shape[:2], np.float32); mw[704:1136, 1364:1726] = 1; mw = cv2.GaussianBlur(mw, (0, 0), 7)[..., None]
wide = wide * (1 - mw) + fillw * mw
lay(wide, 'tanjir', 1398, 930, 0.64)
lay(wide, 'boce', 470, 560, 0.72)
lay(wide, 'pivo', 1238, 560, 0.95)
wide0 = wide.copy()                                # the wide table before the box is put on it
cv2.imwrite(OUT + '/../li/table-wide.jpg', np.clip(wide0, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])   # for the listing pictures
K = 0.62
bsh = shadow_of(mb, table_no_lid, table_bare)
bx, by, bw, bh = cv2.boundingRect(cv2.dilate(mb, np.ones((120, 120), np.uint8)))
piece = cv2.resize(bg[by:by + bh, bx:bx + bw], None, fx=K, fy=K, interpolation=cv2.INTER_AREA)
pa = cv2.resize(cv2.GaussianBlur(cv2.erode(mb, np.ones((3, 3), np.uint8)), (0, 0), 1.2)[by:by + bh, bx:bx + bw], None, fx=K, fy=K, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
# only the tray's own short shadow goes along: beyond ~45 px the tall table has other things (a napkin, a mug's shadow) that would arrive cut off at the edge of the piece
close = cv2.GaussianBlur(cv2.dilate(mb, np.ones((56, 56), np.uint8)), (0, 0), 8).astype(np.float32) / 255
close[:, :] *= np.clip((np.arange(H, dtype=np.float32)[:, None] - (by + 120 - 6)) / 30, 0, 1)   # nothing above the tray's back edge (light comes from there)
bsh = bsh * close
ps = cv2.resize(bsh[by:by + bh, bx:bx + bw], None, fx=K, fy=K, interpolation=cv2.INTER_AREA)[..., None]
WX, WY = 864, 418                                # where the base's centre goes in the wide picture
bcx, bcy = (252 + 862 + 878 + 228) / 4, (496 + 1098) / 2
ox, oy = int(round(WX - (bcx - bx) * K)), int(round(WY - (bcy - by) * K))
reg = wide[oy:oy + piece.shape[0], ox:ox + piece.shape[1]]
tone = np.array([0.985, 0.975, 0.955], np.float32)       # the wide table is a touch warmer and darker
reg[:] = (reg * (1 - ps)) * (1 - pa) + piece * tone * pa
cv2.imwrite(OUT + '/bg-land.jpg', np.clip(wide, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])

bl = cv2.GaussianBlur(wide, (0, 0), 26) * 0.62
cv2.imwrite(OUT + '/bg-blur-land.jpg', np.clip(bl, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 70])
# ---- "bare table" patches (29 Nov, v2 - the box is DELIVERED: it slides onto the table, so until it has stopped the
# place where the base will stand must show the empty table). Feathered edge, so the patch has no outline.
def bare_patch(clean, box, path):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    crop = np.clip(clean[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    f = 26; a = np.zeros(crop.shape[:2], np.float32); a[f:-f, f:-f] = 1; a = cv2.GaussianBlur(a, (0, 0), f / 2.6)
    Image.fromarray(np.dstack([crop[..., ::-1], (a * 255).astype(np.uint8)]), 'RGBA').save(path, 'WEBP', quality=84, method=6)
    return [x0, y0, x1 - x0, y1 - y0]
BARE_T = bare_patch(table_bare, (bx_ := 229 - 150, 500 - 150, 229 + 649 + 150, 500 + 599 + 150), OUT + '/bare.webp')
BARE_W = bare_patch(wide0, (ox - 24, oy - 24, ox + piece.shape[1] + 24, oy + piece.shape[0] + 24), OUT + '/bare-land.webp')
geom = {
  'tall': {'w': W, 'h': H, 'k': 1, 'hinge': HINGE, 'lid': [CB[0], CB[1], CB[2], CB[3]], 'open_top': OPEN_TOP, 'shadow_pad': M, 'floor': [fx0, fy0, fx1, fy1], 'base_c': [bcx, bcy], 'bare': BARE_T},
  'wide': {'w': wide.shape[1], 'h': wide.shape[0], 'k': K,
           'hinge': WY + (HINGE - bcy) * K, 'lid': [WX + (CB[0] - bcx) * K, WY + (CB[1] - bcy) * K, CB[2] * K, CB[3] * K], 'open_top': WY + (OPEN_TOP - bcy) * K,
           'shadow_pad': M * K, 'floor': [WX + (fx0 - bcx) * K, WY + (fy0 - bcy) * K, WX + (fx1 - bcx) * K, WY + (fy1 - bcy) * K], 'base_c': [WX, WY], 'bare': BARE_W}
}
cw_, ch_ = 240, 226
cm = np.zeros((ch_, cw_), np.float32); cv2.rectangle(cm, (20, 19), (cw_ - 20, ch_ - 19), 1.0, -1); cm = cv2.GaussianBlur(cm, (0, 0), 7)
Image.fromarray(np.dstack([np.full((ch_, cw_), 34, np.uint8), np.full((ch_, cw_), 24, np.uint8), np.full((ch_, cw_), 14, np.uint8), (cm * 255).astype(np.uint8)]), 'RGBA').save(OUT + '/lid-cast.png', optimize=True)
json.dump(geom, open(OUT + '/../scene-geom.json', 'w'), indent=1)
print(json.dumps(geom))
# previews of the two states (for checking only)
def preview(img, g, closed, path):
    v = img.copy()
    k = g['k']; x, y, w, h = [int(round(t)) for t in g['lid']]
    if closed:
        L = cv2.resize(lid_out, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); yy0 = y
    else:
        L = cv2.resize(lid_in, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); yy0 = int(round(g['open_top']))
        s = cv2.resize(sa, (int(round((LB[2] + 2 * M) * k)), int(round((LB[3] + 2 * M) * k))))
        sx0, sy0 = x - int(round(M * k)), yy0 - int(round(M * k))
        r = v[sy0:sy0 + s.shape[0], sx0:sx0 + s.shape[1]]; r *= (1 - s[:r.shape[0], :r.shape[1], None])
    r = v[yy0:yy0 + h, x:x + w]; a = L[:r.shape[0], :r.shape[1], 3:4] / 255; r[:] = r * (1 - a) + L[:r.shape[0], :r.shape[1], :3] * a
    cv2.imwrite(path, np.clip(v, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 80])
preview(bg, geom['tall'], True, OUT + '/../prev-tall-closed.jpg'); preview(bg, geom['tall'], False, OUT + '/../prev-tall-open.jpg')
preview(wide, geom['wide'], True, OUT + '/../prev-wide-closed.jpg'); preview(wide, geom['wide'], False, OUT + '/../prev-wide-open.jpg')
