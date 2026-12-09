#!/usr/bin/env python3
# Listing pictures of the 70th birthday invitation "The Long Lunch" (finish pass 7 Dec 2026, Opus; from the 50th tool):
# HTML slides 900x675 css, rendered x3 = 2700x2025. Lettering and palette of the 70th: Gl = Sorts Mill Goudy, Fo = Marcellus,
# Mo = La Belle Aurore; cobalt #1F3F7A, lemon #F2C230, soft blue #8FA9C9, cotton white #FBFAF6, linen #F3EEE4.
# Decision 7 Dec (Nikola: the linen scene is the weakest part): the pictures lean on the CARD (the painted 7 and 0 tiles), the
# French-blue envelope with its painted lemon lining and lemon-yellow seal, and the phone - the scene is only the edge.
# Picture 1 has NO promotional text (rule of 1 Dec 2026). Same party everywhere (Thomas, Sunday April 18, Villa Rosa).
# usage: make_listing_70.py OUTDIR FONTDIR LSHOTS LSCENES FACEDIR ENVDIR BGLAND [names...]
#   LSCENES also holds v-2.6.png, v-6.5.png, v-9.0.png (frames of the 05 video); FACEDIR holds face-sample.jpg (Thomas),
#   face-sample-margaret.jpg, face-writein.jpg; ENVDIR holds open.png (lining) and closed.png (seal); BGLAND = assets/bg-land.jpg
import sys, os, asyncio
OUT, FD, LS, SC, FA, EN, BGL = sys.argv[1:8]; ONLY = sys.argv[8:]
u = lambda p: 'file://' + os.path.abspath(p) + '/'
FONT, LS, SC, FA, EN = u(FD), u(LS), u(SC), u(FA), u(EN); BGL = 'file://' + os.path.abspath(BGL)
COB = '#1F3F7A'; LEM = '#F2C230'; SKY = '#8FA9C9'; IVO = '#FBFAF6'; LIN = '#F3EEE4'; INK = '#1B2F57'
CSS = '''
@font-face{font-family:'Gl';src:url({f}sorts-mill-goudy-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Gi';src:url({f}sorts-mill-goudy-latin-400-italic.woff2) format('woff2')}
@font-face{font-family:'Fo';src:url({f}marcellus-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Mo';src:url({f}la-belle-aurore-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#F3EEE4;font-family:'Fo',Georgia,serif;color:#1B2F57}
.abs{position:absolute}
.h{position:absolute;left:30px;right:30px;top:24px;text-align:center}
.h h1{margin:0;font-family:'Gl';font-weight:400;font-size:44px;line-height:1.06;color:#1F3F7A}
.h p{margin:8px 0 0;font-size:16px;letter-spacing:.2em;text-transform:uppercase;color:#4E6A99}
.band{position:absolute;left:0;right:0;bottom:0;height:50px;background:#1F3F7A;color:#FBFAF6;display:flex;align-items:center;justify-content:center;font-size:18.5px;letter-spacing:.05em}
.band b{color:#F2C230;font-weight:400;margin-left:.4em}
.phone{position:absolute;border-radius:27px;background:#1c2232;padding:7px;box-shadow:0 18px 34px rgba(30,32,40,.34)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.cap{position:absolute;width:256px;text-align:center;font-size:17px;line-height:1.3}
.cap b{display:block;font-family:'Gl';font-weight:400;font-size:22px;color:#1F3F7A;margin-bottom:3px}
.num{display:inline-block;width:28px;height:28px;line-height:29px;border-radius:50%;background:#F2C230;color:#1B2F57;font-family:'Fo';font-size:17px;text-align:center;margin-right:8px;vertical-align:2px}
.card{position:absolute;display:block;box-shadow:0 16px 30px rgba(40,34,22,.28),0 2px 6px rgba(40,34,22,.22)}
.env{position:absolute;display:block;filter:drop-shadow(0 12px 16px rgba(40,34,22,.26))}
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
def linen(pos='center', veil=0.0, size='cover', blur=0):
    return '<div class="bg" style="background-image:url(%s);background-position:%s;background-size:%s;%s"></div>' % (BGL, pos, size, 'filter:blur(%spx);inset:-12px' % blur if blur else '') + \
           ('<div class="abs" style="inset:0;background:rgba(251,250,246,%s)"></div>' % veil if veil else '')
def scene(name, pos='center', size='cover'):
    return '<div class="bg" style="background-image:url(%s%s);background-position:%s;background-size:%s"></div>' % (SC, name, pos, size)
def face(src, x, y, w, rot, extra=''): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);%s">' % (src, x, y, w, rot, extra)
def env(name, x, y, w, rot): return '<img class="env" src="%s%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg)">' % (EN, name, x, y, w, rot)
S = {}
# ---- 1 cover, no text: the card with the big painted 7 and 0 coming out of the open envelope (painted lemon lining), the sealed
#      envelope with the lemon-yellow 70, the phone with the open invitation; the linen table with gifts and flowers only at the edges
S['li-01'] = page(linen('50% 50%', 0, 'cover', 1.2) +
      env('open.png', -40, 150, 300, -10) +
      face(FA + 'face-sample.jpg', 168, 22, 440, 2, 'box-shadow:0 24px 40px rgba(40,34,22,.34),0 3px 8px rgba(40,34,22,.26)') +
      env('closed.png', -22, 470, 250, -7) +
      phone(LS + 'guest-done.png', 668, 132, 192, 5))
# ---- 2 the same invitation for her
S['li-02'] = page(linen('50% 50%', .5, 'cover', 1.2) +
      env('open.png', 30, 160, 300, -9) +
      face(FA + 'face-sample-margaret.jpg', 150, 40, 400, -2, 'box-shadow:0 24px 40px rgba(40,34,22,.3),0 3px 8px rgba(40,34,22,.24)') +
      '<div class="abs" style="left:588px;top:118px;width:296px;font-size:18px;line-height:1.45">'
      '<div style="font-family:Gl;font-size:33px;line-height:1.08;color:%s;margin-bottom:6px">For Mom or for Dad</div>'
      '<div style="font-family:Mo;font-size:34px;line-height:1.1;color:%s;margin-bottom:16px">the same invitation</div>'
      'Type the name &mdash; Margaret, Thomas, Grandma, Papa &mdash; and every other line is yours too: the heading, the lunch, the note.'
      '<div style="margin-top:14px;font-size:16px;color:#4A5672">Blue, white and one painted lemon: calm and timeless, for him or for her.</div></div>' % (COB, '#4E6A99') +
      band('One design for <b>a 70th for him or for her</b>'))
# ---- 3 what the guests see
S['li-03'] = page('<div class="bg" style="background:#E9EEF5"></div>' + head('What your guests see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three([LS + 'guest-stamp.png', LS + 'guest-paint.png', LS + 'guest-done.png'],
            [('The seal', 'The envelope lands on the table; a stamp presses the 70 into the wax.'), ('Painted by hand', 'Blue branches are painted around the words and one lemon turns yellow.'), ('The details', 'Date, place, the lunch &mdash; and big buttons to reply.')]) +
      band('Made for guests of every age: <b>large, clear text and buttons</b>'))
# ---- 4 the guest list with memories (our answer to the photo invitations of the competition)
S['li-04'] = page(head('Every reply &mdash; and every memory', 'your private guest list &middot; no app &middot; no account') +
      phone(LS + 'guest-reply.png', 110, 108, 196, -3) + phone(LS + 'host-list.png', 370, 108, 196, 3) +
      '<div class="cap" style="left:80px;top:540px"><b>Guests reply</b>name &middot; how many &middot; a favorite memory</div>'
      '<div class="cap" style="left:340px;top:540px"><b>You see the list</b>who&rsquo;s coming, the head count, every memory</div>' +
      '<div class="abs" style="left:632px;top:160px;width:240px;font-size:18px;line-height:1.42"><div style="font-family:Mo;font-size:36px;line-height:1.05;color:%s;margin-bottom:12px">to read aloud at the table</div>Guests share a favorite memory of the guest of honor as they reply. You open your guest list link any time &mdash; all the memories are gathered in one place.<div style="margin-top:12px;font-size:15px;color:#4A5672">Replies are stored privately and deleted 60 days after the party.</div></div>' % COB +
      band('One price for the whole guest list &mdash; <b>no fee per guest</b>'))
# ---- 5 the seal, close: the lemon-yellow 70 on the French-blue envelope, the porcelain stamp just lifted beside it
S['li-05'] = page(linen('50% 50%', 0, 'cover', 2) +
      env('closed.png', 18, 92, 880, -2) +
      '<img class="env" src="%sstamp.png" style="left:600px;top:150px;width:104px;transform:rotate(6deg)">' % u(os.path.join(os.path.dirname(os.path.abspath(EN[7:-1])), 'layers'))[0:] +
      '<div class="abs" style="left:0;right:0;top:0;height:160px;background:linear-gradient(rgba(251,250,246,.94) 58%,rgba(251,250,246,0))"></div>' +
      head('Sealed in front of your guests', 'a drop of lemon-yellow wax &middot; a porcelain stamp &middot; the number 70') +
      band('The envelope, the seal and the painted branches are <b>animated &mdash; on their phone</b>'))
# ---- 6 how you make it
S['li-06'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app') +
      three([LS + 'buyer-top.png', LS + 'buyer-form.png', LS + 'buyer-replies.png'],
            [('Open your page', 'The link is in file 01; type your Etsy order number.'), ('Add the details', 'Name, date, place, the lunch &mdash; warm lines are ready to tap.'), ('Send one link', 'WhatsApp, text, email &mdash; and get your guest list link.')]) +
      band('Change something? Edit and send again &mdash; <b>as often as you like</b>'))
# ---- 7 the invitation itself
S['li-07'] = page(linen('30% 50%', .62, 'cover', 2) +
      face(FA + 'face-sample.jpg', 92, 40, 420, -2) +
      '<div class="abs" style="left:560px;top:110px;width:305px;font-size:18px;line-height:1.45">'
      '<div style="font-family:Gl;font-size:36px;line-height:1.08;color:%s;margin-bottom:14px">Cobalt &amp; lemon, painted by hand</div>'
      'A white cotton card with a softly embossed frame. The <b style="font-weight:400;color:%s">7</b> and the <b style="font-weight:400;color:%s">0</b> sit on two hand-painted tiles; blue branches and one yellow lemon frame the words.'
      '<div style="margin-top:14px">Your words on every line &mdash; even the heading. Year of birth (&ldquo;Est. 1957&rdquo;), the lunch and a short note are optional.</div></div>' % (COB, COB, COB) +
      band('Calm, warm and timeless &mdash; <b>for a family 70th</b>'))
# ---- 8 make it a video
S['li-08'] = page(head('Or make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      phone(SC + 'v-2.6.png', 70, 116, 172, -3) + phone(SC + 'v-6.5.png', 262, 132, 172, 2) + phone(SC + 'v-9.0.png', 454, 116, 172, -2) +
      '<div class="abs" style="left:660px;top:150px;width:220px;font-size:17.5px;line-height:1.4"><div style="font-family:Mo;font-size:36px;line-height:1.05;color:%s;margin-bottom:14px">for the family chat</div>'
      'Tap <b style="font-weight:400;color:%s">&ldquo;Make it a video&rdquo;</b> on your page. A few seconds later you have an MP4 with your details &mdash; to send in any chat or to keep.<div style="margin-top:14px;font-size:15px;color:#4A5672">Vertical 1080 &times; 1920, no music. Safari on iPhone (iOS 16.4+) or Chrome.</div></div>' % (COB, COB) +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 9 what you get + the short questions
FILES = [('01', 'Start Here', 'PDF &middot; the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '5&times;7 in with bleed and cut marks (write-in)'), ('03', 'Print-at-home PDF', 'US Letter and A4, with cut marks'), ('04', 'JPG + PNG images', '1500 &times; 2100 px, 300 dpi, in one ZIP'), ('05', 'Animated preview', 'MP4, 12 s, vertical &mdash; what guests see')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:12px"><div style="flex:none;width:50px;height:50px;border-radius:14px;background:%s;color:%s;font:400 21px/51px Fo;text-align:center">%s</div><div><div style="font-family:Gl;font-size:21px;color:#1F3F7A">%s</div><div style="font-size:15.5px;color:#4A5672">%s</div></div></div>' % (((COB, IVO) if i % 2 == 0 else (LEM, INK)) + (n, t, d)) for i, (n, t, d) in enumerate(FILES))
QA = [('Do guests need an app?', 'No &mdash; the link opens in any browser.'), ('How long does my page work?', '30 days from the first opening; up to 100 invitation links.'), ('And after that?', 'Your files are yours forever; every link you sent keeps working.'), ('Can I print it?', 'Yes &mdash; with your details or the write-in PDFs.')]
qa = ''.join('<div style="background:#fff;border:2px solid #D6DEEA;border-radius:16px;padding:11px 16px;margin-bottom:11px"><div style="font-family:Gl;font-size:20px;color:#1F3F7A;margin-bottom:2px">%s</div><div style="font-size:16px;line-height:1.3">%s</div></div>' % q for q in QA)
S['li-09'] = page(head('What you get', '5 files &middot; instant download &middot; the short answers') +
      '<div class="abs" style="left:46px;top:132px;width:440px">' + rows + '</div>' +
      '<div class="abs" style="left:500px;top:128px;width:360px">' + qa + '</div>' +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 10 print + download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file <span style="font-family:Fo">01</span>', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['li-10'] = page(head('Print it, too &mdash; and instant download', 'with your details, or write them in by hand') +
      face(FA + 'face-sample.jpg', 44, 140, 228, -4) + face(FA + 'face-writein.jpg', 214, 158, 228, 4) +
      '<div class="cap" style="left:60px;top:500px;width:370px"><b>Two ways to print</b>your details from your page &middot; or the write-in files 02&#8209;04</div>' +
      '<div class="abs" style="left:478px;top:150px;width:390px">' + ''.join('<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:28px"><div style="flex:none;width:50px;height:50px;border-radius:50%%;background:%s;color:%s;font:400 24px/51px Fo;text-align:center">%d</div><div><div style="font-family:Gl;font-size:25px;color:#1F3F7A;margin-bottom:3px">%s</div><div style="font-size:18.5px;line-height:1.36">%s</div></div></div>' % ((COB, LEM, COB)[i], (IVO, INK, IVO)[i], i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
      band('Best on matte cardstock, <b>250&ndash;300 gsm</b>'))

async def main():
    from playwright.async_api import async_playwright
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        for name, html in S.items():
            if ONLY and name not in ONLY: continue
            fn = '/tmp/_li70_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            for f in ("400 20px Gl", "400 20px Gi", "400 16px Fo", "400 20px Mo"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.wait_for_timeout(150)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            if missing: print('MISSING in', name, missing)
            await pg.screenshot(path='%s/%s.png' % (OUT, name)); await pg.close(); print(name)
        await b.close()
asyncio.run(main())
