/* Friendsmas invitation "Delivered" - guest view + shared codec (29 Nov 2026).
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
   switches the states. */
(function () {
  'use strict';
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  var LIMITS = { k: 40, t: 40, h: 50, d: 10, tm: 5, p: 120, n: 80, g: 60, r: 40, c: 60, rd: 10 };   // g: gift exchange / what to bring
  var DEF = { k: 'You\u2019re invited to', t: 'Friendsmas' };
  // three faces for three kinds of party (any Friendsmas / gift exchange / ugly sweater); the buyer picks one, the choice travels in the link as v
  var DESIGNS = { a: { name: 'Poster', paper: false }, b: { name: 'Parcel', paper: false }, c: { name: 'Ugly Sweater', paper: false } };
  var DEF_DESIGN = 'a';
  function designOf(v) { return Object.prototype.hasOwnProperty.call(DESIGNS, v) ? v : DEF_DESIGN; }
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  /* ---------- codec (shared with the editor) ---------- */
  function encode(obj) {
    var bytes = new TextEncoder().encode(JSON.stringify(obj));
    var bin = '';
    for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function decode(str) {
    var s = String(str).replace(/-/g, '+').replace(/_/g, '/');
    while (s.length % 4) s += '=';
    var bin = atob(s), bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return JSON.parse(new TextDecoder().decode(bytes));
  }
  function clean(d) {
    d = d && typeof d === 'object' ? d : {};
    var o = {};
    Object.keys(LIMITS).forEach(function (k) { o[k] = typeof d[k] === 'string' ? d[k].slice(0, LIMITS[k]).trim() : ''; });
    if (!/^\d{4}-\d{2}-\d{2}$/.test(o.d)) o.d = '';
    if (!/^\d{4}-\d{2}-\d{2}$/.test(o.rd)) o.rd = '';
    if (!/^\d{2}:\d{2}$/.test(o.tm)) o.tm = '';
    o.h = o.h.replace(/^hosted\s+by\s+/i, '');
    o.v = typeof d.v === 'string' && Object.prototype.hasOwnProperty.call(DESIGNS, d.v) ? d.v : '';
    return o;
  }
  function full(d) { // what the invitation shows: defaults for the two heading lines
    var x = {}; Object.keys(d).forEach(function (k) { x[k] = d[k]; });
    if (!x.k) x.k = DEF.k;
    if (!x.t) x.t = DEF.t;
    x.v = designOf(x.v);
    return x;
  }
  function readHash() {
    var p = new URLSearchParams(location.hash.replace(/^#/, ''));
    var data = {};
    if (p.get('m')) { try { data = decode(p.get('m')); } catch (e) { data = {}; } }
    return { data: full(clean(data)), view: p.get('view') || '', size: p.get('size') || '', autoplay: p.get('autoplay') === '1' };
  }

  /* ---------- formatting ---------- */
  function dp(iso) { var a = iso.split('-').map(Number); return { y: a[0], m: a[1], d: a[2], wd: new Date(Date.UTC(a[0], a[1] - 1, a[2])).getUTCDay() }; }
  function fmtDate(iso) { if (!iso) return ''; var p = dp(iso); return DAYS[p.wd] + ', ' + MONTHS[p.m - 1] + ' ' + p.d; }
  function fmtShort(iso) { if (!iso) return ''; var p = dp(iso); return MONTHS[p.m - 1] + ' ' + p.d; }
  function fmtTime(hm) { if (!hm) return ''; var a = hm.split(':').map(Number); return ((a[0] % 12) || 12) + ':' + (a[1] < 10 ? '0' : '') + a[1] + ' ' + (a[0] < 12 ? 'AM' : 'PM'); }
  function rsvpText(d) {
    if (!d.r && !d.rd && !d.c) return '';
    var s = 'RSVP';
    if (d.r) s += ' to ' + d.r;
    if (d.rd) s += ' by ' + fmtShort(d.rd);
    return s;
  }
  window.InviteCodec = { encode: encode, decode: decode, clean: clean, full: full, limits: LIMITS, defaults: DEF, designs: DESIGNS, defaultDesign: DEF_DESIGN, fmtDate: fmtDate, fmtTime: fmtTime, fmtShort: fmtShort, rsvpText: rsvpText };
  window.CardCodec = window.InviteCodec;

  /* ---------- tiny DOM helper ---------- */
  function el(tag, cls, style, parent) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (style) e.setAttribute('style', style);
    if (parent) parent.appendChild(e);
    return e;
  }
  function img(src, cls, style, parent) { var i = el('img', cls, style, parent); i.alt = ''; i.decoding = 'sync'; i.src = src; return i; }
  var SVGNS = 'http://www.w3.org/2000/svg';
  function svg(markup, w, h, parent, style) {
    var s = document.createElementNS(SVGNS, 'svg');
    s.setAttribute('width', w); s.setAttribute('height', h); s.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    s.setAttribute('fill', 'none'); s.setAttribute('aria-hidden', 'true');
    if (style) s.setAttribute('style', style);
    s.innerHTML = markup; // static, trusted markup only
    parent.appendChild(s);
    return s;
  }
  var STAR = '<path d="M28 4l6 15 15 6-15 6-6 15-6-15-15-6 15-6z" fill="#CBA84C"/><path d="M28 10l4.5 11.5L44 26l-11.5 4.5L28 42l-4.5-11.5L12 26l11.5-4.5z" fill="#E8D08A" opacity="0.65"/>';
  var DOTS = '<g fill="#C9B88A"><circle cx="4" cy="4" r="3"/><circle cx="22" cy="4" r="3"/><circle cx="40" cy="4" r="3"/></g>';


  /* ---------- the invitation face with the party details ---------- */
  function buildFace(parent, data, print) {
    var v = designOf(data.v);
    var face = el('div', 'iface d-' + v, null, parent);
    img(A + (print ? 'print-' : 'front-') + v + '.jpg', 'art', null, face);
    if (!print && DESIGNS[v].paper) img(A + 'paper.jpg', 'paper', 'opacity:.16', face);
    var txt = el('div', 'itxt', null, face);
    var inner = el('div', 'iin', null, txt);
    function line(cls, text) { if (!text) return null; var e = el('div', cls, null, inner); e.textContent = text; return e; }
    line('kick', data.k);
    line('title', data.t);
    if (data.h) line('host', 'hosted by ' + data.h);
    var orn = el('div', 'orn', null, inner); el('i', null, null, orn); el('b', null, null, orn); el('i', null, null, orn);
    line('date', fmtDate(data.d));
    line('time', fmtTime(data.tm));
    line('place', data.p);
    line('note', data.n);
    line('gift', data.g);       // plain text on purpose: the personal video draws text lines only
    line('rsvp', rsvpText(data));
    line('contact', data.c);
    return { root: face, txt: txt, inner: inner };
  }
  function fitFace(f) { // shrink everything together until the details fit the empty paper
    var size = 10, guard = 0;
    f.txt.style.fontSize = size + 'px';
    while (f.inner.scrollHeight > f.txt.clientHeight + 1 && size > 6.5 && guard++ < 60) { size -= 0.25; f.txt.style.fontSize = size + 'px'; }
  }
  function whenReady(f, cb) {
    var im = f.root.querySelector('img.art');
    var go = function () { fitFace(f); if (cb) cb(); };
    var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    var pic = im && !im.complete ? new Promise(function (res) { im.onload = im.onerror = res; }) : Promise.resolve();
    fitFace(f);
    Promise.all([fonts, pic]).then(go, go);
  }

  /* ---------- scene, box and envelope geometry ----------
     Scene numbers are in the picture's own pixels (project/tools/build-scene-delivered.py -> scene-geom.json); the rest
     is in stage units. Two pictures of the same table: upright for phones, wide for wide screens. The box's lid is a
     layer of its own: lid = its box when CLOSED [x, y, w, h]; it turns about its lower edge (the hinge) and comes to
     lie below the base. */
  var ENV = { W: 312, H: 430, cardS: 281 / 480, cardX: 156, cardBottom: 424, out: 356, mid: [156, 215] };
  var SCENES = {
    tall: { sfx: '', w: 1152, h: 2048, lid: [206, 441, 689, 651], pad: 110, persp: 3300, bare: [79, 350, 949, 899], by0: 1520 },
    wide: { sfx: '-land', w: 1728, h: 1296, lid: [647.62, 197.28, 427.18, 403.62], pad: 68.2, persp: 2050, bare: [601, 173, 524, 493], by0: 1080 }
  };
  /* env: e = size of the envelope lying in the box, (cx, cy) = where it lies, rot = its turn;
     fin: where the invitation settles (s = size, cx = centre, bottom = lower edge) - moved up, and made smaller only
     if it must, so the buttons never cover it */
  var LAYOUTS = {
    port: { W: 600, H: 1100, scene: SCENES.tall, sk: 0.64, sx: -55.2, sy: -105,
      env: { e: 0.68, cx: 298, cy: 410, rot: -5, tilt: 0 },
      cam0: [26, 1.05], fin: { s: 1.1, cx: 300, bottom: 962 }, hintY: 622, hintSize: 27 },
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.764, sx: -60.1, sy: -9.2,
      env: { e: 0.504, cx: 601, cy: 314, rot: -5, tilt: 0 },
      cam0: [18, 1.05], fin: { s: 0.95, cx: 600, bottom: 772 }, hintY: 472, hintSize: 22 }
  };
  /* two more strips of tape are slapped onto the invitation at the end (too much tape, to the last frame), in the card's
     own units (480 x 672): [picture, left, top, width, turn, delay s] */
  var STICKERS = [['st-tape-a.webp', 356, -30, 168, 0, 4.5], ['st-tape-b.webp', -50, 560, 164, 0, 4.74]];
  var TAPES = [[65.23, 158.63], [14.55, 118.04], [303.03, 128.0], [112.15, 110.41], [231.23, 105.35]];   // where each strip of tape is peeled from (envelope units; build-envelope-delivered.py)
  var IMAGES = ['lid-out.webp', 'lid-in.webp', 'lid-shadow.png', 'lid-cast.png', 'env-dropshadow.png', 'env-pocket.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-tape1.webp', 'env-tape2.webp', 'env-tape3.webp', 'env-tape4.webp', 'env-tape5.webp'];
  var LATE = ['env-flapin.webp', 'hat.webp', 'st-tape-a.webp', 'st-tape-b.webp'];
  var T = { landed: 2600, autoplay: 3000, controls: 5600 };   // ms; all on the 100 ms grid (frame-by-frame video render)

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
      var maxBottom = (top - 12 - offY) / s, minTop = (10 - offY) / s + 34;      // 34: the little hat sits above the card's corner
      if (rr && rr.height > 0 && fin.bottom > maxBottom) fin.bottom = maxBottom;
      if (fin.bottom - 672 * fin.s < minTop) fin.s = Math.max(0.55, (fin.bottom - minTop) / 672);
    }
    state.fin = fin;
    setCardVars();
  }
  function curFin() { return state.fin || state.L.fin; }
  // where the invitation comes to rest, in the envelope's own units (the envelope is scaled and turned about its centre)
  function setCardVars() {
    var L = state.L; if (!L) return;
    var F = curFin(), e = L.env.e, th = L.env.rot * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
    var ax = (ENV.cardX - ENV.W / 2) * e, ay = (ENV.cardBottom - ENV.H / 2) * e;
    var sx = L.env.cx + ax * cs - ay * sn, sy = L.env.cy + ax * sn + ay * cs;        // the card's bottom centre while it is in the envelope (stage)
    var dx = (F.cx - sx) / e, dy = (F.bottom - sy) / e;
    stageEl.style.setProperty('--fx', (dx * cs + dy * sn).toFixed(2) + 'px');
    stageEl.style.setProperty('--fy', (-dx * sn + dy * cs).toFixed(2) + 'px');
    stageEl.style.setProperty('--c1', (F.s / e).toFixed(5));
  }

  function build(data) {
    var L = pickLayout(); state.L = L; state.data = data;
    stageEl.innerHTML = ''; stageEl.className = L === LAYOUTS.port ? 'tall' : 'wide';
    var S = L.scene, sfx = S.sfx, e = L.env.e, port = L === LAYOUTS.port;
    var th = L.env.rot * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
    function out(u, v) { var x = (u - ENV.W / 2) * e, y = (v - ENV.H / 2) * e; return [L.env.cx + x * cs - y * sn, L.env.cy + x * sn + y * cs]; }   // envelope point -> stage
    function px(v) { return v.toFixed(2) + 'px'; }
    var sceneT = 'width:' + S.w + 'px;height:' + S.h + 'px;transform:translate(' + L.sx + 'px,' + L.sy + 'px) scale(' + L.sk + ')';

    var cam = el('div', 'cam', null, stageEl);
    // ---- scene (the picture's own pixels, scaled once) and the shadow the open lid casts on the table
    var sc = el('div', 'scene', sceneT, cam);
    img(A + 'bg' + sfx + '.jpg', 'bg', 'width:' + S.w + 'px;height:' + S.h + 'px', sc);
    // the empty table where the box will stand - shown until the box has slid in and stopped (the box is "delivered")
    img(A + 'bare' + sfx + '.webp', 'bare', 'left:' + S.bare[0] + 'px;top:' + S.bare[1] + 'px;width:' + S.bare[2] + 'px;height:' + S.bare[3] + 'px', sc);
    var lid = S.lid, hinge = lid[1] + lid[3];
    img(A + 'lid-shadow.png', 'lidsh', 'left:' + (lid[0] - S.pad) + 'px;top:' + (hinge - S.pad) + 'px;width:' + (lid[2] + 2 * S.pad) + 'px;height:' + (lid[3] + 2 * S.pad) + 'px', sc);

    stageEl.style.setProperty('--tilt', L.env.tilt + 'deg');
    stageEl.style.setProperty('--by0', S.by0 + 'px'); stageEl.style.setProperty('--cy0', L.cam0[0] + 'px'); stageEl.style.setProperty('--cs0', L.cam0[1]);   // the picture starts a little closer to the closed box
    stageEl.style.setProperty('--out', '-' + ENV.out + 'px');
    stageEl.style.setProperty('--c0', ENV.cardS.toFixed(5));
    stageEl.style.setProperty('--unrot', (-L.env.rot) + 'deg');
    var mid = out(ENV.mid[0], ENV.mid[1] - 60);
    stageEl.style.setProperty('--camo', px(mid[0]) + ' ' + px(mid[1]));

    // ---- envelope: three sheets of the same place, so the invitation can leave the middle one and come to the lens:
    //      1 inside back (+ shadow in the box)  2 invitation  3 FRONT POCKET, flap, the three strips of tape
    function root(cls) {
      return el('div', 'envroot ' + cls, 'left:' + (L.env.cx - ENV.W / 2) + 'px;top:' + (L.env.cy - ENV.H / 2) + 'px;transform:rotate(' + L.env.rot + 'deg) scale(' + e + ')', cam);
    }
    var rb = root('rb');
    var sb = el('div', 'slide', null, rb);
    img(A + 'env-dropshadow.png', 'eshadow', null, el('div', 'eg tl', null, sb));
    var envB = el('div', 'eg tl envB', null, sb);
    img(A + 'env-back.webp', 'full', null, envB);
    img(A + 'env-flapin.webp', 'flapin', null, el('div', 'flapBbox', null, envB));
    var rc = root('rc');
    var cbox = el('div', 'eg tl cardbox', null, el('div', 'slide', null, rc));
    var rig = el('div', 'cardrig', null, cbox);
    var card = el('div', 'card', null, rig);
    var face = buildFace(card, data, false);
    el('div', 'gloss', null, face.root);
    // the finale lives on the invitation itself: a little Santa hat drops onto its corner, then two more strips of tape are slapped on
    img(A + 'hat.webp', 'hat', null, card);
    STICKERS.forEach(function (s, k) {
      img(A + s[0], 'stk', 'left:' + s[1] + 'px;top:' + s[2] + 'px;width:' + s[3] + 'px;--r:' + s[4] + 'deg;--r0:' + (s[4] + (k % 2 ? -26 : 24)) + 'deg;--dl:' + s[5] + 's', card);
    });
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    img(A + 'env-flapshadow.png', 'full flapsh', null, envF);
    img(A + 'env-flap.webp', 'full flapF', null, el('div', 'flapFbox', null, envF));
    TAPES.forEach(function (t, k) {
      img(A + 'env-tape' + (k + 1) + '.webp', 'full tp tp' + (k + 1), 'transform-origin:' + t[0] + 'px ' + t[1] + 'px', envF);
    });

    // ---- the box's lid: above the envelope until it has turned over and lies on the table
    var top = el('div', 'scene top', sceneT, cam);
    var lb = el('div', 'lidbox', 'left:' + lid[0] + 'px;top:' + lid[1] + 'px;width:' + lid[2] + 'px;height:' + lid[3] + 'px;perspective:' + S.persp + 'px', top);
    var lidEl = el('div', 'lid', null, lb);
    img(A + 'lid-cast.png', 'lsh0', 'left:-5.5%;top:-3%;width:114%;height:113%', lb);   // the closed box's own shadow while it slides in
    img(A + 'lid-cast.png', 'lcast', null, lb);      // the shadow the lid throws while it is in the air (under the lid, over the box)
    lb.appendChild(lidEl);
    img(A + 'lid-out.webp', 'lout', null, lidEl);
    img(A + 'lid-in.webp', 'lin', null, lidEl);

    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes to the lens (one flat colour, no gradient)

    var hint = el('div', 'hint', 'top:' + L.hintY + 'px;font-size:' + L.hintSize + 'px;left:' + (L.env.cx - 300) + 'px;right:auto;width:600px', stageEl);
    var coarse = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    el('span', null, null, hint).textContent = (coarse ? 'Tap' : 'Click') + ' the envelope';

    state.face = face; state.card = card;
    scaleStage();
    whenReady(face);
  }

  /* ---------- states ---------- */
  function clearTimers() { state.timers.forEach(clearTimeout); state.timers = []; }
  function later(fn, ms) { state.timers.push(setTimeout(fn, ms)); }
  function controls(show) { if (ctl) ctl.classList.toggle('show', !!show); if (!show) closeChoice(); }

  function arrive() {   // the box knocks, its lid flips open; called only when its pictures are decoded
    clearTimers();
    state.landed = false; state.opened = false; state.finished = false;
    stageEl.classList.remove('open', 'landed', 'still', 'instant', 'done', 'arrive', 'wait');
    controls(false);
    void stageEl.offsetWidth;
    stageEl.classList.add('arrive');
    later(function () {
      state.landed = true; stageEl.classList.add('landed');
      if (state.pending) { state.pending = false; open(); }
    }, T.landed);
    if (state.autoplay) later(open, T.autoplay);
  }
  function still() {    // reduced motion: the box already lies open, the envelope in it
    clearTimers();
    stageEl.classList.remove('open', 'arrive', 'instant', 'done', 'wait');
    stageEl.classList.add('still', 'landed');
    state.landed = true; state.opened = false; state.finished = false;
    controls(false);
  }
  function open() {
    if (state.opened || !state.ready) return;
    if (!state.landed) { state.pending = true; stageEl.classList.add('wait'); return; }
    state.opened = true;
    stageEl.classList.remove('wait');
    scaleStage();
    if (state.reduce) stageEl.classList.add('instant');
    stageEl.classList.add('open');
    later(function () { state.finished = true; stageEl.classList.add('done'); controls(true); }, state.reduce ? 300 : T.controls);
  }
  function loadOne(n) {
    return new Promise(function (res) {
      var i = new Image(), tries = 0;
      i.onload = function () { (i.decode ? i.decode() : Promise.resolve()).then(res, res); };
      i.onerror = function () { if (tries++ < 1) { setTimeout(function () { i.src = A + n + '?r=1'; }, 400); } else res(); };   // one more try (a host may answer 503 once right after a release)
      i.src = A + n;
    });
  }
  var FACE_FONTS = { a: ["400 30px 'Caprasimo'", "600 14px 'Outfit'", "400 14px 'Outfit'"], b: ["400 30px 'Covered By Your Grace'", "400 14px 'Courier Prime'", "700 14px 'Courier Prime'"], c: ["700 30px 'Pixelify Sans'", "500 14px 'Fredoka'", "600 14px 'Fredoka'"] };
  function preload() {  // the arrival never starts with a half-loaded scene, box or envelope; the finale's pictures load meanwhile
    var S = state.L.scene, v = designOf(state.data.v);
    var first = IMAGES.concat(['bg' + S.sfx + '.jpg', 'bare' + S.sfx + '.webp', 'front-' + v + '.jpg']);
    LATE.forEach(loadOne);
    var fonts = document.fonts && document.fonts.load ? Promise.all(FACE_FONTS[v].concat(["400 20px 'Covered By Your Grace'", "600 16px 'Outfit'"]).map(function (f) { return document.fonts.load(f); }).concat([document.fonts.ready])) : Promise.resolve();
    var limit = new Promise(function (res) { setTimeout(res, 6000); });
    return Promise.race([Promise.all(first.map(loadOne).concat([fonts])), limit]);
  }

  /* ---------- RSVP, calendar, directions ---------- */
  function contactKind(c) {
    if (!c) return '';
    if (/@/.test(c)) return 'email';
    return (c.replace(/\D/g, '').length >= 6) ? 'phone' : '';
  }
  function isApple() { return /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && 'ontouchend' in document); }
  function rsvpMessage(d, yes) {
    var who = d.r ? 'Hi ' + d.r + '! ' : 'Hi! ';
    var when = d.d ? ' on ' + fmtDate(d.d) : '';
    return yes ? who + 'I\u2019m in! See you at ' + d.t + when + '. \uD83C\uDF84'
               : who + 'Thanks for inviting me to ' + d.t + '. Sadly I can\u2019t make it this time \u2014 save me a cookie! \uD83C\uDF6A';
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function stamp(y, mo, d, h, mi) { return '' + y + pad(mo) + pad(d) + 'T' + pad(h) + pad(mi) + '00'; }
  function eventTimes(d) { // floating local time; 3 hours by default
    var p = dp(d.d);
    if (!d.tm) { var nx = new Date(Date.UTC(p.y, p.m - 1, p.d + 1)); return { allDay: true, start: '' + p.y + pad(p.m) + pad(p.d), end: '' + nx.getUTCFullYear() + pad(nx.getUTCMonth() + 1) + pad(nx.getUTCDate()) }; }
    var t = d.tm.split(':').map(Number);
    var s = new Date(Date.UTC(p.y, p.m - 1, p.d, t[0], t[1])), e = new Date(s.getTime() + 3 * 3600 * 1000);
    return { allDay: false, start: stamp(p.y, p.m, p.d, t[0], t[1]), end: stamp(e.getUTCFullYear(), e.getUTCMonth() + 1, e.getUTCDate(), e.getUTCHours(), e.getUTCMinutes()) };
  }
  function icsEsc(s) { return String(s || '').replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function eventDetails(d) {
    var a = [];
    if (d.h) a.push('Hosted by ' + d.h);
    if (d.n) a.push(d.n);
    if (d.g) a.push(d.g);
    var r = rsvpText(d); if (r) a.push(r + (d.c ? ' \u2014 ' + d.c : ''));
    return a.join('\n');
  }
  function icsFile(d) {
    var t = eventTimes(d), now = new Date();
    var dtstamp = now.getUTCFullYear() + pad(now.getUTCMonth() + 1) + pad(now.getUTCDate()) + 'T' + pad(now.getUTCHours()) + pad(now.getUTCMinutes()) + pad(now.getUTCSeconds()) + 'Z';
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//WishberrystudioGifts//Invitation//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
      'UID:' + Date.now().toString(36) + Math.random().toString(36).slice(2) + '@wishberrystudiogifts.github.io', 'DTSTAMP:' + dtstamp,
      t.allDay ? 'DTSTART;VALUE=DATE:' + t.start : 'DTSTART:' + t.start, t.allDay ? 'DTEND;VALUE=DATE:' + t.end : 'DTEND:' + t.end,
      'SUMMARY:' + icsEsc(d.t + (d.h ? ' \u2014 ' + d.h : ''))];
    if (d.p) L.push('LOCATION:' + icsEsc(d.p));
    var det = eventDetails(d); if (det) L.push('DESCRIPTION:' + icsEsc(det));
    L.push('END:VEVENT', 'END:VCALENDAR');
    return L.join('\r\n') + '\r\n';
  }
  function googleCal(d) {
    var t = eventTimes(d);
    return 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(d.t + (d.h ? ' \u2014 ' + d.h : '')) +
      '&dates=' + t.start + '/' + t.end + (d.p ? '&location=' + encodeURIComponent(d.p) : '') + '&details=' + encodeURIComponent(eventDetails(d));
  }
  function mapsUrl(place) {
    return isApple() ? 'https://maps.apple.com/?q=' + encodeURIComponent(place) : 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place);
  }

  var choiceEl = null;
  function closeChoice() { if (choiceEl) { choiceEl.innerHTML = ''; choiceEl.hidden = true; } }
  function showChoice(title, items) {
    if (!choiceEl) return;
    choiceEl.innerHTML = '';
    var h = el('div', 'chtitle', null, choiceEl); h.textContent = title;
    var row = el('div', 'crow', null, choiceEl);
    items.forEach(function (it) {
      var a = el(it.href ? 'a' : 'button', 'cbtn', null, row);
      a.textContent = it.label;
      if (it.href) { a.href = it.href; if (it.blank) { a.target = '_blank'; a.rel = 'noopener'; } }
      else a.type = 'button';
      if (it.download) a.setAttribute('download', it.download);
    });
    var x = el('button', 'cbtn ghost', null, row); x.type = 'button'; x.textContent = 'Close'; x.addEventListener('click', closeChoice);
    choiceEl.hidden = false;
  }
  function rsvp(yes) {
    var d = state.data, kind = contactKind(d.c), msg = rsvpMessage(d, yes);
    var items = [];
    if (kind === 'phone') {
      var num = d.c.replace(/[^\d+]/g, ''), digits = num.replace(/\D/g, '').replace(/^00/, '');
      items.push({ label: 'Text message', href: 'sms:' + num + '?&body=' + encodeURIComponent(msg) });
      if (digits.length >= 8) items.push({ label: 'WhatsApp', href: 'https://wa.me/' + digits + '?text=' + encodeURIComponent(msg), blank: true });
    } else if (kind === 'email') {
      items.push({ label: 'Email', href: 'mailto:' + encodeURIComponent(d.c).replace(/%40/g, '@') + '?subject=' + encodeURIComponent('RSVP: ' + d.t) + '&body=' + encodeURIComponent(msg) });
    }
    if (!items.length) return;
    showChoice(yes ? 'Tell ' + (d.r || 'the host') + ' you\u2019re in \u2014 your reply is ready to send:' : 'Let ' + (d.r || 'the host') + ' know \u2014 your reply is ready to send:', items);
  }
  function calendar() {
    var d = state.data, url = null;
    try { url = URL.createObjectURL(new Blob([icsFile(d)], { type: 'text/calendar;charset=utf-8' })); } catch (e) {}
    var items = [];
    if (url) items.push({ label: isApple() ? 'Apple Calendar' : 'Calendar file (.ics)', href: url, download: 'friendsmas.ics' });
    items.push({ label: 'Google Calendar', href: googleCal(d), blank: true });
    showChoice('Add the party to your calendar:', items);
  }
  function buildControls(d) {
    if (!ctl) return;
    ctl.innerHTML = '';
    choiceEl = el('div', 'choice', null, ctl); choiceEl.hidden = true;
    var rows = el('div', 'crows', null, ctl);
    var kind = contactKind(d.c);
    if (kind) {
      var r1 = el('div', 'crow', null, rows);
      var y = el('button', 'cbtn yes', null, r1); y.type = 'button'; y.textContent = 'I\u2019m in!'; y.addEventListener('click', function () { rsvp(true); });
      var no = el('button', 'cbtn', null, r1); no.type = 'button'; no.textContent = 'Can\u2019t make it'; no.addEventListener('click', function () { rsvp(false); });
    }
    var r2 = el('div', 'crow', null, rows);
    if (d.d) { var c = el('button', 'cbtn', null, r2); c.type = 'button'; c.textContent = 'Add to calendar'; c.addEventListener('click', calendar); }
    if (d.p) { var m = el('a', 'cbtn', null, r2); m.textContent = 'Directions'; m.href = mapsUrl(d.p); m.target = '_blank'; m.rel = 'noopener'; }
    var r3 = el('div', 'crow', null, rows);
    var rp = el('button', 'cbtn ghost again', null, r3); rp.type = 'button';
    rp.setAttribute('aria-label', 'Watch again'); rp.title = 'Watch again';
    var ic = el('span', null, null, rp); ic.textContent = '\u21BB'; ic.setAttribute('aria-hidden', 'true');
    var lb = el('span', 'lbl', null, rp); lb.textContent = ' Watch again';
    rp.addEventListener('click', function () { if (!state.ready) return; state.autoplay = true; if (state.reduce) { still(); open(); } else arrive(); });
    if (CFG.shopUrl) { var s = el('a', 'cbtn shop', null, r3); s.textContent = 'Send an invitation like this'; s.href = CFG.shopUrl; s.target = '_blank'; s.rel = 'noopener'; }
  }

  /* ---------- face-only view (editor live preview) ---------- */
  function buildFaceView(data) {
    document.body.classList.add('inside-view'); document.documentElement.classList.add('inside-view');
    ivwrap.innerHTML = '';
    var f = buildFace(ivwrap, data, false);
    function sc() { var s = Math.min(window.innerWidth / 480, window.innerHeight / 672); ivwrap.style.transform = 'translate(-50%,-50%) scale(' + s + ')'; }
    sc(); window.onresize = sc;
    whenReady(f);
  }

  /* ---------- print view: 5x7 card, or Letter / A4 with cut marks ---------- */
  function buildPrintView(data, size) {
    size = size === 'letter' || size === 'a4' ? size : '5x7';
    document.documentElement.classList.add('print-view'); document.body.classList.add('print-view');
    var st = document.createElement('style');
    st.textContent = '@page{size:' + (size === 'letter' ? '8.5in 11in' : size === 'a4' ? '210mm 297mm' : '5in 7in') + ';margin:0}';
    document.head.appendChild(st);
    document.body.innerHTML = '';
    var bar = el('div', 'pbar', null, document.body);
    var p1 = el('p', null, null, bar); p1.textContent = size === '5x7' ? 'Your invitation, 5 \u00d7 7 in \u2014 for a print shop or 5\u00d77 card stock.' : 'Your invitation on ' + (size === 'a4' ? 'A4' : 'US Letter') + ' paper \u2014 cut along the corner marks (5 \u00d7 7 in).';
    var p2 = el('p', null, null, bar); p2.textContent = 'In the print window choose \u201cActual size\u201d or 100% (not \u201cFit\u201d), turn off headers and footers, and turn on background graphics. For a PDF, choose \u201cSave as PDF\u201d.';
    var pb = el('button', null, null, bar); pb.type = 'button'; pb.textContent = 'Print / Save as PDF'; pb.addEventListener('click', function () { window.print(); });
    var sheet = el('div', 'psheet s-' + size, null, document.body);
    var cardBox = el('div', 'pcard', null, sheet);
    if (size !== '5x7') ['tl', 'tr', 'bl', 'br'].forEach(function (c) { el('i', 'mk h ' + c, null, cardBox); el('i', 'mk v ' + c, null, cardBox); });
    var f = buildFace(cardBox, data, true);
    whenReady(f, function () { setTimeout(function () { window.print(); }, 350); });
  }

  /* ---------- boot ---------- */
  function boot() {
    var h = readHash();
    if (h.view === 'face' && ivwrap) { buildFaceView(h.data); return; }
    if (h.view === 'print') { buildPrintView(h.data, h.size); return; }
    if (!stageEl) return;
    clearTimers();
    state.autoplay = h.autoplay; state.ready = false; state.pending = false;
    state.reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    buildControls(h.data);
    build(h.data);
    preload().then(function () {
      state.ready = true;
      fitFace(state.face); scaleStage();
      if (state.reduce) still(); else arrive();
    });
  }
  if (stageEl || ivwrap) {
    if (stageEl) {
      stageEl.addEventListener('click', open);
      stageEl.setAttribute('role', 'button'); stageEl.setAttribute('tabindex', '0');
      stageEl.setAttribute('aria-label', 'Open your invitation');
      stageEl.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
      window.addEventListener('resize', function () {
        if (!state.data || document.body.classList.contains('inside-view') || document.body.classList.contains('print-view')) return;
        var L = pickLayout();
        if (L !== state.L && !state.opened) { boot(); } else { scaleStage(); }
      });
    }
    // NEW STANDARD (product link, Nov 2026): the page is shown only for a link that may be shown —
    // in mode 'hash' that is a correctly signed invitation link (or the buyer's own preview); in mode 'direct' every link.
    // If the shared code did not load, the page stays closed (it never opens "just in case").
    var start = window.ProductLink ? window.ProductLink.guard(boot) : function () { document.body.textContent = 'This page could not load completely. Please reload it.'; };
    window.addEventListener('hashchange', function () { if (!document.body.classList.contains('print-view')) start(); });
    start();
  }
})();
