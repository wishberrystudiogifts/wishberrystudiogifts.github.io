#!/usr/bin/env python3
# 70th: the chosen tall scene shows the edge of the stone and a dark wedge of blurred garden in the top-left corner
# (the brief: the stone is the only ground and runs out of the frame on all four sides). The wedge is replaced by the
# stone next to it (smooth inpainting - that part of the picture is out of focus anyway) plus the photograph's own grain.
# usage: fix_corner_70.py SRC OUT [x_max y_max]   (the wedge lies inside 0..x_max, 0..y_max)
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; XM = int(sys.argv[3]) if len(sys.argv) > 3 else 330; YM = int(sys.argv[4]) if len(sys.argv) > 4 else 170
a = cv2.cvtColor(np.asarray(Image.open(src).convert('RGB')), cv2.COLOR_RGB2BGR)
lum = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
ref = float(np.median(lum[YM + 40:YM + 160, 20:XM]))                       # the sunlit stone just below
m = np.zeros(lum.shape, np.uint8); m[:YM, :XM] = (lum[:YM, :XM] < ref - 28).astype(np.uint8)
n, lab = cv2.connectedComponents(m, connectivity=8); keep = np.zeros_like(m)
if lab[0, 0]: keep[lab == lab[0, 0]] = 1                                    # only the wedge that touches the corner
keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
r = cv2.inpaint(a, keep * 255, 9, cv2.INPAINT_TELEA)
soft = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 6)[..., None]
g = np.random.default_rng(7).standard_normal(a.shape[:2]).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 0.8) * 2.2
r = np.clip(r.astype(np.float32) + (g * soft[..., 0])[..., None], 0, 255)
res = a.astype(np.float32) * (1 - soft) + r * soft
Image.fromarray(cv2.cvtColor(np.clip(res, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).save(out); print('wedge px', int(keep.sum()))
