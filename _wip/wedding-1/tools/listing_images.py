"""Listing pictures 2-10 for the wedding website: real screenshots of the page in drawn phones, one message a picture (2700 x 2025).
Usage: listing_images.py FILM_FRAMES_DIR WALK_SHOTS_DIR SWITCH_SHOTS_DIR OUT_DIR      (film_wed.mjs, walk_wed.mjs, switch_check.mjs)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FILM, WALK, SW, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True); FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
TITLE, SUB, BODY, SCRIPT = lambda s: F('della-respira-latin-400-normal.ttf', s), lambda s: F('cardo-latin-400-italic.ttf', s), lambda s: F('cardo-latin-400-normal.ttf', s), lambda s: F('corinthia-latin-400-normal.ttf', s)
W, H, IVORY, DEEP, TERRA, MUTED = 2700, 2025, (243, 236, 223), (47, 53, 36), (150, 74, 42), (98, 89, 76)
film = lambda t: Image.open('%s/%04d.jpg' % (FILM, round(t * 24))).convert('RGB')
walk = lambda n: Image.open(os.path.join(WALK, n + '.png')).convert('RGB'); sw = lambda n: Image.open(os.path.join(SW, n + '.png')).convert('RGB')
def phone(shot, h):
    w = round(h * 780 / 1688); b = round(h * .016); r = round(h * .07); s = shot.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    p = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), r + b, fill=(29, 27, 25, 255)); p.paste(s, (b, b), m); return p
def canvas(title, sub=None):
    im = Image.new('RGB', (W, H), IVORY); d = ImageDraw.Draw(im); d.text((W / 2, 150), title, font=TITLE(118), fill=DEEP, anchor='mm')
    d.line((W / 2 - 70, 240, W / 2 + 70, 240), fill=TERRA, width=4)
    if sub: d.text((W / 2, 318), sub, font=SUB(62), fill=TERRA, anchor='mm')
    return im, d
def row(im, shots, labels=None, top=430, h=1380, gap=110):
    ps = [phone(s, h) for s in shots]; tot = sum(p.width for p in ps) + gap * (len(ps) - 1); x = (W - tot) // 2; d = ImageDraw.Draw(im)
    for i, p in enumerate(ps):
        sh = Image.new('RGBA', (p.width + 120, p.height + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 78, p.width + 60, p.height + 78), 90, fill=(60, 45, 30, 70)); sh = sh.filter(ImageFilter.GaussianBlur(26)); im.paste(sh, (x - 60, top - 60), sh)
        im.paste(p, (x, top), p)
        if labels: d.text((x + p.width / 2, top + p.height + 70), labels[i], font=BODY(64), fill=MUTED, anchor='mm')
        x += p.width + gap
def save(im, n): im.save(os.path.join(OUT, n), quality=92); im.resize((900, 675), Image.LANCZOS).save(os.path.join(OUT, n.replace('.jpg', '-900.jpg')), quality=85)

im, d = canvas('Delivered to every seat at your table', 'one tap breaks the wax seal, and your invitation unfolds'); row(im, [film(2.25), film(7.2), film(12.0)], ['A waiter sets it down', 'Your initials on the seal', 'Your names, date and place']); save(im, '02-opens.jpg')
im, d = canvas('Night falls as they read', 'and when a guest says yes, the lights come on for them'); row(im, [film(15.0), film(25.2), film(28.5)], ['Evening moves with the page', 'RSVP right on the page', 'The lights are on for you']); save(im, '03-night.jpg')
im, d = canvas('Everything your guests need, on one link'); row(im, [walk('11-guest-days'), walk('12-guest-venue'), walk('13-guest-travel'), walk('14-guest-faq')], ['The weekend', 'Venue and map', 'Getting there', 'Q&A'], top=420, h=1150, gap=80); save(im, '04-details.jpg')
im, d = canvas('Replies gather themselves', 'guests answer on the page — you open one private list'); row(im, [walk('16-guest-rsvp-form'), walk('17-guest-reply-done'), walk('19-guest-list')], ['Meal choice and notes', 'The lights come on', 'Your private guest list']); save(im, '05-rsvp.jpg')
im, d = canvas('No Canva. No account. Ready in minutes.', 'type your details and watch your page change as you type'); row(im, [sw('2-form-website'), walk('03-couple-weekend'), walk('06-couple-links')], ['Live preview as you type', 'Every part is optional', 'One link for all guests']); save(im, '06-easy.jpg')
im, d = canvas('Start with a Save the Date', 'then switch on the whole website — your guests keep the same link'); row(im, [sw('4-guest-std'), sw('3-form-std'), film(12.0)], ['Now: save the date', 'One switch in your form', 'Later: the whole website']); save(im, '07-save-the-date.jpg')
im, d = canvas('Change anything, any time', 'new venue, new schedule? Save it and your guests see it right away'); row(im, [walk('07-couple-links-2'), walk('04-couple-good-to-know'), walk('05-couple-preview')], ['Your private edit link', 'Edit on your phone', 'Preview before you save']); save(im, '08-edit.jpg')
# what you get
im, d = canvas('What you get'); items = ['Your own wedding website on one link, for any phone or computer',
  'An animated invitation: the envelope arrives, the wax seal carries your initials',
  'Save the Date included: send it now, switch on the whole website later',
  'RSVP with meal choice and notes, and a private guest list that fills itself',
  'Your weekend schedule, venue and map, travel, dress code, Q&A and gifts',
  'One photo of the two of you (optional) and a calendar button for guests',
  'Soft original music that starts when a guest taps — with a mute button',
  'Edit as often as you like; the page stays online until 60 days after the wedding']
y = 400
for t in items:
    d.ellipse((330, y + 22, 358, y + 50), fill=TERRA); d.text((410, y), t, font=BODY(62), fill=DEEP); y += 172
d.text((W / 2, 1880), 'A digital product — nothing is shipped. Made by Wishberry Studio.', font=SUB(54), fill=MUTED, anchor='mm'); save(im, '09-what-you-get.jpg')
# the last picture: the night, full frame
n = film(36.6); s = n.resize((round(H * 780 / 1688) * 1, H), Image.LANCZOS); im = Image.new('RGB', (W, H), (18, 20, 34)); bg = n.resize((W, round(W * 1688 / 780)), Image.LANCZOS).crop((0, 1500, W, 1500 + H)).filter(ImageFilter.GaussianBlur(40)); im.paste(bg, (0, 0)); p = phone(n, 1700); im.paste(p, ((W - p.width) // 2, 160), p); save(im, '10-ending.jpg')
print(sorted(f for f in os.listdir(OUT) if not f.endswith('-900.jpg')))
