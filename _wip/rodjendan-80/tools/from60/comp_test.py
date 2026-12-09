#!/usr/bin/env python3
# quick check: the closed envelope laid on the scene with the table's perspective (not a product file)
# usage: comp_test.py scene.png closed.png out.jpg cx cy width ratio [grade]
import sys, numpy as np, cv2
from PIL import Image
scene, env, out, cx, cy, wd, ratio = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
bg = np.asarray(Image.open(scene).convert('RGB')).astype(np.float32)
e = np.asarray(Image.open(env).convert('RGBA')).astype(np.float32)
eh, ew = e.shape[:2]; hgt = wd * eh / ew * ratio; k = 0.045
src = np.float32([[0, 0], [ew, 0], [ew, eh], [0, eh]])
dst = np.float32([[cx - wd / 2 * (1 - k), cy - hgt / 2], [cx + wd / 2 * (1 - k), cy - hgt / 2], [cx + wd / 2 * (1 + k), cy + hgt / 2], [cx - wd / 2 * (1 + k), cy + hgt / 2]])
M = cv2.getPerspectiveTransform(src, dst)
w = cv2.warpPerspective(e, M, (bg.shape[1], bg.shape[0]), flags=cv2.INTER_AREA)
a = w[..., 3:] / 255
sh = cv2.GaussianBlur(np.roll(np.roll(a[..., 0], 14, 0), 4, 1), (0, 0), 16) * 0.55 + cv2.GaussianBlur(np.roll(a[..., 0], 3, 0), (0, 0), 2.5) * 0.5
bg = bg * (1 - np.clip(sh, 0, 0.85) * (1 - a[..., 0]))[..., None]
res = bg * (1 - a) + w[..., :3] * a
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out, quality=90)
