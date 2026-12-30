"""Save the Date COVER (30 Dec 2026): the photographed hand and phone (make_cover_wed.py PHOTO cover-screen-std.png BASE.jpg 60,40,1660,1240) + the product's name
+ the opened envelope from the real page in a round inset.  Usage: cover_std_d.py BASE.jpg FILM_DIR OUT.jpg
Fresh eye, 30 Dec: this picture won over the two drawn phones on ivory (thumbnail 5 of 10); asked for: no letter on a fingertip, a whole soft shadow under the inset,
a smooth inset edge, the envelope larger, a bold line that says what it is."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
base, FILM, out = sys.argv[1:4]; FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf'); F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
TITLE = lambda s: F('della-respira-latin-400-normal.ttf', s)
W, H = 2700, 2025; im = Image.open(base).convert('RGB'); IV = (252, 246, 234); X = 372
veil = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(veil)          # a soft dark veil on the left so the words read on the sky and the cypresses
for x in range(0, 1300): dv.line((x, 0, x, H), fill=round(128 * (1 - x / 1300) ** .8))
im.paste(Image.new('RGB', (W, H), (20, 18, 26)), (0, 0), veil)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
for i, t in enumerate(['SAVE', 'THE', 'DATE']): d.text((X, 150 + i * 226), t, font=TITLE(240), fill=IV + (255,), anchor='la')
def spaced(x, y, t, f, fill, sp):
    for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='la'); x += d.textlength(ch, font=f) + sp
spaced(X + 6, 886, 'ANIMATED WEBSITE', TITLE(57), (255, 226, 200, 255), 4); spaced(X + 6, 962, '+ GUEST REPLIES', TITLE(57), (255, 226, 200, 255), 4)
sh = txt.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, round(v * .8))); im.paste(Image.new('RGB', (W, H), (10, 9, 14)), (0, 0), sh); im.paste(txt, (0, 0), txt)
# the SEALED envelope, from the real page (film frame at 3.75 s + 3.9 s lead), the wax seal with the couple's initials in the middle
# (fresh eye 2, 30 Dec: on the opened envelope the back of the seal above the flap read as a blank blob; a sealed envelope reads at once)
R = 384; K = 3; env = Image.open('%s/%04d.jpg' % (FILM, round((3.75 + 3.9) * 24))).convert('RGB'); c = env.crop((77, 572, 717, 1212)).resize((2 * R * K, 2 * R * K), Image.LANCZOS)
m = Image.new('L', (2 * R * K, 2 * R * K), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R * K - 1, 2 * R * K - 1), fill=255)
disc = Image.new('RGBA', (2 * (R + 14) * K, 2 * (R + 14) * K), (0, 0, 0, 0)); ImageDraw.Draw(disc).ellipse((0, 0, disc.width - 1, disc.height - 1), fill=IV + (255,)); disc.paste(c, (14 * K, 14 * K), m)
disc = disc.resize((2 * (R + 14), 2 * (R + 14)), Image.LANCZOS); cx, cy = X + R + 14, 1570
pad = 160; shd = Image.new('RGBA', (disc.width + 2 * pad, disc.height + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(shd).ellipse((pad, pad + 26, pad + disc.width, pad + disc.height + 26), fill=(0, 0, 0, 150)); shd = shd.filter(ImageFilter.GaussianBlur(34))
im.paste(shd, (cx - disc.width // 2 - pad, cy - disc.height // 2 - pad), shd); im.paste(disc, (cx - disc.width // 2, cy - disc.height // 2), disc)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((W - H) // 2, 0, (W - H) // 2 + H, H)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
