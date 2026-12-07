#!/usr/bin/env python3
# 70th: a cut-out, normalised leaf (make_sprig_70.py norm) still carries a pale grey rim of the photograph's own shadow.
# Only what is clearly GREEN stays (one filled shape), so no light halo shows on the blue envelope or the stone.
# usage: clean_leaf_70.py SRC.png OUT.png
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32) / 255
rgb = a[..., :3]; mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / (mx + 1e-4)
green = ((sat > 0.22) & (rgb[..., 1] >= rgb[..., 0]) & (rgb[..., 1] > rgb[..., 2])).astype(np.uint8)
green = cv2.morphologyEx(green, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
n, lab, st, _ = cv2.connectedComponentsWithStats(green, 8); green = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
cnt, _ = cv2.findContours(green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); green[:] = 0; cv2.drawContours(green, cnt, -1, 1, -1)
al = np.minimum(a[..., 3], cv2.GaussianBlur(green.astype(np.float32), (0, 0), 1.0))
im = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA'); im = im.crop(im.getbbox()); im.save(sys.argv[2]); print(sys.argv[2], im.size)
