#!/usr/bin/env python3
# Listing images of the Friendsmas invitation "Delivered" (29 Nov 2026): HTML slides 900x675 css, rendered x3 = 2700x2025
# with Chrome. Lettering of this product only: Caprasimo (headlines), Outfit (text), Covered By Your Grace (the marker of the note in the lid).
# Its own look inside the shop: white table, kraft board, tomato red, mint and deep green (no other listing of ours has it).
# Usage: python3 make-listing-images-delivered.py <out dir> [names...]
#   pictures: build/li (box, envelope), build/lshots (phone shots), build/faces3 (faces), gen (table), build/assets
import sys, os, asyncio
OUT = sys.argv[1]; ONLY = sys.argv[2:]
F = 'file:///home/claude/work/'
FONT = F + 'fonts/web/'
LI = F + 'build/li/'; LS = F + 'build/lshots/'; FA = F + 'build/faces3/'; AS = F + 'build/assets/'; GEN = F + 'gen/'
TOM = '#E0452E'; GREEN = '#1F5B46'; MINT = '#8ED2B4'; CREAM = '#FBF5E9'; INK = '#243B33'
CSS = '''
@font-face{font-family:'Cap';src:url({f}caprasimo-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Out';font-weight:400;src:url({f}outfit-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Out';font-weight:600;src:url({f}outfit-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Out';font-weight:800;src:url({f}outfit-latin-800-normal.woff2) format('woff2')}
@font-face{font-family:'Gochi';src:url({f}covered-by-your-grace-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#FBF5E9;font-family:'Out',Arial,sans-serif;color:#243B33}
.abs{position:absolute}
.h{position:absolute;left:30px;right:30px;top:26px;text-align:center}
.h h1{margin:0;font-family:'Cap';font-weight:400;font-size:44px;line-height:1.05;color:#E0452E}
.h p{margin:8px 0 0;font-size:16px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#1F5B46}
.band{position:absolute;left:0;right:0;bottom:0;height:52px;background:#1F5B46;color:#FBF5E9;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:600;letter-spacing:.02em}
.band b{color:#F5C242;font-weight:800;margin-left:.4em}
.phone{position:absolute;border-radius:27px;background:#151212;padding:7px;box-shadow:0 16px 32px rgba(40,30,20,.3)}
.phone img{width:100%;height:100%;object-fit:cover;border-radius:21px;display:block}
.cap{position:absolute;width:256px;text-align:center;font-size:16.5px;line-height:1.3}
.cap b{display:block;font-weight:800;font-size:19px;color:#1F5B46;margin-bottom:2px}
.num{display:inline-block;width:28px;height:28px;line-height:28px;border-radius:50%;background:#E0452E;color:#fff;font-size:16px;font-weight:800;text-align:center;margin-right:8px}
.card{position:absolute;box-shadow:0 14px 30px rgba(40,30,20,.3);display:block}
.hand{font-family:'Gochi';color:#1F5B46}
.pill{display:inline-block;background:#E0452E;color:#fff;font-weight:800;border-radius:999px;padding:7px 16px;letter-spacing:.06em;text-transform:uppercase}
.tbl{position:absolute;inset:0;background:#E9E5DE url({l}table-wide.jpg) center/cover}
'''.replace('{f}', FONT).replace('{g}', GEN).replace('{l}', LI)
def page(body, extra=''): return '<!doctype html><meta charset="utf-8"><style>' + CSS + extra + '</style><div class="s">' + body + '</div>'
def head(h, p): return '<div class="h"><h1>%s</h1><p>%s</p></div>' % (h, p)
def band(t): return '<div class="band">%s</div>' % t
def phone(src, x, y, w=178, rot=0): return '<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)"><img src="%s"></div>' % (x, y, w, round(w * 380 / 178), rot, src)
def three(shots, caps, y=122):
    o = ''
    for i, (s, c) in enumerate(zip(shots, caps)):
        cx = 170 + i * 280
        o += phone(LS + s, cx - 89, y) + '<div class="cap" style="left:%dpx;top:%dpx"><b><span class="num">%d</span>%s</b>%s</div>' % (cx - 128, y + 392, i + 1, c[0], c[1])
    return o
S = {}
# ---- covers: three directions (the fresh eye picks one)
TITLE = ('<div style="font-family:Cap;font-size:%dpx;line-height:1;color:%s;white-space:nowrap">Friendsmas</div>'
         '<div style="margin-top:8px;font-weight:800;font-size:%dpx;letter-spacing:.1em;text-transform:uppercase;color:%s;white-space:nowrap">Animated invitation</div>'
         '<div style="margin-top:10px;font-weight:600;font-size:%dpx;color:%s;white-space:nowrap">%s</div>')
SUB = 'RSVP in one tap &middot; 3 designs &middot; no app'
def cover_split(panel, c1, c2, c3):
    return page('<div class="tbl" style="right:300px;background-position:8% 46%;background-size:1250px auto"></div>' +
      '<img class="abs" src="%sbox-full.png" style="left:-196px;top:150px;width:800px;transform:rotate(-3deg)">' % LI +
      '<div class="abs" style="right:0;top:0;bottom:0;width:312px;background:%s"></div>' % panel +
      '<div class="abs" style="right:0;width:312px;top:30px;text-align:center">' + TITLE % (50, c1, 18.5, c2, 13.5, c3, SUB) + '</div>' +
      phone(LS + 'a/guest-09500.png', 606, 176, 212, 3))
S['cover-A'] = cover_split(TOM, '#FFF6E6', '#FFE1A6', '#FFF6E6')
S['cover-C'] = cover_split('#BFE6D2', TOM, GREEN, INK)
TITLE2 = ('<div style="font-family:Cap;font-size:%dpx;line-height:1;color:%s;white-space:nowrap">Friendsmas</div>'
          '<div style="margin-top:7px;font-weight:800;font-size:%dpx;letter-spacing:.1em;text-transform:uppercase;color:%s;white-space:nowrap">Animated invitation</div>')
S['cover-B'] = page('<div class="abs" style="inset:0;background:#EDE9E2"></div><div class="tbl" style="background-size:1240px auto;background-position:50% 44%"></div>' +
      '<img class="abs" src="%sbox-full.png" style="left:-10px;top:214px;width:690px;transform:rotate(-3deg)">' % LI +
      '<div class="abs" style="left:22px;top:16px"><span style="display:inline-block;background:rgba(251,245,233,.97);border-radius:22px;padding:11px 30px 13px;box-shadow:0 8px 22px rgba(40,30,20,.2);text-align:center">' + TITLE2 % (66, TOM, 26, GREEN) + '</span></div>' +
      phone(LS + 'a/guest-09500.png', 606, 62, 268, 3) +
      '<div class="abs pill" style="left:560px;top:30px;font-size:17px;background:%s;transform:rotate(-4deg);box-shadow:0 6px 14px rgba(40,30,20,.28)">&#9654; opens on their phone</div>' % GREEN +
      '<div class="abs" style="left:22px;bottom:16px;background:rgba(251,245,233,.97);border-radius:999px;padding:8px 20px;font-weight:800;font-size:17px;letter-spacing:.04em;color:#1F5B46;box-shadow:0 6px 16px rgba(40,30,20,.2)">RSVP in one tap &middot; 3 designs &middot; link, video or print</div>')
# ---- cover D (29 Nov, after Nikola's review): the relaxed Christmas table of friends is what the buyer sees first - the tree
# with its lights, empty bottles, glasses; the invitation and the phone in front; the pizza box stays in the corner.
G2 = F + 'gen2/'
S['cover-D'] = page('<img class="abs" src="%snaslovna-sto_00003_.png" style="left:0;top:-44px;width:900px;height:675px">' % G2 +
      '<img class="abs" src="%senv-open-a.png" style="left:262px;top:112px;width:222px;transform:rotate(-5deg);filter:drop-shadow(0 14px 18px rgba(40,30,20,.34))">' % LI +
      phone(LS + 'a/guest-09500.png', 512, 92, 212, 3) +
      '<div class="abs" style="left:0;right:0;bottom:0;height:116px;background:#FBF5E9;box-shadow:0 -8px 22px rgba(40,30,20,.22);text-align:center">'
      '<div style="font-family:Cap;font-size:58px;line-height:1;color:#E0452E;margin-top:12px;white-space:nowrap">Friendsmas Invitation</div>'
      '<div style="margin-top:9px;font-weight:800;font-size:17.5px;letter-spacing:.1em;text-transform:uppercase;color:#1F5B46;white-space:nowrap">Animated &middot; RSVP in one tap &middot; 3 designs &middot; link, video or print</div></div>' +
      '<div class="abs pill" style="left:612px;top:44px;font-size:15.5px;white-space:nowrap;background:%s;transform:rotate(-4deg);box-shadow:0 6px 14px rgba(40,30,20,.3)">&#9654; opens on their phone</div>' % GREEN)
# ---- 2 the box and the envelope, close
S['li-02'] = page('<div class="tbl" style="background-position:50% 50%;background-size:1500px auto;filter:brightness(1.02)"></div><div class="abs" style="inset:0;background:rgba(251,245,233,.5)"></div>' +
      '<img class="abs" src="%slid.png" style="left:14px;top:226px;width:262px;transform:rotate(-5deg)">' % LI +
      '<img class="abs" src="%sbox-full.png" style="left:268px;top:150px;width:640px;transform:rotate(2deg)">' % LI.replace('box-full', 'box-full') +
      '<div class="abs hand" style="left:34px;top:156px;font-size:36px;color:#1F5B46;transform:rotate(-4deg);text-shadow:0 0 6px #FBF5E9,0 0 12px #FBF5E9,0 0 18px #FBF5E9">special delivery&hellip;</div>' +
      '<div class="abs" style="left:0;right:0;top:20px;text-align:center"><span style="display:inline-block;background:rgba(251,245,233,.96);border-radius:20px;padding:9px 30px 11px"><span style="font-family:Cap;font-size:38px;color:#E0452E">It arrives in a pizza box</span><br><span style="font-weight:600;font-size:16px;letter-spacing:.14em;text-transform:uppercase;color:#1F5B46">the lid flips open &middot; there&rsquo;s an envelope inside</span></span></div>'
      + band('Sealed the way friends seal things: <b>with way too much tape</b>'))
# ---- 3 what the guests see
S['li-03'] = page(head('What your friends see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three(['a/guest-02600.png', 'a/guest-05300.png', 'a/guest-09500.png'],
            [('Special delivery', 'A pizza box slides onto the table and flips open. Inside: an envelope.'), ('Way too much tape', 'One tap: the tape comes off and the invitation slides out.'), ('You&rsquo;re invited', 'Your details, a little Santa hat and buttons to reply.')]) +
      band('Made for the group chat &mdash; <b>send one link to everyone</b>'))
# ---- 4 how you make it
S['li-04'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app &middot; no account') +
      three(['buyer/buyer-gate-filled.png', 'buyer/buyer-form.png', 'buyer/buyer-send.png'],
            [('Open your page', 'Type your Etsy order number &mdash; your personal page opens.'), ('Add your details', 'Pick a design, fill in a short form. Funny lines are ready to tap.'), ('Send it', 'WhatsApp, text, email &mdash; or copy the link for the group chat.')]) +
      band('Change your mind? Edit and send again &mdash; <b>as often as you like</b>'))
# ---- 5 replies
S['li-05'] = page(head('RSVP in one tap', 'replies come straight to you &middot; no guest list to manage') +
      three(['a/guest-reply.png', 'a/guest-calendar.png', 'b/guest-09500.png'],
            [('&ldquo;I&rsquo;m in!&rdquo;', 'A ready reply opens in their Messages, WhatsApp or email &mdash; to you.'), ('Add to calendar', 'Apple, Google or any calendar. Nobody forgets the date.'), ('Directions', 'One tap opens your address in their maps.')]) +
      band('One price for the whole guest list &mdash; <b>no fee per guest</b>'))
# ---- 6 make it a video
S['li-06'] = page(head('Or make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      phone(LS + 'video/v-02600.png', 70, 124, 172, -3) + phone(LS + 'video/v-05400.png', 262, 140, 172, 2) + phone(LS + 'video/v-09000.png', 454, 124, 172, -2) +
      '<div class="abs" style="left:660px;top:150px;width:220px;font-size:17px;line-height:1.38"><div class="hand" style="font-size:36px;line-height:1;color:#E0452E;transform:rotate(-3deg);margin-bottom:14px">drop it in the group chat</div>'
      'Tap <b>&ldquo;Make it a video&rdquo;</b> on your page. A few seconds later you have an MP4 with your party details &mdash; to send in any chat or to keep.<div style="margin-top:14px;font-size:14.5px;color:#5c6a62">Vertical 1080 &times; 1920, no music. Works in Safari on iPhone (iOS 16.4+) and in Chrome.</div></div>' +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 7 three designs
def face(src, x, y, w, rot): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg)">' % (src, x, y, w, rot)
S['li-07'] = page(head('3 designs, 3 kinds of Friendsmas', 'all included &middot; switch any time') +
      face(FA + 'face-sample-a.png', 54, 130, 236, -2) + face(FA + 'face-sample-b.png', 332, 122, 236, 1) + face(FA + 'face-sample-c.png', 610, 130, 236, 2) +
      ''.join('<div class="cap" style="left:%dpx;top:486px"><b>%s</b>%s</div>' % (x, a, b) for x, a, b in ((44, 'Poster', 'any Friendsmas, dinner or hangout'), (322, 'Parcel', 'white elephant &middot; Secret Santa'), (600, 'Ugly Sweater', 'cross-eyed reindeer included'))) +
      band('Your own words on every line &mdash; <b>even the heading</b>'))
# ---- 8 five files
FILES = [('01', 'Start Here', 'PDF &middot; the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '3 write-in designs, 5&times;7 in, with bleed and cut marks'), ('03', 'Print-at-home PDF', '3 write-in designs on US Letter and A4'), ('04', 'JPG + PNG images', '3 write-in designs, 1500 &times; 2100 px, in one ZIP'), ('05', 'Animated preview', 'MP4, 12 s, vertical &mdash; what guests see, sample details')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:13px"><div style="flex:none;width:52px;height:52px;border-radius:14px;background:%s;color:#fff;font:800 22px/52px Out;text-align:center">%s</div><div><div style="font-weight:800;font-size:20px;color:#1F5B46">%s</div><div style="font-size:15.5px;color:#3f5048">%s</div></div></div>' % (TOM if i % 2 == 0 else GREEN, n, t, d) for i, (n, t, d) in enumerate(FILES))
S['li-08'] = page(head('What you get', '5 files &middot; instant download') +
      '<div class="abs" style="left:56px;top:140px;width:470px">' + rows + '</div>' +
      face(F + 'build/print/Friendsmas-Invitation_A-Poster.jpg', 572, 150, 150, -5) + face(F + 'build/print/Friendsmas-Invitation_C-Ugly-Sweater.jpg', 706, 170, 150, 5) + phone(LS + 'a/guest-09500.png', 656, 316, 116, 0) +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 9 perfect for
PF = ['Friendsmas dinners &amp; hangouts', 'White elephant &amp; gift swaps', 'Secret Santa nights', 'Ugly sweater parties', 'Favorite things parties', 'Roommates, neighbors, work friends']
S['li-09'] = page('<div class="tbl" style="background-position:50% 50%"></div><div class="abs" style="inset:0;background:rgba(251,245,233,.9)"></div>' + head('Perfect for', 'the family you picked') +
      '<div class="abs" style="left:70px;top:150px;width:400px">' + ''.join('<div style="display:flex;align-items:center;gap:12px;margin-bottom:17px;font-size:21px;font-weight:600"><span style="flex:none;width:14px;height:14px;border-radius:50%%;background:%s"></span>%s</div>' % ((TOM, MINT, '#F5C242')[i % 3], t) for i, t in enumerate(PF)) + '</div>' +
      '<img class="abs" src="%senv-open-a.png" style="left:520px;top:120px;width:300px;transform:rotate(5deg);filter:drop-shadow(0 14px 18px rgba(40,30,20,.3))">' % LI +
      '<div class="abs hand" style="left:76px;top:532px;font-size:34px;transform:rotate(-2deg);color:#E0452E">last-minute? ready in two minutes.</div>' + band('Like Christmas, <b>but nobody asks about your job</b>'))
# ---- 10 questions
QA = [('Do my friends need an app?', 'No. The link opens in any phone or computer browser.'), ('Do I need Canva or an account?', 'No. A short form on your personal page &mdash; that is all.'), ('How do I open my page?', 'With the link in file 01 and your Etsy order number.'), ('How long does my page work?', '30 days from the first time you open it; up to 100 invitation links.'), ('And after that?', 'Your 5 files are yours forever, and every link you sent keeps working.'), ('Can I print it?', 'Yes &mdash; with your details (5&times;7, Letter, A4) or the write-in PDFs.')]
S['li-10'] = page(head('Questions? Answers.', 'the short version') +
      '<div class="abs" style="left:52px;right:52px;top:136px;display:grid;grid-template-columns:1fr 1fr;gap:14px 26px">' + ''.join('<div style="background:#fff;border:2px solid #E9DFCB;border-radius:16px;padding:13px 16px"><div style="font-weight:800;font-size:18px;color:#E0452E;margin-bottom:3px">%s</div><div style="font-size:16px;line-height:1.32">%s</div></div>' % qa for qa in QA) + '</div>' +
      band('Stuck? Message us on Etsy &mdash; <b>we reply within 24 hours</b>'))
# ---- 11 print
S['li-11'] = page(head('Print it, too', 'with your details &mdash; or write them in by hand') +
      '<div class="abs" style="left:84px;top:122px;width:282px;height:390px;background:#fff;box-shadow:0 10px 26px rgba(40,30,20,.2)"><img src="%sface-sample-b.png" style="position:absolute;left:46px;top:62px;width:190px;display:block"><i style="position:absolute;left:32px;top:62px;width:10px;height:1px;background:#000"></i><i style="position:absolute;left:46px;top:48px;width:1px;height:10px;background:#000"></i><i style="position:absolute;left:240px;top:62px;width:10px;height:1px;background:#000"></i><i style="position:absolute;left:236px;top:48px;width:1px;height:10px;background:#000"></i></div>' % FA +
      '<div class="cap" style="left:97px;top:526px;width:256px"><b>With your details</b>5&times;7, US Letter or A4 &mdash; from your page</div>' +
      face(F + 'build/print/Friendsmas-Invitation_A-Poster.jpg', 450, 150, 170, -4) + face(F + 'build/print/Friendsmas-Invitation_B-Parcel.jpg', 574, 176, 170, 2) + face(F + 'build/print/Friendsmas-Invitation_C-Ugly-Sweater.jpg', 696, 150, 170, 5) +
      '<div class="cap" style="left:520px;top:440px;width:280px"><b>Write-in versions</b>files 02&ndash;04: lines for the date, time, place and RSVP &mdash; fill them in by hand</div>' +
      band('Best on matte cardstock, <b>250&ndash;300 gsm</b>'))
# ---- 12 how to download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file 01', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['li-12'] = page(head('Instant download', 'three steps &middot; then two minutes to send') +
      '<div class="abs" style="left:60px;right:60px;top:150px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:22px">' + ''.join('<div style="background:#fff;border:2px solid #E9DFCB;border-radius:18px;padding:22px 18px;text-align:center"><div style="width:56px;height:56px;border-radius:50%%;background:%s;color:#fff;font:800 26px/56px Out;margin:0 auto 12px">%d</div><div style="font-family:Cap;font-size:26px;color:#1F5B46;margin-bottom:8px">%s</div><div style="font-size:16.5px;line-height:1.36">%s</div></div>' % ((TOM, GREEN, TOM)[i], i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
      '<img class="abs" src="%slid.png" style="left:372px;top:452px;width:156px;transform:rotate(-4deg)">' % LI + band('Downloads work in a web browser, <b>not in the Etsy app</b>'))

async def main():
    from playwright.async_api import async_playwright
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        for name, html in S.items():
            if ONLY and name not in ONLY: continue
            fn = '/tmp/_li_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            if missing: print('MISSING in', name, missing)
            for f in ("400 20px Cap", "600 16px Out", "400 20px Gochi"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.screenshot(path='%s/%s.png' % (OUT, name)); await pg.close(); print(name)
        await b.close()
asyncio.run(main())
