"""Save the Date cover D (30 Dec 2026): the photographed hand and phone (make_cover_wed.py ... 60,40,1660,1240) + the product's name + the sealed envelope in a round inset.
Usage: cover_std_d.py BASE.jpg FILM_DIR OUT.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
base, FILM, out = sys.argv[1:4]; FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf'); F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
TITLE, SUB = lambda s: F('della-respira-latin-400-normal.ttf', s), lambda s: F('cardo-latin-400-italic.ttf', s)
W, H = 2700, 2025; im = Image.open(base).convert('RGB'); IV = (252, 246, 234)
# a soft dark veil on the left third so the words read on the sky and the cypresses
veil = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(veil)
for x in range(0, 1250): dv.line((x, 0, x, H), fill=round(105 * (1 - x / 1250) ** .8))
im.paste(Image.new('RGB', (W, H), (20, 18, 26)), (0, 0), veil)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); X = 385
for i, t in enumerate(['SAVE', 'THE', 'DATE']): d.text((X, 190 + i * 262), t, font=TITLE(280), fill=IV + (255,), anchor='la')
d.text((X, 1040), 'an animated wedding page', font=SUB(62), fill=(250, 226, 204, 255), anchor='la'); d.text((X, 1126), 'that opens like a letter', font=SUB(62), fill=(250, 226, 204, 255), anchor='la')
sh = txt.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, round(v * .75))); im.paste(Image.new('RGB', (W, H), (10, 9, 14)), (0, 0), sh); im.paste(txt, (0, 0), txt)
# the sealed envelope, from the real page (film frame at 3.75 s + 3.9 s lead)
env = Image.open('%s/%04d.jpg' % (FILM, round((3.75 + 3.9) * 24))).convert('RGB'); c = env.crop((60, 640, 720, 1300)).resize((560, 560), Image.LANCZOS)
m = Image.new('L', (560, 560), 0); ImageDraw.Draw(m).ellipse((0, 0, 559, 559), fill=255); cx, cy = X + 300, 1640
ring = Image.new('RGBA', (640, 640), (0, 0, 0, 0)); dr = ImageDraw.Draw(ring); dr.ellipse((0, 0, 639, 639), fill=(0, 0, 0, 120)); ring = ring.filter(ImageFilter.GaussianBlur(18)); im.paste(ring, (cx - 320, cy - 300), ring)
d2 = ImageDraw.Draw(im); d2.ellipse((cx - 292, cy - 292, cx + 292, cy + 292), fill=IV); im.paste(c, (cx - 280, cy - 280), m)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((W - H) // 2, 0, (W - H) // 2 + H, H)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
