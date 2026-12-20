#!/usr/bin/env python3
"""Surprise 40th "Shhh" - three art directions, one board each (sketch level).
Scenes are real (HF Z-Image-Turbo); envelope, seal and card are SKETCHES drawn in SVG/CSS.
Usage: python3 make_boards.py  ->  out/board-A.html ...; render with headless Chrome."""
import math, random, os

ROOT = os.path.dirname(os.path.abspath(__file__))

def blob(cx, cy, r, seed, n=72, wob=0.045):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    am = [rnd.uniform(0.4, 1.0) for _ in range(4)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + wob * (am[0] * math.sin(3 * a + ph[0]) + am[1] * math.sin(5 * a + ph[1])
                             + 0.6 * am[2] * math.sin(8 * a + ph[2]) + 0.4 * am[3] * math.sin(13 * a + ph[3])))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = "M%.1f,%.1f " % pts[0] + " ".join("L%.1f,%.1f" % p for p in pts[1:]) + " Z"
    return d

LIPS_UP = "M38,104 C58,84 80,72 92,82 Q100,89 108,82 C120,72 142,84 162,104 C140,99 120,101 100,103 C80,101 60,99 38,104 Z"
LIPS_LO = "M38,104 C60,108 80,110 100,108 C120,110 140,108 162,104 C146,132 122,142 100,142 C78,142 54,132 38,104 Z"

def seal_svg(uid, wax, size, seed=7, spec=0.55):
    """Wax seal with lips + finger, lit with SVG lighting filters. viewBox 0..200."""
    b = blob(100, 100, 86, seed)
    return f'''
<svg class="seal" width="{size}" height="{size}" viewBox="0 0 200 200">
  <defs>
    <filter id="w{uid}" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
      <feGaussianBlur in="SourceAlpha" stdDeviation="2.1" result="h"/>
      <feDiffuseLighting in="h" surfaceScale="10" diffuseConstant="1.08" lighting-color="{wax}" result="d">
        <feDistantLight azimuth="232" elevation="50"/></feDiffuseLighting>
      <feSpecularLighting in="h" surfaceScale="10" specularConstant="{spec}" specularExponent="24" lighting-color="#ffffff" result="s">
        <feDistantLight azimuth="232" elevation="50"/></feSpecularLighting>
      <feComposite in="s" in2="d" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="lit"/>
      <feComponentTransfer in="SourceAlpha" result="m"><feFuncA type="linear" slope="60"/></feComponentTransfer>
      <feGaussianBlur in="m" stdDeviation="0.7" result="m2"/>
      <feComposite in="lit" in2="m2" operator="in"/>
    </filter>
    <filter id="ws{uid}" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5"/></filter>
  </defs>
  <path d="{b}" transform="translate(5,8)" fill="#000" opacity=".45" filter="url(#ws{uid})"/>
  <g filter="url(#w{uid})">
    <path d="{b}" fill="#fff" opacity=".42"/>
    <circle cx="100" cy="100" r="68" fill="none" stroke="#fff" stroke-width="9" opacity=".30"/>
    <circle cx="100" cy="100" r="58" fill="#fff" opacity=".10"/>
    <g opacity=".62" fill="#fff">
      <path d="{LIPS_UP}"/><path d="{LIPS_LO}"/>
    </g>
    <rect x="88.5" y="46" width="23" height="112" rx="11.5" fill="#fff" opacity=".55"/>
    <path d="M92.5,60 Q100,50 107.5,60 L107.5,72 Q100,76 92.5,72 Z" fill="#fff" opacity=".22"/>
  </g>
</svg>'''

def envelope_svg(uid, paper, edge, w, kind="point", extra="", lining=None):
    """Horizontal envelope sketch, 430x312 units."""
    h = round(w * 312 / 430)
    flap = '<path d="M0,6 L215,196 L430,6" fill="none" stroke="%s" stroke-width="2.2" opacity=".55"/>' \
           '<path d="M3,6 L215,193 L427,6 Z" fill="#fff" opacity=".07"/>' % edge
    if kind == "straight":
        flap = '<path d="M0,112 L430,112" stroke="%s" stroke-width="2.2" opacity=".55"/>' \
               '<rect x="0" y="0" width="430" height="112" fill="#fff" opacity=".06"/>' % edge
    sides = '<path d="M0,312 L170,160 M430,312 L260,160" stroke="%s" stroke-width="1.4" opacity=".28"/>' % edge
    return f'''
<svg class="env" width="{w}" height="{h}" viewBox="0 0 430 312">
  <defs>
    <filter id="p{uid}" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="{len(uid)+3}" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .10 0" result="g"/>
      <feComposite in="g" in2="SourceAlpha" operator="in" result="gg"/>
      <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="gg"/></feMerge>
    </filter>
    <linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".16"/></linearGradient>
  </defs>
  <rect x="0" y="0" width="430" height="312" rx="5" fill="{paper}" filter="url(#p{uid})"/>
  <rect x="0" y="0" width="430" height="312" rx="5" fill="url(#g{uid})"/>
  {sides}{flap}{extra}
</svg>'''

FONTS = '''
@font-face{font-family:"DMS";src:url(../fonts/DMSerifDisplay-Regular.ttf)}
@font-face{font-family:"DMS";font-style:italic;src:url(../fonts/DMSerifDisplay-Italic.ttf)}
@font-face{font-family:"Jost";font-weight:100 900;src:url(../fonts/Jost.ttf)}
@font-face{font-family:"CP";src:url(../fonts/CourierPrime-Regular.ttf)}
@font-face{font-family:"CP";font-weight:700;src:url(../fonts/CourierPrime-Bold.ttf)}
@font-face{font-family:"Stencil";src:url(../fonts/StardosStencil-Bold.ttf)}
@font-face{font-family:"Anton";src:url(../fonts/Anton-Regular.ttf)}
@font-face{font-family:"IS";src:url(../fonts/InstrumentSerif-Regular.ttf)}
@font-face{font-family:"IS";font-style:italic;src:url(../fonts/InstrumentSerif-Italic.ttf)}
'''

BASE_CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;background:#141214;font-family:"Jost",sans-serif;color:#f3ece2}
.board{width:1080px;padding:36px 36px 40px}
.head{display:flex;align-items:baseline;gap:22px;margin-bottom:22px}
.letter{font:500 84px/1 "DMS",serif;color:var(--acc)}
.title{font:400 60px/1.05 "DMS",serif}
.sub{font:400 30px/1.25 "Jost";opacity:.78;margin-top:6px}
.frames{display:flex;gap:28px}
.frame{position:relative;width:490px;height:871px;border-radius:10px;overflow:hidden;background:#000}
.frame img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.tag{position:absolute;left:14px;top:14px;font:500 24px/1 "Jost";letter-spacing:.08em;text-transform:uppercase;background:rgba(0,0,0,.55);padding:9px 13px 8px;border-radius:5px;z-index:9}
.env{position:absolute;filter:drop-shadow(7px 12px 12px rgba(0,0,0,.5))}
.seal{position:absolute}
.card{position:absolute;left:50%;top:53%;width:346px;height:484px;transform:translate(-50%,-50%);border-radius:4px;box-shadow:0 26px 46px rgba(0,0,0,.55),0 3px 8px rgba(0,0,0,.35);text-align:center;overflow:hidden}
.stage{position:absolute;inset:0;background:radial-gradient(ellipse 70% 55% at 50% 56%,rgba(0,0,0,.42),rgba(0,0,0,0) 72%)}
.notes{margin-top:26px;display:grid;grid-template-columns:1fr 1fr;gap:16px 26px}
.n{font:400 29px/1.28 "Jost"}
.n b{display:block;font:600 22px/1 "Jost";letter-spacing:.12em;text-transform:uppercase;color:var(--acc);margin-bottom:7px}
.sw{display:flex;gap:10px;margin-top:22px;align-items:center;font:400 24px/1 "Jost";opacity:.9}
.sw i{width:54px;height:54px;border-radius:50%;border:2px solid rgba(255,255,255,.25)}
.foot{margin-top:18px;font:400 22px/1.3 "Jost";opacity:.55}
'''

def page(css, body, acc):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}{css}</style></head>' \
           f'<body style="--acc:{acc}">{body}</body></html>'

# ---------------------------------------------------------------- A: LIGHTS OFF
def board_a():
    img = "../src/A2-plum-201211.webp"
    env = envelope_svg("a", "#C9A45C", "#6b4d16", 300,
        extra='<path d="M6,10 L215,197 L424,10" fill="none" stroke="#f6e3a8" stroke-width="1.4" opacity=".8"/>')
    css = '''
.dark img.base{filter:brightness(.17) saturate(.55) contrast(1.15) hue-rotate(-12deg)}
.dark img.beam{-webkit-mask-image:linear-gradient(104deg,transparent 43%,rgba(0,0,0,.95) 49%,rgba(0,0,0,.95) 62%,transparent 70%);filter:brightness(.78) saturate(.9)}
.dark .door{position:absolute;inset:0;background:linear-gradient(104deg,transparent 44%,rgba(255,190,110,.13) 50%,rgba(255,190,110,.13) 61%,transparent 69%);mix-blend-mode:screen}
.a-card{background:#F7F0E2;color:#4A1C3A}
.a-card .fr{position:absolute;inset:13px;border:1.6px solid #B98F3E}
.a-card .fr2{position:absolute;inset:18px;border:.8px solid #B98F3E;opacity:.7}
.a-card .sh{font:italic 400 86px/1 "DMS";margin-top:64px}
.a-card .its{font:500 15px/1 "Jost";letter-spacing:.34em;text-transform:uppercase;margin-top:10px;color:#9A7430}
.a-card .nm{font:400 40px/1.05 "DMS";margin-top:36px}
.a-card .is{font:500 13px/1 "Jost";letter-spacing:.3em;text-transform:uppercase;margin-top:12px}
.a-card .dt{font:500 13.5px/1.75 "Jost";letter-spacing:.14em;text-transform:uppercase;margin-top:30px}
.a-card .dn{font:italic 400 21px/1.2 "DMS";margin-top:20px;color:#9A7430}
.glow{position:absolute;inset:0;background:radial-gradient(ellipse 60% 30% at 70% 4%,rgba(255,214,140,.5),transparent 70%);mix-blend-mode:screen}
'''
    body = f'''
<div class="board">
  <div class="head"><div class="letter">A</div><div><div class="title">Lights Off</div>
    <div class="sub">Gost doživi iznenađenje: soba je u mraku, pa se upali svetlo.</div></div></div>
  <div class="frames">
    <div class="frame dark"><div class="tag">1 · dolazak u mraku</div>
      <img class="base" src="{img}"><img class="beam" src="{img}"><div class="door"></div>
      <div style="position:absolute;left:95px;top:468px;transform:rotate(-5deg)">{env}
        <div style="position:absolute;left:109px;top:95px">{seal_svg("a1", "#6E2552", 84)}</div></div>
    </div>
    <div class="frame"><div class="tag">2 · svetlo se upali</div>
      <img src="{img}"><div class="glow"></div><div class="stage"></div>
      <div class="card a-card"><div class="fr"></div><div class="fr2"></div>
        <div class="sh">Shhh…</div><div class="its">it’s a surprise</div>
        <div class="nm">Sarah</div><div class="is">is turning forty</div>
        <div class="dt">Saturday · February 13<br>Guests arrive by 6:30 pm<br>Sarah walks in at 7:00<br>The Blue Room · Austin</div>
        <div class="dn">Don’t tell Sarah!</div></div>
    </div>
  </div>
  <div class="notes">
    <div class="n"><b>Koverta</b>Staro zlato, hvata zrak svetla iz odškrinutih vrata. Postava: zlatne konfete na šljivi.</div>
    <div class="n"><b>Pečat</b>Šljiva vosak, usne i prst. Pečatnik: mesing sa drškom boje šljive.</div>
    <div class="n"><b>Lice</b>Slonovača, zlatna folija, serif. Mirno, elegantno.</div>
    <div class="n"><b>Finale</b>Scena se osvetli, lampice zatrepere, zlato na kartici zasija.</div>
  </div>
  <div class="sw"><i style="background:#4A1C3A"></i><i style="background:#C9A45C"></i><i style="background:#F7F0E2"></i><i style="background:#6E2552"></i>
    <span style="margin-left:10px">šljiva · staro zlato · slonovača</span></div>
  <div class="foot">Scena je prava slika. Koverta, pečat i kartica su skica — prave se tek za izabrani pravac.</div>
</div>'''
    return page(css, body, "#D9B36A")

# ---------------------------------------------------------------- B: TOP SECRET
def board_b():
    img = "../src/B1-desk-201202.webp"
    extra = '''
<g transform="translate(34,212) rotate(-7) scale(.88)"><rect x="0" y="0" width="190" height="52" rx="4" fill="none" stroke="#B3261E" stroke-width="4" opacity=".82"/>
<text x="95" y="38" text-anchor="middle" font-family="Stencil" font-size="34" fill="#B3261E" opacity=".82" letter-spacing="2">TOP SECRET</text></g>
<circle cx="215" cy="62" r="13" fill="#8c2a22"/><circle cx="215" cy="62" r="13" fill="none" stroke="#5d1712" stroke-width="2"/>
<circle cx="215" cy="150" r="13" fill="#8c2a22"/><circle cx="215" cy="150" r="13" fill="none" stroke="#5d1712" stroke-width="2"/>
<path d="M205,56 C190,90 240,120 225,156 M225,56 C240,90 190,120 205,156 M215,163 C225,200 250,215 300,214" fill="none" stroke="#B3261E" stroke-width="2.4" opacity=".9"/>
'''
    env = envelope_svg("b", "#D9B777", "#7a5a22", 300, kind="straight", extra=extra)
    css = '''
.b-card{background:#EFE6D2;color:#221d18;text-align:left;padding:30px 28px;font-family:"CP"}
.b-card .st{position:absolute;right:16px;top:50px;transform:rotate(8deg);border:3px solid #B3261E;color:#B3261E;font:400 23px/1 "Stencil";padding:7px 9px 4px;border-radius:3px;opacity:.85;letter-spacing:1px}
.b-card .cf{font:700 11.5px/1 "CP";letter-spacing:.22em;opacity:.7}
.b-card .op{font:700 13px/1 "CP";letter-spacing:.2em;margin-top:78px}
.b-card .nm{font:700 35px/1.02 "CP";margin-top:8px}
.b-card .ln{border-top:1.5px solid #221d18;margin:16px 0 10px;opacity:.6}
.b-card .r{font:400 14px/1.2 "CP";margin-top:9px}
.b-card .r b{display:block;font:700 10.5px/1 "CP";letter-spacing:.2em;opacity:.65;margin-bottom:4px}
.b-card .bar{display:inline-block;background:#161412;height:17px;vertical-align:-3px;border-radius:1px}
.b-card .ft{position:absolute;left:28px;right:28px;bottom:26px;font:700 13px/1.3 "CP";color:#B3261E}
'''
    body = f'''
<div class="board">
  <div class="head"><div class="letter">B</div><div><div class="title">Top Secret</div>
    <div class="sub">Poverljiv dosije „Operacija 40“. Duhovito, za njega ili nju.</div></div></div>
  <div class="frames">
    <div class="frame"><div class="tag">1 · dosije stiže</div>
      <img src="{img}">
      <div style="position:absolute;left:95px;top:455px;transform:rotate(4deg)">{env}
        <div style="position:absolute;left:206px;top:128px">{seal_svg("b1", "#A3201B", 80, seed=11)}</div></div>
    </div>
    <div class="frame"><div class="tag">2 · crne trake se sklone</div>
      <img src="{img}"><div class="stage"></div>
      <div class="card b-card"><div class="st">TOP SECRET</div>
        <div class="cf">CASE FILE Nº 40</div>
        <div class="op">OPERATION</div><div class="nm">Sarah’s<br>Surprise 40th</div>
        <div class="ln"></div>
        <div class="r"><b>DATE</b>Saturday, February 13</div>
        <div class="r"><b>AGENTS ARRIVE BY</b>6:30 PM sharp</div>
        <div class="r"><b>SUBJECT WALKS IN</b>7:00 <span class="bar" style="width:74px"></span></div>
        <div class="r"><b>LOCATION</b>The Blue <span class="bar" style="width:128px"></span></div>
        <div class="ft">Sarah suspects nothing.<br>Keep it that way.</div></div>
    </div>
  </div>
  <div class="notes">
    <div class="n"><b>Koverta</b>Natron-žuta sa crvenim koncem oko dva dugmeta. Gumeni pečat „TOP SECRET“ lupi pri dolasku.</div>
    <div class="n"><b>Pečat</b>Crveni vosak, usne i prst. Pečatnik: drvo i mesing.</div>
    <div class="n"><b>Lice</b>Karton dosijea, pisaća mašina, crveni žig.</div>
    <div class="n"><b>Finale</b>Crne trake cenzure skliznu sa vremena i mesta. Gost posle odgovora postaje „Agent #12“.</div>
  </div>
  <div class="sw"><i style="background:#B9783F"></i><i style="background:#D9B777"></i><i style="background:#EFE6D2"></i><i style="background:#B3261E"></i>
    <span style="margin-left:10px">koža · natron · crveni žig</span></div>
  <div class="foot">Scena je prava slika. Koverta, pečat i kartica su skica — prave se tek za izabrani pravac.</div>
</div>'''
    return page(css, body, "#E0A24E")

# ---------------------------------------------------------------- C: HUSH
def board_c():
    img = "../src/C2-red-201213.webp"
    env = envelope_svg("c", "#F6F3EE", "#8a8580", 300,
        extra='<path d="M0,6 L215,196 L430,6" fill="none" stroke="#111" stroke-width="5" opacity=".9"/>')
    lips = f'<svg viewBox="30 40 140 110" width="96" height="76"><path d="{LIPS_UP}" fill="#D7261E"/><path d="{LIPS_LO}" fill="#D7261E"/>' \
           '<rect x="88" y="36" width="24" height="118" rx="12" fill="#111"/><path d="M92.5,52 Q100,43 107.5,52 L107.5,62 Q100,66 92.5,62 Z" fill="#FBF9F5" opacity=".9"/></svg>'
    css = '''
.c-card{background:#FBF9F5;color:#111}
.c-card .lp{margin-top:28px;height:76px}
.c-card .sh{font:400 124px/.95 "Anton";letter-spacing:.01em;margin-top:8px}
.c-card .its{font:italic 400 33px/1 "IS";color:#D7261E;margin-top:4px}
.c-card .rule{width:54px;border-top:3px solid #111;margin:20px auto 16px}
.c-card .nm{font:400 30px/1 "Anton";letter-spacing:.06em;text-transform:uppercase}
.c-card .dt{font:500 12.5px/1.7 "Jost";letter-spacing:.1em;text-transform:uppercase;margin-top:14px}
.c-card .dn{position:absolute;left:0;right:0;bottom:0;background:#111;color:#FBF9F5;font:400 17px/1 "Anton";letter-spacing:.16em;padding:13px 0 11px}
'''
    body = f'''
<div class="board">
  <div class="head"><div class="letter">C</div><div><div class="title">Hush</div>
    <div class="sub">Moderno i glasno: crvena, bela, crna. Iskače među crno-zlatnim listinzima.</div></div></div>
  <div class="frames">
    <div class="frame"><div class="tag">1 · dolazak</div>
      <img src="{img}">
      <div style="position:absolute;left:92px;top:470px;transform:rotate(-6deg)">{env}
        <div style="position:absolute;left:107px;top:92px">{seal_svg("c1", "#D7261E", 88, seed=5, spec=0.8)}</div></div>
    </div>
    <div class="frame"><div class="tag">2 · „SHHH“ se razvuče</div>
      <img src="{img}"><div class="stage" style="opacity:.6"></div>
      <div class="card c-card"><div class="lp">{lips}</div>
        <div class="sh">SHHH</div><div class="its">it’s a surprise</div>
        <div class="rule"></div><div class="nm">Sarah’s 40th</div>
        <div class="dt">Saturday · February 13<br>Guests arrive by 6:30 pm<br>Sarah walks in at 7:00 · The Blue Room</div>
        <div class="dn">DON’T TELL SARAH</div></div>
    </div>
  </div>
  <div class="notes">
    <div class="n"><b>Koverta</b>Čisto bela sa crnom ivicom preklopa. Postava: crna sa belim tačkama.</div>
    <div class="n"><b>Pečat</b>Sjajan crveni vosak, usne i prst — kao trag karmina. Pečatnik: crni lak i hrom.</div>
    <div class="n"><b>Lice</b>Belo, krupna crna slova, crvene usne. Čita se i na najmanjoj sličici.</div>
    <div class="n"><b>Finale</b>„SHHH“ se razvuče slovo po slovo, pa prst sklizne sa usana.</div>
  </div>
  <div class="sw"><i style="background:#D7261E"></i><i style="background:#FBF9F5"></i><i style="background:#111111"></i><i style="background:#C9A45C"></i>
    <span style="margin-left:10px">mak-crvena · bela · crna</span></div>
  <div class="foot">Scena je prava slika. Koverta, pečat i kartica su skica — prave se tek za izabrani pravac.</div>
</div>'''
    return page(css, body, "#FF6A5E")

if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    for k, f in (("A", board_a), ("B", board_b), ("C", board_c)):
        with open(os.path.join(ROOT, "out", f"board-{k}.html"), "w") as fh:
            fh.write(f())
    print("ok")
