#!/usr/bin/env python3
# Surprise 40th: cut a prop photographed on a plain GREEN sweep (HF Z-Image) - alpha from "how green", green spill removed.
# A CHROME part mirrors the sweep and cannot be keyed: env HEAD='cx,cyTop,cyBot,rx,ry,stemX0,stemX1,stemY0' adds a disc
# (two ellipses and the wall between them) and its stem to the object by shape; its green is turned into neutral chrome.
# usage: cut_green_s40.py SRC OUT.png [maxside]
import sys, os, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
g = a[..., 1] - np.maximum(a[..., 0], a[..., 2])                 # > 0 on the sweep
bgm = (g > 0.10).astype(np.uint8)
n, lab = cv2.connectedComponents(bgm, connectivity=4)
border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); border = border[border != 0]
obj = (~np.isin(lab, border)).astype(np.uint8)
obj = cv2.morphologyEx(obj, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
n, lab, st, _ = cv2.connectedComponentsWithStats(obj, 8)
keep = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
HEAD = os.environ.get('HEAD'); head = np.zeros_like(keep)
if HEAD:
    cx, cyt, cyb, rx, ry, sx0, sx1, sy0 = [float(v) for v in HEAD.split(',')]
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    e1 = ((X - cx) / rx) ** 2 + ((Y - cyt) / ry) ** 2 <= 1; e2 = ((X - cx) / rx) ** 2 + ((Y - cyb) / ry) ** 2 <= 1
    wall = (np.abs(X - cx) <= rx) & (Y >= cyt) & (Y <= cyb); stem = (X >= sx0) & (X <= sx1) & (Y >= sy0) & (Y <= cyt)
    head = (e1 | e2 | wall | stem).astype(np.uint8)
    lab2 = cv2.connectedComponentsWithStats(obj, 8)[1]
    keep = ((keep > 0) | (head > 0) | ((obj > 0) & (cv2.dilate(head, np.ones((9, 9), np.uint8)) > 0))).astype(np.uint8)
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
keep = (cv2.GaussianBlur(cv2.medianBlur(keep * 255, 11).astype(np.float32), (0, 0), 2.0) > 127).astype(np.uint8)   # no ragged edge where a dark part met its own shadow
inner = cv2.erode(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
al = cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 1.0)
col = a.copy()
spill = np.clip(col[..., 1] - np.maximum(col[..., 0], col[..., 2]), 0, 1)       # green reflected in chrome and gloss
col[..., 1] -= spill
col[..., 0] += spill * 0.30; col[..., 2] += spill * 0.30                         # what was green becomes a neutral highlight
if HEAD:                                                                         # the chrome: the mirrored sweep becomes a soft warm-grey studio reflection
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    hm = cv2.GaussianBlur(head.astype(np.float32), (0, 0), 1.2)[..., None]
    chrome = np.clip((lum - 0.42) * 1.55 + 0.50, 0, 1)[..., None] * np.array([1.0, 0.975, 0.93], np.float32)
    w_ = hm * np.clip(spill * 6, 0, 1)[..., None]
    col = col * (1 - w_) + chrome * w_
known = inner.astype(bool)
for _ in range(8):
    bl = cv2.blur(col * known[..., None], (5, 5)); wt = cv2.blur(known.astype(np.float32), (5, 5))[..., None]
    fill = bl / np.maximum(wt, 1e-4); grow = (wt[..., 0] > 0.01) & ~known
    col[grow] = fill[grow]; known = known | grow
ys, xs = np.where(al > 0.02); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
im = Image.fromarray((np.dstack([np.clip(col, 0, 1), al]) * 255).astype(np.uint8)[y0:y1, x0:x1], 'RGBA')
if mx and max(im.size) > mx: k = mx / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
im.save(out); print(out, im.size)
