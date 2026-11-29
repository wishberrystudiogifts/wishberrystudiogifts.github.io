#!/usr/bin/env python3
# Buyer package for the FRIENDSMAS INVITATION "Delivered" (29 Nov 2026) — the 5-file recipe with THREE designs
# (A Poster, B Parcel, C Ugly Sweater). The printed files are the write-in versions
# (heading printed, lines for date, time, place and RSVP); printing WITH the buyer's details happens on
# the buyer page (Print it with your details).
#   01_START-HERE.pdf              <- built separately from start-here-party.html
#   02_Print-Shop_5x7_Bleed.pdf    p1-3: A, B, C 5x7 + 0.125" bleed + trim marks · p4-6: A, B, C clean 5x7
#   03_Print-at-Home_Letter-A4.pdf p1-3: US Letter A, B, C · p4-6: A4 A, B, C — actual size, corner cut marks
#   04_Images_JPG-PNG.zip          A, B, C as JPG and PNG (1500x2100 = 5x7 at 300 dpi)
#   05_Animated-Preview.mp4         what guests see (vertical 1080x1920, sample details), from render-page-frames.js
# Input = one make-print.py folder with <Name>-5x7-bleed.pdf, <Name>-5x7.pdf, <Name>.jpg, <Name>.png per design.
# Usage: python3 make-package-invite.py <print-dir> <teaser.mp4|-> <start-here.pdf|-> <out-dir>
import sys, os, io, shutil, struct, time, zipfile
from PIL import Image
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas as rl
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdir, mp4, start, out = sys.argv[1:5]
DESIGNS = [('Friendsmas-Invitation_A-Poster', 'Poster', 'Best on matte cardstock, 250–300 gsm (80–110 lb cover)'),
           ('Friendsmas-Invitation_B-Parcel', 'Parcel', 'Best on matte cardstock, 250–300 gsm (80–110 lb cover)'),
           ('Friendsmas-Invitation_C-Ugly-Sweater', 'Ugly Sweater', 'Best on matte cardstock, 250–300 gsm (80–110 lb cover)')]
os.makedirs(out, exist_ok=True)
f = lambda n, suffix: os.path.join(pdir, n + suffix)
for n, _, _ in DESIGNS:
    for need in ('-5x7-bleed.pdf', '-5x7.pdf', '.jpg', '.png'):
        assert os.path.exists(f(n, need)), 'missing ' + f(n, need)

# 02 — print shop: the three bleed pages, then the three clean pages
w = PdfWriter()
for suffix in ('-5x7-bleed.pdf', '-5x7.pdf'):
    for n, _, _ in DESIGNS:
        for p in PdfReader(f(n, suffix)).pages:
            w.add_page(p)
with open(os.path.join(out, '02_Print-Shop_5x7_Bleed.pdf'), 'wb') as fh:
    w.write(fh)

# 03 — print at home
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf'
fname = 'Helvetica'
if os.path.exists(FONT):
    pdfmetrics.registerFont(TTFont('Poppins', FONT)); fname = 'Poppins'
c = rl.Canvas(os.path.join(out, '03_Print-at-Home_Letter-A4.pdf'))
for label, (pw, ph) in (('US Letter', letter), ('A4', A4)):
    for n, title, tip in DESIGNS:
        c.setPageSize((pw, ph))
        x, y, cw, ch = (pw - 360) / 2, (ph - 504) / 2 + 14, 360, 504
        c.drawImage(f(n, '.jpg'), x, y, cw, ch)
        c.setStrokeColorRGB(.45, .45, .45); c.setLineWidth(.5)
        for cx, sx in ((x, -1), (x + cw, 1)):
            for cy, sy in ((y, -1), (y + ch, 1)):
                c.line(cx + sx * 6, cy, cx + sx * 24, cy)
                c.line(cx, cy + sy * 6, cx, cy + sy * 24)
        c.setFillColorRGB(.35, .35, .35); c.setFont(fname, 8.5)
        c.drawCentredString(pw / 2, y - 40, label + ' · ' + title + ' · Print at "Actual size" / 100% (not "Fit to page") · '
                            'Cut along the corner marks to 5 × 7 in (12.7 × 17.8 cm)')
        c.drawCentredString(pw / 2, y - 54, tip)
        c.showPage()
c.save()

# 04 — images, tagged 300 dpi (20 Nov 2026, PRAVILA §2 check): without the tag Photoshop shows 72 ppi and
# Windows 96 dpi, although 1500 x 2100 px is exactly 5 x 7 in at 300 dpi. Pixels stay identical: the JPG gets
# the JFIF density bytes patched (no re-compression), the PNG is re-saved losslessly with a pHYs chunk.
def with_300dpi(path):
    data = open(path, 'rb').read()
    if data[:2] == b'\xff\xd8':
        assert data[2:4] == b'\xff\xe0' and data[6:11] == b'JFIF\x00', 'JPEG without a JFIF header: ' + path
        return data[:13] + bytes([1]) + struct.pack('>HH', 300, 300) + data[18:]
    buf = io.BytesIO()
    Image.open(io.BytesIO(data)).save(buf, 'PNG', dpi=(300, 300), optimize=True)
    return buf.getvalue()

def add_image(z, src, name):
    zi = zipfile.ZipInfo(name, time.localtime(os.path.getmtime(src))[:6])
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.external_attr = 0o644 << 16
    z.writestr(zi, with_300dpi(src))

with zipfile.ZipFile(os.path.join(out, '04_Images_JPG-PNG.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for n, _, _ in DESIGNS:
        add_image(z, f(n, '.jpg'), n + '_5x7_300dpi.jpg')
        add_image(z, f(n, '.png'), n + '_5x7_300dpi.png')

# 05 — teaser video, 01 — start here
if mp4 != '-':
    shutil.copyfile(mp4, os.path.join(out, '05_Animated-Preview.mp4'))
if start != '-':
    shutil.copyfile(start, os.path.join(out, '01_START-HERE.pdf'))

LIMIT = 20 * 1024 * 1024
for fn in sorted(os.listdir(out)):
    size = os.path.getsize(os.path.join(out, fn))
    print('%-32s %6.2f MB %s' % (fn, size / 1048576, 'OK' if size < LIMIT else 'OVER 20 MB - Etsy will refuse it'))
