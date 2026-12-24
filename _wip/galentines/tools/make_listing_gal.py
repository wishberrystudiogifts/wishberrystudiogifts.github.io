#!/usr/bin/env python3
# Listing pictures 2-10 of the Galentine's invitation "Love Is in the Air" (23 Dec 2026, Opus; from make_listing_s40.py):
# HTML 900x675 css, rendered x3 = 2700x2025, JPEG q90 progressive. Picture 1 (cover) is made by make_cover_gal.py - not here.
# Look: the product's own table (wide gingham scene, soft, under a warm-white veil) or warm white / blush; headings Shrikhand cherry
# (>= 54 px), body Figtree 600 (>= 26 px), small caps Figtree 700 in a cherry band with the card's own scalloped edge; at most one
# Oooh Baby accent. Phones = plain device frames with REAL screenshots (listing_shots_gal.js, phone_shot_gal.js, 05-video.mp4).
# usage: make_listing_gal.py OUTDIR FONTDIR LSHOTS FACEDIR ART5.jpg SRCDIR MOCK7.jpg [names...]
#   ART5.jpg = make_env_closeup_gal.py; MOCK7.jpg = make_cover_gal.py on src/cover-mockup-221202.webp (card + phone, see NOTES)
import sys, os, asyncio
OUT, FD, LS, FA, A5, SRC, M7 = sys.argv[1:8]; ONLY = sys.argv[8:]
u = lambda p: 'file://' + os.path.abspath(p)
FONT, LS, FA, A5, SRC, M7 = u(FD) + '/', u(LS) + '/', u(FA) + '/', u(A5), u(SRC) + '/', u(M7)
CSS = '''
@font-face{font-family:'Sh';src:url({f}Shrikhand-Regular.ttf)}
@font-face{font-family:'Fg';src:url('{f}Figtree[wght].ttf');font-weight:300 900}
@font-face{font-family:'Ob';src:url({f}OoohBaby-Regular.ttf)}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#FDF7F2;font-family:'Fg';font-weight:600;color:#3D0F1C;font-size:26px;line-height:1.24}
.abs{position:absolute}
h1{margin:0;font-family:'Sh';font-weight:400;font-size:56px;line-height:1.02;color:#C82232}
.top{position:absolute;left:28px;right:28px;top:22px;text-align:center}
.top p{margin:9px 0 0;text-wrap:balance}
.band{position:absolute;left:0;right:0;bottom:0;height:46px;background:#C82232;color:#FDF7F2;display:flex;align-items:center;justify-content:center;font-weight:700;letter-spacing:.07em;white-space:nowrap;z-index:9}
.band:before{content:"";position:absolute;left:0;right:0;top:-9px;height:10px;background:radial-gradient(circle at 15px 10px,#C82232 9.6px,rgba(200,34,50,0) 10.2px) -0px 0/30px 10px repeat-x}
.wine{background:#3D0F1C}.wine:before{background:radial-gradient(circle at 15px 10px,#3D0F1C 9.6px,rgba(61,15,28,0) 10.2px) 0 0/30px 10px repeat-x}
.phone{position:absolute;border-radius:28px;background:#17131a;padding:7px;box-shadow:0 0 0 1.5px #4a444f inset,5px 7px 9px rgba(80,20,35,.30),14px 22px 34px rgba(80,20,35,.34)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.bg{position:absolute;background-size:cover}
.lab{position:absolute;text-align:center;font-weight:700;font-size:26px;white-space:nowrap}
.n{display:inline-block;width:38px;height:38px;border-radius:50%;background:#C82232;color:#FDF7F2;font-family:'Sh';font-weight:400;font-size:23px;line-height:39px;text-align:center;margin-right:9px;vertical-align:1px}
.card{position:absolute;display:block;border-radius:2px;box-shadow:3px 4px 5px rgba(80,20,35,.30),14px 20px 30px rgba(80,20,35,.36)}
'''.replace('{f}', FONT)
def page(b): return '<!doctype html><meta charset="utf-8"><style>' + CSS + '</style><div class="s">' + b + '</div>'
def top(h, p, hs=56): return '<div class="top"><h1 style="font-size:%spx">%s</h1><p>%s</p></div>' % (hs, h, p)
def band(t, fs=21, h=46): return '<div class="band" style="font-size:%spx;height:%dpx">%s</div>' % (fs, h, t)
def phone(src, x, y, w, rot=0, r=844 / 390, z=1):
    return '<div class="phone" style="left:%.1fpx;top:%.1fpx;width:%dpx;height:%.1fpx;transform:rotate(%sdeg);z-index:%d"><img src="%s"></div>' % (x, y, w, (w - 14) * r + 14, rot, z, src)
# the table cloth only (no props under the text): the front of the wide scene, soft; veil = warm white, strong under the text
def cloth(veil=(.90, .84, .30), stops=(0, 27, 48), blur=2.5, tail=None):
    a, b, c = veil; s0, s1, s2 = stops
    return ('<div class="bg" style="inset:-12px;background-image:url(%sA-gingham-s-211212.webp);background-size:1500px auto;background-position:50%% 100%%;filter:blur(%spx)"></div>' % (SRC, blur) +
            '<div class="abs" style="inset:0;background:linear-gradient(rgba(253,247,242,%s) %d%%,rgba(253,247,242,%s) %d%%,rgba(253,247,242,%s) %d%%)"></div>' % (a, s0, b, s1, c, s2))
S = {}
def row3(shots, w, y, gap=None, rots=(0, 0, 0), r=844 / 390):
    gap = gap or (900 - 3 * w) / 4
    x0 = (900 - 3 * w - 2 * gap) / 2
    return ''.join(phone(s, x0 + i * (w + gap), y, w, rots[i], r) for i, s in enumerate(shots))
# ---- 2 the balloon story
S['etsy-listing-2'] = page(cloth() + top('It arrives by balloon', 'Your friends tap the envelope, the balloon lifts the flap and the invitation rises. Right on their phones.') +
    row3([LS + 'guest-a-1.3.png', LS + 'guest-o-0.8.png', LS + 'guest-end.png'], 204, 172, 46) + band('NO APP &nbsp;&middot;&nbsp; NO CANVA &nbsp;&middot;&nbsp; ONE LINK FOR THE GROUP CHAT', 22))
# ---- 3 replies
S['etsy-listing-3'] = page(cloth(stops=(0, 32, 52)) + top('Who&rsquo;s coming &mdash; and<br>who&rsquo;s bringing what', 'Guests reply right on the invitation. You get a&nbsp;private guest list with every answer.', 54) +
    row3([LS + 'guest-form.png', LS + 'guest-done.png', LS + 'host-top.png'], 183, 224, 60) + band('ASK ONE QUESTION: &ldquo;WHAT ARE YOU BRINGING?&rdquo; OR &ldquo;YOUR GO-TO DRINK?&rdquo;', 19.5))
# ---- 4 how the buyer makes it
steps = ['Open your page', 'Type the details', 'Send the link']
S['etsy-listing-4'] = page('<div class="abs" style="inset:0;background:#FDE8EC"></div>' + top('No Canva. No design work.', 'Type your party details into a short form and get one link to text to your girls. About two minutes.', 58) +
    row3([LS + 'buyer-gate.png', LS + 'buyer-form.png', LS + 'buyer-send.png'], 204, 168, 78) +
    ''.join('<div class="lab" style="left:%dpx;width:290px;top:622px"><span class="n">%d</span>%s</div>' % (168 + i * 282 - 145, i + 1, t) for i, t in enumerate(steps)))
# ---- 5 the envelope, close: lying on the cloth, the satin ribbon runs from under the wax up to the balloon
# the artwork (cloth, envelope, ribbon, balloon, shadows) is made by make_env_closeup_gal.py; a WINE band here (a cherry one ran into the envelope)
S['etsy-listing-5'] = page('<img class="abs" src="%s" style="left:0;top:0;width:900px">' % A5 +
    '<div class="abs" style="left:30px;top:20px;width:610px"><h1 style="font-size:56px;white-space:nowrap">Sealed with a heart</h1><div style="margin-top:8px;width:585px;text-wrap:balance">A cherry-red envelope, a pearly wax heart pressed with &ldquo;xo&rdquo;, and a satin ribbon tied to a heart balloon.</div></div>' +
    band('PART OF THE ANIMATION ON SCREEN &mdash; NOT A PHYSICAL ENVELOPE', 21).replace('class="band"', 'class="band wine"'))
# ---- 6 your words
def card(src, x, y, w, rot, z=1): return '<img class="card" src="%s%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);z-index:%d">' % (FA, src, x, y, w, rot, z)
S['etsy-listing-6'] = page(cloth() + top('Your party, your words', 'Brunch, girls&rsquo; night, wine &amp; paint, pajama party&hellip; you&nbsp;name it, and every line under it is yours.') +
    card('face-girlsnight.png', 28, 192, 268, -3) + card('face-sample.png', 316, 184, 268, 0) + card('face-winepaint.png', 604, 192, 268, 3) +
    band('THE &ldquo;GALENTINE&rsquo;S&rdquo; HEADING IS PART OF THE DESIGN', 22))
# ---- 7 print (photographed mock-up)
S['etsy-listing-7'] = page('<img class="abs" src="%s" style="left:0;top:62px;width:900px">' % M7 +
    '<div class="abs" style="inset:0;background:linear-gradient(#FDF7F2 0,#FDF7F2 64px,rgba(253,247,242,.94) 152px,rgba(253,247,242,.62) 186px,rgba(253,247,242,0) 232px)"></div>' +
    top('Print it too', 'With your details, straight from your page: 5x7, US&nbsp;Letter or A4. A blank write-in version is included.', 62))
# ---- 8 video
S['etsy-listing-8'] = page(cloth() + top('Or send it as a video', 'Tap &ldquo;Make it a video&rdquo;: a 12-second MP4 with your details, made right on your phone. Ready for the group chat.') +
    phone(LS + 'vid-2.9.png', 34, 170, 256, -3, 16 / 9, 1) + phone(LS + 'vid-5.7.png', 322, 164, 256, 0, 16 / 9, 2) + phone(LS + 'vid-11.5.png', 610, 170, 256, 3, 16 / 9, 1) +
    band('SEND THE LINK TOO FOR RSVPs', 23))   # 24 Dec: 5.7 s = the invitation upright in front of the balloon (4.4 s is now its plain back)
# ---- 9 what you get
IC = {'link': '<path d="M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.700-5.700l-1.500 1.500"/><path d="M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.700 5.700l1.500-1.500"/>'}
def ico(k): return '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#FDF7F2" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % IC[k]
F = [('01', 'Start Here PDF', 'your link and simple steps'), ('02', 'Print-shop PDF', '5x7 with bleed and cut marks'), ('03', 'Print-at-home PDF', 'US Letter &amp; A4'),
     ('04', 'JPG &amp; PNG', 'write-in invitation, 300 DPI'), ('05', 'Animated preview', 'MP4, 12 seconds')]
rows = ''.join('<div style="display:flex;gap:16px;align-items:center;height:78px;border-top:%s"><div style="flex:none;width:54px;height:54px;border-radius:14px;background:#FDE8EC;color:#C82232;font:400 25px/56px Sh;text-align:center">%s</div><div><div style="font-size:27px;font-weight:700;line-height:1.12;color:#C82232">%s</div><div style="line-height:1.15">%s</div></div></div>' % ('0' if i == 0 else '2px solid #FDE8EC', n, t, d) for i, (n, t, d) in enumerate(F))
S['etsy-listing-9'] = page('<div class="abs" style="left:0;right:0;top:22px;text-align:center"><h1 style="font-size:58px">What you get</h1></div>'
    '<div class="abs" style="left:28px;top:98px;width:844px;height:98px;border-radius:22px;background:#C82232;color:#FDF7F2;display:flex;align-items:center;gap:18px;padding:0 22px"><div style="flex:none;width:56px;height:56px;border-radius:50%%;border:2.500px solid #FDF7F2;display:flex;align-items:center;justify-content:center">%s</div><div><div style="font-size:31px;font-weight:700;line-height:1.15">Your personal invitation page</div><div style="font-size:27px;line-height:1.2">link + RSVP guest list</div></div></div>' % ico('link') +
    '<div class="abs" style="left:36px;top:206px;width:462px">' + rows + '</div>' + card('face-writein.png', 500, 262, 212, -5, 1) + phone(LS + 'guest-end.png', 694, 236, 166, 5, z=2) +
    band('INSTANT DOWNLOAD &nbsp;&middot;&nbsp; NOTHING IS SHIPPED', 23))
# ---- 10 questions
QA = [('Do my guests need an app?', 'No. The link opens in any phone browser.'), ('Can I change the details later?', 'Yes. Make a new link while your page is open (30&nbsp;days) and send it to everyone.'),
      ('Will my link stop working?', 'No. Every link you sent keeps working, and your guest list stays until 60&nbsp;days after the party.'), ('Is there music?', 'No, the page and the videos are silent.')]
S['etsy-listing-10'] = page('<div class="abs" style="inset:0;background:#FDE8EC"></div><div class="abs" style="left:0;right:0;top:20px;text-align:center"><h1 style="font-size:60px">Good to know</h1></div>'
    '<div class="abs" style="left:28px;top:98px;width:844px;height:460px;background:#FDF7F2;border-radius:24px;box-shadow:3px 5px 14px rgba(120,30,50,.14);padding:6px 30px;display:flex;flex-direction:column;justify-content:space-evenly">' +
    ''.join('<div><div style="font-weight:700;font-size:30px;color:#C82232;line-height:1.2">%s</div><div style="font-size:27px;line-height:1.22;margin-top:2px">%s</div></div>' % q for q in QA) + '</div>' +
    '<div class="band" style="height:92px;font-size:26px;letter-spacing:0;font-weight:600;line-height:1.28;text-align:center"><div><b style="font-weight:800">How to download:</b> etsy.com in a web browser &rarr;<br>You &rarr; Purchases &rarr; Download files</div></div>')

async def main():
    from playwright.async_api import async_playwright
    from PIL import Image
    import tempfile
    tmp = tempfile.mkdtemp(); os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        for name, html in S.items():
            if ONLY and name not in ONLY: continue
            fn = '%s/%s.html' % (tmp, name); open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn)
            for f in ("400 20px Sh", "600 16px Fg", "700 16px Fg"):
                await pg.evaluate("f => document.fonts.load(f)", f); assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.wait_for_timeout(300)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)"); assert not missing, (name, missing)
            info = await pg.evaluate("""() => { const t = document.querySelector('.top'), b = document.querySelector('.band'); const r = document.createRange(); let bw = 0; if (b) { r.selectNodeContents(b); bw = r.getBoundingClientRect().width; }
              const ph = [...document.querySelectorAll('.phone')].map(e => Math.round(e.getBoundingClientRect().bottom)); return { textBottom: t && Math.round(t.getBoundingClientRect().bottom), bandText: Math.round(bw), phoneBottom: ph }; }""")
            png = '%s/%s.png' % (tmp, name); await pg.screenshot(path=png); await pg.close()
            Image.open(png).convert('RGB').save('%s/%s.jpg' % (OUT, name), quality=90, optimize=True, progressive=True); print(name, info)
        await b.close()
asyncio.run(main())
