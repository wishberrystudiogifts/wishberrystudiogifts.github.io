#!/usr/bin/env python3
# 40th: cutting our own ComfyUI props out of their backgrounds (11 Dec 2026).
#   stamp SRC OUT  amber acrylic + copper stamp on a PALE green backdrop: alpha from the distance to the backdrop colour in Lab
#                  (largest piece, holes filled), green spill taken out (green never above red on amber/copper)
#   peel  SRC OUT  orange peel on WHITE: alpha from saturation (pale pith is still more saturated than the white sweep;
#                  enclosed white between the coils goes too - no flood fill), the photograph's grey shadow dropped
import sys, numpy as np, cv2
from PIL import Image
mode, src, out = sys.argv[1:4]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
def biggest(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
    if n <= 1: return m
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); return m * (lab == k)
def save(rgb, al):
    al = np.clip(al, 0, 1); ys, xs = np.where(al > 0.02); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    p = 4; y0, x0 = max(0, y0 - p), max(0, x0 - p); y1, x1 = min(a.shape[0], y1 + p), min(a.shape[1], x1 + p)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)[y0:y1, x0:x1], 'RGBA').save(out)
if mode == 'stamp':
    lab = cv2.cvtColor((a / 255).astype(np.float32), cv2.COLOR_RGB2Lab)
    bord = np.concatenate([lab[:12].reshape(-1, 3), lab[-12:].reshape(-1, 3), lab[:, :12].reshape(-1, 3), lab[:, -12:].reshape(-1, 3)])
    bg = np.median(bord, 0)
    d = np.hypot(lab[..., 1] - bg[1], lab[..., 2] - bg[2]) + 0.25 * np.abs(lab[..., 0] - bg[0])
    al = np.clip((d - 9) / 12, 0, 1)
    hard = biggest(cv2.morphologyEx((al > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32))
    # fill holes (the translucent handle shows the green through it in places)
    ff = (hard * 255).astype(np.uint8); h, w = ff.shape; fl = ff.copy(); mk = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(fl, mk, (0, 0), 255)
    hard = np.maximum(hard, (fl == 0).astype(np.float32))
    hard = cv2.erode(hard, np.ones((3, 3), np.uint8))
    al = cv2.GaussianBlur(hard, (0, 0), 1.0)
    rgb = a.copy(); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rgb[..., 1] = np.minimum(g, r * 0.78)                      # no green spill: amber and copper keep green under red
    rgb[..., 2] = np.minimum(b, rgb[..., 1] * 0.9)
    save(rgb, al)
elif mode == 'peel':
    mx, mn = a.max(2), a.min(2); S = mx - mn
    al = np.clip((S - 16) / 18, 0, 1)
    hard = biggest(cv2.morphologyEx((al > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32))
    hard = cv2.dilate(hard, np.ones((5, 5), np.uint8))
    al = al * hard; al = cv2.GaussianBlur(al, (0, 0), 0.7)
    rgb = a.copy()
    # pale pith near white: un-premultiply the white backdrop out of the half-transparent edge
    k = np.clip(al, 0.05, 1)[..., None]; rgb = np.clip((rgb - 248 * (1 - k)) / k, 0, 255) * (al[..., None] > 0.05) + rgb * (al[..., None] <= 0.05)
    save(rgb, al)
