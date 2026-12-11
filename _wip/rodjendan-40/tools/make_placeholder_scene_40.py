#!/usr/bin/env python3
# 40th: TEMPORARY placeholder scenes (computed teal felt, warm lamp, out-of-focus warm lights at the top) - only so the page can
# be checked before the real scene exists (Hugging Face quota, 11 Dec). Never shipped. usage: OUT_U OUT_S
import sys, numpy as np, cv2
from PIL import Image
def scene(w, h, seed, out):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 0.8); n /= n.std()
    n2 = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 30); n2 /= n2.std()
    lamp = np.clip(1.15 - 0.9 * np.hypot((xx - w * 0.2) / w, (yy - h * 0.05) / h), 0.25, 1.2)
    base = np.array([18, 66, 72], np.float32)[None, None] * (1 + 0.05 * n + 0.04 * n2)[..., None] * lamp[..., None]
    base *= np.array([1.08, 1.0, 0.92], np.float32)
    top = np.clip(1 - yy / (h * 0.28), 0, 1) ** 1.5
    base *= (1 - 0.55 * top)[..., None]
    b = np.zeros((h, w), np.float32)
    for _ in range(26):
        cx, cy, rr = r.uniform(0, w), r.uniform(0, h * 0.14), r.uniform(18, 46)
        cv2.circle(b, (int(cx), int(cy)), int(rr), float(r.uniform(.4, 1)), -1, cv2.LINE_AA)
    b = cv2.GaussianBlur(b, (0, 0), 3)
    base += b[..., None] * np.array([230, 160, 80], np.float32) * 0.5
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(out)
scene(1152, 2048, 1, sys.argv[1]); scene(1728, 1296, 2, sys.argv[2])
