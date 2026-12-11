# Two Pinterest pins for the 70th "The Long Lunch" (1000 x 1500), same layout as the 80th / tura-2 pins:
# picture 1000 x 800 on top, rule, cobalt panel below with kicker / headline / sub-line / footer.
# Usage: python3 make_pins_70.py <src_dir> <font_dir> <out_dir>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, F, OUT = sys.argv[1] + '/', sys.argv[2] + '/', sys.argv[3]

COB = (31, 63, 122)       # cobalt of the 70th listing panels (#1F3F7A)
LEM = (238, 206, 92)      # lemon yellow (the one lemon on the card)
RULE = (226, 190, 70)
CRM = (250, 247, 238)
SUB = (226, 232, 242)
MUT = (176, 192, 220)

def font(name, size):
    return ImageFont.truetype(F + name, size)

GOUDY = 'goudy-latin.ttf'
MARC = 'marcellus-latin.ttf'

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
    im = Image.new('RGB', (1000, 1500), COB)
    im.paste(pic, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 800, 1000, 803], fill=RULE)
    spaced(d, 893, kicker.upper(), font(MARC, 25), LEM, 4.0)
    hf = font(MARC, 98)
    y = 944
    for line in head:
        centred(d, y, line, hf, CRM)
        y += 118
    centred(d, y + 34, sub, font(GOUDY, 36), SUB)
    d.line([450, 1383, 550, 1383], fill=RULE, width=2)
    centred(d, 1404, 'Wishberry Studio  ·  on Etsy', font(GOUDY, 27), MUT)
    return im

def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((r.width - w) * cx); y = round((r.height - h) * cy)
    return r.crop((x, y, x + w, y + h))

# Pin A - the listing cover (card with the 7 and 0 tiles, phone with the open invitation, blue envelope with yellow wax)
a_pic = cover(Image.open(SRC + 'etsy-listing-1.jpg').convert('RGB'), 1000, 800, 0.5, 0.5)
A = panel(a_pic, 'Digital invitation · guests RSVP on the invite',
          ['70th Birthday', 'Invitation'], 'For men or women · Send one link · Print it too')
A.save(OUT + '/pin-70th-a.jpg', quality=90, optimize=True, progressive=True)

# Pin B - close-up of the Margaret card lying on the linen scene (soft focus)
scene = cover(Image.open(SRC + 'scena-lan-s.png').convert('RGB'), 1000, 800, 0.5, 0.35)
scene = scene.filter(ImageFilter.GaussianBlur(3))
face = Image.open(SRC + 'face-sample-margaret.jpg').convert('RGB')
cw = 900
card = face.resize((cw, round(face.height * cw / face.width)), Image.LANCZOS)
cx, cy = 50, 46
sh = Image.new('L', (1000, 800), 0)
ImageDraw.Draw(sh).rectangle([cx + 10, cy + 16, cx + cw + 10, 820], fill=120)
sh = sh.filter(ImageFilter.GaussianBlur(18))
b_pic = Image.composite(Image.new('RGB', (1000, 800), (60, 48, 36)), scene, sh)
b_pic.paste(card.crop((0, 0, cw, 800 - cy)), (cx, cy))
B = panel(b_pic, 'Blue & white · for her or for him',
          ['Planning Mom\u2019s', '70th birthday?'], 'Guests reply on the invite · Favorite memories in one list')
B.save(OUT + '/pin-70th-b.jpg', quality=90, optimize=True, progressive=True)
print('ok')
