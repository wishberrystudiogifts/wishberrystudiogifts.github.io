"""Naslovna bez teksta - Rodjendanska cestitka "Make a wish" (listing 4621155452), 11. dec 2026.
Slaze se iz slojeva proizvoda (product/birthday-card-1-2026-11-27/assets) + snimak prave stranice primaoca.
Upotreba: python3 cover_bday.py <varijanta> [json sa izmenama rasporeda]"""
import asyncio, json, sys
from playwright.async_api import async_playwright
A = 'file:///home/claude/wishberrystudiogifts.github.io/product/birthday-card-1-2026-11-27/'
N = 'file:///home/claude/naslovna/'
V = sys.argv[1] if len(sys.argv) > 1 else 'a'
P = dict(
    # card (front.jpg 900x1260)
    cx=250, cy=168, cw=268, crot=-4,
    # envelope (env-* 936x1290, flap-in 936x558); x,y = pocket top-left before rotation
    ex=372, ey=338, ew=236, erot=9,
    # phone
    px=636, py=196, pw=196, prot=7, pratio=2.05,
    name='Sophie', bgdx=0, bgdy=0, bgs=1.0, seed=7, ncf=34,
)
if len(sys.argv) > 2: P.update(json.loads(sys.argv[2]))

FLAMES = [[0.32333, 0.04762, 0.2, 0.19048], [0.39867, 0.0319, 0.2, 0.19048], [0.46667, 0.0481, 0.2, 0.19048]]

def rnd(seed):
    import random
    r = random.Random(seed)
    return r.random

def confetti():
    q = rnd(P['seed']); out = []
    GOLD = 'linear-gradient(118deg,#a97a25 0%,#f6e2a0 44%,#c59636 72%,#a8792a 100%)'
    PINK = 'linear-gradient(124deg,#e3a2ad 0%,#f8d4da 52%,#e9b0ba 100%)'
    CREAM = 'linear-gradient(124deg,#eadcc6 0%,#fffaf0 50%,#ecdfca 100%)'
    GREEN = 'linear-gradient(124deg,#234a39 0%,#3d7460 52%,#27503f 100%)'
    COL = [GOLD, GOLD, GOLD, PINK, PINK, CREAM, GREEN]
    # free cloth areas (avoid gift, plates, matches, phone, card centre)
    boxes = [(200, 330, 250, 675), (330, 560, 560, 675), (560, 110, 640, 600), (360, 0, 500, 160), (190, 330, 260, 420)]
    n = 0; guard = 0
    while n < P['ncf'] and guard < 2000:
        guard += 1
        b = boxes[int(q() * len(boxes))]
        x = b[0] + q() * (b[2] - b[0]); y = b[1] + q() * (b[3] - b[1])
        kind = q(); big = 1.35 if q() < 0.4 else 1
        w = (7 + q() * 2.5 if kind < 0.22 else 9.5 + q() * 5) * big
        h = w if kind < 0.22 else (4.5 + q() * 2.5) * big
        ci = int(q() * len(COL))
        if kind < 0.22 and ci == 6: ci = 0
        out.append('<div class="cf" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;height:%.1fpx;transform:rotate(%ddeg)"><i style="background:%s;%s"></i></div>' % (
            x - w / 2, y - h / 2, w, h, int(q() * 360), COL[ci], 'border-radius:50%' if kind < 0.22 else ''))
        n += 1
    return ''.join(out)

# envelope group
EW = P['ew']; EH = round(EW * 1290 / 936); FH = round(EW * 558 / 936)
env = ('<div class="ab" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg);transform-origin:50%% 60%%">' % (P['ex'], P['ey'] - FH, EW, EH + FH, P['erot']) +
       '<div class="ab" style="left:2%%;right:2%%;top:%dpx;bottom:-4px;background:rgba(70,45,25,.42);filter:blur(7px);border-radius:6px;transform:translate(-5px,7px)"></div>' % (FH + 4) +
       '<img class="ab" src="%sassets/env-flapin.webp" style="left:0;top:0;width:%dpx;filter:drop-shadow(-2px 3px 3px rgba(70,45,25,.35))">' % (A, EW) +
       '<img class="ab" src="%sassets/env-back.webp" style="left:0;top:%dpx;width:%dpx">' % (A, FH, EW) +
       '<img class="ab" src="%sassets/env-pocket.webp" style="left:0;top:%dpx;width:%dpx;filter:drop-shadow(0 -1px 2px rgba(70,45,25,.18))">' % (A, FH, EW) +
       '<div class="ename" style="left:0;width:%dpx;top:%dpx;font-size:%dpx">%s</div>' % (EW, FH + round(EH * 0.70), round(EW * 0.19), P['name']) +
       '</div>')

CW = P['cw']; CH = round(CW * 1260 / 900)
fl = ''.join('<img class="ab fl" src="%sassets/flame-%d.webp" style="left:%.2f%%;top:%.2f%%;width:%.2f%%;height:%.2f%%">' % (A, k + 1, b[0] * 100, b[1] * 100, b[2] * 100, b[3] * 100) for k, b in enumerate(FLAMES))
card = ('<div class="ab" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)">' % (P['cx'], P['cy'], CW, CH, P['crot']) +
        '<div class="ab" style="inset:6px -2px -6px 4px;background:rgba(60,38,20,.5);filter:blur(9px);transform:translate(-6px,9px)"></div>' +
        '<div class="ab" style="inset:0;overflow:hidden;border-radius:2px;box-shadow:0 1px 2px rgba(0,0,0,.35)"><img class="ab" src="%sassets/front.jpg" style="left:0;top:0;width:100%%;height:100%%">%s' % (A, fl) +
        '<div class="ab" style="left:20%%;top:-6%%;width:60%%;height:36%%;background:radial-gradient(ellipse at 50%% 45%%,rgba(255,200,110,.28),rgba(255,200,110,0) 65%%);mix-blend-mode:screen"></div>' +
        '<div class="ab" style="inset:0;background:linear-gradient(150deg,rgba(255,255,255,.07),rgba(255,255,255,0) 45%%,rgba(0,0,0,.06))"></div></div>' +
        '</div>')

PW = P['pw']; PH = round(PW * P['pratio'])
phone = ('<div class="ab" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;transform:rotate(%sdeg)">' % (P['px'], P['py'], PW, PH, P['prot']) +
         '<div class="ab" style="inset:10px 4px -4px 6px;background:rgba(50,32,18,.55);filter:blur(10px);border-radius:30px;transform:translate(-8px,10px)"></div>' +
         '<div class="phone"><img src="%sscreen-bday.jpg"><div class="glare"></div></div></div>' % N)

html = '''<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:'Cookie';src:url(%sfonts/cookie-latin-400-normal.woff2) format('woff2')}
*{box-sizing:border-box}html,body{margin:0}
.s{width:900px;height:675px;position:relative;overflow:hidden;background:#e9dfcb}
.ab{position:absolute;display:block}
.cf{position:absolute}.cf i{position:absolute;inset:0;border-radius:1px;box-shadow:-.6px 1.2px 1.6px rgba(64,40,20,.42)}
.ename{position:absolute;display:flex;justify-content:center;font-family:'Cookie',cursive;color:#24553F;opacity:.9;line-height:1;white-space:nowrap}
.phone{position:absolute;inset:0;border-radius:27px;background:linear-gradient(145deg,#3a3d40,#16181a 40%%,#0d0e0f);padding:6px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)}
.phone img{width:100%%;height:100%%;object-fit:cover;object-position:50%% 50%%;border-radius:22px;display:block}
.glare{position:absolute;inset:6px;border-radius:22px;background:linear-gradient(118deg,rgba(255,255,255,.13) 0%%,rgba(255,255,255,0) 38%%);pointer-events:none}
</style><div class="s">
<img class="ab" src="%sassets/bg-land.jpg" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">
%s%s%s%s
<div class="ab" style="inset:0;background:radial-gradient(ellipse 85%% 80%% at 48%% 52%%,rgba(40,25,12,0) 55%%,rgba(40,25,12,.20))"></div>
</div>''' % (A, A, P['bgdx'], P['bgdy'], round(900 * P['bgs']), round(675 * P['bgs']), confetti(), env, card, phone)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        ctx = await b.new_context(viewport={'width': 900, 'height': 675}, device_scale_factor=3)
        pg = await ctx.new_page(); fn = '/tmp/coverb_%s.html' % V; open(fn, 'w').write(html)
        await pg.goto('file://' + fn); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(700)
        miss = await pg.evaluate("[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)")
        if miss: print('MISSING', miss)
        await pg.screenshot(path='/tmp/coverb.png'); await b.close()
    from PIL import Image
    im = Image.open('/tmp/coverb.png').convert('RGB'); im.save('cover-%s.jpg' % V, quality=92)
    im.resize((253, 190), Image.LANCZOS).save('cover-%s-thumb.png' % V)
    im.resize((900, 675), Image.LANCZOS).save('cover-%s-900.jpg' % V, quality=88)
asyncio.run(main())
