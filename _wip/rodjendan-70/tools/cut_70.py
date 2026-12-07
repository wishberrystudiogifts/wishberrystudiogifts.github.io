#!/usr/bin/env python3
# 70th "The Long Lunch": cutting our own ComfyUI pictures out of their plain backgrounds (the cases cut_props_70.py does
# not cover: WHITE objects and painted pictures).
#   chroma SRC OUT.png        a white glazed object on a GREEN backdrop (the ceramic seal stamp): alpha from "how green",
#                             green spill taken out of the glaze, the photograph's own shadow dropped
#   dark SRC OUT.png          a pale object on BLACK (the white blossom): the black reached from the border is background
#   tile SRC OUT.png [side]   one square tile on a dark ground -> the tile alone, squared up (default 720 px)
#   ink SRC OUT.png           blue brush painting on WHITE paper -> the paint alone (alpha = how much pigment), so it can lie
#                             on our own card paper; the paper's white never comes along
#   split SRC.png PREFIX      an RGBA cut-out with several separate things -> PREFIX-1.png, PREFIX-2.png ... (largest first)
import sys, numpy as np, cv2
from PIL import Image
mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
def border_med(a, n=10): return np.median(np.concatenate([a[:n].reshape(-1, a.shape[2]), a[-n:].reshape(-1, a.shape[2]), a[:, :n].reshape(-1, a.shape[2]), a[:, -n:].reshape(-1, a.shape[2])]), 0)
def biggest(mask, keep_rel=0.03):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8); keep = np.zeros(mask.shape, np.uint8)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > keep_rel * big: keep[lab == i] = 1
    return keep
def crop_save(rgb, al, out, pad=4):
    ys, xs = np.where(al > 0.04); y0, y1, x0, x1 = max(ys.min() - pad, 0), ys.max() + 1 + pad, max(xs.min() - pad, 0), xs.max() + 1 + pad
    im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), np.clip(al, 0, 1)])[y0:y1, x0:x1] * 255).astype(np.uint8), 'RGBA'); im.save(out); print(out, im.size)

if mode == 'split':
    im = Image.open(src).convert('RGBA'); a = np.asarray(im); n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8), 8)
    order = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA]); k = 0
    for i in order:
        if st[i, cv2.CC_STAT_AREA] < 0.08 * st[order[0], cv2.CC_STAT_AREA]: break
        k += 1; m = cv2.dilate((lab == i).astype(np.uint8), np.ones((5, 5), np.uint8)); b = a.copy(); b[..., 3] = b[..., 3] * m
        x, y, w, h = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_TOP], st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
        Image.fromarray(b[max(y - 4, 0):y + h + 4, max(x - 4, 0):x + w + 4], 'RGBA').save('%s-%d.png' % (out, k)); print('%s-%d.png' % (out, k), w, h)
    sys.exit(0)

a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
if mode == 'chroma':
    # White glazed porcelain mirrors the green backdrop (the middle of the handle is as green as the backdrop, only darker),
    # so colour alone cannot key it. The object is found by SHAPE: (1) the bright green reached from the border is backdrop;
    # (2) above the brass head everything else is the handle; (3) the head itself = the convex hull of what is surely not
    # green there (its lower rim mirrors the floor and would leak into the stamp's shadow). Then the green is taken out:
    # a mirrored backdrop becomes a neutral reflection of the same brightness (porcelain) or brass-coloured (the head).
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    key = g - np.maximum(r, b)
    bgk = float(np.median(border_med(key[..., None]))); bgl = float(np.median(border_med(lum[..., None])))
    bgm = ((key > 0.80 * bgk) & (lum > 0.80 * bgl)).astype(np.uint8)
    n, lab = cv2.connectedComponents(bgm, connectivity=4)
    brd = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); brd = brd[brd != 0]
    notbg = (~np.isin(lab, brd)).astype(np.uint8)
    yellow = ((r - b > 0.12) & (key < 0.05) & (notbg > 0))
    rows = np.where(yellow.sum(1) >= 8)[0]; y0 = int(rows.min())                       # the top of the brass head
    obj = np.zeros_like(notbg); top = notbg.copy(); top[y0:] = 0
    top = biggest(cv2.morphologyEx(top, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), 0.5)
    sure = (((key < 0.03) | (r - b > 0.06)) & (notbg > 0)); sure[:y0] = False        # brass keeps red far above blue even where it mirrors the green floor
    sure = biggest(cv2.morphologyEx(sure.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), 0.02)
    hull = cv2.convexHull(np.argwhere(sure > 0)[:, ::-1].astype(np.int32)); head = np.zeros_like(notbg); cv2.fillConvexPoly(head, hull, 1)
    obj = np.maximum(top, head)
    cnt, _ = cv2.findContours(obj, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); obj[:] = 0; cv2.drawContours(obj, cnt, -1, 1, -1)   # no holes
    obj = cv2.erode(obj, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))                 # one pixel in: no green rim
    al = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), 1.0)
    spill = np.clip(key / (0.55 * bgk), 0, 1)[..., None]
    brass = a[yellow].mean(0); brass = brass / (brass @ np.array([0.299, 0.587, 0.114], np.float32))
    neutral = lum[..., None] * np.array([0.985, 1.0, 1.02], np.float32)                           # porcelain: a cool neutral reflection
    neutral[y0:] = (lum[y0:, :, None] * brass)                                                    # the head: brass
    rgb = a * (1 - spill) + neutral * spill
    inner = cv2.erode(obj, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    num = cv2.GaussianBlur(rgb * inner[..., None], (0, 0), 3); den = cv2.GaussianBlur(inner, (0, 0), 3)[..., None] + 1e-4
    edge = np.clip(1 - cv2.GaussianBlur(inner, (0, 0), 1.2), 0, 1)[..., None]
    rgb = rgb * (1 - edge) + (num / den) * edge
    crop_save(rgb, al, out)
elif mode == 'dark':
    lum = a.max(2); bgm = (lum < 0.16).astype(np.uint8)
    n, lab = cv2.connectedComponents(bgm, connectivity=4)
    brd = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); brd = brd[brd != 0]
    obj = biggest(~np.isin(lab, brd), 0.2); obj = cv2.erode(obj, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    al = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), 1.0)
    inner = cv2.erode(obj, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    num = cv2.GaussianBlur(a * inner[..., None], (0, 0), 3); den = cv2.GaussianBlur(inner, (0, 0), 3)[..., None] + 1e-4
    edge = np.clip(1 - cv2.GaussianBlur(inner, (0, 0), 1.2), 0, 1)[..., None]
    crop_save(a * (1 - edge) + (num / den) * edge, al, out)
elif mode == 'tile':
    side = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32); bg = float(np.median(border_med(lum[..., None])))
    m = biggest((lum > bg + 0.22 * (np.percentile(lum, 90) - bg)), 0.5)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); c = max(cnt, key=cv2.contourArea)
    # the four corners of the tile (it is photographed almost square on): extreme points along the diagonals
    pts = c.reshape(-1, 2).astype(np.float32); s_ = pts.sum(1); d_ = pts[:, 0] - pts[:, 1]
    quad = np.array([pts[s_.argmin()], pts[d_.argmax()], pts[s_.argmax()], pts[d_.argmin()]], np.float32)
    cen = quad.mean(0); quad = cen + (quad - cen) * float(__import__("os").environ.get("TILE_K", 1.0))                                        # a hair inside: no dark rim, the page rounds the corners
    Mx = cv2.getPerspectiveTransform(quad, np.array([[0, 0], [side, 0], [side, side], [0, side]], np.float32))
    t = cv2.warpPerspective(a, Mx, (side, side), flags=cv2.INTER_AREA)
    Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)).save(out); print(out, quad.round().tolist())
elif mode == 'ink':
    paper = np.percentile(a.reshape(-1, 3), 99, axis=0)                                           # the paper's white
    d = np.clip((paper - a) / paper, 0, 1)                                                        # how much each channel is absorbed
    al = np.clip(d.max(2) * 1.12 - 0.035, 0, 1)                                                   # pigment density (red is absorbed most by cobalt)
    al = al * (cv2.GaussianBlur((al > 0.10).astype(np.float32), (0, 0), 2.0) > 0.02)               # drop the paper's faint grain
    rgb = np.clip((a - paper * (1 - al[..., None])) / np.maximum(al[..., None], 0.12), 0, 1)       # un-premultiplied paint colour
    core = np.percentile(a[al > 0.6], 50, axis=0) if (al > 0.6).any() else np.array([0.12, 0.25, 0.48])
    thin = np.clip((0.35 - al) / 0.25, 0, 1)[..., None]; rgb = rgb * (1 - thin) + core * thin      # the faintest wash keeps the paint's hue
    crop_save(rgb, al, out, pad=6)
