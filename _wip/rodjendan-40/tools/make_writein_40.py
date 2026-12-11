#!/usr/bin/env python3
# 40th: the write-in card for the package (files 02-04): paper + record (face-full.jpg) + the printed heading lines + ruled lines
# to fill in by hand (name, date, time, place, RSVP). Same fonts and colours as the page. usage: FACE FONTDIR
import sys, os
from PIL import Image, ImageDraw, ImageFont
FACE, F = sys.argv[1:3]; K = 1500 / 480
TEAL = (20, 62, 68); TANG = (207, 95, 43)
im = Image.open(os.path.join(FACE, 'face-full.jpg')).convert('RGB'); d = ImageDraw.Draw(im)
def f(n, s): return ImageFont.truetype(os.path.join(F, n), round(s * K))
def ctext(y, t, fnt, col, track=0.0):
    ws = [d.textlength(c, font=fnt) for c in t]; tr = track * fnt.size; W = sum(ws) + tr * (len(t) - 1); x = 750 - W / 2
    for c, w in zip(t, ws): d.text((x, y * K), c, font=fnt, fill=col); x += w + tr
ctext(292, 'PLEASE JOIN US TO CELEBRATE', f('space-grotesk-latin-600-normal.ttf', 11.5), TEAL, .24)
ctext(312, 'The Greatest Hits of', f('grand-hotel-latin-400-normal.ttf', 30), TANG)
def rule(y, x0=110, x1=370, lbl=None):
    d.line([(x0 * K, y * K), (x1 * K, y * K)], fill=TEAL, width=3)
    if lbl: ctext(y + 4, lbl, f('space-grotesk-latin-500-normal.ttf', 7.5), TEAL, .24)
rule(398, 120, 360)
# the little level meter between two hairlines (as on the page)
cy = 420; d.line([(170 * K, cy * K), (215 * K, cy * K)], fill=TANG, width=3); d.line([(265 * K, cy * K), (310 * K, cy * K)], fill=TANG, width=3)
for i, hh in enumerate((4.5, 9, 13, 7.5, 5)):
    x = (226 + i * 6.5) * K; d.rectangle([x, (cy - hh / 2) * K, x + 2.6 * K, (cy + hh / 2) * K], fill=TANG)
for y, l in ((462, 'DATE'), (492, 'TIME'), (522, 'PLACE'), (552, None), (590, 'RSVP')):
    rule(y, 100, 380, l)
im.save(os.path.join(FACE, 'face-writein.jpg'), quality=95, subsampling=0); im.save(os.path.join(FACE, 'face-writein.png'))
im.resize((750, 1050), Image.LANCZOS).save('/tmp/writein.jpg', quality=88)
