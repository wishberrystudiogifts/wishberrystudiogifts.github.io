#!/usr/bin/env python3
# 60th "Zdravica": cut the photographed props out of their plain backgrounds (our own ComfyUI photographs).
#   white : an opaque, coloured object on a white sweep (stamp tool, rosemary) -> alpha from "how far from the white
#           background" (colour distance + saturation), holes kept, the mask tightened and the colour bled inward so no
#           white rim is left; the photograph's own shadow is dropped (the page draws a shadow that follows the height).
#   black : glass on black -> alpha from brightness (highlights, rim) + the wine as an almost opaque body.
# usage: cut_props_toast.py MODE SRC OUT.png [maxside]
import sys, numpy as np, cv2
from PIL import Image
mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
mxc, mnc = a.max(2), a.min(2); sat = (mxc - mnc) / (mxc + 1e-4); lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
if mode == 'white':
    bgc = np.median(np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), 0)
    dist = np.linalg.norm(a - bgc, axis=2)
    # background = pale and colourless (the sweep and the soft grey shadow on it), reached from the border; whatever the
    # flood cannot reach is the object - so white highlights INSIDE the brass and the wood stay part of it
    T = float(__import__('os').environ.get('CUT_SAT', 0.10))
    bgm = ((sat < T) & (lum > 0.22)).astype(np.uint8)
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
else:
    wine = np.clip((sat - 0.45) / 0.2, 0, 1) * np.clip((a[..., 0] - a[..., 2] - 0.05) / 0.10, 0, 1) * np.clip(lum / 0.04, 0, 1)
    wine = cv2.GaussianBlur(wine, (0, 0), 1.2)
    glass = np.clip((mxc - 0.045) / 0.50, 0, 1) ** 0.85
    al = np.clip(np.maximum(glass, wine * 0.93), 0, 1)
    rgb = np.clip(a / np.maximum(al[..., None], 0.08), 0, 1)        # un-premultiply against black
    rgb = rgb * (1 - wine[..., None]) + a * 1.0 * wine[..., None] / np.maximum(np.clip(al, 0.5, 1)[..., None], 0.5)
ys, xs = np.where(al > 0.02); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; pad = 6
x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(a.shape[1], x1 + pad), min(a.shape[0], y1 + pad)
im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8)[y0:y1, x0:x1], 'RGBA')
if mx and max(im.size) > mx: im = im.resize((round(im.width * mx / max(im.size)), round(im.height * mx / max(im.size))), Image.LANCZOS)
im.save(out); print(out, im.size, 'box', (x0, y0, x1, y1))
