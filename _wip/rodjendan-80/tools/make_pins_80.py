# Two Pinterest pins for the 80th "The Family Album" (1000 x 1500), same layout as the tura-2 pins:
# picture 1000 x 800 on top, gold rule, colour panel below with kicker / headline / sub-line / footer.
# Usage: python3 make_pins_80.py <out_dir>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = __file__.rsplit('/', 1)[0]
W80 = HERE + '/..'
F = HERE + '/fonts-ttf/'
OUT = sys.argv[1]

GRN = (30, 60, 47)        # #1E3C2F
GOLD = (233, 207, 142)    # #E9CF8E
RULE = (185, 138, 58)     # #B98A3A
CRM = (247, 241, 228)     # #F7F1E4
MUT = (205, 192, 160)

def font(name, size):
    return ImageFont.truetype(F + name, size)

OS = 'old-standard-tt-latin-400-normal.ttf'
SC = 'spectral-sc-latin-500-normal-lnum.ttf'

def spaced(draw, y, text, fnt, fill, tracking, W=1000):
    # letter-spaced line, centred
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
    im = Image.new('RGB', (1000, 1500), GRN)
    im.paste(pic, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 800, 1000, 803], fill=RULE)
    spaced(d, 893, kicker.upper(), font(SC, 27), GOLD, 4.2)
    hf = font(OS, 104)
    y = 948
    for line in head:
        centred(d, y, line, hf, CRM)
        y += 118
    centred(d, y + 34, sub, font(OS, 37), (232, 224, 204))
    d.line([450, 1383, 550, 1383], fill=RULE, width=2)
    centred(d, 1404, 'Wishberry Studio  ·  on Etsy', font(OS, 27), MUT)
    return im

def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((r.width - w) * cx); y = round((r.height - h) * cy)
    return r.crop((x, y, x + w, y + h))

# Pin A - the listing cover (card, phone with the open invitation, envelope with the green seal, cake)
a_pic = cover(Image.open(W80 + '/out/listing/etsy-listing-1.jpg').convert('RGB'), 1000, 800, 0.5, 0.5)
A = panel(a_pic, 'Digital invitation · guests RSVP on the invite',
          ['80th Birthday', 'Invitation'], 'For mom or dad · Send one link · Print it too')
A.save(OUT + '/pin-80th-a.jpg', quality=90, optimize=True, progressive=True)

# Pin B - close-up of the card lying on the green leather scene
scene = cover(Image.open(W80 + '/src/hf-scenaB2-s_8401.png').convert('RGB'), 1000, 800, 0.5, 0.45)
scene = scene.filter(ImageFilter.GaussianBlur(3))
face = Image.open(W80 + '/out/face/face-sample.jpg').convert('RGB')
cw = 900
card = face.resize((cw, round(face.height * cw / face.width)), Image.LANCZOS)
cx, cy = 50, 46
sh = Image.new('L', (1000, 800), 0)
ImageDraw.Draw(sh).rectangle([cx + 10, cy + 16, cx + cw + 10, 820], fill=150)
sh = sh.filter(ImageFilter.GaussianBlur(18))
b_pic = Image.composite(Image.new('RGB', (1000, 800), (8, 16, 12)), scene, sh)
b_pic.paste(card.crop((0, 0, cw, 800 - cy)), (cx, cy))
B = panel(b_pic, 'Green & gold · friends from every decade',
          ['Planning an 80th', 'birthday party?'], 'Guests reply on the invite · Every decade in one list')
B.save(OUT + '/pin-80th-b.jpg', quality=90, optimize=True, progressive=True)
print('ok')
