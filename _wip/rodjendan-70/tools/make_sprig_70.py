#!/usr/bin/env python3
# 70th "The Long Lunch": the detail under the seal - two lemon leaves and one white blossom (our own ComfyUI photographs,
# cut out) laid out on the envelope's 430 x 312 units (x 3 px), their stem ends hidden under the wax.
#   norm SRC.png OUT.png [flip]            a cut-out leaf turned so that it lies horizontally, the TIP to the right (flip = turn round)
#   sprig LEAF_A.png LEAF_B.png BLOSSOM.png OUT.png     (leaves already normalised: tip to the right)
#        env: LA_DEG (163) LB_DEG (-16) LEAF_LEN (86) BL_SIZE (30) BL_DX (-25) BL_DY (29)
import sys, os, numpy as np, cv2
from PIL import Image
E = lambda k, d: float(os.environ.get(k, d))
if sys.argv[1] == 'norm':
    im = Image.open(sys.argv[2]).convert('RGBA'); a = np.asarray(im); ys, xs = np.where(a[..., 3] > 60)
    pts = np.stack([xs, ys], 1).astype(np.float32); mean = pts.mean(0); _, _, vt = np.linalg.svd(pts - mean, full_matrices=False)
    ang = np.degrees(np.arctan2(vt[0, 1], vt[0, 0]))
    big = Image.new('RGBA', (im.width * 2, im.height * 2), (0, 0, 0, 0)); big.alpha_composite(im, (im.width // 2, im.height // 2))
    r = big.rotate(ang, resample=Image.BICUBIC, expand=True); r = r.crop(r.getbbox())
    # the tip is the end where the leaf is narrowest far from the middle: compare the widths of the two outer fifths
    al = np.asarray(r)[..., 3] > 60; w = al.sum(0).astype(np.float32); n = len(w) // 5
    if w[:n].mean() > w[-n:].mean(): r = r.transpose(Image.ROTATE_180)       # the thin stem end goes LEFT (the stalk is thinner than the tip)
    if len(sys.argv) > 4: r = r.transpose(Image.ROTATE_180)
    r.save(sys.argv[3]); print(sys.argv[3], r.size, 'angle %.1f' % ang); sys.exit(0)
LA, LB, BL, OUT = sys.argv[2:6]
S = 3; W, H = 430, 312; SC = (215.0, 168.0)
lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
def put_leaf(src, deg, ln, back=10.0):
    im = Image.open(src).convert('RGBA'); k = ln * S / im.width; im = im.resize((round(ln * S), max(1, round(im.height * k))), Image.LANCZOS)
    d = 2 * im.width + 8; pad = Image.new('RGBA', (d, d), (0, 0, 0, 0)); pad.paste(im, (d // 2 - round(back * S), d // 2 - im.height // 2))   # the stem end a little behind the centre
    pad = pad.rotate(-deg, resample=Image.BICUBIC, center=(d / 2, d / 2))
    lay.alpha_composite(pad, (round(SC[0] * S - d / 2), round(SC[1] * S - d / 2)))
put_leaf(LA, E('LA_DEG', 163), E('LEAF_LEN', 86)); put_leaf(LB, E('LB_DEG', -16), E('LEAF_LEN', 86) * 0.93)
b = Image.open(BL).convert('RGBA'); sz = round(E('BL_SIZE', 30) * S); k = sz / max(b.size); b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS).rotate(E('BL_ROT', 12), resample=Image.BICUBIC, expand=True)
# the blossom's small shadow on the leaves and the paper (sun from the upper left)
ba = np.asarray(b).astype(np.float32)[..., 3] / 255; sh = cv2.GaussianBlur(np.roll(np.roll(np.pad(ba, 12), 4, 0), 3, 1), (0, 0), 2.4) * 0.34
shim = Image.fromarray(np.dstack([np.zeros(sh.shape + (3,)) + 30, sh * 255]).astype(np.uint8), 'RGBA')
bx, by = round((SC[0] + E('BL_DX', -25)) * S - b.width / 2), round((SC[1] + E('BL_DY', 29)) * S - b.height / 2)
lay.alpha_composite(shim, (bx - 12, by - 12)); lay.alpha_composite(b, (bx, by))
lay.save(OUT); print(OUT, lay.size)
