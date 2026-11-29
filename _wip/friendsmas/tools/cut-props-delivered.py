# Friendsmas "Delivered": cuts the Santa hat and the stickers out of their grey backgrounds (our own pictures).
#   python3 cut-props-delivered.py <gen dir> <out dir>
import sys, numpy as np, cv2
from PIL import Image
GEN, OUT = sys.argv[1], sys.argv[2]
def grab(img, sure_fg, prob_fg, sure_bg, it=5):
    m = np.full(img.shape[:2], cv2.GC_PR_BGD, np.uint8)
    m[prob_fg] = cv2.GC_PR_FGD; m[sure_fg] = cv2.GC_FGD; m[sure_bg] = cv2.GC_BGD
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, m, None, bgd, fgd, it, cv2.GC_INIT_WITH_MASK)
    return ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8) * 255
def finish(img, mask, name, pad=6, soften=1.0, decont=None):
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); mask = (lab == k).astype(np.uint8) * 255
    inv = cv2.bitwise_not(mask); ff = inv.copy(); cv2.floodFill(ff, None, (0, 0), 0); mask = cv2.bitwise_or(mask, ff)          # holes filled
    a = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (0, 0), soften)
    x, y, w, h = cv2.boundingRect(mask); x = max(0, x - pad); y = max(0, y - pad); w = min(img.shape[1] - x, w + 2 * pad); h = min(img.shape[0] - y, h + 2 * pad)
    rgb = img.copy()
    if decont is not None:                               # colour at the rim comes from inside the object, not from the grey background
        inner = cv2.erode(mask, np.ones((7, 7), np.uint8)); src = cv2.inpaint(img, cv2.bitwise_not(inner), 4, cv2.INPAINT_TELEA) if False else None
        blur = cv2.blur(img.astype(np.float32) * (inner[..., None] / 255.0), (15, 15)); wgt = cv2.blur(inner.astype(np.float32) / 255.0, (15, 15))[..., None]
        fillc = blur / np.maximum(wgt, 1e-3); rim = (inner == 0)[..., None]
        rgb = np.where(rim, fillc, img).astype(np.uint8)
    out = cv2.cvtColor(np.dstack([rgb, a])[y:y + h, x:x + w], cv2.COLOR_BGRA2RGBA)
    Image.fromarray(out).save(OUT + '/' + name); print(name, out.shape)
# ---- hat
im = cv2.imread(GEN + '/hat-512.webp'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
red = (hsv[..., 1] > 120) & (hsv[..., 2] > 80)
white = (hsv[..., 2] > 236) & (hsv[..., 1] < 22)
box = np.zeros(im.shape[:2], bool); box[250:880, 110:930] = True
sure = (red | white) & box; sure = cv2.erode(sure.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
prob = cv2.dilate((red | white).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
finish(im, grab(im, sure, prob & box, ~box), 'hat.png', soften=1.4, decont=True)
# ---- stickers: white-bordered shapes on mid grey
im = cv2.imread(GEN + '/stickers-513.webp'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
fg = ((hsv[..., 2] > 222) | (hsv[..., 1] > 55) | (hsv[..., 2] < 75)).astype(np.uint8) * 255      # white rim, colour, black outline - never the grey shadow
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(fg)
order = sorted([i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 12000], key=lambda i: (cen[i][1] > 512, cen[i][0]))
for j, i in enumerate(order):
    m = (lab == i).astype(np.uint8) * 255
    finish(im, m, 'sticker-%d.png' % j, pad=4, soften=0.9, decont=True)
