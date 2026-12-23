#!/usr/bin/env python3
# Galentine's (23 Dec 2026, from make_writein_s40.py): the write-in card for the package (files 02-04): the card art without words
# (face-bg.jpg) + small Figtree capitals and blank lines to write on, inside the page's own text zone (y 272..616, x 62..418 of
# 480 x 672): "THE PARTY" over one long line (the place of "Brunch"), then DATE, TIME, PLACE (two lines), RSVP TO. "xoxo" stays.
# Rows are 46 units (0.48 in) apart - room for a hand. usage: make_writein_gal.py FACEDIR FONTDIR -> FACEDIR/face-writein.jpg + .png (1500 x 2100)
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FACE, F = sys.argv[1:3]; K = 1500 / 480; INK = (96, 22, 38); CHERRY = (200, 34, 50)
src = Image.open(os.path.join(FACE, 'face-bg.jpg')).convert('RGB'); assert src.size == (1500, 2100), src.size
im = src.copy(); d = ImageDraw.Draw(im)
f = ImageFont.truetype(os.path.join(F, 'Figtree[wght].ttf'), round(12 * K)); f.set_variation_by_axes([700]); TR = .2
def tw(t): return sum(d.textlength(c, font=f) for c in t) + TR * f.size * (len(t) - 1)
def text(x, base, t, col):
    for c in t: d.text((x, base * K), c, font=f, fill=col, anchor='ls'); x += d.textlength(c, font=f) + TR * f.size
    return x
def line(x0, x1, base): d.line([(x0, base * K + 1), (x1, base * K + 1)], fill=INK, width=3)
X0, X1 = 68 * K, 412 * K
text(750 - tw('THE PARTY') / 2, 284, 'THE PARTY', CHERRY); line(100 * K, 380 * K, 338)
for i, l in enumerate(('DATE', 'TIME', 'PLACE', None, 'RSVP TO')):
    b = 390 + i * 46
    line((text(X0, b, l, INK) + 5 * K) if l else X0, X1, b)
# safe zone: everything added (and "xoxo") at least 0.3 in = 90 px from the trim; the red block and its varnish hearts bleed on purpose
diff = np.abs(np.asarray(im).astype(int) - np.asarray(src).astype(int)).sum(2) > 30; ys, xs = np.nonzero(diff)
print('added marks x %d..%d y %d..%d' % (xs.min(), xs.max(), ys.min(), ys.max())); assert xs.min() >= 90 and xs.max() <= 1410 and ys.max() <= 2010
a = np.asarray(src).astype(int)[1850:2100]; m = (a[..., 1] < 215) & (a[..., 0] > 225); yy = np.nonzero(m)[0]; print('xoxo bottom', 1850 + yy.max(), '-> %.3f in from the trim' % ((2100 - 1850 - yy.max()) / 300))
im.save(os.path.join(FACE, 'face-writein.jpg'), quality=95, subsampling=0); im.save(os.path.join(FACE, 'face-writein.png'), optimize=True)
