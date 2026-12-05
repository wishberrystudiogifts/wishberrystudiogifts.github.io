#!/usr/bin/env python3
# Listing pictures of the 50th birthday invitation "Fifty & Fabulous" (texts 3 Dec 2026, Opus; from the 60th tool): HTML slides 900x675 css, rendered x3 = 2700x2025.
# Finish pass 5 Dec 2026 (Opus): the 50th's own lettering and palette - Gl = Bodoni Moda 600, Fo = Tenor Sans, Mo = Parisienne
# (the aliases are kept so the slides need no other change); dark rose #6B2A44, rose gold #B9776A, blush ivory #FBF1EA.
# Its own look in the shop: champagne, blush and rose gold over a cocktail table at night.
# Picture 1 has NO promotional text (rule of 1 Dec 2026): the table, the sealed envelope with the number, the card, a phone.
# usage: make_listing_50.py OUTDIR FONTDIR LSHOTS LSCENES FACEDIR [names...]
import sys, os, asyncio
OUT, FD, LS, SC, FA = sys.argv[1:6]; ONLY = sys.argv[6:]
u = lambda p: 'file://' + os.path.abspath(p) + '/'
FONT, LS, SC, FA = u(FD), u(LS), u(SC), u(FA)
BUR = '#6B2A44'; GOLD = '#B9776A'; IVO = '#FBF1EA'; INK = '#3B2630'; DARK = '#0f0a0c'
CSS = '''
@font-face{font-family:'Gl';src:url({f}bodoni-moda-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Fo';src:url({f}tenor-sans-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Mo';src:url({f}parisienne-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#FBF1EA;font-family:'Fo',Georgia,serif;color:#3B2630}
.abs{position:absolute}
.h{position:absolute;left:30px;right:30px;top:24px;text-align:center}
.h h1{margin:0;font-family:'Gl';font-weight:400;font-size:42px;line-height:1.08;color:#6B2A44}
.h p{margin:8px 0 0;font-size:16px;letter-spacing:.2em;text-transform:uppercase;color:#A3645C}
.dark .h h1{color:#FBF1EA}.dark .h p{color:#E8B4A4}
.band{position:absolute;left:0;right:0;bottom:0;height:50px;background:#6B2A44;color:#FBF1EA;display:flex;align-items:center;justify-content:center;font-size:18.5px;letter-spacing:.06em}
.band b{color:#F0C2B2;font-weight:400;margin-left:.4em}
.phone{position:absolute;border-radius:27px;background:#151010;padding:7px;box-shadow:0 18px 34px rgba(10,5,3,.42)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.cap{position:absolute;width:256px;text-align:center;font-size:17px;line-height:1.3}
.cap b{display:block;font-family:'Gl';font-weight:400;font-size:21px;color:#6B2A44;margin-bottom:3px}
.dark .cap{color:#F0E0DA}.dark .cap b{color:#FBF1EA}
.num{display:inline-block;width:28px;height:28px;line-height:29px;border-radius:50%;background:#B9776A;color:#fff;font-family:'Fo';font-size:17px;text-align:center;margin-right:8px;vertical-align:2px}
.card{position:absolute;display:block;box-shadow:0 16px 34px rgba(10,5,3,.38)}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
'''.replace('{f}', FONT)
def page(body, cls=''): return '<!doctype html><meta charset="utf-8"><style>' + CSS + '</style><div class="s %s">' % cls + body + '</div>'
def head(h, p): return '<div class="h"><h1>%s</h1><p>%s</p></div>' % (h, p)
def band(t): return '<div class="band">%s</div>' % t
def phone(src, x, y, w=178, rot=0): return '<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)"><img src="%s"></div>' % (x, y, w, round(w * 386 / 178), rot, src)
def three(shots, caps, y=118, dark=False):
    o = ''
    for i, (s, c) in enumerate(zip(shots, caps)):
        cx = 170 + i * 280
        o += phone(s, cx - 89, y) + '<div class="cap" style="left:%dpx;top:%dpx"><b><span class="num">%d</span>%s</b>%s</div>' % (cx - 128, y + 398, i + 1, c[0], c[1])
    return o
def scene(name, pos='center', veil=0.0, size='cover'):
    return '<div class="bg" style="background-image:url(%s%s);background-position:%s;background-size:%s"></div>' % (SC, name, pos, size) + \
           ('<div class="abs" style="inset:0;background:rgba(15,8,11,%s)"></div>' % veil if veil else '')
def face(src, x, y, w, rot, extra=''): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);%s">' % (src, x, y, w, rot, extra)
S = {}
# ---- 1 cover, no text: the blush velvet table, the sealed envelope with the number, the invitation, the phone
S['li-01'] = page(scene('land-sealed.png', '50% 50%', 0, '1060px auto') +
      face(FA + 'face-sample.jpg', 70, 150, 236, -6, 'box-shadow:0 22px 40px rgba(6,3,2,.6),0 3px 8px rgba(6,3,2,.4)') +
      phone(LS + 'guest-done.png', 640, 96, 196, 4))
# ---- 2 the seal, close: pressed in front of the guest
S['li-02'] = page(scene('land-stamp.png', '50% 38%', 0, '1560px auto') +   # 30 %: the stamp's handle clears the subtitle (fresh eye 5 Dec)
      '<div class="abs" style="left:0;right:0;top:0;height:150px;background:linear-gradient(rgba(15,8,11,.9) 55%,rgba(15,8,11,0))"></div>' +
      head('Sealed in front of your guests', 'a drop of wax &middot; a stamp &middot; the number 50') + band('The envelope, the seal, the cork and the disco lights are <b>animated &mdash; on their phone</b>'), 'dark')
# ---- 3 what the guests see
S['li-03'] = page('<div class="bg" style="background:#1a0f13"></div>' + head('What your guests see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three([LS + 'guest-stamp.png', LS + 'guest-disco.png', LS + 'guest-done.png'],
            [('The seal', 'The envelope lands on the table; a stamp presses the 50 into the wax.'), ('Pop &amp; disco', 'The invitation turns upright &mdash; a cork pops, the disco lights sweep.'), ('The details', 'Date, place, the evening, dress code &mdash; and buttons to reply.')]) +
      band('Made for guests of every age: <b>large, clear text and buttons</b>'), 'dark')
# ---- 4 the guest list (the strongest point against the competition)
S['li-04'] = page(head('Every reply in one place', 'your private guest list &middot; no app &middot; no account') +
      phone(LS + 'guest-reply.png', 120, 108, 196, -3) + phone(LS + 'host-list.png', 380, 108, 196, 3) +
      '<div class="cap" style="left:90px;top:540px"><b>Guests reply</b>name &middot; how many &middot; a birthday wish</div>'
      '<div class="cap" style="left:350px;top:540px"><b>You see the list</b>who&rsquo;s coming, the head count, every wish</div>' +
      '<div class="abs" style="left:640px;top:170px;width:230px;font-size:18px;line-height:1.42"><div style="font-family:Mo;font-size:38px;line-height:1;color:%s;margin-bottom:12px">no more chasing replies</div>Guests tap <b style="font-weight:400;color:%s">&ldquo;I&rsquo;ll be there&rdquo;</b> right on the invitation. You open your guest list link any time &mdash; it updates itself.<div style="margin-top:12px;font-size:15px;color:#7a5f66">Replies are stored privately and deleted 60 days after the party.</div></div>' % (BUR, BUR) +
      band('One price for the whole guest list &mdash; <b>no fee per guest</b>'))
# ---- 5 how you make it
S['li-05'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app') +
      three([LS + 'buyer-top.png', LS + 'buyer-form.png', LS + 'buyer-replies.png'],
            [('Open your page', 'The link is in file 01; type your Etsy order number.'), ('Add the details', 'Name, date, place, the evening &mdash; fun lines are ready to tap.'), ('Send one link', 'WhatsApp, text, email &mdash; and get your guest list link.')]) +
      band('Change something? Edit and send again &mdash; <b>as often as you like</b>'))
# ---- 6 the invitation itself
S['li-06'] = page(scene('land-disco.png', '82% 40%', 0.62, '1300px auto') +   # the scene's own card hides behind the big card (fresh eye 5 Dec: a ghost card under the text)
      face(FA + 'face-sample.jpg', 92, 40, 420, -2) +
      '<div class="abs" style="left:560px;top:120px;width:300px;color:#F0E0DA;font-size:18px;line-height:1.45">'
      '<div style="font-family:Gl;font-size:34px;line-height:1.1;color:#FBF1EA;margin-bottom:14px">Champagne &amp; rose gold</div>'
      'A rose-gold-foil <b style="font-weight:400;color:#F0C2B2">50</b> rising from an art-deco sunburst, &ldquo;Fifty &amp; Fabulous&rdquo; in script and her name in big letters.'
      '<div style="margin-top:14px">Your words on every line &mdash; even the heading and the script line. Year of birth (&ldquo;Est. 1977&rdquo;), the evening&rsquo;s schedule and the dress code are optional.</div></div>' +
      band('Glam and a little cheeky &mdash; <b>for a fabulous fiftieth</b>'), 'dark')
# ---- 7 make it a video
S['li-07'] = page(head('Or make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      phone(SC + 'v-2.6.png', 70, 116, 172, -3) + phone(SC + 'v-6.5.png', 262, 132, 172, 2) + phone(SC + 'v-9.0.png', 454, 116, 172, -2) +
      '<div class="abs" style="left:660px;top:150px;width:220px;font-size:17.5px;line-height:1.4"><div style="font-family:Mo;font-size:37px;line-height:1;color:%s;margin-bottom:14px">for the group chat</div>'
      'Tap <b style="font-weight:400;color:%s">&ldquo;Make it a video&rdquo;</b> on your page. A few seconds later you have an MP4 with your details &mdash; to send in any chat or to keep.<div style="margin-top:14px;font-size:15px;color:#7a5f66">Vertical 1080 &times; 1920, no music. Safari on iPhone (iOS 16.4+) or Chrome.</div></div>' % (BUR, BUR) +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 8 what you get
FILES = [('01', 'Start Here', 'PDF &middot; the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '5&times;7 in with bleed and cut marks (write-in version)'), ('03', 'Print-at-home PDF', 'US Letter and A4, with corner cut marks'), ('04', 'JPG + PNG images', '1500 &times; 2100 px, 300 dpi, in one ZIP'), ('05', 'Animated preview', 'MP4, 12 s, vertical &mdash; what guests see, sample details')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:13px"><div style="flex:none;width:52px;height:52px;border-radius:14px;background:%s;color:#fff;font:400 22px/53px Fo;text-align:center">%s</div><div><div style="font-family:Gl;font-size:21px;color:#6B2A44">%s</div><div style="font-size:16px;color:#5e4a52">%s</div></div></div>' % (BUR if i % 2 == 0 else GOLD, n, t, d) for i, (n, t, d) in enumerate(FILES))
S['li-08'] = page(head('What you get', '5 files &middot; instant download') + '<div class="abs" style="left:56px;top:136px;width:470px">' + rows + '</div>' +
      face(FA + 'face-writein.jpg', 560, 150, 170, -5) + phone(LS + 'guest-done.png', 700, 210, 132, 4) +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 9 questions
QA = [('Do my guests need an app?', 'No. The link opens in any phone or computer browser.'), ('How do guests reply?', 'Right on the invitation: name, how many, a wish. You see it all on your list.'), ('How do I open my page?', 'With the link in file 01 and your Etsy order number.'), ('How long does my page work?', '30 days from the first time you open it; up to 100 invitation links.'), ('And after that?', 'Your 5 files are yours forever, and every link you sent keeps working.'), ('Can I print it?', 'Yes &mdash; with your details (5&times;7, Letter, A4) or the write-in PDFs.')]
S['li-09'] = page(head('Questions? Answers.', 'the short version') +
      '<div class="abs" style="left:52px;right:52px;top:128px;bottom:72px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr 1fr;gap:16px 24px">' + ''.join('<div style="background:#fff;border:2px solid #EDD9D3;border-radius:18px;padding:16px 20px;display:flex;flex-direction:column;justify-content:center"><div style="font-family:Gl;font-size:23px;color:#6B2A44;margin-bottom:6px">%s</div><div style="font-size:19px;line-height:1.34">%s</div></div>' % qa for qa in QA) + '</div>' +
      band('Stuck? Message us on Etsy &mdash; <b>we reply within 24 hours</b>'))
# ---- 10 print + download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file 01', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['li-10'] = page(head('Print it, too &mdash; and instant download', 'with your details, or write them in by hand') +
      face(FA + 'face-sample.jpg', 44, 140, 228, -4) + face(FA + 'face-writein.jpg', 214, 158, 228, 4) +
      '<div class="cap" style="left:60px;top:500px;width:370px"><b>Two ways to print</b>your details from your page &middot; or the write-in files 02&#8209;04</div>' +
      '<div class="abs" style="left:478px;top:150px;width:390px">' + ''.join('<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:28px"><div style="flex:none;width:50px;height:50px;border-radius:50%%;background:%s;color:#fff;font:400 24px/51px Fo;text-align:center">%d</div><div><div style="font-family:Gl;font-size:25px;color:#6B2A44;margin-bottom:3px">%s</div><div style="font-size:18.5px;line-height:1.36">%s</div></div></div>' % ((BUR, GOLD, BUR)[i], i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
      band('Best on matte cardstock, <b>250&ndash;300 gsm</b>'))

async def main():
    from playwright.async_api import async_playwright
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        for name, html in S.items():
            if ONLY and name not in ONLY: continue
            fn = '/tmp/_li50_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            for f in ("400 20px Gl", "400 16px Fo", "400 20px Mo"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            bgs = await pg.evaluate("[...document.querySelectorAll('.bg')].map(e => getComputedStyle(e).backgroundImage).filter(x => x !== 'none')")
            if missing: print('MISSING in', name, missing)
            await pg.screenshot(path='%s/%s.png' % (OUT, name)); await pg.close(); print(name, len(bgs))
        await b.close()
asyncio.run(main())
