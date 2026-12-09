#!/usr/bin/env python3
# Listing pictures of the 80th birthday invitation "The Family Album" (9 Dec 2026, Opus; from make_listing_70.py):
# HTML slides 900x675 css, rendered x3 = 2700x2025, saved as etsy-listing-1..10.jpg. Lettering of the 80th: Os = Old Standard TT,
# Oi = its italic, Sc = Spectral SC 500, Ms = Mrs Saint Delafield. Palette: dark green #1E3C2F, old gold #B98A3A, pale gold
# #E9CF8E, cream #F7F1E4. Picture 1 has NO text (rule of 1 Dec 2026). Same party everywhere (Eleanor, Saturday May 15,
# The Garden Room); picture 2 William. No photographs of people anywhere.
# usage: make_listing_80.py OUTDIR FONTDIR LSHOTS LSCENES FACEDIR ENVDIR SCENE_S STAMP [names...]
#   FONTDIR = the product's fonts/ (woff2); LSHOTS = listing_shots_80.js output; LSCENES = listing_scenes_80.js output + v-*.png
#   (frames of the 05 video); FACEDIR = out/face (face-sample.jpg, face-sample-william.jpg, face-writein.jpg); ENVDIR = out/env
#   (open.png, closed.png); SCENE_S = out/layers/scena-s.png; STAMP = out/layers/stamp.png
import sys, os, asyncio
OUT, FD, LS, SC, FA, EN, SCN, STP = sys.argv[1:9]; ONLY = sys.argv[9:]
u = lambda p: 'file://' + os.path.abspath(p) + '/'
f1 = lambda p: 'file://' + os.path.abspath(p)
FONT, LS, SC, FA, EN = u(FD), u(LS), u(SC), u(FA), u(EN); SCN, STP = f1(SCN), f1(STP)
GRN = '#1E3C2F'; GLD = '#B98A3A'; PG = '#E9CF8E'; CRM = '#F7F1E4'; INK = '#16271E'; MUT = '#4A5A50'
CSS = '''
@font-face{font-family:'Os';src:url({f}old-standard-tt-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Oi';src:url({f}old-standard-tt-latin-400-italic.woff2) format('woff2')}
@font-face{font-family:'Ob';src:url({f}old-standard-tt-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'Sc';src:url({f}spectral-sc-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'Ms';src:url({f}mrs-saint-delafield-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#F7F1E4;font-family:'Os',Georgia,serif;color:#16271E;font-variant-numeric:lining-nums}
.abs{position:absolute}
.s *{font-variant-numeric:lining-nums!important}   /* the `font` shorthand resets it - Spectral SC 01 read as o1 */
.h{position:absolute;left:30px;right:30px;top:22px;text-align:center}
.h h1{margin:0;font-family:'Os';font-weight:400;font-size:43px;line-height:1.06;color:#1E3C2F}
.h p{margin:8px 0 0;font-family:'Sc';font-size:15px;letter-spacing:.2em;text-transform:uppercase;color:#8A6A2E}
.dark .h h1{color:#F7F1E4}.dark .h p{color:#E9CF8E}
.band{position:absolute;left:0;right:0;bottom:0;height:50px;background:#1E3C2F;border-top:2px solid #B98A3A;color:#F7F1E4;display:flex;align-items:center;justify-content:center;font-family:'Os';font-size:19px;letter-spacing:.03em}
.band b{color:#E9CF8E;font-weight:400;margin-left:.35em}
.phone{position:absolute;border-radius:27px;background:#15181a;padding:7px;box-shadow:0 18px 34px rgba(0,0,0,.4)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.cap{position:absolute;width:256px;text-align:center;font-size:17px;line-height:1.3}
.cap b{display:block;font-family:'Os';font-weight:400;font-size:22px;color:#1E3C2F;margin-bottom:3px}
.dark .cap{color:#EFE6D2}.dark .cap b{color:#E9CF8E}
.num{display:inline-block;width:28px;height:28px;line-height:29px;border-radius:50%;background:#E9CF8E;color:#16271E;font-family:'Sc';font-size:17px;text-align:center;margin-right:8px;vertical-align:2px}
.card{position:absolute;display:block;box-shadow:0 18px 34px rgba(0,0,0,.42),0 3px 8px rgba(0,0,0,.3)}
.env{position:absolute;display:block;filter:drop-shadow(0 14px 18px rgba(0,0,0,.4))}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
'''.replace('{f}', FONT)
def page(body, cls=''): return '<!doctype html><meta charset="utf-8"><style>' + CSS + '</style><div class="s %s">' % cls + body + '</div>'
def head(h, p): return '<div class="h"><h1>%s</h1><p>%s</p></div>' % (h, p)
def band(t): return '<div class="band">%s</div>' % t
def phone(src, x, y, w=178, rot=0): return '<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)"><img src="%s"></div>' % (x, y, w, round(w * 386 / 178), rot, src)
def three(shots, caps, y=118):
    o = ''
    for i, (s, c) in enumerate(zip(shots, caps)):
        cx = 170 + i * 280
        o += phone(s, cx - 89, y) + '<div class="cap" style="left:%dpx;top:%dpx"><b><span class="num">%d</span>%s</b>%s</div>' % (cx - 128, y + 398, i + 1, c[0], c[1])
    return o
def leather(pos='center', veil=0.0, size='cover', blur=0, dark=False):
    return '<div class="bg" style="background-image:url(%s);background-position:%s;background-size:%s;%s"></div>' % (SCN, pos, size, 'filter:blur(%spx);inset:-14px' % blur if blur else '') + \
           ('<div class="abs" style="inset:0;background:rgba(%s,%s)"></div>' % ('8,16,11' if dark else '247,241,228', veil) if veil else '')
def face(src, x, y, w, rot, extra=''): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);%s">' % (src, x, y, w, rot, extra)
def env(name, x, y, w, rot): return '<img class="env" src="%s%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg)">' % (EN, name, x, y, w, rot)
S = {}
# ---- 1 cover, NO text: the card (Eleanor) large with the gold 80, out of the OPEN envelope (green-and-gold lining behind it),
#      the CLOSED envelope with the green wax 80 lower left, the phone with the open invitation on the right; the leather scene
#      with the cake (lit candles) and gifts as the surround, a little soft
COVER = SCN   # revision 2: the cover backdrop out/layers/naslovna-pozadina.png (cake with seven lit candles, no bow), passed as SCENE
# revision 9 Dec: NO open envelope on the cover (the green-and-gold lining read as Christmas); the phone 25 % larger and in front;
# the closed envelope lies on the leather: a soft contact shadow and a gentle light from the upper left (like the scene)
def lying_env(x, y, w, rot):
    h = round(w * 936 / 1290)
    return ('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)">' % (x, y, w, h, rot) +
            '<div class="abs" style="left:4%%;right:-2%%;top:10%%;bottom:-6%%;border-radius:6px;background:rgba(4,8,5,.7);filter:blur(10px);transform:translate(8px,10px)"></div>' +
            '<div class="abs" style="left:1%%;right:1%%;top:2%%;bottom:0;border-radius:3px;background:rgba(4,8,5,.5);filter:blur(2.5px);transform:translate(1px,2px)"></div>' +
            '<img src="%sclosed.png" style="position:absolute;inset:0;width:100%%;height:100%%">' % EN +
            '<div class="abs" style="inset:0;-webkit-mask:url(%sclosed.png) 0 0/100%% 100%%;mask:url(%sclosed.png) 0 0/100%% 100%%;background:linear-gradient(135deg,rgba(255,236,200,.22) 0%%,rgba(255,236,200,0) 45%%,rgba(0,0,0,.16) 100%%)"></div></div>' % (EN, EN))
S['etsy-listing-1'] = page('<div class="bg" style="background-image:url(%s);background-size:950px auto;background-position:14px -24px;background-repeat:no-repeat;filter:blur(1.1px);inset:-10px"></div>' % COVER +
      '<div class="abs" style="inset:0;background:radial-gradient(ellipse at 48% 45%,rgba(8,16,11,0) 45%,rgba(8,16,11,.35))"></div>' +
      face(FA + 'face-sample.jpg', 36, 34, 396, -3) +
      lying_env(392, 486, 252, 4) +
      phone(LS + 'guest-done.png', 652, 70, 232, 4))
# ---- 2 the same invitation for him
S['etsy-listing-2'] = page(leather('20% 10%', .55, '1350px auto', 2, True) +
      env('open.png', 20, 150, 300, -9) +
      face(FA + 'face-sample-william.jpg', 140, 36, 405, -2) +
      '<div class="abs" style="left:592px;top:112px;width:290px;font-size:18px;line-height:1.45;color:#EFE6D2">'
      '<div style="font-family:Os;font-size:31px;line-height:1.08;color:#F7F1E4;margin-bottom:4px;white-space:nowrap">For Mom or for Dad</div>'
      '<div style="font-family:Ms;font-size:40px;line-height:1.1;color:%s;margin-bottom:14px">the same invitation</div>'
      'Type the name &mdash; William, Eleanor, Grandma, Papa &mdash; and every line is yours: the heading, the schedule, the note.'
      '<div style="margin-top:12px;font-size:16px;color:#E9CF8E">Only the words change &mdash; the card has no photo.</div>'
      '<div style="margin-top:12px;font-size:16px;color:#D9C9A0">Green and gold like an old family album &mdash; for him or for her.</div></div>' % PG +
      band('One design for <b>an 80th for him or for her</b>'), 'dark')
# ---- 3 what the guests see
S['etsy-listing-3'] = page('<div class="bg" style="background:#EFE8D8"></div>' + head('What your guests see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three([LS + 'guest-sealed.png', LS + 'guest-gold.png', LS + 'guest-done.png'],
            [('The seal', 'The envelope lands on the table; a brass stamp presses the 80 into green wax.'), ('The decades turn', 'The decades flip by like album pages &mdash; 10, 20, 30&hellip; &mdash; and stop at a golden 80.'), ('The details', 'Date, place, the afternoon &mdash; and big buttons to reply.')]) +
      band('Made for guests of every age: <b>clear text and big buttons</b>'))
# ---- 4 friends from every decade
S['etsy-listing-4'] = page(head('Friends from every decade', 'your private guest list &middot; no app &middot; no account') +
      phone(LS + 'guest-reply.png', 100, 108, 196, -3) + phone(LS + 'host-groups.png', 360, 108, 196, 3) +
      '<div class="cap" style="left:70px;top:540px"><b>Guests reply</b>name &middot; how many<br>since when &middot; a wish</div>'
      '<div class="cap" style="left:330px;top:540px"><b>You see the list</b>grouped by decade, the head count, every message</div>' +
      '<div class="abs" style="left:628px;top:150px;width:246px;font-size:18px;line-height:1.42"><div style="font-family:Ms;font-size:36px;line-height:1.05;color:%s;margin-bottom:12px;white-space:nowrap">a whole life in one list</div>Each guest taps how long they have known the guest of honor &mdash; Family, the 1950s, the 60s, the 70s&hellip; Your list gathers them decade by decade, lovely to read aloud before the cake.<div style="margin-top:12px;font-size:15px;color:%s">Replies are stored privately and deleted 60 days after the party.</div></div>' % (GRN, MUT) +
      band('One price for the whole guest list &mdash; <b>no fee per guest</b>'))
# ---- 5 the seal, close: the green wax 80 with its gold ribbon tails, the brass-and-ebony stamp just lifted beside it
S['etsy-listing-5'] = page(leather('50% 80%', .15, 'cover', 3, True) +
      env('closed.png', 18, 110, 860, -2) +
      '<div class="abs" style="left:%dpx;top:%dpx;width:150px;height:70px;border-radius:50%%;background:rgba(20,10,4,.5);filter:blur(8px);transform:translate(-2px,14px) rotate(-2deg)"></div>' % (18 + 860 * 645 / 1290 - 75, 110 + 860 * 504 / 1290 - 35) +
      '<img class="abs" src="%sclosed.png" style="left:18px;top:110px;width:860px;transform:rotate(-2deg);-webkit-mask:radial-gradient(circle 70px at 50%% 53.8%%,#000 0,#000 66px,transparent 70px);mask:radial-gradient(circle 70px at 50%% 53.8%%,#000 0,#000 66px,transparent 70px)">' % EN +
      '<div class="abs" style="left:612px;top:329px;width:104px;height:26px;border-radius:50%;background:rgba(10,6,3,.5);filter:blur(9px)"></div>' +
      '<img src="%s" style="position:absolute;left:640px;top:96px;width:78px;transform:rotate(7deg);filter:saturate(.75) brightness(.93) drop-shadow(0 6px 6px rgba(0,0,0,.35))">' % STP +
      '<div class="abs" style="left:0;right:0;top:0;height:150px;background:linear-gradient(rgba(8,16,11,.94) 62%%,rgba(8,16,11,0))"></div>' +
      head('Sealed while your guests watch', 'a drop of forest-green wax &middot; a brass stamp &middot; the number 80') +
      band('The envelope, the seal and the turning pages are <b>animated &mdash; on their phone</b>'), 'dark')
# ---- 6 how you make it
S['etsy-listing-6'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app') +
      three([LS + 'buyer-top.png', LS + 'buyer-form.png', LS + 'buyer-replies.png'],
            [('Open your page', 'The link is in file 01; type your Etsy order number.'), ('Add the details', 'Name, date, place, the afternoon &mdash; warm lines are ready to tap.'), ('Send one link', 'WhatsApp, text, email &mdash; and get your guest list link.')]) +
      band('Change something? Edit and send again &mdash; <b>as often as you like</b>'))
# ---- 7 the invitation itself
S['etsy-listing-7'] = page(leather('80% 20%', .6, '1350px auto', 2.5, True) +
      face(FA + 'face-sample.jpg', 96, 26, 396, -2) +
      '<div class="abs" style="left:560px;top:96px;width:310px;font-size:18px;line-height:1.45;color:#EFE6D2">'
      '<div style="font-family:Os;font-size:36px;line-height:1.08;color:#F7F1E4;margin-bottom:14px">Green &amp; gold, like a family album</div>'
      'A cream card like an album page with a fine gold frame. The golden <span style="color:%s">80</span> sits on a dark green plaque held by four photo corners, with the years under it.'
      '<div style="margin-top:14px">Your words on every line &mdash; even the heading. The years (&ldquo;1947 &mdash; 2027&rdquo;), the afternoon and a short note are optional.</div></div>' % PG +
      band('Warm, elegant and easy to read &mdash; <b>for a family 80th</b>'), 'dark')
# ---- 8 make it a video
S['etsy-listing-8'] = page(head('Or make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      phone(SC + 'v-2.6.png', 70, 116, 172, -3) + phone(SC + 'v-7.05.png', 262, 132, 172, 2) + phone(SC + 'v-9.0.png', 454, 116, 172, -2) +
      '<div class="abs" style="left:660px;top:150px;width:220px;font-size:17.5px;line-height:1.4"><div style="font-family:Ms;font-size:40px;line-height:1.05;color:%s;margin-bottom:14px">for the family chat</div>'
      'Tap <span style="color:%s">&ldquo;Make it a video&rdquo;</span> on your page. A few seconds later you have an MP4 with your details &mdash; to send in any chat or to keep.<div style="margin-top:14px;font-size:15px;color:%s">Vertical 1080 &times; 1920, no music. Safari on iPhone (iOS 16.4+) or Chrome.</div></div>' % (GRN, GRN, MUT) +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 9 what you get + the short questions
FILES = [('01', 'Start Here', 'PDF &middot; the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '5&times;7 in with bleed and cut marks &mdash; to fill in by hand'), ('03', 'Print-at-home PDF', 'US Letter and A4, with cut marks'), ('04', 'JPG + PNG images', '1500 &times; 2100 px, 300 dpi, in one ZIP'), ('05', 'Animated preview', 'MP4, 12 s, vertical &mdash; what guests see')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:12px"><div style="flex:none;width:50px;height:50px;border-radius:14px;background:%s;color:%s;font:500 20px/51px Sc;text-align:center">%s</div><div><div style="font-family:Os;font-size:21px;color:#1E3C2F">%s</div><div style="font-size:15.5px;color:#4A5A50">%s</div></div></div>' % (((GRN, CRM) if i % 2 == 0 else (PG, INK)) + (n, t, d)) for i, (n, t, d) in enumerate(FILES))
QA = [('Do guests need an app?', 'No &mdash; the link opens in any browser.'), ('How long can I edit my invitation?', 'Your personal page stays open for 30 days from the first opening (up to 100 invitation links).'), ('And the invitations I already sent?', 'They keep working &mdash; and your files are yours forever.'), ('Can I add a photo?', 'No &mdash; the card and the scene are the same for everyone; only the words are yours.')]
qa = ''.join('<div style="background:#fff;border:2px solid #E2D6B8;border-radius:16px;padding:11px 16px;margin-bottom:11px"><div style="font-family:Os;font-size:20px;color:#1E3C2F;margin-bottom:2px">%s</div><div style="font-size:16px;line-height:1.3">%s</div></div>' % q for q in QA)
S['etsy-listing-9'] = page(head('What you get', '5 files &middot; instant download &middot; the short answers') +
      '<div class="abs" style="left:46px;top:132px;width:440px">' + rows + '</div>' +
      '<div class="abs" style="left:500px;top:128px;width:360px">' + qa + '</div>' +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 10 print + download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file <span style="font-family:Sc">01</span>', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['etsy-listing-10'] = page(head('Print it, too &mdash; and instant download', 'with your details, or write them in by hand') +
      face(FA + 'face-sample.jpg', 44, 140, 228, -4) + face(FA + 'face-writein.jpg', 214, 158, 228, 4) +
      '<div class="cap" style="left:60px;top:500px;width:370px"><b>Two ways to print</b>your details from your page &middot; or the write-in files 02&#8209;04</div>' +
      '<div class="abs" style="left:478px;top:150px;width:390px">' + ''.join('<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:28px"><div style="flex:none;width:50px;height:50px;border-radius:50%%;background:%s;color:%s;font:500 22px/51px Sc;text-align:center">%d</div><div><div style="font-family:Os;font-size:25px;color:#1E3C2F;margin-bottom:3px">%s</div><div style="font-size:18.5px;line-height:1.36">%s</div></div></div>' % ((GRN, PG, GRN)[i], (CRM, INK, CRM)[i], i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
      band('Best on matte cardstock, <b>250&ndash;300 gsm</b>'))

async def main():
    from playwright.async_api import async_playwright
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        for name, html in S.items():
            if ONLY and name not in ONLY: continue
            fn = '/tmp/_li80_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            for f in ("400 20px Os", "400 20px Oi", "400 16px Sc", "400 20px Ms"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.wait_for_timeout(150)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            if missing: print('MISSING in', name, missing)
            png = '/tmp/_li80_%s.png' % name
            await pg.screenshot(path=png); await pg.close()
            Image.open(png).convert('RGB').save('%s/%s.jpg' % (OUT, name), quality=90, optimize=True, progressive=True); print(name)
        await b.close()
asyncio.run(main())
