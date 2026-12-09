#!/usr/bin/env python3
# 50th: stand the cut-out feather upright (quill end down, quill on the centre line) - the envelope tool turns it from there.
# usage: upright_feather.py IN.png OUT.png
import sys, numpy as np
from PIL import Image
im = Image.open(sys.argv[1]); a = np.asarray(im)[..., 3]
ys, xs = np.where(a > 128); pts = np.stack([xs, ys], 1).astype(np.float32); mean = pts.mean(0)
u, s, vt = np.linalg.svd(pts - mean, full_matrices=False); ax = vt[0]; ang = np.degrees(np.arctan2(ax[0], -ax[1]))
r = im.rotate(ang, resample=Image.BICUBIC, expand=True); r = r.crop(r.getbbox()); A = np.asarray(r)[..., 3]
if (A[: A.shape[0] // 5] > 128).sum() < (A[-A.shape[0] // 5:] > 128).sum(): r = r.rotate(180); A = np.asarray(r)[..., 3]
qx = np.where(A[-12:].max(0) > 128)[0].mean(); half = int(max(qx, r.width - qx)) + 4
cv = Image.new('RGBA', (2 * half, r.height), (0, 0, 0, 0)); cv.alpha_composite(r, (int(half - qx), 0)); cv.save(sys.argv[2]); print(sys.argv[2], cv.size)
