#!/usr/bin/env python3
# 70th: small stains and specks on the EMPTY stone (rust-coloured spots, black dots - the model's idea of "natural") read
# as dirt under an invitation. Everything small that differs clearly from the stone around it, below the props, is painted
# over with the stone next to it. The veining and the large soft clouding stay.
# usage: clean_stone_70.py SRC OUT Y_FROM [X0 X1]     (only rows below Y_FROM, optional column range)
import sys, numpy as np, cv2
from PIL import Image
src, out, y0 = sys.argv[1], sys.argv[2], int(sys.argv[3])
a = cv2.cvtColor(np.asarray(Image.open(src).convert('RGB')), cv2.COLOR_RGB2BGR)
x0, x1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, a.shape[1])
lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); med = cv2.medianBlur(a, 41); labm = cv2.cvtColor(med, cv2.COLOR_BGR2LAB).astype(np.float32)
dL = np.abs(lab[..., 0] - labm[..., 0]); dC = np.hypot(lab[..., 1] - labm[..., 1], lab[..., 2] - labm[..., 2])
m = ((dL > 16) | (dC > 5.5)).astype(np.uint8); m[:y0] = 0; m[:, :x0] = 0; m[:, x1:] = 0
n, lb, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] < 2500 and max(st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]) < 110: keep[lb == i] = 1     # small things only
keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
r = cv2.inpaint(a, keep * 255, 7, cv2.INPAINT_TELEA)
g = cv2.GaussianBlur(np.random.default_rng(11).standard_normal(a.shape[:2]).astype(np.float32), (0, 0), 0.8) * 2.0
soft = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 3)[..., None]
res = a.astype(np.float32) * (1 - soft) + np.clip(r.astype(np.float32) + g[..., None], 0, 255) * soft
Image.fromarray(cv2.cvtColor(np.clip(res, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).save(out); print('spots', int((st[1:, cv2.CC_STAT_AREA] < 2500).sum()), 'px', int(keep.sum()))
