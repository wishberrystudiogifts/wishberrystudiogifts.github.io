#!/usr/bin/env python3
# 60th "Zdravica": the scene, graded for candlelight (the tall source came out more evenly lit than the wide one).
# usage: build_scene_toast.py SRC_TALL SRC_WIDE OUT
import sys, os, numpy as np, cv2
from PIL import Image
st, sw, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
def grade(im, expo, warm, vig, cy=0.55, lift=0.0):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255; h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx / w - 0.5) / 0.75, (yy / h - cy) / 0.72)
    v = 1 - vig * np.clip(r - 0.35, 0, 1.2) ** 1.6
    a = a ** 1.06 * expo * v[..., None] * np.array([1 + warm, 1 + warm * 0.25, 1 - warm * 1.1], np.float32)
    a = a + lift * (1 - a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
t = grade(Image.open(st), 0.90, 0.045, 0.62); t.save(os.path.join(OUT, 'bg.jpg'), quality=88, optimize=True, progressive=True)
w = grade(Image.open(sw), 0.98, 0.0, 0.30, cy=0.5); w.save(os.path.join(OUT, 'bg-wide-16x9.jpg'), quality=88, optimize=True, progressive=True)
for f in os.listdir(OUT): print(f, os.path.getsize(os.path.join(OUT, f)))
