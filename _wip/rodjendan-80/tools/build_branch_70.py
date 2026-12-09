#!/usr/bin/env python3
# 70th "The Long Lunch": the cobalt branch painted in the card's side margin (the finale paints it stroke by stroke).
# Our own ComfyUI watercolour twig is too wide for the narrow margin (34-78 of 480 units), so the branch is COMPOSED:
# every leaf is a real brush stroke taken from that painting (cut_70.py ink -> leaves separated from the stem here),
# set anew along the path the page paints along (STROKES.left in invite.js), small and close to the stem; the stem is one
# thin stroke in the painting's own cobalt. Output: the LEFT branch on the whole card x 3 (1440 x 2016, transparent) and
# the RIGHT one (mirrored path, other leaves, and NO leaves where the lemon hangs: 390-446 / 584-634).
# usage: build_branch_70.py TWIG_INK.png OUT_LEFT.png OUT_RIGHT.png [leaves_sheet.png]
import sys, numpy as np, cv2
from PIL import Image
SRC, OUTL, OUTR = sys.argv[1:4]
S = 3; W, H = 480 * S, 672 * S
PATH = [(62, 636), (50, 580), (44, 520), (45, 460), (50, 400), (58, 345), (70, 296)]      # = STROKES.left (card units)
tw = np.asarray(Image.open(SRC).convert('RGBA')).astype(np.float32) / 255; al = tw[..., 3]
# ---- the leaves of the painted twig: what survives an opening wider than the stem
k = max(9, int(0.052 * al.shape[1]) | 1)
blob = cv2.morphologyEx((al > 0.25).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
n, lab, st, cen = cv2.connectedComponentsWithStats(blob, 8)
axis_x = np.average(np.arange(al.shape[1]), weights=(al > 0.25).sum(0) * 0 + ((al > 0.25) & (blob == 0)).sum(0) + 1e-3)   # the stem's x
stemcol = tw[..., :3][(al > 0.6) & (blob == 0)].mean(0)
leaves = []
for i in range(1, n):
    med = np.median(st[1:, cv2.CC_STAT_AREA])
    if st[i, cv2.CC_STAT_AREA] < 0.35 * med or st[i, cv2.CC_STAT_AREA] > 1.9 * med: continue      # crumbs, and leaves that stayed joined
    m = cv2.dilate((lab == i).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k // 2 * 2 + 1, k // 2 * 2 + 1)))
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
    ys, xs = np.where(lab == i); pts = np.stack([xs, ys], 1).astype(np.float32); mu = pts.mean(0); _, _, vt = np.linalg.svd(pts - mu, full_matrices=False)
    d = vt[0]; proj = (pts - mu) @ d; e0, e1 = mu + d * proj.min(), mu + d * proj.max()
    base, tip = (e0, e1) if abs(e0[0] - axis_x) < abs(e1[0] - axis_x) else (e1, e0)          # the base is the end at the stem
    ang = np.degrees(np.arctan2(tip[1] - base[1], tip[0] - base[0])); ln = float(np.hypot(*(tip - base)))
    pad = int(ln * 0.75); M = cv2.getRotationMatrix2D((float(base[0]), float(base[1])), ang, 1.0); M[0, 2] += pad * 0.12 - base[0]; M[1, 2] += pad - base[1]
    rgba = np.dstack([tw[..., :3], al * m]); r = cv2.warpAffine(rgba, M, (int(ln + pad * 0.5), 2 * pad), flags=cv2.INTER_LINEAR)
    ys2, xs2 = np.where(r[..., 3] > 0.05); r = r[max(ys2.min() - 2, 0):ys2.max() + 3, :xs2.max() + 3]
    leaves.append((r, ln, pad * 0.12, pad - max(ys2.min() - 2, 0)))                               # picture, length, base x, base y
print('leaves', len(leaves), 'stem colour', (stemcol * 255).round())
if len(sys.argv) > 4:
    hh = max(l[0].shape[0] for l in leaves); sheet = np.ones((hh, sum(l[0].shape[1] + 10 for l in leaves), 3), np.float32); x = 0
    for r, *_ in leaves: sheet[:r.shape[0], x:x + r.shape[1]] = sheet[:r.shape[0], x:x + r.shape[1]] * (1 - r[..., 3:]) + r[..., :3] * r[..., 3:]; x += r.shape[1] + 10
    Image.fromarray((sheet * 255).astype(np.uint8)).save(sys.argv[4])

def spline(P, n=400):
    P = np.asarray(P, np.float32); t = np.linspace(0, len(P) - 1, n); out = []
    for u in t:
        i = min(int(u), len(P) - 2); f = u - i; p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    return np.asarray(out, np.float32)
def over(dst, src, x, y):
    h, w = src.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, dst.shape[1]), min(y + h, dst.shape[0])
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; d = dst[y0:y1, x0:x1]; a = s[..., 3:]
    oa = a + d[..., 3:] * (1 - a); d[..., :3] = (s[..., :3] * a + d[..., :3] * d[..., 3:] * (1 - a)) / np.maximum(oa, 1e-4); d[..., 3:] = oa
def branch(path, seed, xlim=(30.5, 80.0), skip=None):        # xlim: no paint outside (0.3 in from the edge / the words)
    r = np.random.default_rng(seed); cv_ = np.zeros((H, W, 4), np.float32)
    C = spline(path) * S; seg = np.hypot(*np.diff(C, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]
    def at(s):
        i = int(np.clip(np.searchsorted(cum, s), 1, len(C) - 1)); f = (s - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-4)
        p = C[i - 1] + (C[i] - C[i - 1]) * f; t = C[i] - C[i - 1]; return p, t / np.hypot(*t)
    # the stem: one thin stroke, a little thicker at the foot, pigment uneven along it
    stem = np.zeros((H, W), np.float32)
    for i in range(len(C) - 1):
        wd = (2.3 - 1.1 * cum[i] / L) * S
        cv2.line(stem, tuple(np.round(C[i] * 8).astype(int)), tuple(np.round(C[i + 1] * 8).astype(int)), 1.0, max(1, int(round(wd))), cv2.LINE_AA, 3)
    nz = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 10); nz /= nz.std()
    stem = cv2.GaussianBlur(stem, (0, 0), 0.7) * np.clip(0.80 + 0.12 * nz, 0.5, 1)
    cv_[..., :3] = stemcol; cv_[..., 3] = stem
    # the leaves: alternately left and right, smaller toward the tip, each one a brush stroke of the painting
    s = 20.0 * S; side = 1; order = r.permutation(len(leaves)); j = 0
    while s < L - 6 * S:
        p, t = at(s); f = s / L; ln_u = (33.0 - 11.0 * f) * r.uniform(0.92, 1.08)                  # leaf length in card units
        if not (skip and skip[0] < p[1] / S < skip[1] and side == skip[2]):
            pic, ln, bx, by = leaves[order[j % len(leaves)]]; j += 1
            if side < 0: pic = pic[::-1]; by2 = pic.shape[0] - by
            else: by2 = by
            k_ = ln_u * S / ln; im = cv2.resize(pic, (max(2, round(pic.shape[1] * k_)), max(2, round(pic.shape[0] * k_))), interpolation=cv2.INTER_AREA)
            a_stem = np.degrees(np.arctan2(t[1], t[0])); a = a_stem + side * r.uniform(26, 34)
            tipx = p[0] / S + ln_u * np.cos(np.radians(a))                                        # keep the tip inside the margin band
            lim = xlim[0] if tipx < p[0] / S else xlim[1]
            if (tipx - lim) * (1 if tipx < p[0] / S else -1) < 0: k_ *= max(0.55, abs(lim - p[0] / S) / max(abs(tipx - p[0] / S), 1e-3)); im = cv2.resize(pic, (max(2, round(pic.shape[1] * k_)), max(2, round(pic.shape[0] * k_))), interpolation=cv2.INTER_AREA)
            d = int(2 * max(im.shape[:2]) + 8); pad = np.zeros((d, d, 4), np.float32); ox, oy = d // 2 - round(bx * k_), d // 2 - round(by2 * k_)
            pad[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
            M = cv2.getRotationMatrix2D((d / 2, d / 2), -a, 1.0); rot = cv2.warpAffine(pad, M, (d, d), flags=cv2.INTER_LINEAR)
            over(cv_, rot, int(round(p[0] - d / 2)), int(round(p[1] - d / 2)))
        s += (23.0 - 6.0 * f) * S * r.uniform(0.93, 1.07); side = -side
    p, t = at(L); pic, ln, bx, by = leaves[order[j % len(leaves)]]; k_ = 20.0 * S / ln                # the tip leaf continues the stem
    im = cv2.resize(pic, (max(2, round(pic.shape[1] * k_)), max(2, round(pic.shape[0] * k_))), interpolation=cv2.INTER_AREA)
    d = int(2 * max(im.shape[:2]) + 8); pad = np.zeros((d, d, 4), np.float32); ox, oy = d // 2 - round(bx * k_), d // 2 - round(by * k_); pad[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    rot = cv2.warpAffine(pad, cv2.getRotationMatrix2D((d / 2, d / 2), -np.degrees(np.arctan2(t[1], t[0])), 1.0), (d, d), flags=cv2.INTER_LINEAR)
    over(cv_, rot, int(round(p[0] - d / 2 - t[0] * 2 * S)), int(round(p[1] - d / 2 - t[1] * 2 * S)))
    ys, xs = np.where(cv_[..., 3] > 0.05); print('extent (card units): x %.0f-%.0f  y %.0f-%.0f' % (xs.min() / S, xs.max() / S, ys.min() / S, ys.max() / S))
    return Image.fromarray((np.clip(cv_, 0, 1) * 255).astype(np.uint8), 'RGBA')
branch(PATH, 5).save(OUTL)
branch([(480 - x, y) for x, y in PATH], 12, xlim=(400.0, 449.5), skip=(566, 646, 1)).save(OUTR)      # the right branch: its own leaves; none on the inner side where the lemon hangs
