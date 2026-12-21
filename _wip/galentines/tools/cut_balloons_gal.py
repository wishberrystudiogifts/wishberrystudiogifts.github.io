#!/usr/bin/env python3
# Galentine's "Love Is in the Air" (21 Dec 2026): cuts the three heart foil balloons (cherry red, hot pink, blush) out of ONE studio
# picture on white (HF Z-Image-Turbo, seed 211221, 1872 x 1248). The wall shadows (soft, pinkish grey) and the white ribbons are
# NOT part of the cut-out: the page draws its own ribbon and its own shadow on the cloth.
# Method: a balloon pixel is both REDDER (Lab a*) and more SATURATED than the wall and its shadow (either test alone took a piece
# of shadow; GrabCut grew into the shadows too - not used). Holes (white highlights of the foil) are filled, the mask is smoothed
# and tightened by 2 px, and every edge pixel takes the colour of the nearest INSIDE pixel, so no white rim is left.
# usage: cut_balloons_gal.py SRC OUT_DIR
import sys, os
import numpy as np, cv2
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
im = np.asarray(Image.open(SRC).convert('RGB')); H, W = im.shape[:2]
bgr = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
A = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 1] - 128.0   # Lab a*: wall 0..2, grey shadow <= 6, foil >= 11
SAT = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)[..., 1] / 255
BOXES = {'red': (60, 200, 655, 860), 'pink': (655, 200, 1215, 860), 'blush': (1222, 200, 1790, 880)}   # x0, y0, x1, y1 (generous)
TH = {'red': (9.0, 0.30), 'pink': (9.0, 0.24), 'blush': (11.5, 0.125)}
EL = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
for name, (x0, y0, x1, y1) in BOXES.items():
    ta, ts = TH[name]
    m = ((A[y0:y1, x0:x1] > ta) & (SAT[y0:y1, x0:x1] > ts)).astype(np.uint8); h, w = m.shape
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, EL(3))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8); k = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]); m = (lab == k).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, EL(11))
    ff = m.copy(); m2 = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 2); m = ((ff != 2) | (m == 1)).astype(np.uint8)   # highlights = holes
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6) > 0.5).astype(np.uint8)            # smooth the outline
    m = cv2.erode(m, EL(5))
    al = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
    inner = cv2.erode(m, EL(7))
    rgb = im[y0:y1, x0:x1].astype(np.float32)
    # nearest inside pixel for every pixel (labels of the distance transform)
    dist, labels = cv2.distanceTransformWithLabels((1 - inner).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(inner); lut = np.zeros((labels.max() + 1, 3), np.float32); lut[labels[ys, xs]] = rgb[ys, xs]
    rgb2 = np.where(inner[..., None] == 1, rgb, lut[labels])
    rgb2 = np.where(inner[..., None] == 1, rgb2, cv2.GaussianBlur(rgb2, (0, 0), 1.2))
    out = np.dstack([np.clip(rgb2, 0, 255), np.clip(al, 0, 1) * 255]).astype(np.uint8)
    pil = Image.fromarray(out, 'RGBA'); bb = pil.getbbox(); pil = pil.crop(bb)
    pil.save(os.path.join(OUT, 'balloon-' + name + '.png'), optimize=True)
    print(name, pil.size)
