#!/usr/bin/env python3
# Galentine's "Love Is in the Air" (24 Dec 2026): the upright scene, retouched. Fresh eye 2/2: "behind the red balloon's neck a
# curled ribbon of the pink balloon lies on the cloth - it reads as a torn-off piece of OUR ribbon". The loose strands on the
# cloth are replaced by the cloth itself: the same gingham from just below, brought to the right size and place (the checks
# grow toward the lens, so the source is searched over shift and scale against a ring round the patch) and to the patch's own
# light. The little loop at the pink balloon's knot stays (it belongs to that balloon).
# usage: retouch_scene_gal.py SRC.webp OUT.png [CHECK.jpg]
import sys, numpy as np, cv2
from PIL import Image
src = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
H, W = src.shape[:2]
m = np.zeros((H, W), np.uint8)
for pts, wd in (([(541, 650), (548, 668), (544, 690), (528, 712), (540, 722), (562, 700), (570, 690)], 30),
                ([(590, 730), (612, 706), (640, 676), (668, 648), (688, 630)], 30),
                ([(596, 728), (622, 742), (652, 756)], 26)):
    cv2.polylines(m, [np.asarray(pts, np.int32)], False, 255, wd, cv2.LINE_AA)
m[:649] = np.where(np.arange(W)[None, :] < 610, 0, m[:649])            # keep the loop at the knot
m = (m > 40).astype(np.uint8)
x0, x1, y0, y1 = 480, 730, 610, 790
ring = cv2.dilate(m, np.ones((31, 31), np.uint8)) - cv2.dilate(m, np.ones((5, 5), np.uint8))
gray = cv2.cvtColor(src.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
hp = gray - cv2.GaussianBlur(gray, (0, 0), 14)
yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
R = ring[y0:y1, x0:x1].astype(bool); T = hp[y0:y1, x0:x1]
best = (1e18, 0, 0, 1)
for s in np.arange(1.0, 1.10, 0.01):
    for dy in range(110, 200, 2):
        for dx in range(-24, 25, 2):
            mx = (cx + (xx - cx) * s + dx).astype(np.float32); my = (cy + (yy - cy) * s + dy).astype(np.float32)
            if my.max() >= H - 1: continue
            P = cv2.remap(hp, mx, my, cv2.INTER_LINEAR)
            e = float(((P - T)[R] ** 2).mean())
            if e < best[0]: best = (e, dx, dy, s)
e, dx, dy, s = best
for s2 in np.arange(s - 0.008, s + 0.009, 0.004):                        # refine
    for dy2 in np.arange(dy - 2, dy + 2.1, 0.5):
        for dx2 in np.arange(dx - 2, dx + 2.1, 0.5):
            mx = (cx + (xx - cx) * s2 + dx2).astype(np.float32); my = (cy + (yy - cy) * s2 + dy2).astype(np.float32)
            P = cv2.remap(hp, mx, my, cv2.INTER_LINEAR); e2 = float(((P - T)[R] ** 2).mean())
            if e2 < best[0]: best = (e2, dx2, dy2, s2)
e, dx, dy, s = best; print('best: rms', round(e ** 0.5, 2), 'dx', dx, 'dy', dy, 'scale', round(float(s), 3))
mx = (cx + (xx - cx) * s + dx).astype(np.float32); my = (cy + (yy - cy) * s + dy).astype(np.float32)
patch = cv2.remap(src, mx, my, cv2.INTER_CUBIC)
# the patch's own light: low frequencies of the target (the masked part filled in from around) over those of the source
tgt = src[y0:y1, x0:x1].copy(); mm = m[y0:y1, x0:x1]
fill = cv2.inpaint(tgt.astype(np.uint8), cv2.dilate(mm, np.ones((9, 9), np.uint8)), 9, cv2.INPAINT_TELEA).astype(np.float32)
lo_t = cv2.GaussianBlur(fill, (0, 0), 22); lo_p = cv2.GaussianBlur(patch, (0, 0), 22)
patch = patch * (lo_t / np.maximum(lo_p, 1))
a = cv2.GaussianBlur(cv2.dilate(mm, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3.2)[..., None]
out = src.copy(); out[y0:y1, x0:x1] = tgt * (1 - a) + patch * a
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
if len(sys.argv) > 3:
    c = np.hstack([src[520:900, 380:820], out[520:900, 380:820]]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((1320, 570), Image.LANCZOS).save(sys.argv[3], quality=92)
