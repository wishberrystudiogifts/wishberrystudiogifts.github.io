"""Listing pictures 3-11 for the SAVE THE DATE (30 Dec 2026): real screenshots of the page in drawn phones, one message a picture (2700 x 2025).
Usage: std_images.py FILM_DIR WALK_STD_DIR WALK_SITE_DIR OUT_DIR
  FILM_DIR = GUEST=1 film_std.mjs OUT 24 3.9 (the real guest's page) · WALK_STD_DIR = walk_std.mjs OUT (the buyer's real path) · WALK_SITE_DIR = walk_wed.mjs OUT (the whole website, for the upgrade picture)
  ONLY=03,08 makes only those.  Pictures 01 and 02 are the covers (cover_std.py, cover_std_d.py).  Fraunces must be installed for the walks (see listing_images.py)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FILM, WALK, SITE, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(__file__); FD = os.path.join(HERE, '..', 'fonts-ttf')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
SANS, SANSB = (lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)), (lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s))
TITLE, SUB, BODY = lambda s: F('della-respira-latin-400-normal.ttf', s), lambda s: F('cardo-latin-400-italic.ttf', s), lambda s: F('cardo-latin-400-normal.ttf', s)
W, H, IVORY, DEEP, TERRA, MUTED, OLIVE = 2700, 2025, (243, 236, 223), (47, 53, 36), (150, 74, 42), (98, 89, 76), (76, 84, 54)
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]; want = lambda n: not ONLY or n in ONLY
LEAD = 3.9
film = lambda t: Image.open('%s/%04d.jpg' % (FILM, round((t + LEAD) * 24))).convert('RGB')
walk = lambda n: Image.open(os.path.join(WALK, n + '.png')).convert('RGB').crop((0, 0, 780, 1688)); site = lambda n: Image.open(os.path.join(SITE, n + '.png')).convert('RGB').crop((0, 0, 780, 1688))
def framed(shot):      # as on a phone: the status bar above the page and the home bar's room below, so nothing of the page sits in the round corners
    w, h = shot.size; im = Image.new('RGB', (w, h + 96 + 60)); im.paste(Image.new('RGB', (w, 96), shot.getpixel((5, 2))), (0, 0)) if max(shot.getpixel((5, 2))) > 225 else im.paste(shot.crop((0, 0, w, 3)).resize((w, 96)), (0, 0));   # a light page: one plain colour above (stretched rows smeared a coloured border)
    im.paste(shot, (0, 96)); im.paste(Image.new('RGB', (w, 60), shot.getpixel((5, h - 4))), (0, h + 96)); d = ImageDraw.Draw(im)   # below: one plain colour (stretched rows smeared any text that touched the edge)
    lum = sum(im.getpixel((80, 40))) / 3; ink = (255, 255, 255) if lum < 150 else (30, 30, 30); sans = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 34)
    d.text((70, 50), '9:41', font=sans, fill=ink, anchor='lm')
    for i in range(4): d.rounded_rectangle((592 + i * 11, 62 - 5 * i - 6, 598 + i * 11, 64), 2, fill=ink)
    d.rounded_rectangle((658, 40, 708, 64), 7, outline=ink, width=2); d.rounded_rectangle((662, 44, 700, 60), 4, fill=ink)
    lb = sum(im.getpixel((w // 2, h + 96 + 30))) / 3; d.rounded_rectangle((w / 2 - 130, h + 96 + 26, w / 2 + 130, h + 96 + 36), 5, fill=(255, 255, 255) if lb < 150 else (40, 40, 40)); return im
def phone(shot, h):
    shot = framed(shot); w = round(h * shot.width / shot.height); b = round(h * .016); r = round(h * .07); s = shot.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    p = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); dp = ImageDraw.Draw(p); dp.rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), r + b, fill=(78, 76, 74, 255)); dp.rounded_rectangle((3, 3, w + 2 * b - 4, h + 2 * b - 4), r + b - 3, fill=(20, 19, 18, 255)); p.paste(s, (b, b), m); return p
def canvas(title, sub=None):
    im = Image.new('RGB', (W, H), IVORY); d = ImageDraw.Draw(im); d.text((W / 2, 150), title, font=TITLE(118), fill=DEEP, anchor='mm')
    d.line((W / 2 - 70, 240, W / 2 + 70, 240), fill=TERRA, width=4)
    if sub: d.text((W / 2, 318), sub, font=SUB(62), fill=TERRA, anchor='mm')
    return im, d
def put(im, p, x, top):
    sh = Image.new('RGBA', (p.width + 120, p.height + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 78, p.width + 60, p.height + 78), 90, fill=(60, 45, 30, 70)); sh = sh.filter(ImageFilter.GaussianBlur(26)); im.paste(sh, (x - 60, top - 60), sh); im.paste(p, (x, top), p)
def row(im, shots, labels=None, top=430, h=1380, gap=110, size=64):
    ps = [phone(s, h) for s in shots]; tot = sum(p.width for p in ps) + gap * (len(ps) - 1); x = (W - tot) // 2; d = ImageDraw.Draw(im)
    for i, p in enumerate(ps):
        put(im, p, x, top)
        if labels: d.text((x + p.width / 2, top + p.height + 70), labels[i], font=BODY(size), fill=MUTED, anchor='mm')
        x += p.width + gap
def save(im, n): im.save(os.path.join(OUT, n), quality=92); im.resize((900, 675), Image.LANCZOS).save(os.path.join(OUT, n.replace('.jpg', '-900.jpg')), quality=85)

if want('03'): im, d = canvas('An envelope arrives at their seat', 'one tap, and it opens like a real letter'); row(im, [film(-1.95), film(3.75), film(5.8), film(9.6)], ['Laid at their place', 'Sealed with your initials', 'Your letter slides out', 'Your names, date, place'], top=480, h=1200, gap=110, size=58); save(im, '03-opens.jpg')
if want('04'): im, d = canvas('Counting the days with you', 'a countdown, your photo, and one tap puts the date in their calendar'); row(im, [film(9.6), film(12.0)], ['Straight into their calendar', 'Days to go, and your photo'], gap=420); save(im, '04-countdown.jpg')
if want('05'): im, d = canvas('Find out early who can come', 'guests answer on the page — every reply lands on one private list'); row(im, [walk('s7-reply-form'), walk('s8-reply-done'), walk('s9-guest-list')], ['A quick early answer', 'Guests see their reply', 'Your private guest list']); save(im, '05-replies.jpg')
if want('06'): im, d = canvas('Evening falls as they read', 'and when a guest hopes to come, the lights come on for them'); row(im, [film(14.04), film(21.2), film(27.8)], ['Dusk moves with the page', 'The lights are on for you', 'A seat is waiting for you']); save(im, '06-night.jpg')
if want('07'): im, d = canvas('No Canva. No account. Ready in minutes.', 'type your names and your date — your page changes as you type'); row(im, [walk('s2a-form-names'), walk('s3-form-fields'), walk('s4-preview')], ['A live preview as you type', 'Names, a line, a photo', 'Look before you send']); save(im, '07-easy.jpg')
if want('08'):      # one link, any way: the buyer's own share buttons + how the link looks in a message (the page's real link preview: title, line and picture)
    im, d = canvas('One link. Send it any way you like.', 'text message, WhatsApp, email — everyone opens the same page'); h = 1380; top = 430
    p = phone(walk('s5-links'), h)
    # a plain message thread, not any app's own look
    cw, ch = 780, 1688; chat = Image.new('RGB', (cw, ch), (236, 232, 226)); dc = ImageDraw.Draw(chat); dc.rectangle((0, 0, cw, 150), fill=(250, 248, 244)); dc.text((cw / 2, 92), 'Family', font=SANS(42), fill=(40, 40, 40), anchor='mm')
    def bubble(y, lines, me=True):
        fw = max(dc.textlength(t, font=SANS(36)) for t in lines) + 56; bh = 46 * len(lines) + 40; x0 = cw - 40 - fw if me else 40
        dc.rounded_rectangle((x0, y, x0 + fw, y + bh), 34, fill=(76, 84, 54) if me else (255, 255, 255))
        for i, t in enumerate(lines): dc.text((x0 + 28, y + 20 + i * 46), t, font=SANS(36), fill=(255, 255, 255) if me else (40, 40, 40))
        return y + bh
    y = bubble(210, ['We have a date!!']); y = bubble(y + 18, ['Keep June 12 free'])
    pv = Image.open(os.path.join(HERE, '../../../product/wedding-tuscany-1-2026-12-26/assets/preview.jpg')).convert('RGB'); kw = 560; kh = round(kw * pv.height / pv.width); x0 = cw - 40 - kw; y += 18
    card = Image.new('RGB', (kw, kh + 150), (255, 255, 255)); card.paste(pv.resize((kw, kh), Image.LANCZOS), (0, 0)); dk = ImageDraw.Draw(card); dk.text((26, kh + 24), 'We’re getting married!', font=SANSB(38), fill=(30, 30, 30)); dk.text((26, kh + 84), 'Tap to open', font=SANS(32), fill=(110, 110, 110))
    m = Image.new('L', card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, kw - 1, kh + 149), 34, fill=255); chat.paste(card, (x0, y), m); y += kh + 150
    y = bubble(y + 40, ['Oh my goodness!!', 'It opened like a real letter'], False); y = bubble(y + 18, ['Answered. See you in Tuscany'], False)
    q = phone(chat, h); gap = 150; x = (W - p.width - q.width - gap) // 2; put(im, p, x, top); put(im, q, x + p.width + gap, top)
    d.text((x + p.width / 2, top + p.height + 70), 'Your share buttons', font=BODY(64), fill=MUTED, anchor='mm'); d.text((x + p.width + gap + q.width / 2, top + q.height + 70), 'How your link arrives', font=BODY(64), fill=MUTED, anchor='mm'); save(im, '08-send.jpg')
if want('09'): im, d = canvas('Later: your whole wedding website', 'a separate listing in our shop — same link, and the replies you have stay'); row(im, [film(9.6), walk('s6b-upgrade'), site('09-guest-card-buttons'), site('11-guest-days')], ['Now: save the date', 'Move up from your page', 'The whole website', 'The weekend schedule'], top=500, h=1120, gap=130, size=54); save(im, '09-upgrade.jpg')
if want('10'):
    im, d = canvas('What you get'); items = ['An animated save the date on one link, for any phone or computer',
      'It opens like a letter: an envelope at their seat, sealed in wax with your initials',
      'Your names, your date and your place, with a countdown of the days',
      'A calendar button, so the date goes straight into their phone',
      '“Will you be able to come?” — early replies on a private list that fills itself',
      'One photo of the two of you (optional) — the design itself is fixed, as shown',
      'Soft original music that starts when a guest taps — with a mute button',
      'Edit as often as you like; the page stays online until 60 days after the wedding',
      'One payment: no subscription and no fee per guest']
    y = 390
    for t in items:
        d.ellipse((330, y + 22, 358, y + 50), fill=TERRA); d.text((410, y), t, font=BODY(62), fill=DEEP); y += 158
    d.text((W / 2, 1900), 'One finished design: your words, your initials, your photo. A digital product — nothing is shipped.', font=SUB(54), fill=MUTED, anchor='mm'); save(im, '10-what-you-get.jpg')
if want('11'):
    n = film(27.8); im = Image.new('RGB', (W, H), (18, 20, 34)); bg = n.resize((W, round(W * 1688 / 780)), Image.LANCZOS).crop((0, 1500, W, 1500 + H)).filter(ImageFilter.GaussianBlur(40)); im.paste(bg, (0, 0)); p = phone(n, 1700); im.paste(p, ((W - p.width) // 2, 160), p); save(im, '11-ending.jpg')
print(sorted(f for f in os.listdir(OUT) if not f.endswith('-900.jpg')))
