#!/usr/bin/env python3
# 40th: hides what is not teal felt in a corner of a scene (the edge of the mat / table) or a small spot, by copying felt from a
# place DX px to the side (same height = same lamp light), with a feathered mask. usage: fix_felt_40.py IN OUT x0 y0 x1 y1 DX [mode]
#   mode 'edge' (default): mask = pixels in the box that are not teal felt (red >= blue or very dark), grown and feathered
#   mode 'box': the whole box (feathered) - for a spot
import sys, numpy as np, cv2
from PIL import Image
IN, OUT = sys.argv[1], sys.argv[2]; x0, y0, x1, y1, DX = map(int, sys.argv[3:8]); mode = sys.argv[8] if len(sys.argv) > 8 else 'edge'
a = np.asarray(Image.open(IN).convert('RGB')).astype(np.float32); h, w = a.shape[:2]
m = np.zeros((h, w), np.float32)
if mode == 'box': m[y0:y1, x0:x1] = 1
else:
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bad = ((r >= b * 0.92) | ((r + g + b) < 60)).astype(np.float32)
    m[y0:y1, x0:x1] = bad[y0:y1, x0:x1]
    m = cv2.dilate(m, np.ones((25, 25), np.uint8))
    # everything between the bad pixels and the corner too (the edge is a band; below / left of it is table)
    for yy in range(y0, y1):
        xs = np.where(m[yy, x0:x1] > 0)[0]
        if len(xs): m[yy, x0:x0 + xs.max() + 1] = 1
m = cv2.GaussianBlur(m, (0, 0), 9); m = np.clip(m * 1.3, 0, 1)
src = np.roll(a, -DX, axis=1)
# match the brightness of the copied felt to the felt just outside the mask (a slow gradient, so one gain per row band)
out = a * (1 - m[..., None]) + src * m[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print('masked px', int((m > 0.5).sum()))
