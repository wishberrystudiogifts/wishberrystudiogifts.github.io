# Two Pinterest pins for the 40th "The Greatest Hits" (1000 x 1500), same layout as the 70th / 80th pins:
# picture 1000 x 800 on top, tangerine rule, petrol panel below with kicker / headline / sub-line / footer.
# Fonts of the product itself: Young Serif (headline, lining digits - no "4.0" look), Space Grotesk (kicker, lines).
# Usage: python3 make_pins_40.py <src_dir> <font_dir> <out_dir>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, F, OUT = sys.argv[1] + '/', sys.argv[2] + '/', sys.argv[3]

PET = (20, 62, 68)        # petrol #143E44 (listing panels)
TAN = (207, 95, 43)       # tangerine #CF5F2B (rule)
PTAN = (242, 178, 126)    # light tangerine #F2B27E (kicker)
CRM = (246, 238, 226)     # cream #F6EEE2
SUB = (222, 214, 200)
MUT = (150, 178, 176)

YS = 'marcellus-latin.ttf'   # headline: Marcellus (lining digits; Young Serif draws an old-style 0 -> reads oddly in '40th')
SG6 = 'space-grotesk-latin-600-normal.ttf'
SG4 = 'space-grotesk-latin-400-normal.ttf'

def font(name, size):
    return ImageFont.truetype(F + name, size)

def spaced(draw, y, text, fnt, fill, tracking, W=1000):
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (W - total) / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill)
        x += w + tracking

def centred(draw, y, text, fnt, fill, W=1000):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)

def panel(pic, kicker, head, sub):
    im = Image.new('RGB', (1000, 1500), PET)
    im.paste(pic, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 800, 1000, 804], fill=TAN)
    spaced(d, 890, kicker.upper(), font(SG6, 24), PTAN, 3.2)
    hf = font(YS, 96)
    y = 942
    for line in head:
        centred(d, y, line, hf, CRM)
        y += 116
    centred(d, y + 30, sub, font(SG4, 32), SUB)
    d.line([450, 1383, 550, 1383], fill=TAN, width=2)
    centred(d, 1402, 'Wishberry Studio  ·  on Etsy', font(SG4, 26), MUT)
    return im

def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((r.width - w) * cx); y = round((r.height - h) * cy)
    return r.crop((x, y, x + w, y + h))

# Pin A - the listing cover (Michael card with the record and 40, phone with the open invite, tangerine envelope, teal seal)
a_pic = cover(Image.open(SRC + 'etsy-listing-1.jpg').convert('RGB'), 1000, 800, 0.5, 0.5)
A = panel(a_pic, 'Digital invitation · guests RSVP on the invite',
          ['40th Birthday', 'Invitation'], 'For men or women · Send one link · Print it too')
A.save(OUT + '/pin-40th-a.jpg', quality=90, optimize=True, progressive=True)

# Pin B - the Jessica card lying on the teal felt scene (soft focus), the record and the 40 at the top
scene = cover(Image.open(SRC + 'scena-s.png').convert('RGB'), 1000, 800, 0.5, 0.4)
scene = scene.filter(ImageFilter.GaussianBlur(3))
face = Image.open(SRC + 'face-sample-jessica.jpg').convert('RGB')
cw = 900
card = face.resize((cw, round(face.height * cw / face.width)), Image.LANCZOS)
cx, cy = 50, 46
sh = Image.new('L', (1000, 800), 0)
ImageDraw.Draw(sh).rectangle([cx + 10, cy + 16, cx + cw + 10, 820], fill=130)
sh = sh.filter(ImageFilter.GaussianBlur(18))
b_pic = Image.composite(Image.new('RGB', (1000, 800), (8, 24, 26)), scene, sh)
b_pic.paste(card.crop((0, 0, cw, 800 - cy)), (cx, cy))
B = panel(b_pic, 'Tangerine, teal & vinyl · for her or for him',
          ['Throwing a', '40th party?'], 'Guests reply and add a song to the playlist')
B.save(OUT + '/pin-40th-b.jpg', quality=90, optimize=True, progressive=True)
print('ok')
