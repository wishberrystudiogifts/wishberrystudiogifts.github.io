"""Save the Date listing (30 Dec 2026): the three cover drafts and the phone screen for the photographed cover.
Usage: cover_std.py FILM_DIR OUT_DIR            (FILM_DIR = film_std.mjs frames, LEAD 3.9)
  -> OUT/cover-screen-std.png (film frame + status bar, for make_cover_wed.py), OUT/A.jpg (ivory, two phones), OUT/B.jpg (the evening scene behind, two phones),
     each with -190.jpg (4:3 thumbnail) and -sq190.jpg (square crop).  C (photographed hand) is made with make_cover_wed.py from cover-screen-std.png.
Why two phones and a headline (30 Dec): 9 of 9 leading save the date covers looked at carry a headline that names the product, 5 of 9 show a sealed envelope
on one phone and the opened save the date on the next. Ours shows the same two moments, from the real page."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FILM, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
TITLE, SUB, BODY, SCRIPT = lambda s: F('della-respira-latin-400-normal.ttf', s), lambda s: F('cardo-latin-400-italic.ttf', s), lambda s: F('cardo-latin-400-normal.ttf', s), lambda s: F('corinthia-latin-400-normal.ttf', s)
W, H, IVORY, DEEP, TERRA, MUTED, OLIVE = 2700, 2025, (243, 236, 223), (47, 53, 36), (150, 74, 42), (98, 89, 76), (86, 98, 58)
LEAD = 3.9
film = lambda t: Image.open('%s/%04d.jpg' % (FILM, round((t + LEAD) * 24))).convert('RGB')

def with_status(shot):      # 96 px of status bar above the page, as on a phone
    w, h = shot.size; im = Image.new('RGB', (w, h + 96)); im.paste(shot.crop((0, 0, w, 6)).resize((w, 96)), (0, 0)); im.paste(shot, (0, 96)); d = ImageDraw.Draw(im)
    sans = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 34) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else BODY(36)
    d.text((70, 50), '9:41', font=sans, fill='white', anchor='lm')
    for i in range(4): d.rounded_rectangle((592 + i * 11, 62 - 5 * i - 6, 598 + i * 11, 64), 2, fill='white')
    d.rounded_rectangle((658, 40, 708, 64), 7, outline='white', width=2); d.rounded_rectangle((662, 44, 700, 60), 4, fill='white')
    return im

def phone(shot, h, status=True):
    shot = with_status(shot) if status else shot; sw, sh = shot.size
    w = round(h * sw / sh); b = round(h * .016); r = round(h * .068); s = shot.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    p = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); dp = ImageDraw.Draw(p)
    dp.rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), r + b, fill=(92, 88, 84, 255)); dp.rounded_rectangle((3, 3, w + 2 * b - 4, h + 2 * b - 4), r + b - 3, fill=(20, 19, 18, 255)); p.paste(s, (b, b), m)
    iw = round(w * .27); dp.rounded_rectangle(((w + 2 * b - iw) // 2, b + round(h * .012), (w + 2 * b + iw) // 2, b + round(h * .012) + round(h * .028)), round(h * .014), fill=(12, 12, 12, 255))    # the camera island
    return p

def place(im, p, x, y, dark=False):
    sh = Image.new('RGBA', (p.width + 240, p.height + 240), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((120, 150, p.width + 120, p.height + 150), 100, fill=(0, 0, 0, 150) if dark else (70, 50, 30, 95)); sh = sh.filter(ImageFilter.GaussianBlur(38))
    im.paste(sh, (x - 120, y - 120), sh); im.paste(p, (x, y), p)

def badge(im, cx, cy, lines, r=120, fill=TERRA, ink=IVORY):
    d = ImageDraw.Draw(im); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill); d.ellipse((cx - r + 14, cy - r + 11, cx + r - 11, cy + r - 11), outline=ink, width=3)
    n = len(lines); y = cy - (n - 1) * 29
    for t in lines: d.text((cx, y), t, font=TITLE(44), fill=ink, anchor='mm'); y += 58

def thumbs(im, name):
    im.save(os.path.join(OUT, name + '.jpg'), quality=93); im.resize((190, 143), Image.LANCZOS).save(os.path.join(OUT, name + '-190.jpg'), quality=90)
    im.resize((900, 675), Image.LANCZOS).save(os.path.join(OUT, name + '-900.jpg'), quality=88)
    im.crop(((W - H) // 2, 0, (W - H) // 2 + H, H)).resize((190, 190), Image.LANCZOS).save(os.path.join(OUT, name + '-sq190.jpg'), quality=90)

ENV, LETTER = film(3.75), film(9.6)
with_status(LETTER).save(os.path.join(OUT, 'cover-screen-std.png'))
PH = 1500; pe, pl = phone(ENV, PH), phone(LETTER, PH); GAP = 96; X0 = (W - pe.width - pl.width - GAP) // 2; Y0 = 408; BX = X0 - 130

# A — ivory paper: the two moments, large (picture 2 of the listing since the fresh eye of 30 Dec; the badges are gone, one bold line says what it is)
PH = 1500; pe, pl = phone(film(4.9), PH), phone(LETTER, PH); GAP = 150; X0 = (W - pe.width - pl.width - GAP) // 2; Y0 = 440
im = Image.new('RGB', (W, H), IVORY); d = ImageDraw.Draw(im)
d.text((W / 2, 150), 'It opens like a real letter', font=TITLE(150), fill=DEEP, anchor='mm'); d.line((W / 2 - 70, 262, W / 2 + 70, 262), fill=TERRA, width=4)
d.text((W / 2, 336), 'one finished design — your names, your date, your initials on the seal', font=SUB(64), fill=TERRA, anchor='mm')
place(im, pe, X0, Y0); place(im, pl, X0 + pe.width + GAP, Y0)
d.text((X0 - 60, 1100), 'one tap', font=SUB(76), fill=MUTED, anchor='rm'); d.text((X0 + pe.width + GAP + pl.width + 60, 1100), 'your day', font=SUB(76), fill=MUTED, anchor='lm')
thumbs(im, 'A')

# B — the evening of the page itself behind the phones
n = film(-3.5); bg = n.resize((W, round(W * n.height / n.width)), Image.LANCZOS).crop((0, 250, W, 250 + H)).filter(ImageFilter.GaussianBlur(14)); im = Image.blend(bg, Image.new('RGB', (W, H), (26, 24, 30)), .34)
veil = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(veil)
for y in range(0, 520): dv.line((0, y, W, y), fill=round(150 * (1 - y / 520)))
im.paste(Image.new('RGB', (W, H), (22, 20, 26)), (0, 0), veil); d = ImageDraw.Draw(im)
d.text((W / 2, 150), 'SAVE THE DATE', font=TITLE(190), fill=(250, 244, 232), anchor='mm')
d.text((W / 2, 302), 'an animated wedding page — it opens like a real letter', font=SUB(70), fill=(244, 214, 190), anchor='mm')
place(im, pe, X0, Y0, True); place(im, pl, X0 + pe.width + GAP, Y0, True)
badge(im, BX, 760, ['NO', 'CANVA'], fill=(176, 92, 61)); badge(im, BX, 1090, ['GUESTS', 'REPLY'], fill=IVORY, ink=DEEP); badge(im, W - BX, 760, ['YOUR', 'INITIALS'], fill=IVORY, ink=DEEP); badge(im, W - BX, 1090, ['COUNT', 'DOWN'], fill=(176, 92, 61))
thumbs(im, 'B')
print('made', sorted(os.listdir(OUT)))
