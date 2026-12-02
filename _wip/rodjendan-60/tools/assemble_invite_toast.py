#!/usr/bin/env python3
# 60th "Zdravica": builds the product's invite.js from the New Year's Eve invitation's file (shared parts: codec,
# calendar, replies, print view, boot) + this product's own blocks (face, geometry, scene, states).
# usage: assemble_invite_toast.py SITE_ROOT PRODUCT_FOLDER      env: AGE (60), WORD (Sixty)
import sys, os, re
SITE, PROD = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '60'); WORD = os.environ.get('WORD', 'Sixty')
src = open(os.path.join(SITE, 'product/new-years-eve-invitation-1-2026-11-27/invite.js'), encoding='utf-8').read()
def cut(a, b):
    i = src.index(a); j = src.index(b, i); return src[i:j]
def between(a, b, new):
    global src
    i = src.index(a); j = src.index(b, i); src = src[:i] + new + src[j:]

HEAD = '''/* %(AGE)sth birthday invitation "The Toast" — guest view + shared codec (2 Dec 2026). First of the birthday SERIES:
   the landscape envelope, the wax seal pressed in front of the guest and the card that turns upright are the series'
   signature; the scene, palette, paper, wax, face, fonts and the finale belong to this number only.
   ONE story — a dinner table after dusk:
     1. ARRIVAL  — a place setting by candlelight (grey linen, a burgundy napkin on a gold-rimmed plate, red wine,
                   roses, rosemary). An ivory envelope is dropped onto the napkin: its shadow gathers under it as it
                   lands. A drop of burgundy wax falls on the point of the flap, a brass stamp comes down, presses and
                   lifts: the number stays in the wax, over two sprigs of rosemary.
     2. OPENING  — tap: the flap lifts with its seal (burgundy liner marbled with gold), the invitation slides out of
                   the pocket lying on its side, rises from the table and turns upright.
     3. THE TOAST— behind it two glasses of red wine come up and touch; the candle light runs over the gold number.
     4. THE CARD — it steps forward and the details write in.
   Details arrive inside the link (#m=...), are decoded in the browser and only ever inserted with textContent, so a
   crafted link cannot inject markup. Animation = CSS (transform / opacity only; one z-index step when the invitation
   leaves the envelope). This file builds the scene and switches the states. */
(function () {
  'use strict';
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  var AGE = '%(AGE)s', WORD = '%(WORD)s';
  var LIMITS = { k: 46, s: 26, t: 22, y: 4, h: 40, d: 10, tm: 5, p: 100, sc: 70, dc: 36, n: 64, r: 30, c: 40, rd: 10, ev: 22 };
  var DEF = { k: 'Please join us for a dinner celebrating', s: WORD + ' Years of', t: 'Margaret' };
  var DESIGNS = { a: { name: 'Ivory & Gold', paper: false } };
  var DEF_DESIGN = 'a';
''' % dict(AGE=AGE, WORD=WORD)
between('/* New Year', '  function designOf(v)', HEAD)
src = src.replace("    if (!/^\\d{2}:\\d{2}$/.test(o.tm)) o.tm = '';\n", "    if (!/^\\d{2}:\\d{2}$/.test(o.tm)) o.tm = '';\n    if (!/^\\d{4}$/.test(o.y)) o.y = '';\n    if (!/^[A-Za-z0-9_-]{22}$/.test(o.ev)) o.ev = ''; // guest list id (shared/rsvp.js)\n")
src = src.replace("    if (!x.k) x.k = DEF.k;\n    if (!x.t) x.t = DEF.t;\n", "    if (!x.k) x.k = DEF.k;\n    if (!x.s) x.s = DEF.s;\n    if (!x.t) x.t = DEF.t;\n")
src = src.replace("defaultDesign: DEF_DESIGN,", "defaultDesign: DEF_DESIGN, age: AGE,")

FACE = '''  /* ---------- the invitation face: the number and the wreath are in the picture, the words are laid over it ---------- */
  function buildFace(parent, data, print) {
    var v = designOf(data.v);
    var face = el('div', 'iface d-' + v, null, parent);
    img(A + (print ? 'print-' : 'front-') + v + '.jpg', 'art', null, face);
    // .itxt is the box the details must fit (fitFace and the video maker shrink everything in it together); the first line
    // and the year are its children too, placed absolutely above it (px sizes: they never shrink)
    var txt = el('div', 'itxt', null, face);
    var inner = el('div', 'iin', null, txt);
    var top = el('div', 'itop', null, inner); top.textContent = data.k;
    if (data.y) { var est = el('div', 'iest', null, inner); est.textContent = 'Est. ' + data.y; }
    function line(cls, text) { if (!text) return null; var e = el('div', cls, null, inner); e.textContent = text; return e; }
    line('scr', data.s);
    line('title', data.t);
    var orn = el('div', 'orn', null, inner); el('i', null, null, orn); el('b', null, null, orn); el('i', null, null, orn);
    line('date', fmtDate(data.d));
    line('time', fmtTime(data.tm));
    line('place', data.p);
    line('sched', data.sc);
    line('dress', data.dc);
    line('note', data.n);
    var r = rsvpText(data);
    line('rsvp', r && data.h ? r + '  \\u00b7  Hosted by ' + data.h : (r || (data.h ? 'Hosted by ' + data.h : '')));
    line('contact', data.c);
    return { root: face, txt: txt, inner: inner };
  }
'''
between('  /* ---------- the invitation face with the party details ---------- */', '  function fitFace(f)', FACE)

GEOM = '''  /* ---------- scene and envelope geometry ----------
     Scene numbers are in the picture's own pixels; everything else is in stage units. Two pictures of the same kind
     of table: upright for phones, 4:3 for wide screens. The envelope (430 x 312 units, landscape) lies on the napkin
     with the table's own perspective: tilt = how far the table leans away from the lens. */
  var ENV = { W: 430, H: 312, seal: [215, 168], c0: 400 / 672, out: 300, P: 2400 };
  var SCENES = { tall: { sfx: '', w: 1152, h: 2048 }, wide: { sfx: '-land', w: 1728, h: 1296 } };
  /* env: e = size of the envelope on the table, (cx, cy) = where it lies; drop: where it is let go (offset up the
     screen, its size and turn there); mid: where the invitation stands for the toast; fin: where it settles
     (s = size, cx = centre, bottom = lower edge) - moved up, and made smaller only if it must, so the buttons never
     cover it; glass: width of a glass */
  var LAYOUTS = {
    port: { W: 600, H: 1100, scene: SCENES.tall, sk: 0.5372, sx: -9.4, sy: 0,
      env: { e: 0.874, cx: 293.5, cy: 666, tilt: 45 }, drop: { y: -250, s: 1.42, rot: -7 },
      mid: { s: 0.84, cx: 300, cy: 668 }, fin: { s: 1.2, cx: 300, bottom: 902 }, hintY: 846, hintSize: 19, glass: 200, stamp: 64 },
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.6945, sx: 0, sy: 0,
      env: { e: 1.16, cx: 611, cy: 576, tilt: 50 }, drop: { y: -280, s: 1.4, rot: 6 },
      mid: { s: 0.84, cx: 600, cy: 530 }, fin: { s: 1.02, cx: 600, bottom: 790 }, hintY: 842, hintSize: 17, glass: 210, stamp: 82 }
  };
  var IMAGES = ['env-dropshadow.png', 'env-pocket.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'drop.webp', 'stamp.webp', 'glint.webp'];
  var LATE = ['env-flapin.webp', 'glass.webp', 'foil.webp'];
  var T = { landed: 3000, autoplay: 3100, controls: 5300 };   // ms; all on the 100 ms grid (frame-by-frame video render)

  /* ---------- guest view ---------- */
  var stageEl = document.getElementById('stage');
  var ivwrap = document.getElementById('ivwrap');
  var ctl = document.getElementById('controls');
  var state = { timers: [], L: null, face: null, data: null, fin: null, landed: false, opened: false, pending: false, ready: false, finished: false };

  function pickLayout() { return (window.innerWidth / window.innerHeight) < 0.9 ? LAYOUTS.port : LAYOUTS.land; }

  function scaleStage() {
    var L = state.L; if (!L) return;
    var vw = window.innerWidth, vh = window.innerHeight;
    var s = Math.min(vw / L.W, vh / L.H);
    stageEl.style.width = L.W + 'px'; stageEl.style.height = L.H + 'px';
    stageEl.style.transform = 'translate(-50%,-50%) scale(' + s + ')';
    placeControls(s, vw, vh);
  }

  // Buttons sit under the card. The settled card is moved up - and made smaller only if it must - so the buttons never cover it.
  function placeControls(s, vw, vh) {
    var L = state.L, fin = { s: L.fin.s, cx: L.fin.cx, bottom: L.fin.bottom };
    var offX = (vw - L.W * s) / 2, offY = (vh - L.H * s) / 2;
    if (ctl) {
      var wide = L === LAYOUTS.land;
      ctl.classList.toggle('wide', wide);
      var w = Math.max(0, Math.min(vw - 20, 560));
      var cx = offX + fin.cx * s;
      var left = wide ? Math.max(10, Math.min(vw - 10 - w, cx - w / 2)) : (vw - w) / 2;
      ctl.style.width = w + 'px'; ctl.style.left = left + 'px'; ctl.style.right = 'auto';
      var rows = ctl.querySelector('.crows'), rr = rows ? rows.getBoundingClientRect() : null;
      var top = rr ? rr.top : vh;
      var maxBottom = (top - 12 - offY) / s, minTop = (10 - offY) / s;
      if (rr && rr.height > 0 && fin.bottom > maxBottom) fin.bottom = maxBottom;
      if (fin.bottom - 672 * fin.s < minTop) fin.s = Math.max(0.55, (fin.bottom - minTop) / 672);
    }
    state.fin = fin;
    setCardVars();
  }
  function curFin() { return state.fin || state.L.fin; }
  // where the invitation stands for the toast and where it settles, in the envelope's own units (by then its sheet lies flat to the lens)
  function setCardVars() {
    var L = state.L; if (!L) return;
    var F = curFin(), e = L.env.e, M = L.mid;
    function v(n, x) { stageEl.style.setProperty(n, x); }
    v('--mx', ((M.cx - L.env.cx) / e).toFixed(2) + 'px'); v('--my', ((M.cy - L.env.cy) / e).toFixed(2) + 'px'); v('--cm', (M.s / e).toFixed(5));
    v('--fx', ((F.cx - L.env.cx) / e).toFixed(2) + 'px'); v('--fy', ((F.bottom - 336 * F.s - L.env.cy) / e).toFixed(2) + 'px'); v('--c1', (F.s / e).toFixed(5));
  }

  function build(data) {
    var L = pickLayout(); state.L = L; state.data = data;
    stageEl.innerHTML = ''; stageEl.className = '';
    var S = L.scene, e = L.env.e, port = L === LAYOUTS.port, ta = L.env.tilt * Math.PI / 180;
    function out(u, v) {            // a point of the lying envelope -> stage (the same perspective the style sheet applies)
      var x = u - ENV.W / 2, y = v - ENV.H / 2, k = ENV.P / (ENV.P - y * Math.sin(ta));
      return [L.env.cx + x * k * e, L.env.cy + y * Math.cos(ta) * k * e];
    }
    function px(v) { return v.toFixed(2) + 'px'; }
    function sv(n, x) { stageEl.style.setProperty(n, x); }

    var cam = el('div', 'cam', null, stageEl);
    var sc = el('div', 'scene', 'width:' + S.w + 'px;height:' + S.h + 'px;transform:translate(' + L.sx + 'px,' + L.sy + 'px) scale(' + L.sk + ')', cam);
    img(A + 'bg' + S.sfx + '.jpg', 'bg', 'width:' + S.w + 'px;height:' + S.h + 'px', sc);

    sv('--tilt', L.env.tilt + 'deg'); sv('--persp', ENV.P + 'px'); sv('--c0', ENV.c0.toFixed(5)); sv('--out', '-' + ENV.out + 'px');
    sv('--dy', px(L.drop.y / e)); sv('--ds', L.drop.s); sv('--dr', L.drop.rot + 'deg');
    var sealC = out(ENV.seal[0], ENV.seal[1]);
    sv('--camo', px(sealC[0]) + ' ' + px(sealC[1]));

    // ---- envelope: three sheets of the same place, so the invitation can leave the middle one and come to the lens:
    //      1 shadow on the napkin + inside back + open flap   2 invitation   3 FRONT POCKET, flap with sprigs and seal
    function root(cls) { return el('div', 'envroot ' + cls, 'left:' + (L.env.cx - ENV.W / 2) + 'px;top:' + (L.env.cy - ENV.H / 2) + 'px;transform:scale(' + e + ')', cam); }
    var rb = root('rb');
    var shw = el('div', 'eg tl', null, rb);                          // the shadows stay on the napkin while the envelope falls onto them
    img(A + 'env-dropshadow.png', 'eshadow eair', null, shw);
    img(A + 'env-dropshadow.png', 'eshadow econ', null, shw);
    var envB = el('div', 'eg tl envB', null, el('div', 'slide', null, rb));
    img(A + 'env-back.webp', 'full', null, envB);
    img(A + 'env-flapin.webp', 'flapin', null, el('div', 'flapBbox', null, envB));
    var rc = root('rc');
    var cbox = el('div', 'eg tl cardbox', null, el('div', 'slide', null, rc));
    var rig = el('div', 'cardrig', null, cbox);
    var card = el('div', 'card', null, rig);
    var face = buildFace(card, data, false);
    el('i', null, null, el('div', 'foil', null, face.root));         // candle light running over the gold
    el('div', 'gloss', null, face.root);
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    var label = el('div', 'elabel', null, envF); label.textContent = 'You\\u2019re invited';
    img(A + 'env-flapshadow.png', 'full flapsh', null, envF);
    var flapF = el('div', 'flapF', null, el('div', 'flapFbox', null, envF));
    img(A + 'env-flap.webp', 'full', null, flapF);
    img(A + 'env-sprig.webp', 'full', null, flapF);
    var so = 'transform-origin:' + ENV.seal[0] + 'px ' + ENV.seal[1] + 'px';
    img(A + 'env-wax0.webp', 'full wax0', so, flapF);
    img(A + 'env-seal.webp', 'full seal', null, flapF);
    el('div', 'pshadow', 'left:' + (ENV.seal[0] - 46) + 'px;top:' + (ENV.seal[1] - 40) + 'px', flapF);
    img(A + 'glint.webp', 'glint', 'left:' + (ENV.seal[0] - 60) + 'px;top:' + (ENV.seal[1] - 62) + 'px', flapF);

    // ---- what stands UP from the table (not in the envelope's plane): the falling drop of wax, the stamp
    var dw = L.stamp * 0.30;
    img(A + 'drop.webp', 'drop', 'left:' + (sealC[0] - dw / 2) + 'px;top:' + (sealC[1] - dw * 1.5) + 'px;width:' + dw + 'px;height:' + (dw * 1.6) + 'px', cam);
    var sw = L.stamp, sh = sw * 571 / 240;
    img(A + 'stamp.webp', 'stamp', 'left:' + (sealC[0] - sw / 2) + 'px;top:' + (sealC[1] - sh + sw * 0.22) + 'px;width:' + sw + 'px;height:' + sh + 'px', cam);

    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes up (one flat colour, no gradient)
    // ---- the toast, BEHIND the invitation: the bowls of two glasses above its top edge, the stems hidden by it
    var gw = L.glass, gh = gw * 464 / 300, ctop = L.mid.cy - 336 * L.mid.s, gy = ctop - gh * 0.66;
    [-1, 1].forEach(function (d) {
      var g = el('div', 'gl ' + (d < 0 ? 'l' : 'r'), 'left:' + (L.mid.cx + d * gw * 0.49 - gw / 2) + 'px;top:' + gy + 'px;width:' + gw + 'px;height:' + gh + 'px', cam);
      img(A + 'glass.webp', null, d > 0 ? 'transform:scaleX(-1)' : null, g);
    });
    img(A + 'glint.webp', 'clink', 'left:' + (L.mid.cx - 70) + 'px;top:' + (gy + gh * 0.16 - 70) + 'px', cam);

    var hint = el('div', 'hint', 'top:' + L.hintY + 'px;font-size:' + L.hintSize + 'px;left:' + (L.env.cx - 300) + 'px;right:auto;width:600px', stageEl);
    var coarse = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    hint.textContent = (coarse ? 'Tap' : 'Click') + ' the envelope to open';

    state.face = face; state.card = card;
    scaleStage();
    whenReady(face);
  }

'''
between('  /* ---------- scene and envelope geometry ----------', '  /* ---------- states ---------- */', GEOM)
src = src.replace("function arrive() {   // the envelope slides onto the table; called only when its pictures are decoded", "function arrive() {   // the envelope is dropped onto the napkin and sealed; called only when its pictures are decoded")
src = src.replace("function still() {    // reduced motion: the envelope already lies on the table", "function still() {    // reduced motion: the sealed envelope already lies on the napkin")
between("  var FACE_FONTS = ", "  function preload()", "  var FACE_FONTS = { a: [\"400 30px 'Gloock'\", \"400 30px 'Monsieur La Doulaise'\", \"400 16px 'Forum'\"] };\n")
src = src.replace(".concat([\"500 14px 'Cinzel'\"])", "")
# replies, calendar
src = src.replace("return yes ? who + 'Yes, I\\u2019ll be at the ' + d.t + when + '. Can\\u2019t wait! \\uD83E\\uDD42'\n               : who + 'Thank you for inviting me to the ' + d.t + '. Sorry, I can\\u2019t make it this time. Happy New Year! \\u2728';",
                  "return yes ? who + 'Yes, I\\u2019ll be there' + when + ' to celebrate ' + d.t + '. Can\\u2019t wait! \\uD83E\\uDD42'\n               : who + 'Thank you for the invitation to ' + d.t + '\\u2019s ' + AGE + 'th birthday dinner. Sorry, I can\\u2019t make it \\u2014 raise a glass for me! \\u2728';")
assert "raise a glass" in src
src = src.replace("function eventDetails(d) {\n    var a = [];", "function evTitle(d) { return d.t + '\\u2019s ' + AGE + 'th Birthday'; }\n  function eventDetails(d) {\n    var a = [];\n    if (d.sc) a.push(d.sc);\n    if (d.dc) a.push('Dress code: ' + d.dc);")
src = src.replace("'SUMMARY:' + icsEsc(d.t + (d.h ? ' \\u2014 ' + d.h : ''))]", "'SUMMARY:' + icsEsc(evTitle(d))]")
src = src.replace("encodeURIComponent(d.t + (d.h ? ' \\u2014 ' + d.h : '')) +", "encodeURIComponent(evTitle(d)) +")
src = src.replace("encodeURIComponent('RSVP: ' + d.t)", "encodeURIComponent('RSVP: ' + evTitle(d))")
src = src.replace("download: 'new-years-eve-party.ics'", "download: 'birthday-dinner.ics'")
src = src.replace("showChoice('Add the party to your calendar:', items);", "showChoice('Add the dinner to your calendar:', items);")
# the guest list (shared/rsvp.js, 2 Dec 2026): taken from the LAB invitation, wording for a birthday dinner
lab = open(os.path.join(SITE, 'product/lab-party-1-2026-11-24/invite.js'), encoding='utf-8').read()
i = lab.index('  /* Guest list (shared/rsvp.js'); j = lab.index('  function calendar()', i); guest = lab[i:j]
guest = guest.replace("wishLabel: 'A note for ' + (d.r || 'the host') + ' (optional)'", "wishLabel: 'A birthday wish for ' + d.t + ' (optional)'")
guest = guest.replace("encodeURIComponent('RSVP: ' + d.t)", "encodeURIComponent('RSVP: ' + evTitle(d))")
assert 'birthday wish' in guest
i = src.index('  function rsvp(yes) {'); j = src.index('  function calendar()', i); src = src[:i] + guest + src[j:]
src = src.replace("    if (kind) {\n      var r1 = el('div', 'crow', null, rows);", "    if (kind || (d.ev && window.WBRsvp)) {\n      var r1 = el('div', 'crow', null, rows);")
assert 'd.ev && window.WBRsvp)) {' in src
for bad in ('New Year', 'Cinzel', 'DISC', 'sparkl', 'fw-', 'Midnight'):
    assert bad not in src, bad
os.makedirs(os.path.join(SITE, PROD), exist_ok=True)
open(os.path.join(SITE, PROD, 'invite.js'), 'w', encoding='utf-8').write(src)
print('invite.js', len(src))
