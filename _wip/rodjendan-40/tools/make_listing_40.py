#!/usr/bin/env python3
# Listing pictures of the 40th birthday invitation "The Greatest Hits" (11 Dec 2026, Opus; from make_listing_80.py):
# HTML slides 900x675 css, rendered x3 = 2700x2025, saved as etsy-listing-1..10.jpg. Lettering of the 40th (names kept from the
# 80th tool): Os/Oi/Ob = Young Serif, Sc = Space Grotesk 600, Ms = Grand Hotel. Palette: petrol #143E44, tangerine #CF5F2B, light
# tangerine #F2B27E, cream #F6EEE2. Picture 1 has NO text (rule of 1 Dec 2026). Same party everywhere (Michael, Saturday May 22,
# The Skyline Lounge); picture 2 Jessica. No photographs of people anywhere.
# usage: make_listing_80.py OUTDIR FONTDIR LSHOTS LSCENES FACEDIR ENVDIR SCENE_S STAMP [names...]
#   FONTDIR = the product's fonts/ (woff2); LSHOTS = listing_shots_80.js output; LSCENES = listing_scenes_80.js output + v-*.png
#   (frames of the 05 video); FACEDIR = out/face (face-sample.jpg, face-sample-william.jpg, face-writein.jpg); ENVDIR = out/env
#   (open.png, closed.png); SCENE_S = out/layers/scena-s.png; STAMP = out/layers/stamp.png
import sys, os, asyncio
OUT, FD, LS, SC, FA, EN, SCN, STP = sys.argv[1:9]; ONLY = sys.argv[9:]
u = lambda p: 'file://' + os.path.abspath(p) + '/'
f1 = lambda p: 'file://' + os.path.abspath(p)
FONT, LS, SC, FA, EN = u(FD), u(LS), u(SC), u(FA), u(EN); SCN, STP = f1(SCN), f1(STP)
GRN = '#143E44'; GLD = '#CF5F2B'; PG = '#F2B27E'; CRM = '#F6EEE2'; INK = '#10282B'; MUT = '#46585A'
CSS = '''
@font-face{font-family:'Os';src:url({f}young-serif-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Oi';src:url({f}young-serif-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Ob';src:url({f}young-serif-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Sc';src:url({f}space-grotesk-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Sg';src:url({f}space-grotesk-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'Ms';src:url({f}grand-hotel-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#F4ECDE;font-family:'Sg',Arial,sans-serif;color:#10282B;font-variant-numeric:lining-nums}
.abs{position:absolute}
.s *{font-variant-numeric:lining-nums!important}
.h{position:absolute;left:30px;right:30px;top:22px;text-align:center}
.h h1{margin:0;font-family:'Os';font-weight:400;font-size:41px;line-height:1.06;color:#143E44}
.h p{margin:8px 0 0;font-family:'Sc';font-size:14px;letter-spacing:.2em;text-transform:uppercase;color:#B4501F}
.dark .h h1{color:#F6EEE2}.dark .h p{color:#F2B27E}
.band{position:absolute;left:0;right:0;bottom:0;height:50px;background:#143E44;border-top:2px solid #CF5F2B;color:#F6EEE2;display:flex;align-items:center;justify-content:center;font-family:'Sg';font-size:18px;letter-spacing:.02em}
.band b{color:#F2B27E;font-weight:400;margin-left:.35em}
.phone{position:absolute;border-radius:27px;background:#15181a;padding:7px;box-shadow:0 18px 34px rgba(0,0,0,.4)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.cap{position:absolute;width:256px;text-align:center;font-size:17px;line-height:1.3}
.cap b{display:block;font-family:'Os';font-weight:400;font-size:21px;color:#143E44;margin-bottom:3px}
.dark .cap{color:#F6EEE2}.dark .cap b{color:#F2B27E}
.num{display:inline-block;width:28px;height:28px;line-height:29px;border-radius:50%;background:#F2B27E;color:#10282B;font-family:'Sc';font-size:17px;text-align:center;margin-right:8px;vertical-align:2px}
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
           ('<div class="abs" style="inset:0;background:rgba(%s,%s)"></div>' % ('6,18,20' if dark else '244,236,222', veil) if veil else '')
def face(src, x, y, w, rot, extra=''): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);%s">' % (src, x, y, w, rot, extra)
def env(name, x, y, w, rot): return '<img class="env" src="%s%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg)">' % (EN, name, x, y, w, rot)
S = {}
# ---- 1 cover, NO text: the card (Michael) large with the record and the 40, the CLOSED tangerine envelope with the teal wax 40 lying
#      on the felt (contact shadow, lamp light), the phone with the open invitation on the right; the night scene (felt, record,
#      cocktails) as the surround, a little soft
COVER = SCN
def lying_env(x, y, w, rot):
    h = round(w * 936 / 1290)
    return ('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)">' % (x, y, w, h, rot) +
            '<div class="abs" style="left:4%%;right:-2%%;top:10%%;bottom:-6%%;border-radius:6px;background:rgba(2,10,12,.7);filter:blur(10px);transform:translate(8px,10px)"></div>' +
            '<div class="abs" style="left:1%%;right:1%%;top:2%%;bottom:0;border-radius:3px;background:rgba(2,10,12,.5);filter:blur(2.5px);transform:translate(1px,2px)"></div>' +
            '<img src="%sclosed.png" style="position:absolute;inset:0;width:100%%;height:100%%">' % EN +
            '<div class="abs" style="inset:0;-webkit-mask:url(%sclosed.png) 0 0/100%% 100%%;mask:url(%sclosed.png) 0 0/100%% 100%%;background:linear-gradient(135deg,rgba(255,226,190,.20) 0%%,rgba(255,226,190,0) 45%%,rgba(0,0,0,.18) 100%%)"></div></div>' % (EN, EN))
S['etsy-listing-1'] = page('<div class="bg" style="background-image:url(%s);background-size:1000px auto;background-position:-40px -10px;background-repeat:no-repeat;filter:blur(1.1px);inset:-10px"></div>' % COVER +
      '<div class="abs" style="inset:0;background:radial-gradient(ellipse at 48% 45%,rgba(6,18,20,0) 45%,rgba(6,18,20,.38))"></div>' +
      face(FA + 'face-sample.jpg', 36, 34, 396, -3) +
      lying_env(392, 470, 262, 4) +
      phone(LS + 'guest-done.png', 652, 70, 232, 4))
# ---- 2 the same invitation for her
S['etsy-listing-2'] = page(leather('20% 10%', .55, '1350px auto', 2, True) +
      env('open.png', 20, 150, 300, -9) +
      face(FA + 'face-sample-jessica.jpg', 140, 36, 405, -2) +
      '<div class="abs" style="left:592px;top:112px;width:290px;font-size:18px;line-height:1.45;color:#F6EEE2">'
      '<div style="font-family:Os;font-size:31px;line-height:1.08;color:#F6EEE2;margin-bottom:4px;white-space:nowrap">For him or for her</div>'
      '<div style="font-family:Ms;font-size:40px;line-height:1.1;color:%s;margin-bottom:14px">the same invitation</div>'
      'Type the name &mdash; Jessica, Michael, Jess, Mike &mdash; and every line is yours: the heading, the night, the note.'
      '<div style="margin-top:12px;font-size:16px;color:#F2B27E">Only the words change &mdash; the card has no photo.</div>'
      '<div style="margin-top:12px;font-size:16px;color:#D8CBB8">Tangerine, teal and copper &mdash; a vinyl night for a 40th.</div></div>' % PG +
      band('One design for <b>a 40th for him or for her</b>'), 'dark')
# ---- 3 what the guests see
S['etsy-listing-3'] = page('<div class="bg" style="background:#EFE5D4"></div>' + head('What your guests see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three([LS + 'guest-sealed.png', LS + 'guest-stop.png', LS + 'guest-done.png'],
            [('The seal', 'The envelope lands on the felt; a copper stamp presses the 40 into teal wax.'), ('The record spins', 'The record on the card spins like a turntable and stops on a big 40.'), ('The details', 'Date, place, the night &mdash; and big buttons to reply.')]) +
      band('A party invitation that <b>plays like a record</b>'))
# ---- 4 the playlist
S['etsy-listing-4'] = page(head('Your guests build the playlist', 'private guest list &middot; no app &middot; no account') +
      phone(LS + 'guest-reply.png', 100, 108, 196, -3) + phone(LS + 'host-groups.png', 360, 108, 196, 3) +
      '<div class="cap" style="left:70px;top:540px"><b>Guests reply</b>name &middot; how many<br>&middot; a song request</div>'
      '<div class="cap" style="left:330px;top:540px"><b>You see the list</b>the head count, every reply, every song</div>' +
      '<div class="abs" style="left:628px;top:150px;width:246px;font-size:18px;line-height:1.42"><div style="font-family:Ms;font-size:38px;line-height:1.05;color:%s;margin-bottom:12px;white-space:nowrap">songs for the party</div>Guests who say &ldquo;I&rsquo;ll be there&rdquo; can add a song they want to hear. Your list gathers them under &ldquo;Songs for the playlist&rdquo; &mdash; copy them straight into your party playlist.<div style="margin-top:12px;font-size:15px;color:%s">Replies are stored privately and deleted 60 days after the party.</div></div>' % (GLD, MUT) +
      band('One price for the whole guest list &mdash; <b>no fee per guest</b>'))
# ---- 5 the seal, close: teal wax 40 in a ring of grooves, the amber and copper stamp just lifted beside it
S['etsy-listing-5'] = page(leather('50% 80%', .15, 'cover', 3, True) +
      env('closed.png', 18, 165, 860, -2) +
      '<div class="abs" style="left:%dpx;top:%dpx;width:150px;height:70px;border-radius:50%%;background:rgba(4,14,16,.5);filter:blur(8px);transform:translate(-2px,14px) rotate(-2deg)"></div>' % (18 + 860 * 645 / 1290 - 75, 165 + 860 * 504 / 1290 - 35) +
      '<img class="abs" src="%sclosed.png" style="left:18px;top:165px;width:860px;transform:rotate(-2deg);-webkit-mask:radial-gradient(circle 70px at 50%% 53.8%%,#000 0,#000 66px,transparent 70px);mask:radial-gradient(circle 70px at 50%% 53.8%%,#000 0,#000 66px,transparent 70px)">' % EN +
      '<div class="abs" style="left:612px;top:384px;width:104px;height:26px;border-radius:50%;background:rgba(4,10,12,.55);filter:blur(9px)"></div>' +
      '<img src="%s" style="position:absolute;left:640px;top:147px;width:84px;transform:rotate(7deg);filter:drop-shadow(0 6px 6px rgba(0,0,0,.35))">' % STP +
      '<div class="abs" style="left:0;right:0;top:0;height:150px;background:linear-gradient(rgba(6,18,20,.94) 62%%,rgba(6,18,20,0))"></div>' +
      head('Sealed while your guests watch', 'a drop of teal wax &middot; an amber &amp; copper stamp &middot; the number 40') +
      band('The envelope, the seal and the spinning record are <b>animated &mdash; on their phone</b>'), 'dark')
# ---- 6 how you make it
S['etsy-listing-6'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app') +
      three([LS + 'buyer-top.png', LS + 'buyer-form.png', LS + 'buyer-replies.png'],
            [('Open your page', 'The link is in file 01; type your Etsy order number.'), ('Add the details', 'Name, date, place, the night &mdash; fun lines are ready to tap.'), ('Send one link', 'WhatsApp, text, email &mdash; and get your guest list link.')]) +
      band('Change something? Edit and send again &mdash; <b>as often as you like</b>'))
# ---- 7 the invitation itself
S['etsy-listing-7'] = page(leather('80% 20%', .6, '1350px auto', 2.5, True) +
      face(FA + 'face-sample.jpg', 96, 26, 396, -2) +
      '<div class="abs" style="left:560px;top:96px;width:310px;font-size:18px;line-height:1.45;color:#F6EEE2">'
      '<div style="font-family:Os;font-size:34px;line-height:1.1;color:#F6EEE2;margin-bottom:14px">Tangerine, teal &amp; a big <span style="color:%s">40</span></div>'
      'A warm cream card with a black vinyl record and a tangerine label &mdash; your 40 right in the middle &mdash; and the name in bold retro lettering.'
      '<div style="margin-top:14px">Your words on every line &mdash; even the heading. The year of birth (&ldquo;Est. 1987&rdquo;), the night and a short note are optional.</div></div>' % PG +
      band('Bold, fun and easy to read &mdash; <b>a 40th with style</b>'), 'dark')
# ---- 8 make it a video
S['etsy-listing-8'] = page(head('Or make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      phone(SC + 'v-2.6.png', 70, 116, 172, -3) + phone(SC + 'v-7.2.png', 262, 132, 172, 2) + phone(SC + 'v-9.0.png', 454, 116, 172, -2) +
      '<div class="abs" style="left:660px;top:150px;width:220px;font-size:17.5px;line-height:1.4"><div style="font-family:Ms;font-size:42px;line-height:1.05;color:%s;margin-bottom:14px">for the group chat</div>'
      'Tap <span style="color:%s">&ldquo;Make it a video&rdquo;</span> on your page. A few seconds later you have an MP4 with your details &mdash; to send in any chat or to keep.<div style="margin-top:14px;font-size:15px;color:%s">Vertical 1080 &times; 1920, no music. Safari on iPhone (iOS 16.4+) or Chrome.</div></div>' % (GLD, GRN, MUT) +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 9 what you get + the short questions
FILES = [('01', 'Start Here', 'PDF &middot; the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '5&times;7 in with bleed and cut marks &mdash; to fill in by hand'), ('03', 'Print-at-home PDF', 'US Letter and A4, with cut marks'), ('04', 'JPG + PNG images', '1500 &times; 2100 px, 300 dpi, in one ZIP'), ('05', 'Animated preview', 'MP4, 12 s, vertical &mdash; what guests see')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:12px"><div style="flex:none;width:50px;height:50px;border-radius:14px;background:%s;color:%s;font:600 20px/51px Sc;text-align:center">%s</div><div><div style="font-family:Os;font-size:20px;color:#143E44">%s</div><div style="font-size:15.5px;color:#46585A">%s</div></div></div>' % (((GRN, CRM) if i % 2 == 0 else (PG, INK)) + (n, t, d)) for i, (n, t, d) in enumerate(FILES))
QA = [('Do guests need an app?', 'No &mdash; the link opens in any browser.'), ('How long can I edit my invitation?', 'Your personal page stays open for 30 days from the first opening (up to 100 invitation links).'), ('And the invitations I already sent?', 'They keep working &mdash; and your files are yours forever.'), ('Can I add a photo?', 'No &mdash; the card and the scene are the same for everyone; only the words are yours.')]
qa = ''.join('<div style="background:#fff;border:2px solid #E8C3A2;border-radius:16px;padding:11px 16px;margin-bottom:11px"><div style="font-family:Os;font-size:19px;color:#143E44;margin-bottom:2px">%s</div><div style="font-size:15.5px;line-height:1.3">%s</div></div>' % q for q in QA)
S['etsy-listing-9'] = page(head('What you get', '5 files &middot; instant download &middot; the short answers') +
      '<div class="abs" style="left:46px;top:132px;width:440px">' + rows + '</div>' +
      '<div class="abs" style="left:500px;top:128px;width:360px">' + qa + '</div>' +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 10 print + download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file <span style="font-family:Sc">01</span>', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['etsy-listing-10'] = page(head('Print it, too &mdash; and instant download', 'with your details, or write them in by hand') +
      face(FA + 'face-sample.jpg', 44, 140, 228, -4) + face(FA + 'face-writein.jpg', 214, 158, 228, 4) +
      '<div class="cap" style="left:60px;top:500px;width:370px"><b>Two ways to print</b>your details from your page &middot; or the write-in files 02&#8209;04</div>' +
      '<div class="abs" style="left:478px;top:150px;width:390px">' + ''.join('<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:28px"><div style="flex:none;width:50px;height:50px;border-radius:50%%;background:%s;color:%s;font:600 22px/51px Sc;text-align:center">%d</div><div><div style="font-family:Os;font-size:24px;color:#143E44;margin-bottom:3px">%s</div><div style="font-size:18px;line-height:1.36">%s</div></div></div>' % ((GRN, PG, GRN)[i], (CRM, INK, CRM)[i], i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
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
            fn = '/tmp/_li40_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            for f in ("400 20px Os", "400 16px Sc", "400 16px Sg", "400 20px Ms"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.wait_for_timeout(150)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            if missing: print('MISSING in', name, missing)
            png = '/tmp/_li40_%s.png' % name
            await pg.screenshot(path=png); await pg.close()
            Image.open(png).convert('RGB').save('%s/%s.jpg' % (OUT, name), quality=90, optimize=True, progressive=True); print(name)
        await b.close()
asyncio.run(main())
