#!/usr/bin/env python3
# Surprise 40th "Top Secret" (20 Dec 2026, from make_writein_40.py): the write-in card for the package (files 02-04): the card art
# (face-full.jpg = face-bg.jpg + the TOP SECRET stamp) + typed labels and blank lines to write on, in the text zone y 270..590,
# x 78..402 of the 480 x 672 card: OPERATION + a long line + "'s 40th"; DATE, GUESTS ARRIVE BY, WALKS IN AT, LOCATION, RSVP TO;
# at the bottom the red pen line "Shhh... it's a surprise!". Labels Cutive Mono #2a2422, thin lines #2a2422, lines 34 units
# (0.354 in) apart (0.349 in after the 98.5 % safe-zone scale). usage: make_writein_s40.py FACEDIR FONTDIR  -> FACEDIR/face-writein.jpg + .png (1500 x 2100)
import sys, os
from PIL import Image, ImageDraw, ImageFont
FACE, F = sys.argv[1:3]; K = 1500 / 480
INK = (42, 36, 34); NAVY = (30, 42, 82); RED = (184, 36, 30)
im = Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB'); assert im.size == (1500, 2100), im.size
d = ImageDraw.Draw(im)
def f(n, s): return ImageFont.truetype(os.path.join(F, n), round(s * K))
MONO = 'CutiveMono-Regular.ttf'
def tw(t, fnt, track): return sum(d.textlength(c, font=fnt) for c in t) + track * fnt.size * (len(t) - 1)
def text(x, base, t, fnt, col, track=0.0):   # x in px, base = baseline in units
    for c in t: d.text((x, base * K), c, font=fnt, fill=col, anchor='ls'); x += d.textlength(c, font=fnt) + track * fnt.size
    return x
def line(x0, x1, base, w=2): d.line([(x0, base * K + 1), (x1, base * K + 1)], fill=INK, width=w)
X0, X1 = 90 * K, 390 * K
# OPERATION: the label centred, then a long line + "'s 40th" in the name's lettering
lab = f(MONO, 11.5); tr = .32
text(750 - tw('OPERATION', lab, tr) / 2, 292, 'OPERATION', lab, INK, tr)
nm = f('AlfaSlabOne-Regular.ttf', 30); sfx = '\u2019s 40th'; sw = d.textlength(sfx, font=nm)
line(X0, X1 - sw - 8 * K, 334)
d.text((X1 - sw, 334 * K), sfx, font=nm, fill=NAVY, anchor='ls')
# the typed rows
row = f(MONO, 10.5); tr = .18
for i, l in enumerate(('DATE', 'GUESTS ARRIVE BY', 'WALKS IN AT', 'LOCATION', 'RSVP TO')):
    base = 378 + i * 34
    x = text(X0, base, l, row, INK, tr)
    line(x + 7 * K, X1, base)
# the red pen line at the bottom
pen = f('ReenieBeanie.ttf', 33); t = 'Shhh\u2026 it\u2019s a surprise!'
d.text((750, 568 * K), t, font=pen, fill=RED, anchor='ms')
# safe zone of the print files: the frame words CLASSIFIED / EYES ONLY of the card art reach 0.29 in from the trim; the whole card
# is drawn at 98.5 % on its own paper (the outer 11 px are the plain paper of the art), so every mark is >= 0.32 in from the trim
SAFE = float(os.environ.get('SAFE', 0.985))
if SAFE < 1:
    sm = im.resize((round(1500 * SAFE), round(2100 * SAFE)), Image.LANCZOS); bg = Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB')
    bg.paste(sm, ((1500 - sm.width) // 2, (2100 - sm.height) // 2)); im = bg
im.save(os.path.join(FACE, 'face-writein.jpg'), quality=95, subsampling=0); im.save(os.path.join(FACE, 'face-writein.png'))
im.resize((750, 1050), Image.LANCZOS).save('/tmp/writein-s40.jpg', quality=88)
print('ok', 'name line %.0f units' % ((X1 - sw - 8 * K - X0) / K))
