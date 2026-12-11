# Last-minute New Year's Eve pins (1000 x 1500), tura 20-27 Dec 2026 (P-261207-K1 + K2, Nikola 11. dec: "Da za sve tri").
# Same layout as tura-2 NYE pins: picture 1000 x 800, gold rule, navy panel with kicker / headline / sub-line / footer.
# Pictures are composed from the live product: guest page frames (phone) and the face view, on the product's table scene.
# Usage: python3 make_pins_nye.py <shots_dir> <assets_dir> <font_dir> <out_dir>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SH, AS, F, OUT = [a.rstrip('/') + '/' for a in sys.argv[1:5]]
NAVY = (21, 28, 56); GOLD = (206, 172, 100); CRM = (246, 240, 226); SUB = (222, 216, 202); MUT = (160, 160, 178)
CORM = 'cormorant-garamond-latin-600-normal.ttf'; CORM5 = 'cormorant-garamond-latin-500-normal.ttf'; CIN = 'cinzel-latin-500-normal.ttf'

def font(n, s): return ImageFont.truetype(F + n, s)

def spaced(d, y, text, fnt, fill, tr, W=1000):
    ws = [d.textlength(c, font=fnt) for c in text]; x = (W - sum(ws) - tr * (len(text) - 1)) / 2
    for c, w in zip(text, ws): d.text((x, y), c, font=fnt, fill=fill); x += w + tr

def centred(d, y, text, fnt, fill, W=1000):
    d.text(((W - d.textlength(text, font=fnt)) / 2, y), text, font=fnt, fill=fill)

def panel(pic, kicker, head, sub):
    im = Image.new('RGB', (1000, 1500), NAVY); im.paste(pic, (0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 800, 1000, 803], fill=GOLD)
    spaced(d, 893, kicker.upper(), font(CIN, 24), GOLD, 3.2)
    y = 940
    for line in head: centred(d, y, line, font(CORM, 108), CRM); y += 118
    centred(d, y + 34, sub, font(CORM5, 40), SUB)
    d.line([450, 1383, 550, 1383], fill=GOLD, width=2)
    centred(d, 1404, 'Wishberry Studio  ·  on Etsy', font(CORM5, 29), MUT)
    return im

def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((r.width - w) * cx); y = round((r.height - h) * cy)
    return r.crop((x, y, x + w, y + h))

def scene(blur=4, cy=0.5, dark=0.0):
    s = cover(Image.open(AS + 'bg-land.jpg').convert('RGB'), 1000, 800, 0.5, cy).filter(ImageFilter.GaussianBlur(blur))
    if dark: s = Image.blend(s, Image.new('RGB', s.size, (0, 0, 0)), dark)
    return s

def shadow_paste(base, layer, x, y, rot=0, blur=16, off=(10, 16), op=150, radius=0):
    """paste an RGBA layer rotated, with a soft drop shadow"""
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = layer.split()[3]
    sh = Image.new('L', base.size, 0); sh.paste(a.point(lambda v: v * op // 255), (x + off[0], y + off[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.paste(Image.new('RGB', base.size, (0, 0, 0)), (0, 0), sh)
    base.paste(layer, (x, y), layer)

def card(v, w):
    im = Image.open(SH + 'face-%s.png' % v).convert('RGBA')
    bb = im.getbbox(); im = im.crop(bb)
    # face view has its own soft box-shadow: keep only the opaque card
    a = im.split()[3].point(lambda t: 255 if t > 250 else 0); im.putalpha(a); im = im.crop(a.getbbox())
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

def phone(v, w, t='13.0', top=0.0):
    sc = Image.open(SH + 'phone-%s-%s.png' % (v, t)).convert('RGB')
    h = round(w * 2.05); pad = max(6, w // 32); r = w // 7
    inner = cover(sc, w - 2 * pad, h - 2 * pad, 0.5, top)
    ph = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=(18, 19, 22, 255), outline=(70, 72, 78, 255), width=2)
    m = Image.new('L', inner.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, inner.width - 1, inner.height - 1], r - pad, fill=255)
    ph.paste(inner, (pad, pad), m)
    return ph

PINS = {}
# nye-c (20 Dec) - Midnight Silver face + phone with the same invitation and reply buttons
p = scene(4, 0.5, 0.15); shadow_paste(p, card('a', 470), 70, 40, rot=3); shadow_paste(p, phone('a', 300, top=0.12), 610, 120, rot=-4)
PINS['nye-c'] = panel(p, 'Invite everyone tonight · one link',
                      ['New Year’s Eve', 'in a few days?'], 'Guests reply on the invite · Print it too')
# nye-d (22 Dec) - Ivory Confetti face + phone
p = scene(4, 0.4, 0.10); shadow_paste(p, card('c', 470), 90, 40, rot=-3); shadow_paste(p, phone('c', 300, top=0.12), 620, 110, rot=4)
PINS['nye-d'] = panel(p, 'Arrives tonight · no stamps, no app',
                      ['Too late to mail', 'invitations?'], 'Send one link tonight · Replies come to you')
# nye-e (24 Dec) - phone big with the reply buttons, Gold Countdown face behind
p = scene(5, 0.6, 0.25); shadow_paste(p, card('b', 430), 70, 60, rot=-5); shadow_paste(p, phone('b', 340, top=0.16), 560, 60, rot=3)
PINS['nye-e'] = panel(p, 'E-invite sites charge per guest',
                      ['One price for', 'every guest'], 'Your whole guest list · One link · Print it too')
# nye-f (26 Dec) - close-up of the Gold Countdown card on the table
p = scene(3, 0.5, 0.2); c = card('b', 900); shadow_paste(p, c.crop((0, 0, 900, 760)), 50, 46, blur=18, off=(10, 16), op=170)
PINS['nye-f'] = panel(p, 'Ready in five minutes · send it tonight',
                      ['Last-minute', 'NYE party?'], 'Add your details · They reply on the invite')
for k, im in PINS.items():
    im.save(OUT + 'pin-%s.jpg' % k, quality=90, optimize=True, progressive=True)
print('ok', list(PINS))
