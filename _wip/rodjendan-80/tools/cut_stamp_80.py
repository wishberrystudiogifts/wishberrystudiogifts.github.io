#!/usr/bin/env python3
# 80th: cut the ebony + brass seal stamp out of its white sweep. (cut_props "white" eats the handle: ebony is as neutral
# as the photograph's own shadow.) Object = clearly darker than the sweep, or clearly coloured (brass); the soft grey
# cast shadow (light, neutral) is dropped; largest blob, holes filled, edge tightened 1 px and feathered, colour bled inward.
# usage: cut_stamp_80.py SRC OUT.png
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255
lum = a @ np.array([0.299, 0.587, 0.114], np.float32); sat = (a.max(2) - a.min(2)) / (a.max(2) + 1e-4)
bg = float(np.median(np.concatenate([lum[:12].ravel(), lum[-12:].ravel(), lum[:, :12].ravel(), lum[:, -12:].ravel()])))
m = ((lum < 0.30) | ((sat > 0.26) & (lum < bg - 0.05))).astype(np.uint8)      # ebony is very dark; brass is coloured; the cast shadow is mid-grey and neutral
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
ff = m.copy(); h, w = m.shape; mask = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, mask, (0, 0), 1); m = m | (1 - ff)      # fill holes
m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
al = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.9)
core = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)[..., None]
bl = cv2.GaussianBlur(a * core, (0, 0), 4) / np.maximum(cv2.GaussianBlur(core, (0, 0), 4)[..., None] if core.ndim == 2 else cv2.GaussianBlur(core[..., 0], (0, 0), 4)[..., None], 1e-3)
rgb = a * core + bl * (1 - core)                                                             # no white rim
ys, xs = np.where(al > 0.03); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
Image.fromarray((np.clip(np.dstack([rgb, al])[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8), 'RGBA').save(sys.argv[2]); print(sys.argv[2], (x1 - x0, y1 - y0))
