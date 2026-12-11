#!/usr/bin/env python3
# 40th: the AI drew faint pseudo-text on the record label in the upright scene (fresh eye 11 Dec) - smooth the label inside an
# ellipse (median of the label's own paper), keeping the spindle hole. usage: IN OUT cx cy rx ry holex holey holer
import sys, numpy as np, cv2
from PIL import Image
IN, OUT = sys.argv[1:3]; cx, cy, rx, ry, hx, hy, hr = map(float, sys.argv[3:10])
a = np.asarray(Image.open(IN).convert('RGB')).copy()
sm = cv2.medianBlur(cv2.medianBlur(a, 21), 21)
sm = cv2.GaussianBlur(sm, (0, 0), 3)
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
m = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1).astype(np.float32)
m *= (np.hypot(xx - hx, (yy - hy) * 1.8) > hr).astype(np.float32)
m = cv2.GaussianBlur(m, (0, 0), 4)
n = np.random.default_rng(4).normal(0, 2.2, a.shape).astype(np.float32)
out = a * (1 - m[..., None]) + (sm.astype(np.float32) + n) * m[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
