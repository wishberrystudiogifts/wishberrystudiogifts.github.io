#!/usr/bin/env python3
# 50th "Fifty & Fabulous" (from the 60th tool, + mode "feather"): cut the photographed props out of their plain backgrounds (our own ComfyUI photographs).
#   white : an opaque, coloured object on a white sweep (stamp tool, rosemary) -> alpha from "how far from the white
#           background" (colour distance + saturation), holes kept, the mask tightened and the colour bled inward so no
#           white rim is left; the photograph's own shadow is dropped (the page draws a shadow that follows the height).
#   key   : thin leafy things on white (rosemary): alpha from colour alone.
#   black : glass on black -> alpha from brightness (highlights, rim) + the wine as an almost opaque body.
# usage: cut_props_toast.py MODE SRC OUT.png [maxside]
import sys, numpy as np, cv2
from PIL import Image
mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
mxc, mnc = a.max(2), a.min(2); sat = (mxc - mnc) / (mxc + 1e-4); lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
if mode == 'feather':
    # a pale blush feather on BLACK: alpha = how bright the pixel is (every wispy strand keeps its own softness);
    # colour = the photograph divided by alpha (un-premultiplied), so no black fringe is left on a light envelope
    bg = np.median(np.concatenate([a[:10].reshape(-1, 3), a[-10:].reshape(-1, 3), a[:, :10].reshape(-1, 3), a[:, -10:].reshape(-1, 3)]), 0)
    v = np.clip((a - bg).max(2), 0, 1)
    vr = float(np.percentile(v[v > 0.3], 80))                       # how bright the feather itself is
    soft = np.clip((v - 0.03) / (vr * 0.92), 0, 1)                  # a thin strand: as see-through as it is dim
    core = cv2.morphologyEx((v > 0.48 * vr / 0.9).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))   # the solid vane (strands and the gaps between them are thinner than this)
    core = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 1.5) * (v > 0.30)
    al = np.maximum(soft, core)
    big = cv2.dilate((al > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(big, 8)
    if n > 1: al = al * (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])))                 # only the feather, no stray specks
    rgb = np.clip((a - bg * (1 - al[..., None])) / np.maximum(al[..., None], 0.10), 0, 1)
    ref = np.percentile(a[core > 0.9], 60, axis=0)
    thin = np.clip((0.30 - al) / 0.18, 0, 1)[..., None]              # the faintest strands take the feather's own colour
    rgb = rgb * (1 - thin) + ref * thin
    fluff = (ref * 0.5 + np.array([1.0, 0.9, 0.9], np.float32) * 0.5) * (0.93 + 0.07 * np.clip(v / vr, 0, 1))[..., None]
    out_ = np.clip(1 - cv2.GaussianBlur(core, (0, 0), 2.0) * 1.3, 0, 1)[..., None]
    rgb = rgb * (1 - out_) + fluff * out_                                # the down outside the vane is pale pink, never grey
    ys, xs = np.where(al > 0.06); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    im = Image.fromarray((np.dstack([rgb, al])[y0:y1, x0:x1] * 255).astype(np.uint8), 'RGBA')
    if mx and max(im.size) > mx: k = mx / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(out); print(out, im.size); sys.exit(0)
if mode == 'white':
    bgc = np.median(np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), 0)
    dist = np.linalg.norm(a - bgc, axis=2)
    # background = pale and colourless (the sweep and the soft grey shadow on it), reached from the border; whatever the
    # flood cannot reach is the object - so white highlights INSIDE the brass and the wood stay part of it
    T = float(__import__('os').environ.get('CUT_SAT', 0.10))
    bgm = ((sat < T) & (lum > 0.22))
    SM = float(__import__('os').environ.get('CUT_SMOOTH', 0))        # > 0: a SMOOTH tinted patch reached from the border is the object's
    if SM:                                                            # shadow on the sweep (a cork is rough everywhere, its shadow is not)
        mu = cv2.blur(lum, (11, 11)); sd = np.sqrt(np.clip(cv2.blur(lum * lum, (11, 11)) - mu * mu, 0, None))
        bgm = bgm | ((cv2.erode(1 - (sd < SM).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0) & (lum > 0.3) & (sd < SM))
    bgm = bgm.astype(np.uint8)
    n, lab = cv2.connectedComponents(bgm, connectivity=4)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); border = border[border != 0]
    core = (~np.isin(lab, border)).astype(np.uint8)
    core = cv2.morphologyEx(core, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    keep = np.zeros_like(core)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > 0.02 * big: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    inner = cv2.erode(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    al = cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 1.1)
    # bleed the object's colour outward so the soft edge carries no white
    col = a.copy(); known = inner.astype(bool)
    for _ in range(10):
        bl = cv2.blur(col * known[..., None], (5, 5)); wt = cv2.blur(known.astype(np.float32), (5, 5))[..., None]
        fill = bl / np.maximum(wt, 1e-4); grow = (wt[..., 0] > 0.01) & ~known
        col[grow] = fill[grow]; known = known | grow
    rgb = col
elif mode == 'key':
    # thin leaves with gaps between them: the flood cannot reach the gaps, so key on colour alone (the shadow is grey)
    m = np.clip((sat - 0.17) / 0.10, 0, 1) * np.clip((0.97 - lum) / 0.05, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 0.8); known = m > 0.85; al = np.clip((m - 0.25) / 0.6, 0, 1)
    col = a.copy()
    for _ in range(6):
        bl = cv2.blur(col * known[..., None], (5, 5)); wt = cv2.blur(known.astype(np.float32), (5, 5))[..., None]
        fill = bl / np.maximum(wt, 1e-4); grow = (wt[..., 0] > 0.01) & ~known
        col[grow] = fill[grow]; known = known | grow
    rgb = col
else:
    # the "black" sweep is really a dark grey gradient: fit it from the left and right strips (a smooth quadratic), then
    # glass = what is brighter than it (rim, highlights) or clearly darker (refraction lines); wine = the red body
    h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); Xn, Yn = X / w - 0.5, Y / h - 0.5
    strip = (np.abs(Xn) > 0.40) & (Yn < 0.30)
    A = np.stack([np.ones_like(Xn), Xn, Yn, Xn * Xn, Yn * Yn, Xn * Yn], -1)
    bg = np.zeros_like(a)
    for c in range(3):
        co, *_ = np.linalg.lstsq(A[strip], a[..., c][strip], rcond=None); bg[..., c] = A @ co
    d = a - bg; up = np.clip(d.max(2), 0, 1); dn = np.clip((-d).max(2), 0, 1)
    wine = np.clip((a[..., 0] - np.maximum(a[..., 1], a[..., 2]) - 0.035) / 0.05, 0, 1)
    wine = cv2.GaussianBlur(cv2.morphologyEx(wine, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), (0, 0), 1.0)
    hi = np.clip((up - 0.035) / 0.42, 0, 1) ** 0.8
    dk = np.clip((dn - 0.03) / 0.09, 0, 1) * 0.95                                          # much darker than the sweep = the deep body of the wine (and the glass's dark refraction lines)
    al = np.clip(np.maximum(np.maximum(hi, dk), wine * 0.95), 0, 1)
    floor = Yn > float(__import__('os').environ.get('CUT_FLOOR', 0.47))                    # the table under the foot is not part of the glass
    al = al * (1 - floor)
    rgb = np.clip((a - (1 - al[..., None]) * bg) / np.maximum(al[..., None], 0.06), 0, 1)
    body = np.clip(np.maximum(wine, dk / 0.95 * (1 - hi)), 0, 1)[..., None]
    rgb = rgb * (1 - body) + np.clip(a * 1.25 + np.array([0.075, 0.004, 0.016], np.float32), 0, 1) * body
    al = cv2.GaussianBlur(al, (0, 0), 0.7)
ys, xs = np.where(al > 0.02); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; pad = 6
x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(a.shape[1], x1 + pad), min(a.shape[0], y1 + pad)
im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8)[y0:y1, x0:x1], 'RGBA')
if mx and max(im.size) > mx: im = im.resize((round(im.width * mx / max(im.size)), round(im.height * mx / max(im.size))), Image.LANCZOS)
im.save(out); print(out, im.size, 'box', (x0, y0, x1, y1))
