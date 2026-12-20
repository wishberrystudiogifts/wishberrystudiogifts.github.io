#!/usr/bin/env python3
# Surprise 40th "Top Secret" copy (20 Dec 2026): NAME=Surprise-40th-Birthday-Invitation; the small print on the 03 pages in the
# product's Cutive Mono, embedded (no unembedded Helvetica anywhere: every canvas starts with that font); file 05 is optional -
# give "-" for 05.mp4 while the video is not made yet (it comes from the video helper and is copied in later).
# Buyer package of a birthday-series invitation (from the 60th tool, 3 Dec 2026) - the 5-file recipe, ONE design.
# NAME and PEN come from the environment: NAME=50th-Birthday-Invitation PEN="rose gold, black or gold"
# The printed files are the WRITE-IN version (heading, number and script line printed; rules for the name, date, time,
# place and RSVP); printing WITH the buyer's details happens on the buyer page ("Print it with your details").
#   01_START-HERE.pdf              <- make_start_here.py + render_start_here.py
#   02_Print-Shop_5x7_Bleed.pdf    p1: 5x7 + 0.125" bleed with trim marks in the bleed · p2: clean 5x7
#   03_Print-at-Home_Letter-A4.pdf p1: US Letter · p2: A4 - actual size, corner cut marks
#   04_Images_JPG-PNG.zip          JPG and PNG, 1500 x 2100 = 5 x 7 in at 300 dpi (tagged)
#   05_Animated-Preview.mp4        what guests see (vertical 1080 x 1920, sample details)
# usage: NAME=... PEN=... FONT=CutiveMono-Regular.ttf make_package_s40.py WRITEIN.jpg 05.mp4|- 01.pdf OUTDIR
import sys, os, io, re, shutil, struct, time, zipfile
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas as rl
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
src, mp4, start, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
NAME = os.environ['NAME']; PEN = os.environ['PEN']; assert re.fullmatch(r'(Surprise-)?\d{2}(st|nd|rd|th)-Birthday-Invitation', NAME), NAME
pdfmetrics.registerFont(TTFont('Small', os.environ['FONT'])); FN = 'Small'
im = Image.open(src).convert('RGB'); assert im.size == (1500, 2100), im.size
B = 38                                                    # 0.125 in at 300 dpi (37.5)
a = np.asarray(im); bl = np.pad(a, ((B, B), (B, B), (0, 0)), mode='reflect')   # the paper continues into the bleed; the frame is 78 px inside
bleed = Image.fromarray(bl)
tmp = '/tmp/_pkg_s40'; os.makedirs(tmp, exist_ok=True)
im.save(tmp + '/f.jpg', quality=95, subsampling=0); bleed.save(tmp + '/b.jpg', quality=95, subsampling=0); im.save(tmp + '/f.png', optimize=True)
IN = 72
# 02 - print shop
c = rl.Canvas(os.path.join(out, '02_Print-Shop_5x7_Bleed.pdf'), initialFontName=FN)
W2, H2 = 5.25 * IN, 7.25 * IN
c.setPageSize((W2, H2)); c.drawImage(ImageReader(tmp + '/b.jpg'), 0, 0, W2, H2)
c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(.4); t = .125 * IN
for x in (t, W2 - t):
    for y in (t, H2 - t):
        sx = -1 if x < W2 / 2 else 1; sy = -1 if y < H2 / 2 else 1
        c.line(x + sx * 2, y, x + sx * (t - 1), y); c.line(x, y + sy * 2, x, y + sy * (t - 1))
c.showPage()
c.setPageSize((5 * IN, 7 * IN)); c.drawImage(ImageReader(tmp + '/f.jpg'), 0, 0, 5 * IN, 7 * IN); c.showPage(); c.save()
# 03 - print at home
c = rl.Canvas(os.path.join(out, '03_Print-at-Home_Letter-A4.pdf'), initialFontName=FN)
for label, (pw, ph) in (('US Letter', letter), ('A4', A4)):
    c.setPageSize((pw, ph)); x, y, cw, ch = (pw - 360) / 2, (ph - 504) / 2 + 14, 360, 504
    c.drawImage(ImageReader(tmp + '/f.jpg'), x, y, cw, ch)
    c.setStrokeColorRGB(.45, .45, .45); c.setLineWidth(.5)
    for cx, sx in ((x, -1), (x + cw, 1)):
        for cy, sy in ((y, -1), (y + ch, 1)):
            c.line(cx + sx * 6, cy, cx + sx * 24, cy); c.line(cx, cy + sy * 6, cx, cy + sy * 24)
    c.setFillColorRGB(.3, .3, .3); c.setFont(FN, 8)
    # three short lines (the typewriter face is wide: one long line would run into the printer's margin on A4)
    c.drawCentredString(pw / 2, y - 38, label + ' · Print at "Actual size" / 100% (not "Fit to page")')
    c.drawCentredString(pw / 2, y - 50, 'Cut along the corner marks to 5 × 7 in (12.7 × 17.8 cm)')
    c.drawCentredString(pw / 2, y - 62, 'Best on matte cardstock, 250–300 gsm (80–110 lb cover)')
    c.drawCentredString(pw / 2, y - 74, 'Write with a fine ' + PEN + ' pen')
    c.showPage()
c.save()
# 04 - images tagged 300 dpi (pixels unchanged)
def with_300dpi(path):
    data = open(path, 'rb').read()
    if data[:2] == b'\xff\xd8':
        assert data[2:4] == b'\xff\xe0' and data[6:11] == b'JFIF\x00', 'JPEG without a JFIF header: ' + path
        return data[:13] + bytes([1]) + struct.pack('>HH', 300, 300) + data[18:]
    buf = io.BytesIO(); Image.open(io.BytesIO(data)).save(buf, 'PNG', dpi=(300, 300), optimize=True); return buf.getvalue()
with zipfile.ZipFile(os.path.join(out, '04_Images_JPG-PNG.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for ext in ('jpg', 'png'):
        zi = zipfile.ZipInfo('%s_5x7_300dpi.%s' % (NAME, ext), time.localtime()[:6]); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
        z.writestr(zi, with_300dpi(tmp + '/f.' + ext))
if mp4 != '-': shutil.copyfile(mp4, os.path.join(out, '05_Animated-Preview.mp4'))
if os.path.abspath(start) != os.path.abspath(os.path.join(out, '01_START-HERE.pdf')): shutil.copyfile(start, os.path.join(out, '01_START-HERE.pdf'))
for fn in sorted(os.listdir(out)):
    size = os.path.getsize(os.path.join(out, fn))
    print('%-32s %6.2f MB %s' % (fn, size / 1048576, 'OK' if size < 3.8 * 1048576 else ('OK (<20 MB; over 3.8 MB for Claude in Chrome)' if size < 20 * 1048576 else 'OVER 20 MB')))
