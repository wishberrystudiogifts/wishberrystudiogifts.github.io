"""Listing pictures 2-10 for the wedding website: real screenshots of the page in drawn phones, one message a picture (2700 x 2025).
Usage: listing_images.py FILM_FRAMES_DIR WALK_SHOTS_DIR SWITCH_SHOTS_DIR OUT_DIR      (film_wed.mjs, walk_wed.mjs, switch_check.mjs)
28 Dec 2026: the film is the REAL guest's page (GUEST=1 film_wed.mjs OUT 24 0, no waiter's hand): nothing of the demo is in a picture.
  ONLY=02,03,09,10 makes only those (they need the film alone);  PATCH05=1 only rewrites the middle label of an existing 05-rsvp.jpg in OUT_DIR.
  Pictures 04-08 need the walk and switch shots. The couple's pages and the guest list ask Google Fonts for Fraunces: where that address is closed, install the font first (npm pack @fontsource-variable/fraunces, woff2 -> ttf into ~/.fonts, fc-cache), else the headings come out in a fallback serif."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FILM, WALK, SW, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True); FD = os.path.join(os.path.dirname(__file__), '..', 'fonts-ttf')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
TITLE, SUB, BODY, SCRIPT = lambda s: F('della-respira-latin-400-normal.ttf', s), lambda s: F('cardo-latin-400-italic.ttf', s), lambda s: F('cardo-latin-400-normal.ttf', s), lambda s: F('corinthia-latin-400-normal.ttf', s)
W, H, IVORY, DEEP, TERRA, MUTED = 2700, 2025, (243, 236, 223), (47, 53, 36), (150, 74, 42), (98, 89, 76)
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]; want = lambda n: not ONLY or n in ONLY
LEAD = 3.6      # seconds of the waiter's hand at the start of the film (film_wed.mjs OUT 24 3.6)
film = lambda t: Image.open('%s/%04d.jpg' % (FILM, round((t + LEAD) * 24))).convert('RGB')
walk = lambda n: Image.open(os.path.join(WALK, n + '.png')).convert('RGB'); sw = lambda n: Image.open(os.path.join(SW, n + '.png')).convert('RGB')
def phone(shot, h):
    w = round(h * 780 / 1688); b = round(h * .016); r = round(h * .07); s = shot.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    p = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); dp = ImageDraw.Draw(p); dp.rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), r + b, fill=(78, 76, 74, 255)); dp.rounded_rectangle((3, 3, w + 2 * b - 4, h + 2 * b - 4), r + b - 3, fill=(20, 19, 18, 255)); p.paste(s, (b, b), m); return p   # a thin lighter rim: a metal edge, not a marker outline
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

if os.environ.get('PATCH05'):   # the middle phone shows the guest's reply card (it covers the lights): the label says what is seen
    im = Image.open(os.path.join(OUT, '05-rsvp.jpg')).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle((1020, 1840, 1680, 1930), fill=IVORY); d.text((W / 2, 430 + 1380 + round(1380 * .016) * 2 + 70), 'Guests see their reply', font=BODY(64), fill=MUTED, anchor='mm'); save(im, '05-rsvp.jpg'); print('05 patched'); sys.exit()
if want('02'): im, d = canvas('An envelope arrives at their seat', 'one tap, and it opens like a real letter'); row(im, [film(-1.93), film(3.75), film(5.35), film(9.6)], ['Laid at their place', 'Sealed with your initials', 'Your letter slides out', 'Your names, date, place'], top=500, h=1180, gap=78); save(im, '02-opens.jpg')
if want('03'): im, d = canvas('Night falls as they read', 'and when a guest says yes, the lights come on for them'); row(im, [film(15.6), film(22.6), film(26.1)], ['Evening moves with the page', 'RSVP right on the page', 'The lights are on for you']); save(im, '03-night.jpg')
if want('04'): im, d = canvas('Everything your guests need, on one link'); row(im, [film(13.2), walk('11-guest-days'), walk('12-guest-venue'), walk('13-guest-travel')], ['Your photo, your words', 'The weekend', 'Venue and map', 'Getting there'], top=420, h=1150, gap=80); save(im, '04-details.jpg')
if want('05'): im, d = canvas('Replies gather themselves', 'guests answer on the page — you open one private list'); row(im, [walk('16-guest-rsvp-form'), walk('17-guest-reply-done'), walk('19-guest-list')], ['Head count and a note', 'Guests see their reply', 'Your private guest list'], top=420, h=1320); d.text((W / 2, 1962), 'the small “made by” note under a reply is yours to switch off — one tick in your form', font=SUB(46), fill=MUTED, anchor='mm'); save(im, '05-rsvp.jpg')
if want('06'): im, d = canvas('No Canva. No account. Ready in minutes.', 'type your details and watch your page change as you type'); row(im, [sw('2b-form-website'), walk('03-couple-weekend'), walk('06-couple-links')], ['A live preview of your page', 'Switch parts on or off', 'One link for all guests']); save(im, '06-easy.jpg')
if want('07'): im, d = canvas('Start with a Save the Date', 'then switch on the whole website — your guests keep the same link'); row(im, [sw('4-guest-std'), sw('3-form-std'), film(9.6)], ['Now: save the date', 'One switch in your form', 'Later: the whole website']); save(im, '07-save-the-date.jpg')
if want('08'): im, d = canvas('Change anything, any time', 'new venue, new schedule? Save it and your guests see it right away'); row(im, [walk('07-couple-links-2'), walk('04-couple-good-to-know'), walk('05-couple-preview')], ['Your private edit link', 'Edit on your phone', 'Preview before you save']); save(im, '08-edit.jpg')
# what you get
if want('09'):
    im, d = canvas('What you get'); items = ['Your own wedding website on one link, for any phone or computer',
      'An animated invitation: an envelope at their seat, sealed in wax with your initials',
      'Save the Date included: send it now, switch on the whole website later',
      'RSVP with head count and a note for meals — on a private list that fills itself',
      'Your weekend schedule, venue and map, travel, dress code, Q&A and gifts',
      'One photo of the two of you (optional) and a calendar button for guests',
      'Soft original music that starts when a guest taps — with a mute button',
      'Edit as often as you like; the page stays online until 60 days after the wedding',
      'One payment: no subscription and no fee per guest']
    y = 390
    for t in items:
        d.ellipse((330, y + 22, 358, y + 50), fill=TERRA); d.text((410, y), t, font=BODY(62), fill=DEEP); y += 158
    d.text((W / 2, 1900), 'One finished design: your words, your initials, your photo. A digital product — nothing is shipped.', font=SUB(54), fill=MUTED, anchor='mm'); save(im, '09-what-you-get.jpg')
# the last picture: the night, full frame
if want('10'):
    n = film(34.2); s = n.resize((round(H * 780 / 1688) * 1, H), Image.LANCZOS); im = Image.new('RGB', (W, H), (18, 20, 34)); bg = n.resize((W, round(W * 1688 / 780)), Image.LANCZOS).crop((0, 1500, W, 1500 + H)).filter(ImageFilter.GaussianBlur(40)); im.paste(bg, (0, 0)); p = phone(n, 1700); im.paste(p, ((W - p.width) // 2, 160), p); save(im, '10-ending.jpg')
print(sorted(f for f in os.listdir(OUT) if not f.endswith('-900.jpg')))
