#!/usr/bin/env python3
# 70th "The Long Lunch": the ONE lemon on the right branch - first only a cobalt brush outline (our own ComfyUI painting,
# cut_70.py ink), then the same drawing with the fruit washed in lemon yellow (the wash is computed: the area the outline
# encloses, a wet edge, uneven pigment, one sliver of bare paper as the highlight). Both 168 x 150 (56 x 50 card units x 3).
# usage: build_lemon_70.py LEMON_INK.png OUT_OUTLINE.png OUT_FILL.png [flip]
import sys, numpy as np, cv2
from PIL import Image
src, o1, o2 = sys.argv[1:4]
im = Image.open(src).convert('RGBA')
if len(sys.argv) > 4: im = im.transpose(Image.FLIP_LEFT_RIGHT)           # the stalk toward the stem it hangs from
im = im.crop(im.getbbox()); BW, BH = 168 * 4, 150 * 4                      # work at x4, then down
k = min((BW - 24) / im.width, (BH - 24) / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
cv_ = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); cv_.alpha_composite(im, ((BW - im.width) // 2, (BH - im.height) // 2))
a = np.asarray(cv_).astype(np.float32) / 255; al = a[..., 3]
ink = cv2.morphologyEx((al > 0.22).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
n, lab, st, _ = cv2.connectedComponentsWithStats(1 - ink, 4)
brd = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))); inner = [i for i in range(1, n) if i not in brd]
big = max(inner, key=lambda i: st[i, cv2.CC_STAT_AREA]); fruit = (lab == big).astype(np.uint8)          # what the outline encloses
fruit = cv2.dilate(fruit, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))                          # the wash runs under the line
r = np.random.default_rng(3); H, W = fruit.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
soft = cv2.GaussianBlur(fruit.astype(np.float32), (0, 0), 2.0)
n1 = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 26); n1 /= n1.std()
n2 = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 2.2); n2 /= n2.std()
dist = cv2.distanceTransform(fruit, cv2.DIST_L2, 5); wet = np.exp(-dist / 9.0)                            # pigment gathers at the wet edge
ys, xs = np.where(fruit > 0); cx, cy, rw, rh = xs.mean(), ys.mean(), np.ptp(xs) / 2, np.ptp(ys) / 2
hl = np.exp(-((((xx - (cx - 0.42 * rw)) * 0.80 + (yy - (cy - 0.36 * rh)) * 0.60) / (0.30 * rw)) ** 2 + (((yy - (cy - 0.36 * rh)) * 0.80 - (xx - (cx - 0.42 * rw)) * 0.60) / (0.075 * rh)) ** 2))   # a sliver of bare paper
dens = np.clip(0.88 + 0.07 * n1 + 0.03 * n2 + 0.12 * wet, 0, 1) * soft * (1 - 0.92 * np.clip(hl * 1.6, 0, 1))
lit = np.clip(0.5 + 0.5 * n1 - 0.35 * wet, 0, 1)[..., None]
yel = np.array([234, 180, 30], np.float32) / 255 * (1 - lit) + np.array([246, 202, 54], np.float32) / 255 * lit   # around #F2C230
# outline over the wash
oa = al[..., None]; wa = dens[..., None]
rgb = (a[..., :3] * oa + yel * wa * (1 - oa)); A = oa + wa * (1 - oa); rgb = rgb / np.maximum(A, 1e-4)
def save(rgb_, A_, out):
    x = Image.fromarray((np.clip(np.dstack([rgb_, A_[..., 0]]), 0, 1) * 255).astype(np.uint8), 'RGBA').resize((168, 150), Image.LANCZOS); x.save(out); print(out, x.size)
save(a[..., :3], oa, o1); save(rgb, A, o2)
