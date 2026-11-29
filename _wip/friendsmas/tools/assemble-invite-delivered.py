# builds the Friendsmas invitation "Delivered" (29 Nov 2026) in <site>/product/friendsmas-invitation-1-2026-11-29/:
#   invite.js  = the kept parts of the New Year's Eve "Midnight" page (codec, reply / calendar / directions buttons,
#                print view, guarded start) + this product's own head, faces, scene, box, envelope and finale
#                (invite-delivered-mid.js) + one new field (g: gift exchange / what to bring)
#   invite.css = written here in full (only the print view and the layout of the buttons are kept)
#   index.html, personalize-<sfx>.html = from the same base, with this product's own wording
# usage: python3 assemble-invite-delivered.py <site root> <build dir (assets, env-geom.json)> <entry suffix>
import sys, os, json, shutil, re
SITE, BUILD, SFX = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = SITE + '/product/new-years-eve-invitation-1-2026-11-27/'
DST = SITE + '/product/friendsmas-invitation-1-2026-11-29/'
KEY = 'friendsmas-1'; VER = '20261129h'
os.makedirs(DST + 'assets', exist_ok=True); os.makedirs(DST + 'fonts', exist_ok=True)
env = json.load(open(BUILD + '/env-geom.json'))

# ------------------------------------------------------------------ invite.js
src = open(BASE + 'invite.js').read().split('\n')
a = src.index("(function () {")
b = next(i for i, l in enumerate(src) if l.startswith("  /* ---------- scene and envelope geometry"))
c = next(i for i, l in enumerate(src) if l.startswith("  /* ---------- RSVP, calendar, directions"))
head = '''/* Friendsmas invitation "Delivered" - guest view + shared codec (29 Nov 2026).
   The codec, the reply / calendar / directions buttons, the print view and the guarded start are the ones of our other
   invitations; the scene, the pizza box, the envelope, its opening, the finale, the three faces and the wording are
   new and belong to this product only. Tone: casual and funny - a party for friends, not a family Christmas.
   ONE story - "Friendsmas, delivered":
     1. ARRIVAL  - a coffee table in a flat, seen from above: mismatched mugs of cocoa, tangled fairy lights, a tiny
                   tree with ONE ornament, clementines, popcorn, a striped sock - and a closed pizza box. The box
                   knocks twice from the inside, its lid flips open and lands flat: instead of a pizza, an envelope.
     2. TAPE     - tap: the envelope was shut the way friends shut things - with far too much paper tape. The three
                   strips are peeled off one by one, the straight flap opens (tomato liner with white doodles).
     3. THE CARD - the invitation slides out of the FRONT POCKET (a sheet of its own above the card), then comes up
                   to the lens while the table falls into shade.
     4. FINALE   - a tiny Santa hat drops onto the invitation's corner; tape and stickers are slapped on around it;
                   the party details write in.
   Details arrive inside the link (#m=...), are decoded in the browser and only ever inserted with textContent, so a
   crafted link cannot inject markup. Animation = CSS (transform / opacity only); this file builds the scene and
   switches the states. */'''
mid = open(HERE + '/invite-delivered-mid.js').read().rstrip('\n')
out = head + '\n' + '\n'.join(src[a:b]) + '\n' + mid + '\n\n' + '\n'.join(src[c:])
def rep(o, n, count=1):
    global out
    assert out.count(o) == count, (out.count(o), o[:70])
    out = out.replace(o, n)
rep("var LIMITS = { k: 40, t: 40, h: 50, d: 10, tm: 5, p: 120, n: 80, r: 40, c: 60, rd: 10 };", "var LIMITS = { k: 40, t: 40, h: 50, d: 10, tm: 5, p: 120, n: 80, g: 60, r: 40, c: 60, rd: 10 };   // g: gift exchange / what to bring")
rep("var DEF = { k: 'You\\u2019re invited to our', t: 'New Year\\u2019s Eve Party' };", "var DEF = { k: 'You\\u2019re invited to', t: 'Friendsmas' };")
rep("var DESIGNS = { a: { name: 'Midnight Silver', paper: false }, b: { name: 'Gold Countdown', paper: false }, c: { name: 'Ivory Confetti', paper: false } };", "var DESIGNS = { a: { name: 'Poster', paper: false }, b: { name: 'Parcel', paper: false }, c: { name: 'Ugly Sweater', paper: false } };")
rep("// three faces, the buyer picks one on the editor page (20 Nov 2026); the choice travels in the link as v", "// three faces for three kinds of party (any Friendsmas / gift exchange / ugly sweater); the buyer picks one, the choice travels in the link as v")
rep("var DEF_DESIGN = 'b';", "var DEF_DESIGN = 'a';")
rep("    line('note', data.n);\n", "    line('note', data.n);\n    line('gift', data.g);       // plain text on purpose: the personal video draws text lines only\n")
rep("    if (d.n) a.push(d.n);\n", "    if (d.n) a.push(d.n);\n    if (d.g) a.push(d.g);\n")
rep("return yes ? who + 'Yes, I\\u2019ll be at the ' + d.t + when + '. Can\\u2019t wait! \\uD83E\\uDD42'", "return yes ? who + 'I\\u2019m in! See you at ' + d.t + when + '. \\uD83C\\uDF84'")
rep(": who + 'Thank you for inviting me to the ' + d.t + '. Sorry, I can\\u2019t make it this time. Happy New Year! \\u2728';", ": who + 'Thanks for inviting me to ' + d.t + '. Sadly I can\\u2019t make it this time \\u2014 save me a cookie! \\uD83C\\uDF6A';")
rep("download: 'new-years-eve-party.ics'", "download: 'friendsmas.ics'")
rep("y.textContent = 'I\\u2019ll be there';", "y.textContent = 'I\\u2019m in!';")
rep("showChoice(yes ? 'Tell ' + (d.r || 'the host') + ' you\\u2019re coming \\u2014 your reply is ready to send:'", "showChoice(yes ? 'Tell ' + (d.r || 'the host') + ' you\\u2019re in \\u2014 your reply is ready to send:'")
tapes = 'var TAPES = [' + ', '.join('[%s, %s]' % (t['ox'], t['oy']) for t in env['tapes']) + '];   // where each strip of tape is peeled from (envelope units; build-envelope-delivered.py)\n  '
rep("  var IMAGES = ['lid-out.webp'", "  " + tapes + "var IMAGES = ['lid-out.webp'")
for bad in ('New Year', 'Midnight', 'sparkler', 'fw-', 'DISC', 'Cinzel', 'Cormorant', 'champagne'):
    assert bad not in out, bad
open(DST + 'invite.js', 'w').write(out); print('invite.js', len(out))

# ------------------------------------------------------------------ invite.css
old = open(BASE + 'invite.css').read()
pv = old[old.index('/* ---------- face-only preview ---------- */'):old.index('/* buttons (27 Nov 2026)')]
FONTS = [('Outfit', 400, 'outfit'), ('Outfit', 600, 'outfit'), ('Outfit', 700, 'outfit'), ('Caprasimo', 400, 'caprasimo'),
         ('Courier Prime', 400, 'courier-prime'), ('Courier Prime', 700, 'courier-prime'), ('Covered By Your Grace', 400, 'covered-by-your-grace'),
         ('Pixelify Sans', 700, 'pixelify-sans'), ('Fredoka', 400, 'fredoka'), ('Fredoka', 500, 'fredoka'), ('Fredoka', 600, 'fredoka')]
ff = ''
for fam, w, slug in FONTS:
    fn = '%s-latin-%d-normal.woff2' % (slug, w); shutil.copy(HERE + '/../fonts/web/' + fn, DST + 'fonts/' + fn)
    ff += "@font-face{font-family:'%s';font-weight:%d;src:url(fonts/%s) format('woff2');font-display:block}\n" % (fam, w, fn)
F = env['F']
css = r'''/* Friendsmas invitation "Delivered" (29 Nov 2026) - guest page.
   Lettering of this product (all SIL OFL, served from fonts/): Covered By Your Grace (the marker that wrote the note in
   the lid and the words on the envelope - both baked into the pictures - and the hint), Outfit (buttons); the three
   faces have their own - A Poster: Caprasimo + Outfit, B Parcel: Covered By Your Grace + Courier Prime, C Ugly
   Sweater: Pixelify Sans + Fredoka.
   Motion: transform and opacity only (and one z-index step when the invitation leaves the envelope).
   States on #stage: arrive -> landed -> open -> done; still / instant = reduced motion. */
''' + ff + r'''*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#2b221a;overflow:hidden;font-family:'Outfit','Segoe UI',Arial,sans-serif;-webkit-tap-highlight-color:transparent}
body{position:fixed;left:0;top:0;width:100%;height:100%}      /* a fixed box that clips: the scene is larger than the stage, and a phone must not widen its viewport for it */
body.print-view{position:static}
.backdrop{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;display:block}
#stage{position:absolute;left:50%;top:50%;overflow:hidden;z-index:1;cursor:pointer;background:#e9e4dc}
#stage.tall{overflow:visible}      /* phones: the upright picture is larger than the stage, so a taller screen simply sees more table */
#stage.done{cursor:default}
.cam{position:absolute;inset:0;transform-origin:var(--camo)}
.scene{position:absolute;left:0;top:0;transform-origin:0 0}
.scene.top{z-index:5;pointer-events:none}
.scene img{position:absolute;left:0;top:0;display:block;max-width:none}
.scene img.lidsh{opacity:0}
.scene img.bare,.scene img.lsh0{opacity:0}
.veil{position:absolute;inset:-500px;background:#1c1510;opacity:0;z-index:6;pointer-events:none}
/* ---------- the pizza box's lid: it turns about its lower edge (the hinge) and lands on the table below the base ---------- */
.lidbox{position:absolute;perspective-origin:50% 100%}
.lid{position:absolute;inset:0;transform-origin:50% 100%;transform-style:preserve-3d}
.scene .lid img{width:100%;height:100%;-webkit-backface-visibility:hidden;backface-visibility:hidden}
.scene img.lcast{left:-9%%;top:-9%%;width:118%%;height:118%%;transform-origin:50%% 92.4%%;opacity:0}
.scene .lid img.lin{transform:rotateX(180deg)}
#stage:not(.arrive):not(.still) .envroot{visibility:hidden}
/* ---------- envelope (312 x 430 units), three sheets of the same place: inside back -> invitation -> FRONT POCKET, flap, tape ---------- */
.envroot{position:absolute;width:312px;height:430px;transform-origin:50% 50%;pointer-events:none}
.envroot.rb{z-index:2}.envroot.rc{z-index:3}.envroot.rf{z-index:4}
.slide{position:absolute;inset:0;transform-origin:50% 50%}
.eg{position:absolute;inset:0}
.tl{transform-origin:50% 50%;transform:perspective(1100px) rotateX(var(--tilt))}
.eg img.full{position:absolute;left:0;top:0;width:312px;height:430px;display:block}
.eshadow{position:absolute;left:-34px;top:-34px;width:380px;height:498px;display:block}
.flapBbox{position:absolute;left:-12px;top:-%(FB)dpx;width:336px;height:%(FB)dpx;perspective:1100px;perspective-origin:50%% 100%%}
.flapin{position:absolute;left:0;top:0;width:336px;height:%(FB)dpx;transform-origin:50%% 100%%;transform:rotateX(-90deg);opacity:0}
.flapFbox{position:absolute;left:0;top:0;width:312px;height:430px;perspective:1100px;perspective-origin:50%% 0}
.flapF{transform-origin:50%% 0}
.cardrig{position:absolute;left:156px;top:424px;width:0;height:0}
.card{position:absolute;left:-240px;bottom:0;width:480px;height:672px;transform-origin:50%% 100%%;transform:scale(var(--c0))}
.card::before{content:"";position:absolute;inset:0;box-shadow:0 22px 50px rgba(20,12,6,.6),0 3px 9px rgba(20,12,6,.42);opacity:0}
.gloss{position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.10) 0%%,rgba(255,255,255,.02) 38%%,rgba(255,255,255,0) 60%%);pointer-events:none}
.hat{position:absolute;left:-58px;top:-76px;width:178px;display:block;opacity:0;transform-origin:42%% 78%%;pointer-events:none}
.stk{position:absolute;display:block;opacity:0;pointer-events:none}
#stage .itxt{opacity:0}
.hint{position:absolute;z-index:5;text-align:center;font-family:'Covered By Your Grace','Comic Sans MS',cursive;font-weight:400;line-height:1;opacity:0;transition:opacity .4s;pointer-events:none}
.hint span{display:inline-block;background:#1F5B46;color:#FFF8EA;border-radius:999px;padding:.36em .9em .3em;letter-spacing:.03em;box-shadow:0 5px 14px rgba(40,22,8,.32)}
.landed .hint{opacity:1;animation:hintpulse 2.2s ease-in-out infinite}
.open .hint,.wait .hint{opacity:0;animation:none}
#stage.wait{cursor:progress}
/* ---------- 1. ARRIVAL: the box is delivered: it slides onto the table (0.12 s .. 1.0 s), then its lid flips open and lands (.. 2.4 s), the envelope hops as it lands ---------- */
.arrive .lidbox{animation:boxin .9s linear .12s both}
.arrive .lsh0{animation:boxsh 2.4s linear both}
.arrive .bare{animation:barefade 2.4s linear both}
.arrive .envroot{animation:envshow 2.4s linear both}
.arrive .lid{animation:lidopen 2.1s linear .3s both}
.arrive .lcast{animation:lidcast 2.1s linear .3s both}
.arrive .cam{animation:camarrive 2.4s linear both}
.arrive .lidsh{animation:lidshadow 2.1s linear .3s both}
.arrive .slide{animation:hop .46s ease-out 1.96s both}
.still .lid{transform:rotateX(-180deg)}
.still .lidsh{opacity:1}
@keyframes lidopen{0%{transform:rotateX(0deg)}36%{transform:rotateX(0deg);animation-timing-function:cubic-bezier(.2,.7,.4,1)}54%{transform:rotateX(-112deg);animation-timing-function:cubic-bezier(.5,0,.9,.6)}79%{transform:rotateX(-180deg);animation-timing-function:ease-out}86%{transform:rotateX(-173.5deg);animation-timing-function:ease-in}93%{transform:rotateX(-180deg)}100%{transform:rotateX(-180deg)}}
@keyframes boxin{0%{transform:translate(0px,var(--by0)) rotate(-4deg);animation-timing-function:cubic-bezier(.15,.75,.3,1)}74%{transform:translate(0px,-12px) rotate(.9deg);animation-timing-function:cubic-bezier(.4,0,.5,1)}100%{transform:translate(0px,0px) rotate(0deg)}}
@keyframes boxsh{0%{opacity:.62}41%{opacity:.62}47%{opacity:0}100%{opacity:0}}
@keyframes barefade{0%{opacity:1}41%{opacity:1}46%{opacity:0}100%{opacity:0}}
@keyframes envshow{0%{opacity:0}41%{opacity:0}42%{opacity:1}100%{opacity:1}}
@keyframes lidcast{0%%{transform:translate(0px,0px) rotateX(0deg);opacity:0}36%%{transform:translate(0px,0px) rotateX(0deg);opacity:0;animation-timing-function:cubic-bezier(.2,.7,.4,1)}54%%{transform:translate(14px,10px) rotateX(-96deg);opacity:.5;animation-timing-function:cubic-bezier(.5,0,.9,.6)}79%%{transform:translate(4px,4px) rotateX(-180deg);opacity:.55}84%%{transform:translate(0px,0px) rotateX(-180deg);opacity:0}100%%{transform:translate(0px,0px) rotateX(-180deg);opacity:0}}
@keyframes camarrive{0%%{transform:translate(0px,var(--cy0)) scale(var(--cs0))}30%%{transform:translate(0px,var(--cy0)) scale(var(--cs0));animation-timing-function:cubic-bezier(.45,0,.3,1)}88%%{transform:translate(0px,0px) scale(1)}100%%{transform:translate(0px,0px) scale(1)}}
@keyframes lidshadow{0%%{opacity:0}73%%{opacity:0}79%%{opacity:1}86%%{opacity:.82}93%%{opacity:1}100%%{opacity:1}}
@keyframes hop{0%%{transform:translate(0px,0px) rotate(0deg)}32%%{transform:translate(-2px,-6px) rotate(-1.6deg)}100%%{transform:translate(0px,0px) rotate(0deg)}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@keyframes fadeout{from{opacity:1}to{opacity:0}}
@keyframes hintpulse{0%%,100%%{opacity:.62}50%%{opacity:1}}
/* ---------- 2. TAPE (tap): the three strips are peeled off, the flap opens; 3. the invitation slides out of the pocket
              and comes to the lens; 4. hat, tape and stickers land on it (5.6 s from the tap) ---------- */
.open .cam{animation:camstrike 3.1s linear both}
.open .tp2{animation:peelL .5s cubic-bezier(.5,0,.6,1) .12s both}
.open .tp5{animation:peelR .5s cubic-bezier(.5,0,.6,1) .3s both}
.open .tp4{animation:peelL .5s cubic-bezier(.5,0,.6,1) .48s both}
.open .tp3{animation:peelR .5s cubic-bezier(.5,0,.6,1) .64s both}
.open .tp1{animation:peelM .54s cubic-bezier(.5,0,.6,1) .8s both}
.open .flapsh{animation:fadeout .3s ease-in 1.3s both}
.open .flapF{animation:flapA .4s cubic-bezier(.5,0,.9,.5) 1.3s both}
.open .flapin{animation:flapB .45s cubic-bezier(.1,.5,.4,1) 1.7s both}
.open .cardrig{animation:cardout 1.1s cubic-bezier(.45,0,.3,1) 2s both,cardfin 1.05s cubic-bezier(.45,0,.2,1) 3.1s forwards}
.open .envroot.rc{animation:rcup .01s linear 3.1s both}
.open .cardbox{animation:cardflat 1.05s cubic-bezier(.45,0,.2,1) 3.1s both}
.open .envroot.rb,.open .envroot.rf{animation:fadeout .8s ease 3.25s both}      /* the envelope has done its job: it goes while the table falls into shade */
.open .card{animation:cardgrow 1.05s cubic-bezier(.45,0,.2,1) 3.1s both}
.open .card::before{animation:fadein 1.05s ease 3.1s both}
.open .veil{animation:veilin 1.05s ease-in-out 3.1s both}
.open .itxt{animation:fadein .8s ease 4.1s both}
.open .hat{animation:hatdrop .8s linear 3.95s both,hatsway 3.4s ease-in-out 4.8s infinite}
.open .stk{animation:slap .5s linear var(--dl) both}
@keyframes camstrike{0%%{transform:scale(1);animation-timing-function:cubic-bezier(.4,0,.2,1)}22.6%%{transform:scale(1.42)}42%%{transform:scale(1.42);animation-timing-function:cubic-bezier(.42,0,.58,1)}100%%{transform:scale(1)}}
@keyframes peelL{0%%{transform:translate(0px,0px) rotate(0deg) scale(1);opacity:1}38%%{transform:translate(0px,-3px) rotate(-16deg) scale(1.05);opacity:1}100%%{transform:translate(-64px,-92px) rotate(-74deg) scale(.92);opacity:0}}
@keyframes peelR{0%%{transform:translate(0px,0px) rotate(0deg) scale(1);opacity:1}38%%{transform:translate(0px,-3px) rotate(15deg) scale(1.05);opacity:1}100%%{transform:translate(70px,-88px) rotate(70deg) scale(.92);opacity:0}}
@keyframes peelM{0%%{transform:translate(0px,0px) rotate(0deg) scale(1);opacity:1}40%%{transform:translate(0px,-4px) rotate(-11deg) scale(1.04);opacity:1}100%%{transform:translate(-96px,-120px) rotate(-52deg) scale(.94);opacity:0}}
@keyframes flapA{0%%{transform:rotateX(0deg);opacity:1}99%%{opacity:1}100%%{transform:rotateX(90deg);opacity:0}}
@keyframes flapB{0%%{transform:rotateX(-90deg);opacity:1}100%%{transform:rotateX(0deg);opacity:1}}
@keyframes cardout{0%%{transform:translate(0px,0px)}100%%{transform:translate(0px,var(--out))}}
@keyframes cardfin{0%%{transform:translate(0px,var(--out))}100%%{transform:translate(var(--fx),var(--fy))}}
@keyframes cardgrow{0%%{transform:rotate(0deg) scale(var(--c0))}100%%{transform:rotate(var(--unrot)) scale(var(--c1))}}
@keyframes cardflat{0%%{transform:perspective(1100px) rotateX(var(--tilt))}100%%{transform:perspective(1100px) rotateX(0deg)}}
@keyframes rcup{from{z-index:3}to{z-index:7}}
@keyframes veilin{from{opacity:0}to{opacity:.46}}
@keyframes hatdrop{0%%{transform:translate(-22px,-250px) rotate(-30deg) scale(1.16);opacity:0;animation-timing-function:cubic-bezier(.4,0,.72,.82)}14%%{opacity:1}58%%{transform:translate(0px,0px) rotate(4deg) scale(1.03,.94);opacity:1;animation-timing-function:ease-in-out}76%%{transform:translate(0px,-6px) rotate(-3deg) scale(.995,1.02);animation-timing-function:ease-in-out}100%%{transform:translate(0px,0px) rotate(0deg) scale(1);opacity:1}}
@keyframes hatsway{0%%,100%%{transform:rotate(0deg)}30%%{transform:rotate(1.7deg)}72%%{transform:rotate(-1.4deg)}}
@keyframes slap{0%%{transform:rotate(var(--r0)) scale(1.5);opacity:0;animation-timing-function:cubic-bezier(.4,0,.6,1)}30%%{opacity:1}60%%{transform:rotate(var(--r)) scale(.96);opacity:1;animation-timing-function:ease-in-out}100%%{transform:rotate(var(--r)) scale(1);opacity:1}}
/* reduced motion: no arrival, the finale appears at once and stays calm */
.instant *{animation-duration:.001s!important;animation-delay:0s!important;animation-iteration-count:1!important}
.instant .hat{animation:fadein .001s both!important}
@media (prefers-reduced-motion:reduce){.hint{animation:none!important}}
/* inside-only preview mode */
html.inside-view,body.inside-view{background:transparent}
body.inside-view #ivwrap{position:absolute;left:50%%;top:50%%;width:480px;height:672px}
body.inside-view #stage,body.inside-view .backdrop,body.inside-view #controls{display:none}
/* ---------- invitation face: the party details on the empty part of each picture ---------- */
.iface{position:absolute;inset:0;overflow:hidden;background:#F6EEDD}
.iface img.art{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.itxt{position:absolute;left:44px;right:44px;top:146px;height:338px;display:flex;align-items:center;justify-content:center;font-size:10px;will-change:opacity}
.iin{width:100%%;display:flex;flex-direction:column;align-items:center;text-align:center;font-style:normal}
.iin>div{font-style:normal;line-height:1.28;max-width:100%%;overflow-wrap:anywhere}
.iin .title,.iin .place,.iin .note,.iin .gift{text-wrap:balance}
.iin .orn{display:flex;align-items:center;gap:1em}
.iin .orn i,.iin .orn b{display:block}
/* A Poster - any Friendsmas: a two-colour print on cream paper. Caprasimo + Outfit; tomato title with its pink "first pass" showing */
.iface.d-a{background:#F6EEDD}
.iface.d-a .itxt{top:104px;height:414px;left:50px;right:50px}
.iface.d-a .iin{color:#1F5B46;font-family:'Outfit',Arial,sans-serif}
.iface.d-a .kick{font-weight:600;font-size:1.55em;letter-spacing:.24em;text-transform:uppercase}
.iface.d-a .title{font-family:'Caprasimo',Georgia,serif;font-weight:400;font-size:6.3em;line-height:1;margin-top:.2em;color:#E0452E;text-shadow:.035em .04em 0 #EDB83C}
.iface.d-a .host{font-weight:400;font-size:2em;margin-top:.5em}
.iface.d-a .orn{margin:1.25em 0 1.1em}
.iface.d-a .orn i{width:4.4em;height:.26em;border-radius:.2em;background:#1F5B46}
.iface.d-a .orn b{width:1.7em;height:1.7em;background:#EDB83C;clip-path:polygon(50%% 0,61%% 39%%,100%% 50%%,61%% 61%%,50%% 100%%,39%% 61%%,0 50%%,39%% 39%%)}
.iface.d-a .date{font-weight:700;font-size:1.9em;letter-spacing:.15em;text-transform:uppercase}
.iface.d-a .time{margin-top:.3em;font-weight:600;font-size:2.05em;letter-spacing:.03em}
.iface.d-a .place{margin-top:.45em;font-weight:400;font-size:2em}
.iface.d-a .note{margin-top:.55em;font-weight:600;font-size:1.76em;color:#E0452E}
.iface.d-a .gift{margin-top:.35em;font-weight:400;font-size:1.8em}
.iface.d-a .rsvp{margin-top:1.05em;font-weight:700;font-size:1.55em;letter-spacing:.14em;text-transform:uppercase;color:#E0452E}
.iface.d-a .contact{margin-top:.15em;font-weight:600;font-size:1.85em}
/* B Parcel - gift exchange: a present in kraft paper with a big address label. Typewriter (Courier Prime) + a marker (Covered By Your Grace); left aligned like a label */
.iface.d-b{background:#C49E70}
.iface.d-b .itxt{top:150px;height:414px;left:54px;right:84px;justify-content:flex-start}
.iface.d-b .iin{align-items:flex-start;text-align:left;color:#2B2622;font-family:'Courier Prime','Courier New',monospace}
.iface.d-b .kick{font-weight:700;font-size:1.5em;letter-spacing:.1em;text-transform:uppercase;color:#C63C2E}
.iface.d-b .title{font-family:'Covered By Your Grace','Comic Sans MS',cursive;font-weight:400;font-size:7.2em;line-height:.9;margin-top:.1em;color:#2B2622}
.iface.d-b .host{font-weight:400;font-size:1.8em;margin-top:.25em}
.iface.d-b .orn{margin:1em 0 .95em;width:100%%}
.iface.d-b .orn i{width:100%%;height:.16em;background:#C63C2E}
.iface.d-b .orn b,.iface.d-b .orn i:last-child{display:none}
.iface.d-b .date{font-weight:700;font-size:1.8em;letter-spacing:.04em;text-transform:uppercase}
.iface.d-b .time{margin-top:.2em;font-weight:400;font-size:1.7em}
.iface.d-b .place{margin-top:.35em;font-weight:400;font-size:1.64em}
.iface.d-b .note{margin-top:.55em;font-weight:400;font-size:1.64em}
.iface.d-b .gift{margin-top:.3em;font-weight:700;font-size:1.65em;color:#C63C2E}
.iface.d-b .rsvp{max-width:64%%;margin-top:.95em;font-weight:700;font-size:1.5em;letter-spacing:.05em;text-transform:uppercase;color:#C63C2E}
.iface.d-b .contact{margin-top:.1em;font-weight:400;font-size:1.7em;max-width:64%%}
/* C Ugly Sweater - a knitted sweater with a sewn-on patch. Pixelify Sans (stitched, like the knit) + Fredoka (round, soft) */
.iface.d-c{background:#B3261E}
.iface.d-c .itxt{top:197px;height:322px;left:64px;right:72px}
.iface.d-c .iin{color:#1E4D3A;font-family:'Fredoka',Arial,sans-serif}
.iface.d-c .kick{font-weight:600;font-size:1.4em;letter-spacing:.2em;text-transform:uppercase}
.iface.d-c .title{font-family:'Pixelify Sans','Courier New',monospace;font-weight:700;font-size:5.7em;line-height:1;margin-top:.16em;color:#C62B22}
.iface.d-c .host{font-weight:500;font-size:1.8em;margin-top:.4em}
.iface.d-c .orn{margin:.9em 0 .8em;gap:.8em}
.iface.d-c .orn i{width:3.8em;height:.3em;background:#1E7A4D}
.iface.d-c .orn b{width:1.5em;height:1.5em;background:#C62B22;clip-path:polygon(50%% 0,100%% 100%%,0 100%%)}
.iface.d-c .date{font-weight:600;font-size:1.75em;letter-spacing:.12em;text-transform:uppercase}
.iface.d-c .time{margin-top:.25em;font-weight:500;font-size:1.85em}
.iface.d-c .place{margin-top:.4em;font-weight:400;font-size:1.85em}
.iface.d-c .note{margin-top:.45em;font-weight:600;font-size:1.62em}
.iface.d-c .gift{margin-top:.3em;font-weight:600;font-size:1.65em;color:#C62B22}
.iface.d-c .rsvp{margin-top:.9em;font-weight:600;font-size:1.45em;letter-spacing:.12em;text-transform:uppercase;color:#C62B22}
.iface.d-c .contact{margin-top:.1em;font-weight:500;font-size:1.7em}

/* ---------- guest buttons: reply, calendar, directions ---------- */
#controls{position:fixed;left:0;right:0;bottom:max(14px,env(safe-area-inset-bottom));display:flex;flex-direction:column;align-items:center;gap:8px;z-index:5;opacity:0;transition:opacity .9s;pointer-events:none;padding:0 10px}
#controls.show{opacity:1;pointer-events:auto}
.crows{display:flex;flex-direction:column;align-items:center;gap:8px;max-width:100%%}
#controls.wide .crows{flex-direction:row;flex-wrap:wrap;justify-content:center}
.crow{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
.cbtn{font:600 16.5px/1 'Outfit','Segoe UI',Arial,sans-serif;padding:13px 18px;border-radius:999px;border:1px solid rgba(255,250,240,.4);background:rgba(23,56,45,.86);color:#FFF8EA;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);text-decoration:none;cursor:pointer;white-space:nowrap;text-align:center}
.cbtn.yes{background:#E0452E;color:#fff;border-color:#E0452E}
.cbtn.ghost{background:rgba(23,56,45,.6)}
.choice{background:rgba(23,56,45,.94);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.25);border-radius:18px;padding:12px;max-width:560px;display:flex;flex-direction:column;gap:10px;align-items:center}
.choice[hidden]{display:none}
.chtitle{font:500 17px/1.35 'Outfit','Segoe UI',Arial,sans-serif;color:#FFF8EA;text-align:center;padding:0 6px}
.choice .cbtn{background:#FFF8EA;color:#17382D;border-color:#FFF8EA}
.choice .cbtn.ghost{background:transparent;color:#FFF8EA;border-color:rgba(255,255,255,.45)}
@media (max-width:420px){.cbtn{font-size:16px;padding:12px 15px}}
/* the four answers in two equal columns; "watch again" and "send one like this" are quiet */
#controls:not(.wide) .crow{display:grid;grid-template-columns:1fr 1fr;width:336px;max-width:100%%}
#controls:not(.wide) .crow:last-child{display:flex;width:auto}
#controls:not(.wide) .crow>.cbtn:only-child{grid-column:1/-1}
.cbtn.again,.cbtn.shop{background:transparent;border-color:transparent;-webkit-backdrop-filter:none;backdrop-filter:none;font-weight:500;font-size:15px;padding:8px 12px;color:#F3E9D6;text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(243,233,214,.5);text-shadow:0 1px 4px rgba(20,12,6,.7)}
.cbtn.again{text-decoration:none}

'''.replace('%%', '%').replace('%(FB)d', str(F + 16))
css += pv.replace('background:#7A1F2B', 'background:#E0452E')
for bad in ('Cinzel', 'Cormorant', 'Fraunces', 'Josefin', 'Limelight'):
    assert bad not in css, bad
open(DST + 'invite.css', 'w').write(css); print('invite.css', len(css))

# ------------------------------------------------------------------ pictures and the licence text of the fonts
for f in sorted(os.listdir(BUILD + '/assets')):
    shutil.copy(BUILD + '/assets/' + f, DST + 'assets/' + f)
shutil.copy(BASE + 'fonts/OFL.txt', DST + 'fonts/OFL.txt')

# ------------------------------------------------------------------ pages
def page(name, reps, dst_name):
    s = open(BASE + name).read()
    for o, n, cnt in reps:
        assert s.count(o) == cnt, (name, s.count(o), o[:80])
        s = s.replace(o, n)
    open(DST + dst_name, 'w').write(s); return s
URL = 'https://wishberrystudiogifts.github.io/product/friendsmas-invitation-1-2026-11-29/'
idx = page('index.html', [
    ('You\'re invited to a New Year\'s Eve party. Tap to open your invitation.', 'You\'re invited to Friendsmas. Tap to open your invitation.', 1),
    ('<meta property="og:title" content="You\'re invited! \U0001F942">', '<meta property="og:title" content="You\'re invited! \U0001F384">', 1),
    ('Tap to open your invitation ✨', 'Special delivery — tap to open your invitation \U0001F355', 1),
    ('https://wishberrystudiogifts.github.io/product/new-years-eve-invitation-1-2026-11-27/', URL, 2),
    ('<meta name="theme-color" content="#09080a">', '<meta name="theme-color" content="#2b221a">', 1),
    ('invite.css?v=20261127n', 'invite.css?v=' + VER, 1), ('/shared/config.js?v=20261127n', '/shared/config.js?v=' + VER, 1), ('invite.js?v=20261127n', 'invite.js?v=' + VER, 1),
    ("ProductLink.recipientPage({ product: 'new-years-eve-1' });", "ProductLink.recipientPage({ product: '%s' });" % KEY, 1),
    ("occasion: 'new-years-eve-1',", "occasion: '%s'," % KEY, 1),
], 'index.html')
chips_t = ''.join('\n          <button class="chip" type="button" data-for="t">%s</button>' % t for t in ['Friendsmas', 'Friendsmas Party', 'White Elephant Party', 'Ugly Sweater Party', 'Favorite Things Party', 'Holiday Hangout'])
chips_n = ''.join('\n          <button class="chip" type="button" data-for="n">%s</button>' % t for t in ['Like Christmas, but nobody asks about your job.', 'Dress code: whatever&rsquo;s clean.', 'Ugly sweaters strongly encouraged.', 'The family you picked. The snacks you didn&rsquo;t.', 'Come hungry. Leave with leftovers.'])
chips_g = ''.join('\n          <button class="chip" type="button" data-for="g">%s</button>' % t for t in ['White elephant &mdash; $20 limit', 'Secret Santa &mdash; $20 limit', 'Bring a gift. Leave with a worse one.', 'Potluck &mdash; bring a dish to share', 'Bring your favorite thing &mdash; $15 limit'])
per = page('personalize-t8nz.html', [
    ("<title>Make your New Year's Eve party invitation</title>", '<title>Make your Friendsmas invitation</title>', 1),
    ('<div class="top">New Year\'s Eve Party Invitation</div>', '<div class="top">Friendsmas Invitation</div>', 1),
    ("ProductLink.entry({ product: 'new-years-eve-1' });", "ProductLink.entry({ product: '%s' });" % KEY, 1),
    ('/shared/config.js?v=20261127n', '/shared/config.js?v=' + VER, 1), ('invite.js?v=20261127n', 'invite.js?v=' + VER, 1), ('/video/videomaker.js?v=20261127n', '/video/videomaker.js?v=' + VER, 1),
    ('<button class="dz" type="button" role="radio" aria-checked="false" data-v="a"><img src="assets/thumb-a.jpg" alt="Midnight Silver design" width="300" height="420">Midnight Silver</button>', '<button class="dz" type="button" role="radio" aria-checked="true" data-v="a"><img src="assets/thumb-a.jpg" alt="Poster design" width="300" height="420">Poster</button>', 1),
    ('<button class="dz" type="button" role="radio" aria-checked="true" data-v="b"><img src="assets/thumb-b.jpg" alt="Gold Countdown design" width="300" height="420">Gold Countdown</button>', '<button class="dz" type="button" role="radio" aria-checked="false" data-v="b"><img src="assets/thumb-b.jpg" alt="Parcel design" width="300" height="420">Parcel</button>', 1),
    ('<img src="assets/thumb-c.jpg" alt="Ivory Confetti design" width="300" height="420">Ivory Confetti</button>', '<img src="assets/thumb-c.jpg" alt="Ugly Sweater design" width="300" height="420">Ugly Sweater</button>', 1),
    ('<p class="help">All three designs are included &mdash; switch any time.</p>', '<p class="help">All three designs are included &mdash; switch any time. Poster fits any Friendsmas, Parcel a gift exchange, Ugly Sweater a sweater party.</p>', 1),
    ('<input id="t" maxlength="40" placeholder="New Year\'s Eve Party" autocomplete="off">', '<input id="t" maxlength="40" placeholder="Friendsmas" autocomplete="off">', 1),
    ('''
          <button class="chip" type="button" data-for="t">New Year's Eve Party</button>
          <button class="chip" type="button" data-for="t">New Year's Party</button>
          <button class="chip" type="button" data-for="t">Countdown Party</button>
          <button class="chip" type="button" data-for="t">New Year's Eve Dinner</button>
          <button class="chip" type="button" data-for="t">Midnight Celebration</button>''', chips_t, 1),
    ('placeholder="For example: The Millers"', 'placeholder="For example: Anna &amp; Jake"', 1),
    ('<details><summary>Change the first line (&ldquo;You&rsquo;re invited to our&rdquo;)</summary>', '<details><summary>Change the first line (&ldquo;You&rsquo;re invited to&rdquo;)</summary>', 1),
    ('<input id="k" maxlength="40" placeholder="You&rsquo;re invited to our" autocomplete="off">', '<input id="k" maxlength="40" placeholder="You&rsquo;re invited to" autocomplete="off">', 1),
    ('''<button class="chip" type="button" data-for="k">You&rsquo;re invited to our</button>
            <button class="chip" type="button" data-for="k">Please join us for a</button>
            <button class="chip" type="button" data-for="k">Join us for our</button>''', '''<button class="chip" type="button" data-for="k">You&rsquo;re invited to</button>
            <button class="chip" type="button" data-for="k">Clear your calendar for</button>
            <button class="chip" type="button" data-for="k">Get yourself to</button>
            <button class="chip" type="button" data-for="k">Come hungry to</button>''', 1),
    ('placeholder="For example: 18 Harbor View Drive, Springfield"', 'placeholder="For example: 24 Holly Lane, Apt 3B, Springfield"', 1),
    ('<input id="n" maxlength="80" placeholder="For example: Dress to sparkle!" autocomplete="off">', '''<input id="n" maxlength="80" placeholder="For example: Dress code: whatever&rsquo;s clean." autocomplete="off">
        <div class="chips">%s
        </div>
        <label for="g">Gift exchange or what to bring <span class="opt">(optional)</span></label>
        <input id="g" maxlength="60" placeholder="For example: White elephant &mdash; $20 limit" autocomplete="off">
        <div class="chips">%s
        </div>''' % (chips_n, chips_g), 1),
    ('Guests tap &ldquo;I&rsquo;ll be there&rdquo; and a ready reply', 'Guests tap &ldquo;I&rsquo;m in!&rdquo; and a ready reply', 1),
    ('download="new-years-eve-video-invitation.mp4"', 'download="friendsmas-video-invitation.mp4"', 1),
    ("KEY = 'inviteDraft-new-years-eve-1';", "KEY = 'inviteDraft-%s';" % KEY, 1),
    ("var F = ['k', 't', 'h', 'd', 'tm', 'p', 'n', 'r', 'c', 'rd'];", "var F = ['k', 't', 'h', 'd', 'tm', 'p', 'n', 'g', 'r', 'c', 'rd'];", 1),
    ("var SHARE_TEXT = 'You’re invited! \U0001F942 Tap to open your invitation:';", "var SHARE_TEXT = 'You’re invited! \U0001F384 Tap to open your invitation:';", 1),
    ("  if (!$('d').value) $('d').value = new Date().getFullYear() + '-12-31'; // New Year's Eve: the date is almost always December 31\n", '', 1),
    ("var VT = 'new-years-eve-1', VFILE = 'new-years-eve-video-invitation.mp4'", "var VT = '%s', VFILE = 'friendsmas-video-invitation.mp4'" % KEY, 1),
], 'personalize-%s.html' % SFX)
# the buyer page's own colours: deep green and tomato instead of navy and gold
p = DST + 'personalize-%s.html' % SFX; s = open(p).read()
for o, n in (('#16213F', '#1F5B46'), ('#8B6A24', '#E0452E'), ('#6E531B', '#C23A26'), ('#EEF1F7', '#EAF6F0'), ('#CFD6E4', '#BFE3D2'), ('#F4F6FA', '#F1F8F4'), ('#B8893B', '#E0452E'), ('rgba(122,31,43,.28)', 'rgba(160,50,30,.26)')):
    assert o in s, o; s = s.replace(o, n)
open(p, 'w').write(s)
left = [m for m in re.findall(r"[^\n]*(?:New Year|new-years|Midnight|sparkle|Countdown)[^\n]*", s + idx + out + css)]
print('still mentions the base:', left[:8])
