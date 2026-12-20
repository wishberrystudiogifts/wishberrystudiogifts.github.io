#!/usr/bin/env python3
# Listing pictures of the Surprise 40th birthday invitation "Top Secret" (20 Dec 2026, Opus; from make_listing_40.py):
# HTML slides 900x675 css, rendered x3 = 2700x2025, saved as etsy-listing-1..10.jpg (quality 90, progressive, as the 40th).
# Lettering of this product: headings Alfa Slab One (Ah), small caps lines Cutive Mono (Cm), one red pen accent per picture at
# most Reenie Beanie (Rb), labels / numbers Stardos Stencil (St); running text Source Sans 3 (Ss, system font; the product has no
# text face of its own and the typewriter face is too thin for long text on a phone). Palette: navy #0b1226 / #1e2a52, cream
# #f1e9da / #f3ecdb, red #b0261e (labels) / #b8241e (pen), manila #E2BE7E (highlights on navy). Picture 1 has NO text (rule of
# 1 Dec 2026). Same party everywhere (Sarah, Saturday February 13, The Blue Room, host Emma); picture 2 Michael (host Anna).
# usage: make_listing_s40.py OUTDIR FONTDIR LSHOTS LSCENES FACEDIR ENVDIR ENV5DIR SCENE_S STAMP [names...]
#   FONTDIR = _wip/surprise40/fonts-ttf; LSHOTS = listing_shots_s40.js output; LSCENES = listing_scenes_s40.js output;
#   FACEDIR = out/face (face-sample.jpg, face-sample-michael.jpg, face-writein.jpg); ENVDIR = out/env (closed.png, open.png);
#   ENV5DIR = the envelope rendered with ENV_S=5 (closed.png, for picture 5); SCENE_S = src/B2-navy-s-201222.webp; STAMP = out/layers/stamp.png
import sys, os, asyncio
OUT, FD, LS, SC, FA, EN, E5, SCN, STP = sys.argv[1:10]; ONLY = sys.argv[10:]
u = lambda p: 'file://' + os.path.abspath(p) + '/'
f1 = lambda p: 'file://' + os.path.abspath(p)
FONT, LS, SC, FA, EN, E5 = u(FD), u(LS), u(SC), u(FA), u(EN), u(E5); SCN, STP = f1(SCN), f1(STP)
NAVY = '#1e2a52'; NIGHT = '#0b1226'; CRM = '#f3ecdb'; PAPER = '#f1e9da'; RED = '#b0261e'; PEN = '#b8241e'; MAN = '#E2BE7E'; INK = '#1a1d2b'; MUT = '#4a4e5e'
SS = 'file:///usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf'
CSS = '''
@font-face{font-family:'Ah';src:url({f}AlfaSlabOne-Regular.ttf)}
@font-face{font-family:'Cm';src:url({f}CutiveMono-Regular.ttf)}
@font-face{font-family:'Rb';src:url({f}ReenieBeanie.ttf)}
@font-face{font-family:'St';src:url({f}StardosStencil-Bold.ttf);font-weight:700}
@font-face{font-family:'Ss';src:url('{ss}');font-weight:200 900}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#f1e9da;font-family:'Ss',Arial,sans-serif;font-weight:500;color:#1a1d2b}
.abs{position:absolute}
.h{position:absolute;left:30px;right:30px;top:24px;text-align:center}
.h h1{margin:0;font-family:'Ah';font-weight:400;font-size:40px;line-height:1.08;color:#1e2a52;letter-spacing:.005em}
.h p{margin:8px 0 0;font-family:'Cm';font-size:18px;letter-spacing:.13em;text-transform:uppercase;color:#b0261e;-webkit-text-stroke:.6px #b0261e}
.dark .h h1{color:#f3ecdb}.dark .h p{color:#E2BE7E;-webkit-text-stroke:.6px #E2BE7E}
.band{position:absolute;left:0;right:0;bottom:0;height:50px;background:#1e2a52;border-top:3px solid #b0261e;color:#f3ecdb;display:flex;align-items:center;justify-content:center;font-family:'Ss';font-weight:600;font-size:19px;letter-spacing:.01em}
.band b{color:#E2BE7E;font-weight:600;margin-left:.3em}
.phone{position:absolute;border-radius:27px;background:#101218;padding:7px;box-shadow:0 18px 34px rgba(0,0,0,.4)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:21px;display:block}
.cap{position:absolute;width:262px;text-align:center;font-size:17.5px;line-height:1.28}
.cap b{display:block;font-family:'Ah';font-weight:400;font-size:21px;color:#1e2a52;margin-bottom:4px}
.num{display:inline-block;width:29px;height:29px;line-height:31px;border-radius:50%;background:#b0261e;color:#f3ecdb;font-family:'St';font-weight:700;font-size:18px;text-align:center;margin-right:8px;vertical-align:2px}
.card{position:absolute;display:block;box-shadow:0 18px 34px rgba(0,0,0,.45),0 3px 8px rgba(0,0,0,.3)}
.env{position:absolute;display:block;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
'''.replace('{f}', FONT).replace('{ss}', SS)
def page(body, cls=''): return '<!doctype html><meta charset="utf-8"><style>' + CSS + '</style><div class="s %s">' % cls + body + '</div>'
def head(h, p): return '<div class="h"><h1>%s</h1><p>%s</p></div>' % (h, p)
def band(t, fs=19): return '<div class="band" style="font-size:%spx">%s</div>' % (fs, t)
def phone(src, x, y, w=178, rot=0, ratio=386 / 178): return '<div class="phone" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)"><img src="%s"></div>' % (x, y, w, round(w * ratio), rot, src)
def three(shots, caps, y=120):
    o = ''
    for i, (s, c) in enumerate(zip(shots, caps)):
        cx = 170 + i * 280
        o += phone(s, cx - 89, y) + '<div class="cap" style="left:%dpx;top:%dpx"><b><span class="num">%d</span>%s</b>%s</div>' % (cx - 131, y + 396, i + 1, c[0], c[1])
    return o
def desk(pos='center', veil=0.0, size='cover', blur=0):
    return '<div class="bg" style="background-image:url(%s);background-position:%s;background-size:%s;%s"></div>' % (SCN, pos, size, 'filter:blur(%spx);inset:-14px' % blur if blur else '') + \
           ('<div class="abs" style="inset:0;background:rgba(6,10,24,%s)"></div>' % veil if veil else '')
def face(src, x, y, w, rot, extra=''): return '<img class="card" src="%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg);%s">' % (src, x, y, w, rot, extra)
def env(name, x, y, w, rot, base=None): return '<img class="env" src="%s%s" style="left:%dpx;top:%dpx;width:%dpx;transform:rotate(%sdeg)">' % (base or EN, name, x, y, w, rot)
def lying_env(x, y, w, rot):   # the closed envelope lying on the blotter: contact shadow + lamp light from the upper right
    h = round(w * 936 / 1290)
    return ('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)">' % (x, y, w, h, rot) +
            '<div class="abs" style="left:4%%;right:-2%%;top:10%%;bottom:-6%%;border-radius:6px;background:rgba(2,4,14,.72);filter:blur(10px);transform:translate(-6px,10px)"></div>' +
            '<div class="abs" style="left:1%%;right:1%%;top:2%%;bottom:0;border-radius:3px;background:rgba(2,4,14,.5);filter:blur(2.5px);transform:translate(-1px,2px)"></div>' +
            '<img src="%sclosed.png" style="position:absolute;inset:0;width:100%%;height:100%%">' % EN +
            '<div class="abs" style="inset:0;-webkit-mask:url(%sclosed.png) 0 0/100%% 100%%;mask:url(%sclosed.png) 0 0/100%% 100%%;background:linear-gradient(225deg,rgba(255,236,200,.16) 0%%,rgba(255,236,200,0) 45%%,rgba(0,0,10,.22) 100%%)"></div></div>' % (EN, EN))
S = {}
# ---- 1 cover, NO text: the case file (Sarah) large with the red 40, the closed manila envelope with the red wax and the TOP SECRET
#      mark lying on the navy blotter, the phone with the open invitation and the reply buttons; the desk scene (balloons, gifts,
#      files, the rubber stamp, magnifying glass, sunglasses) as the surround, a little soft
# 20 Dec, after the fresh eye (cover read as pasted layers): everything lies ON the in-focus part of the blotter with the desk's own
#      slight perspective; each object has a tight contact shadow and a longer cast shadow away from the lamp (upper right); the card has
#      a lifted lower-left corner and a paper edge; one warm light + grain over all of it; nothing touches the frame; bigger phone
def lit(inner, x, y, w, h, rot, rx=13, lift=False, r=4):
    T = 'transform:perspective(1500px) rotateX(%sdeg) rotate(%sdeg);transform-origin:50%% 60%%' % (rx, rot)
    sh = ('<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;%s">' % (x, y, w, h, T) +
          '<div class="abs" style="inset:0;border-radius:%dpx;background:rgba(1,3,12,.62);filter:blur(22px);transform:translate(-22px,26px)"></div>' % r +
          '<div class="abs" style="inset:1px;border-radius:%dpx;background:rgba(1,3,12,.78);filter:blur(4px);transform:translate(-4px,5px)"></div>' % r +
          ('<div class="abs" style="left:-3%;bottom:-3%;width:46%;height:30%;border-radius:40%;background:rgba(1,3,12,.7);filter:blur(16px)"></div>' if lift else '') + '</div>')
    return sh + '<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;%s">%s</div>' % (x, y, w, h, T, inner)
def card_obj(src, x, y, w, rot):
    h = round(w * 7 / 5)
    inner = ('<img src="%s" style="position:absolute;inset:0;width:100%%;height:100%%;border-radius:2px">' % src +
             '<div class="abs" style="inset:0;border-radius:2px;box-shadow:inset 1px -1px 0 rgba(255,255,255,.55),inset -1px 1px 0 rgba(60,40,20,.28);background:linear-gradient(42deg,rgba(255,250,236,.20) 0%,rgba(255,250,236,0) 16%,rgba(255,250,236,0) 70%,rgba(255,226,170,.10) 100%)"></div>')
    return lit(inner, x, y, w, h, rot, 11, True, 2)
def env_obj(x, y, w, rot):
    h = round(w * 936 / 1290)
    inner = ('<img src="%sclosed.png" style="position:absolute;inset:0;width:100%%;height:100%%">' % EN +
             '<div class="abs" style="inset:0;-webkit-mask:url(%sclosed.png) 0 0/100%% 100%%;mask:url(%sclosed.png) 0 0/100%% 100%%;background:linear-gradient(215deg,rgba(255,232,190,.14) 0%%,rgba(255,232,190,0) 40%%,rgba(0,0,14,.30) 100%%)"></div>' % (EN, EN))
    return lit(inner, x, y, w, h, rot, 22, False, 4)
def phone_obj(src, x, y, w, rot):
    h = round(w * 386 / 178)
    inner = ('<div class="phone" style="left:0;top:0;width:%dpx;height:%dpx"><img src="%s"></div>' % (w, h, src) +
             '<div class="abs" style="inset:0;border-radius:28px;background:linear-gradient(118deg,rgba(255,255,255,.10) 0%%,rgba(255,255,255,0) 24%%,rgba(255,255,255,0) 100%%);pointer-events:none"></div>')
    return lit(inner, x, y, w, h, rot, 9, False, 28)
GRAIN = ('<svg class="abs" style="inset:0;mix-blend-mode:overlay;opacity:.16" width="900" height="675"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="7"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="900" height="675" filter="url(#g)"/></svg>')
LIGHT = ('<div class="abs" style="inset:0;background:radial-gradient(ellipse 70% 60% at 82% 6%,rgba(255,206,140,.22),rgba(255,206,140,0) 70%);mix-blend-mode:screen"></div>'
         '<div class="abs" style="inset:0;background:radial-gradient(ellipse 85% 75% at 58% 42%,rgba(4,7,20,0) 55%,rgba(4,7,20,.55) 100%)"></div>')
def cover(face_src, phone_src):
    return page('<div class="bg" style="background-image:url(%s);background-size:1010px auto;background-position:-64px -30px;background-repeat:no-repeat"></div>' % SCN +
                env_obj(372, 418, 318, 7) + card_obj(face_src, 44, 40, 396, -3.2) + phone_obj(phone_src, 622, 64, 236, 3.2) + LIGHT + GRAIN)
# 20 Dec, final review: the phone on the cover shows the guest's screen with the buyer-optional "made by" note switched off
#      (guest_clean_s40.js) - a shop link on the guest's phone read as an advert on the first picture
S['etsy-listing-1'] = cover(FA + 'face-sample.jpg', LS + 'guest-done-clean.png')
# ---- 2 the same invitation for him
# 20 Dec (regeneration): built with the cover's objects (card_obj / env_obj: same perspective, contact + cast shadows, LIGHT, GRAIN);
#      the desk scene unblurred as on the cover, a navy veil on the right under the text panel
S['etsy-listing-2'] = page('<div class="bg" style="background-image:url(%s);background-size:1010px auto;background-position:-40px -30px;background-repeat:no-repeat"></div>' % SCN +
      env_obj(36, 366, 300, -9) + card_obj(FA + 'face-sample-michael.jpg', 156, 30, 372, -2.6) + LIGHT +
      '<div class="abs" style="inset:0;background:linear-gradient(90deg,rgba(6,10,24,0) 52%,rgba(6,10,24,.80) 63%,rgba(6,10,24,.86) 100%)"></div>' + GRAIN +
      '<div class="abs" style="left:590px;top:96px;width:292px;font-size:19px;line-height:1.42;color:#f3ecdb">'
      '<div style="font-family:Ah;font-size:33px;line-height:1.1;color:#f3ecdb;margin-bottom:8px">For him<br>or for her</div>'
      '<div style="font-family:Cm;font-size:18px;letter-spacing:.13em;-webkit-text-stroke:.6px %s;color:%s;margin:4px 0 16px;white-space:nowrap">THE SAME TOP SECRET</div>'
      'Type the name once &mdash; Michael, Sarah, Mike, Jess &mdash; and the file reads &ldquo;Michael&rsquo;s 40th&rdquo;. Every line is yours.'
      '<div style="margin-top:12px;font-size:17px;color:%s">Only the words change &mdash; the card has no photo.</div>'
      '<div style="margin-top:12px;font-size:17px;color:#cfd3e0">Navy, cream and red &mdash; no flowers, no glitter.</div></div>' % (MAN, MAN, MAN) +
      band('One design for <b>a surprise 40th for him or for her</b>'), 'dark')
# ---- 3 what the guests see
S['etsy-listing-3'] = page(head('What your guests see', 'one link &middot; opens on any phone &middot; nothing to install') +
      three([LS + 'guest-sealed.png', LS + 'guest-bars.png', LS + 'guest-done.png'],
            [('Top secret', 'A manila envelope lands on the desk, sealed in red wax and stamped TOP SECRET.'),
             ('Classified', 'The case file opens with the times and the place under black bars &mdash; then they wipe away.'),
             ('The details', 'When and where in one block &mdash; and big buttons to reply.')]) +
      band('A surprise party invitation that <b>keeps the secret</b>'))
# ---- 4 only you see the replies (the real flow, the buyer's "made by" note OFF: the reply box being filled in, Agent #2 sworn, the host's list)
S['etsy-listing-4'] = page(head('Only you see the replies', 'private guest list &middot; no app &middot; no account') +
      three([LS + 'guest-form.png', LS + 'guest-sworn.png', LS + 'host-top.png'],
            [('Guests reply', 'Right on the invitation: name, how many, a wish.'),
             ('Agent #2, sworn', 'Every yes gets an agent number &mdash; and an oath to keep the secret.'),
             ('Your private list', 'Every reply, the head count &mdash; and who has sworn.')]) +
      band('Guests reply on the invitation. Every answer goes to your private list &mdash; <b>not to the group chat.</b>', 17))
# ---- 5 the seal, close: red wax stamped SHHH / 40 / TOP SECRET, the TOP SECRET mark, the black and chrome stamp beside it
EW, EX, EY = 780, 60, 150; EH = round(EW * 1560 / 2150)
SX, SY = EX + EW * 215 / 430, EY + EH * 168 / 312          # the seal's centre on the picture
S['etsy-listing-5'] = page(desk('50% 85%', .12, 'cover', 3) +
      env('closed.png', EX, EY, EW, -2, E5) +
      # 20 Dec, final review: the stamp LIES on the envelope (it stood upright on a flat envelope and seemed to float): the die points at the
      # seal it has just pressed, a tight contact shadow and a soft cast shadow fall away from the lamp (upper right)
      '<div class="abs" style="left:%dpx;top:%dpx;width:68px;filter:drop-shadow(-4px 5px 3px rgba(20,8,0,.55)) drop-shadow(-13px 15px 13px rgba(20,8,0,.34))">'
      '<img src="%s" style="display:block;width:68px;transform:rotate(64deg)"></div>' % (SX + 256, SY - 208, STP) +
      '<div class="abs" style="left:0;right:0;top:0;height:150px;background:linear-gradient(rgba(6,10,24,.95) 62%,rgba(6,10,24,0))"></div>' +
      head('Sealed while your guests watch', 'red wax &middot; SHHH &middot; a top secret stamp') +
      band('The envelope, the seal and the stamps are <b>animated &mdash; on their phone</b>'), 'dark')
# ---- 6 how you make it
S['etsy-listing-6'] = page(head('Ready in about two minutes', 'on your phone or computer &middot; no Canva &middot; no app') +
      three([LS + 'buyer-gate.png', LS + 'buyer-form.png', LS + 'buyer-send.png'],
            [('Open your page', 'The link is in file 01; type your Etsy order number.'),
             ('Add the details', 'Date, two times, the place &mdash; lines are ready to tap.'),
             ('Send one link', 'The same link to every guest &mdash; just not to Sarah.')]) +
      band('Change something? Edit it and <b>send the new link</b>'))
# ---- 7 the invitation itself
S['etsy-listing-7'] = page(desk('75% 10%', .62, '1350px auto', 2.5) +
      face(FA + 'face-sample.jpg', 92, 26, 396, -2) +
      '<div class="abs" style="left:556px;top:92px;width:318px;font-size:19px;line-height:1.42;color:#f3ecdb">'
      '<div style="font-family:Ah;font-size:30px;line-height:1.12;color:#f3ecdb;margin-bottom:14px;white-space:nowrap">Navy, red &amp; a big <span style="color:%s">40</span></div>'
      'A cream case file in a red CLASSIFIED frame, the Bureau of Surprise Parties emblem around a big red 40 &mdash; and the name in bold navy lettering.'
      '<div style="margin-top:14px">Two times keep the surprise safe: when guests must be there, and when the guest of honor walks in. The plan for the night, dress code and a note are optional.</div></div>' % MAN +
      band('Typed like a case file &mdash; <b>easy to read</b>'), 'dark')
# ---- 8 make it a video (20 Dec regeneration: frames of the REAL video 05-video.mp4 at 2.9 / 7.9 / 11.5 s, extracted into LSCENES as vid-*.png)
VR = 16 / 9
S['etsy-listing-8'] = page(head('Make it a video', '12 seconds &middot; your details &middot; made on your own phone') +
      # 20 Dec, final review: three big phones fanned across the whole height between the heading and the band (they sat in the top two
      # thirds with empty cream below); frames of the real 05 video, which now ends on the card alone, like the buyer's own video
      phone(SC + 'vid-2.9.png', 30, 152, 226, -4, VR) + phone(SC + 'vid-7.9.png', 228, 170, 226, 0, VR) + phone(SC + 'vid-11.5.png', 426, 152, 226, 4, VR) +
      '<div class="abs" style="left:690px;top:160px;width:192px;font-size:17.5px;line-height:1.36"><div style="font-family:Rb;font-size:46px;line-height:.9;color:%s;margin-bottom:14px">for the group chat</div>'
      'Tap &ldquo;Make it a video&rdquo; on your page. Seconds later you have an MP4 with your details &mdash; for any chat Sarah is not in.<div style="margin-top:14px;font-size:15.5px;color:%s">Vertical 1080 &times; 1920, no music. Made in Safari on iPhone (iOS 16.4+) or in Chrome.</div></div>' % (PEN, MUT) +
      band('Link, video or print &mdash; <b>all three are included</b>'))
# ---- 9 what you get + the short questions
FILES = [('01', 'Start Here PDF', 'the link to your personal page + simple steps'), ('02', 'Print-shop PDF', '5&times;7 in with bleed and cut marks &mdash; blank, to write by hand'),
         ('03', 'Print-at-home PDF', 'US Letter and A4, with cut marks'), ('04', 'JPG &amp; PNG images', '1500 &times; 2100 px, 300 dpi, in one ZIP'),
         ('05', 'Animated preview video', 'MP4, 12 s, vertical &mdash; what guests see (sample details)')]
rows = ''.join('<div style="display:flex;align-items:center;gap:14px;margin-bottom:13px"><div style="flex:none;width:50px;height:50px;border-radius:12px;background:%s;color:%s;font:700 22px/52px St;text-align:center">%s</div><div><div style="font-family:Ah;font-size:19.5px;color:#1e2a52">%s</div><div style="font-size:17.5px;line-height:1.22;color:#4a4e5e">%s</div></div></div>' % (((NAVY, CRM) if i % 2 == 0 else (RED, CRM)) + (n, t, d)) for i, (n, t, d) in enumerate(FILES))
QA = [('Do guests need an app?', 'No &mdash; the link opens in any browser.'),
      ('Who sees the replies?', 'Only you, on your private guest list. Replies are deleted 60 days after the party.'),
      ('Will my link stop working?', 'No. Links you have sent never expire. Your own editing page stays open 30 days from the first opening &mdash; message us if you need longer.'),
      ('Can I add a photo?', 'No &mdash; the card and the scene are the same for everyone; only the words are yours.')]
qa = ''.join('<div style="background:#fffaf1;border:2px solid #d9c49a;border-radius:14px;padding:10px 15px;margin-bottom:10px"><div style="font-family:Ah;font-size:17.5px;color:#1e2a52;margin-bottom:3px">%s</div><div style="font-size:17px;line-height:1.26">%s</div></div>' % q for q in QA)
S['etsy-listing-9'] = page(head('What you get', '5 files &middot; instant download &middot; the short answers') +
      '<div class="abs" style="left:40px;top:136px;width:440px">' + rows + '</div>' +
      '<div class="abs" style="left:496px;top:128px;width:370px">' + qa + '</div>' +
      band('A digital product &mdash; <b>nothing is shipped</b>'))
# ---- 10 print + download
ST = [('Buy', 'Your files are ready the moment you pay.'), ('Download', 'Open etsy.com in a web browser (not the Etsy app) &rarr; You &rarr; Purchases &rarr; Download files.'), ('Open file 01', 'Tap the big button, type your Etsy order number &mdash; your page opens.')]
S['etsy-listing-10'] = page(head('Print it, too &mdash; and instant download', 'with your details, or write them in by hand') +
      face(FA + 'face-sample.jpg', 42, 138, 232, -4) + face(FA + 'face-writein.jpg', 212, 156, 232, 4) +
      '<div class="cap" style="left:30px;top:498px;width:432px"><b>Two ways to print</b>your details from your page &middot; or the write-in files 02&#8209;04</div>' +
      '<div class="abs" style="left:480px;top:150px;width:390px">' + ''.join('<div style="display:flex;gap:16px;align-items:flex-start;margin-bottom:26px"><div style="flex:none;width:50px;height:50px;border-radius:50%%;background:%s;color:%s;font:700 23px/53px St;text-align:center">%d</div><div><div style="font-family:Ah;font-size:23px;color:#1e2a52;margin-bottom:3px">%s</div><div style="font-size:18.5px;line-height:1.34">%s</div></div></div>' % ((NAVY, RED, NAVY)[i], CRM, i + 1, a, b) for i, (a, b) in enumerate(ST)) + '</div>' +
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
            fn = '/tmp/_lis40_%s.html' % name; open(fn, 'w').write(html)
            pg = await ctx.new_page(); await pg.goto('file://' + fn); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            for f in ("400 20px Ah", "400 16px Cm", "400 20px Rb", "700 16px St", "500 16px Ss", "600 16px Ss"):
                await pg.evaluate("f => document.fonts.load(f)", f)
                assert await pg.evaluate("f => document.fonts.check(f)", f), f
            await pg.wait_for_timeout(150)
            missing = await pg.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
            assert not missing, ('MISSING in', name, missing)
            png = '/tmp/_lis40_%s.png' % name
            await pg.screenshot(path=png); await pg.close()
            Image.open(png).convert('RGB').save('%s/%s.jpg' % (OUT, name), quality=90, optimize=True, progressive=True); print(name)
        await b.close()
asyncio.run(main())
