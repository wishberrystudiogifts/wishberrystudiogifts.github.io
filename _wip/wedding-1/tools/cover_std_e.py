"""Save the Date COVER, version by Nikola's word (30 Dec 2026, 12:00): "from the seat at the table — a hand holds the phone, on it the part with the couple's photo;
beside it on the table our gloved hand with the envelope".
  1) tools/seal_on_photo.py src/T-std-sto-foto-301231.webp SEAL.png          (our S·L seal over the generated one)
  2) tools/make_cover_wed.py SEAL.png SCREEN.png BASE.jpg 230,225,1430,1125    (SCREEN = film_std frame at 12.0 s + status bar: the countdown and the couple's photo)
  3) cover_std_e.py BASE.jpg OUT.jpg                                           (the product's name over the sky)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
base, out = sys.argv[1:3]; FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf'); TITLE = lambda s: ImageFont.truetype(os.path.join(FD, 'della-respira-latin-400-normal.ttf'), s)
W, H = 2700, 2025; im = Image.open(base).convert('RGB'); IV = (253, 247, 236)
veil = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(veil)
for y in range(0, 560): dv.line((0, y, W, y), fill=round(150 * (1 - y / 560) ** 1.1))
im.paste(Image.new('RGB', (W, H), (18, 17, 26)), (0, 0), veil)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
def spaced(cx, y, t, f, fill, sp):
    w = sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1); x = cx - w / 2
    for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='ls'); x += d.textlength(ch, font=f) + sp
spaced(W / 2, 250, 'SAVE THE DATE', TITLE(214), IV + (255,), 10)
spaced(W / 2, 372, 'ANIMATED WEBSITE  +  GUEST REPLIES', TITLE(64), (255, 228, 204, 255), 7)
sh = txt.split()[3].filter(ImageFilter.GaussianBlur(13)).point(lambda v: min(255, round(v * .85))); im.paste(Image.new('RGB', (W, H), (8, 8, 12)), (0, 0), sh); im.paste(txt, (0, 0), txt)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((W - H) // 2, 0, (W - H) // 2 + H, H)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
