/* Galentine's Day party invitation "Love Is in the Air" — guest view + shared codec (21 Dec 2026). The page engine is the
   birthday series' (landscape envelope 430 x 312, the card's path and timing after the tap - so the video template's geometry
   holds); everything the guest SEES belongs to this product: a pink-and-white checked cloth with heart balloons, rosé and
   macarons; a cherry-red envelope with a heart-bottom flap, a liner of paper hearts and a heart wax seal; a warm-white card
   with a cherry colour block ("YOU'RE INVITED TO" / "Galentine's", in the picture) and the details under it.
   ONE story - a heart balloon brings the invitation:
     1. ARRIVAL  — a red heart balloon floats down with the sealed envelope hanging on its ribbon. The ribbon is TIED UNDER
                   THE HEART SEAL (the wax was poured over it: its two tails peek out under the heart, the ribbon leaves at
                   the heart's notch), so the envelope hangs flat from its middle and swings under the balloon; it settles on
                   the cloth and the balloon stays above it, swaying on the ribbon. No wax is poured, nothing is stamped (that
                   is the birthday series' signature).
     2. OPENING  — tap: the balloon rises and PULLS THE FLAP OPEN by the ribbon (the ribbon's end stays on the flap's point
                   all the way round); the invitation slides out of the pocket, rises from the table and turns upright - in
                   front of the balloon, which stays tied to the open flap.
     3. FINALE   — three more heart balloons, set free, rise past behind the card (2.55-4.45 s after the tap; over before
                   the words at 4.5 s).
   21 Dec 2026, Nikola: in the first version the ribbon ran under the flap to the card and the balloon "pulled the card out" -
   "a balloon tied to nothing, the envelope opens over it, the string is skipped by the flap - it looks unserious". Rule since
   then: whatever holds or pulls something is visibly FASTENED to it in every frame.
     4. THE CARD — it steps forward and the details write in (4.5 s).
   The base video is recorded from this page, so page and video cannot differ. Details arrive inside the link (#m=...), are
   decoded in the browser and only ever inserted with textContent, so a crafted link cannot inject markup.
   Animation = CSS (transform / rotate / opacity only; one z-index step when the invitation leaves the envelope). This file
   builds the scene and switches the states. */
(function () {
  'use strict';
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  // mb: '0' = the buyer turned the "made by" note off; anything else / absent = on.
  // q: the one thing guests are asked in the reply form - '' a note for the host, 'b' what they are bringing, 'd' their go-to drink
  var LIMITS = { t: 22, s: 44, h: 40, d: 10, tm: 5, p: 100, sc: 70, dc: 36, n: 64, r: 30, c: 40, rd: 10, ev: 22, mb: 1, q: 1 };
  var DEF = { t: 'Brunch', s: 'bubbly, bites & my favorite girls' };   // t = the kind of party: the face already says "You're invited to Galentine's"
  var DESIGNS = { a: { name: 'Love Is in the Air', paper: false } };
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
    if (o.q !== 'b' && o.q !== 'd') o.q = '';
    if (!/^[A-Za-z0-9_-]{22}$/.test(o.ev)) o.ev = ''; // guest list id (shared/rsvp.js)
    o.h = o.h.replace(/^hosted\s+by\s+/i, '');
    o.v = typeof d.v === 'string' && Object.prototype.hasOwnProperty.call(DESIGNS, d.v) ? d.v : '';
    return o;
  }
  function full(d) { // what the invitation shows: defaults for the two heading lines
    var x = {}; Object.keys(d).forEach(function (k) { x[k] = d[k]; });
    if (!x.s) x.s = DEF.s;
    if (!x.t) x.t = DEF.t;
    x.v = designOf(x.v);
    return x;
  }
  /* THE PUBLIC DEMO (22 Dec 2026): the page's bare address - no #m - shows the whole invitation with SAMPLE details, so a
     shopper can try on a phone what the guests will get (shared/config.js: allowBare for this product). The reply form is
     the real one in its demo mode: nothing is stored, nothing is sent (shared/rsvp.js, demo). A link WITH details is still
     shown only when it is signed. The sample party is always the next 13 February. */
  function sample() {
    var n = new Date(), y = n.getFullYear();
    if (n.getMonth() > 1 || (n.getMonth() === 1 && n.getDate() > 13)) y++;
    return { t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: y + '-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
      dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: y + '-02-06', h: 'Emma & Chloe', q: 'b' };
  }
  function readHash() {
    var p = new URLSearchParams(location.hash.replace(/^#/, ''));
    var data = {}, view = p.get('view') || '';
    var demo = !p.get('m') && !view;
    if (p.get('m')) { try { data = decode(p.get('m')); } catch (e) { data = {}; } }
    if (demo) data = sample();
    return { data: full(clean(data)), view: view, size: p.get('size') || '', autoplay: p.get('autoplay') === '1', demo: demo };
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

  // a CSS cubic-bezier easing as a function (the keyframe rules written by this file are sampled along the moves' own easings)
  function bezier(x1, y1, x2, y2) { return function (x) { var lo = 0, hi = 1, t = x, i, u; for (i = 0; i < 40; i++) { t = (lo + hi) / 2; u = 3 * (1 - t) * (1 - t) * t * x1 + 3 * (1 - t) * t * t * x2 + t * t * t; if (u < x) lo = t; else hi = t; } return 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t; }; }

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


  /* ---------- the invitation face: the colour block with "YOU'RE INVITED TO" / "Galentine's" is in the picture (front-a.jpg /
     print-a.jpg, its scallops end at y ~ 247); the buyer's words go under it (.itxt, y 272..616, x 62..418) ---------- */
  function buildFace(parent, data, print, live) {
    var v = designOf(data.v);
    var face = el('div', 'iface d-' + v, null, parent);
    img(A + (print ? 'print-' : 'front-') + v + '.jpg', 'art', null, face);
    // .itxt is the box the details must fit (fitFace and the video maker shrink everything in it together)
    var txt = el('div', 'itxt', null, face);
    var inner = el('div', 'iin', null, txt);
    function line(cls, text) { if (!text) return null; var e = el('div', cls, null, inner); e.textContent = text; if (cls === 'rsvp' || cls === 'sched') e.setAttribute('data-text', text); return e; }
    line('title', data.t);   // the kind of party ("Brunch"), fitted to ONE line by its ink
    line('scr', data.s);
    line('date', fmtDate(data.d));
    line('time', fmtTime(data.tm));
    line('place', keepAtCommas(data.p));
    line('sched', keepTogether(data.sc));
    line('dress', data.dc);
    line('note', data.n);
    var r = rsvpText(data);
    line('rsvp', r && data.h ? r + '  \u00b7  Hosted by ' + data.h : (r || (data.h ? 'Hosted by ' + data.h : '')));
    line('contact', data.c);
    return { root: face, txt: txt, inner: inner, live: !!live };
  }
  // a schedule like "3:00 Afternoon tea · 4:00 Toasts & stories · 5:00 Cake" must not break inside a part (series, 6 Dec): the words of
  // each short part are held together (no-break spaces), so a line can only break at a dot
  // 23 Dec 2026: an address like "Mia's Apartment, 8 Pearl Street, Denver" must not break inside a part ("…, 8 / Pearl Street…"):
  // the words of each short part between commas are held together, so a line breaks after a comma. Only the card's own line -
  // the calendar, the map and the when/where block keep the buyer's text as typed.
  function keepAtCommas(t) {
    if (!t || t.indexOf(', ') < 0) return t;
    return t.split(', ').map(function (p) { return p.length <= 26 ? p.replace(/ /g, '\u00a0') : p; }).join(', ');
  }
  function keepTogether(t) {
    if (!t || t.indexOf(' \u00b7 ') < 0) return t;
    return t.split(' \u00b7 ').map(function (p) { return p.length <= 24 ? p.replace(/ /g, '\u00a0') : p; }).join(' \u00b7 ');
  }
  /* ---------- fitting the details (series rule, 80th 9 Dec): the LARGEST type that fits wins ----------
     Sizes are tried from FIT.max down: at each size every dotted line (schedule, RSVP) that does not fit on one line breaks
     at EVERY dot (breakAtDot, all-or-nothing), the title (the kind of party) gets its largest em that keeps its INK in
     x 62..418, and the first size at which everything fits the zone (.itxt: y 272..616, x 62..418) is kept. Before going
     under FIT.keep px the title gives way first (down to FIT.nameMin em). The chosen size is set on .iin in px - not on .itxt
     - so the video maker's measuring frame (which refits .itxt from 10 px down) reads exactly these lines: guest page = face =
     print = video. */
  var FIT = { max: 11.5, keep: 9.25, min: 6.5, step: 0.25, name: 5.6, nameMin: 4.2 };
  var measureCtx = null;
  function nameNeed(t) {   // half-width of the title's ink per px of font size, from the centre (advance-centred)
    measureCtx = measureCtx || document.createElement('canvas').getContext('2d');
    measureCtx.font = "400 100px 'Shrikhand', Georgia, serif";
    var m = measureCtx.measureText(t.textContent), a = m.width;
    var L = isFinite(m.actualBoundingBoxLeft) ? m.actualBoundingBoxLeft : 0, R = isFinite(m.actualBoundingBoxRight) ? m.actualBoundingBoxRight : a;
    return Math.max(a / 2 + L, R - a / 2, 1) / 100;
  }
  function tryFit(f, size, cap, need) {
    restoreDots(f);
    f.inner.style.fontSize = size + 'px';
    var t = f.inner.querySelector('.title');
    if (t) { var room = f.txt.clientWidth / 2 - 2; t.style.fontSize = Math.min(cap, room / (need * size)).toFixed(3) + 'em'; }
    breakAtDot(f);
    return f.inner.offsetHeight <= f.txt.clientHeight + 0.5 && f.inner.scrollWidth <= f.txt.clientWidth + 0.5;
  }
  function fitFace(f) {
    var t = f.inner.querySelector('.title'), need = t ? nameNeed(t) : 1, s, c;
    f.txt.style.fontSize = '10px';
    for (s = FIT.max; s >= FIT.keep - 1e-6; s -= FIT.step) if (tryFit(f, s, FIT.name, need)) return s;
    for (c = FIT.name - 0.1; c >= FIT.nameMin - 1e-6; c -= 0.1) if (tryFit(f, FIT.keep, c, need)) return FIT.keep;
    for (s = FIT.keep - FIT.step; s > FIT.min + 1e-6; s -= FIT.step) if (tryFit(f, s, FIT.nameMin, need)) return s;
    tryFit(f, FIT.min, FIT.nameMin, need); return FIT.min;
  }
  function restoreDots(f) {
    ['.rsvp', '.sched'].forEach(function (sel) { var e = f.inner.querySelector(sel); if (e && e.getAttribute('data-text') !== null) e.textContent = e.getAttribute('data-text'); });
  }
  // "RSVP ... · Hosted by ..." that wraps right after the dot left a lonely dot at the end of the line (fresh eye, 5 Dec 2026):
  // then the dot becomes a line break (one text node - the video reads the same text; .rsvp keeps line breaks)
  function breakAtDot(f) {   // the schedule line ("1:00 … · 2:00 … · 4:00 …") and the RSVP line ("RSVP … · Hosted by …")
    // 7 Dec (finish pass): ALL or nothing - when such a line does not fit on one line, EVERY dot becomes a line break, so the
    // guest page, the print and the video maker's measuring frame (which refits at its own size) always show the same lines
    // and a phrase like "Hosted by" never ends a line apart from its names.
    var changed = false, SEP = '  \u00b7  ', SEP1 = ' \u00b7 ';
    ['.rsvp', '.sched'].forEach(function (sel) {
      var el = f.inner.querySelector(sel), node = el && el.firstChild;
      if (!node || node.nodeType !== 3) return;
      var sep = sel === '.rsvp' ? SEP : SEP1;
      if (node.data.indexOf(sep) < 0) return;
      // 80th (9 Dec): one line or more is read from the LAYOUT height, not from screen rectangles - on the guest page the card
      // lies rotated on its side while it is fitted, and the rectangles of a rotated line looked like a wrapped line there
      // (the guest page broke every dotted line, the face view / print / video measure did not)
      var lh = parseFloat(window.getComputedStyle(el).lineHeight) || 1;
      if (el.offsetHeight < lh * 1.5) return;   // one line: the dots stay
      node.data = node.data.split(sep).join('\n');
      changed = true;
    });
    return changed;
  }
  function whenReady(f, cb) {
    var im = f.root.querySelector('img.art');
    var go = function () { fitFace(f); if (cb) cb(); };
    var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    var pic = im && !im.complete ? new Promise(function (res) { im.onload = im.onerror = res; }) : Promise.resolve();
    fitFace(f);
    Promise.all([fonts, pic]).then(go, go);
  }

  /* ---------- scene and envelope geometry ----------
     Scene numbers are in the picture's own pixels; everything else is in stage units. Two pictures of the same kind
     of table: upright for phones, 4:3 for wide screens. The envelope (430 x 312 units, landscape) lies on the cloth
     with the table's own perspective: tilt = how far the table leans away from the lens. */
  var ENV = { W: 430, H: 312, seal: [215, 163], c0: 400 / 672, out: 318, P: 2400 };   // out 318 (22 Dec; was 300): the card comes to rest clearly ABOVE the envelope, on the open flap - at 300 its lower edge lay exactly on the envelope's rim and read as "behind it"
  var SCENES = { tall: { sfx: '', w: 1152, h: 2048 }, wide: { sfx: '-land', w: 1728, h: 1296 } };
  /* env: e = size of the envelope on the table, (cx, cy) = where it lies; drop: where it is let go (offset up the
     screen, its size and turn there); mid: where the invitation stands for the finale; fin: where it settles
     (s = size, cx = centre, bottom = lower edge) - moved up, and made smaller only if it must, so the buttons never
     cover it. Nothing else lies beside the envelope (nothing moves at the landing). The numbers are the series' own, unchanged
     (series signature: the video template's geometry depends on them). */
  var LAYOUTS = {
    port: { W: 600, H: 1100, scene: SCENES.tall, sk: 0.5372, sx: -9.4, sy: 0,
      env: { e: 0.874, cx: 293.5, cy: 666, tilt: 45 }, drop: { y: -250, s: 1.42, rot: -7 },
      mid: { s: 0.84, cx: 300, cy: 668 }, fin: { s: 1.2, cx: 300, bottom: 902 }, hintY: 846, hintSize: 19, bal: { w: 270, rl: 150 } },   // bal: the red balloon's width and its ribbon's length, in envelope units
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.6945, sx: 0, sy: 0,
      env: { e: 1.16, cx: 611, cy: 576, tilt: 50 }, drop: { y: -280, s: 1.4, rot: 6 },
      mid: { s: 0.84, cx: 600, cy: 530 }, fin: { s: 1.02, cx: 600, bottom: 790 }, hintY: 842, hintSize: 17, bal: { w: 200, rl: 105 } }
  };
  var IMAGES = ['env-dropshadow.png', 'env-pocket.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-seal.webp', 'balloon-red.webp', 'balloon-pink.webp', 'back-a.jpg'];
  var LATE = ['env-flapin.webp'];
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
    // how far the window reaches beyond the stage, in stage units (the shade and the finale's balloons go that far)
    state.band = { x: Math.max(0, vw - L.W * s) / 2 / s, y: Math.max(0, vh - L.H * s) / 2 / s };
    stageEl.style.setProperty('--bandy', (Math.max(0, vh - L.H * s) / 2 / s).toFixed(1) + 'px');
    stageEl.style.setProperty('--bandx', (Math.max(0, vw - L.W * s) / 2 / s).toFixed(1) + 'px');
    // The SCENE alone grows (about the stage's middle) until it covers the whole window - on a tall phone ~1.18x - so the picture
    // runs edge to edge and nothing is letterboxed; the envelope, the card and the buttons keep their sizes (the cloth is the same
    // gingham everywhere, so the envelope still lies on it). Beyond 1.3x (very wide windows) the out-of-focus copy behind (#fill)
    // shows at the sides and the scene's edges melt into it.
    if (state.sceneEl) {
      var f = Math.min(1.3, Math.max(vw / s / L.W, vh / s / L.H));
      state.sceneEl.style.transform = 'translate(' + (L.W / 2 - (L.W / 2 - L.sx) * f).toFixed(2) + 'px,' + (L.H / 2 - (L.H / 2 - L.sy) * f).toFixed(2) + 'px) scale(' + (L.sk * f).toFixed(5) + ')';
    }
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
      var maxBottom = (top - 12 - offY) / s, minTop = (Math.max(10, offY + 6) - offY) / s;   // 20 Dec: never above the stage's own top edge (the stage clips: the frame word CLASSIFIED was cut off on tall phones)
      if (rr && rr.height > 0 && fin.bottom > maxBottom) fin.bottom = maxBottom;
      if (fin.bottom - 672 * fin.s < minTop) fin.s = Math.max(0.55, (fin.bottom - minTop) / 672);
    }
    state.fin = fin;
    setCardVars();
  }
  function curFin() { return state.fin || state.L.fin; }
  // where the invitation stands for the finale and where it settles, in the envelope's own units (by then its sheet lies flat to the lens)
  function setCardVars() {
    var L = state.L; if (!L) return;
    var F = curFin(), e = L.env.e, M = L.mid;
    function v(n, x) { stageEl.style.setProperty(n, x); }
    v('--mx', ((M.cx - L.env.cx) / e).toFixed(2) + 'px'); v('--my', ((M.cy - L.env.cy) / e).toFixed(2) + 'px'); v('--cm', (M.s / e).toFixed(5));
    v('--fx', ((F.cx - L.env.cx) / e).toFixed(2) + 'px'); v('--fy', ((F.bottom - 336 * F.s - L.env.cy) / e).toFixed(2) + 'px'); v('--c1', (F.s / e).toFixed(5));
    /* 24 Dec 2026 (fresh eye 2/2: "at the end the balloon is gone"): the red balloon stays in the story - when the card steps
       forward it drifts up behind it and keeps peeking over the card's upper edge, swaying; its ribbon runs down behind the
       card. As much of it shows as the window has room for above the card (on a short phone only its two lobes). */
    var B = L.bal, bh = B.w * 536 / 480, band = state.band || { x: 0, y: 0 };
    var top = Math.max(F.bottom - 672 * F.s - 0.46 * bh * e, -band.y + 8);
    v('--bpx', (ENV.W / 2 + (F.cx + 0.2 * 480 * F.s - L.env.cx) / e - (16 - 0.015 * B.w)).toFixed(2) + 'px');
    v('--bpy', (ENV.H / 2 + (top - L.env.cy) / e + B.rl + bh - 9).toFixed(2) + 'px');
  }

  function build(data) {
    var L = pickLayout(); state.L = L; state.data = data;
    stageEl.innerHTML = ''; stageEl.className = '';
    stageEl.classList.add(L === LAYOUTS.port ? 'lp' : 'll');   // the layout, for the few sizes that differ (the finale's balloons)
    var S = L.scene, e = L.env.e, port = L === LAYOUTS.port, ta = L.env.tilt * Math.PI / 180;
    function out(u, v) {            // a point of the lying envelope -> stage (the same perspective the style sheet applies)
      var x = u - ENV.W / 2, y = v - ENV.H / 2, k = ENV.P / (ENV.P - y * Math.sin(ta));
      return [L.env.cx + x * k * e, L.env.cy + y * Math.cos(ta) * k * e];
    }
    function px(v) { return v.toFixed(2) + 'px'; }
    function sv(n, x) { stageEl.style.setProperty(n, x); }

    var fill = document.getElementById('fill');   // the same scene behind the stage, out of focus, covering the whole window
    if (!fill) { fill = document.createElement('div'); fill.id = 'fill'; document.body.insertBefore(fill, document.body.firstChild); }
    fill.innerHTML = ''; img(A + 'bg' + S.sfx + '.jpg', null, null, fill);
    var cam = el('div', 'cam', null, stageEl);
    var sc = el('div', 'scene', 'width:' + S.w + 'px;height:' + S.h + 'px;transform:translate(' + L.sx + 'px,' + L.sy + 'px) scale(' + L.sk + ')', cam);
    img(A + 'bg' + S.sfx + '.jpg', 'bg', 'width:' + S.w + 'px;height:' + S.h + 'px', sc);
    state.sceneEl = sc;

    sv('--tilt', L.env.tilt + 'deg'); sv('--persp', ENV.P + 'px'); sv('--c0', ENV.c0.toFixed(5)); sv('--out', '-' + ENV.out + 'px');
    sv('--dy', px(L.drop.y / e)); sv('--ds', L.drop.s); sv('--dr', L.drop.rot + 'deg');
    var sealC = out(ENV.seal[0], ENV.seal[1]);
    sv('--camo', px(sealC[0]) + ' ' + px(sealC[1]));

    // ---- envelope: three sheets of the same place, so the invitation can leave the middle one and come to the lens:
    //      1 shadow on the cloth + inside back + open flap   2 invitation   3 FRONT POCKET, flap with the heart seal
    function root(cls) { return el('div', 'envroot ' + cls, 'left:' + (L.env.cx - ENV.W / 2) + 'px;top:' + (L.env.cy - ENV.H / 2) + 'px;transform:scale(' + e + ')', cam); }
    var rb = root('rb');
    var shw = el('div', 'eg tl', null, rb);                          // the shadows stay on the cloth while the envelope falls onto them
    img(A + 'env-dropshadow.png', 'eshadow eair', null, shw);
    img(A + 'env-dropshadow.png', 'eshadow econ', null, shw);
    var envB = el('div', 'eg tl envB', null, el('div', 'slide', null, rb));
    img(A + 'env-back.webp', 'full', null, envB);
    img(A + 'env-flapin.webp', 'flapin', null, el('div', 'flapBbox', null, envB));
    var rc = root('rc');
    var cbox = el('div', 'eg tl cardbox', null, el('div', 'slide', null, rc));
    var rig = el('div', 'cardrig', null, cbox);
    var card = el('div', 'card', null, rig);
    var face = buildFace(card, data, false, true);
    el('div', 'gloss', null, face.root);
    /* 24 Dec 2026: the invitation lies FACE DOWN in the envelope and turns over as it rises. Through the open throat the guest
       sees clean paper (the printed back: small blush hearts) - with the face up, the end of the big word showed there, half a
       letter ("an S peeking out reads as a glitch", fresh eye 2/2). The turn is drawn flat - the card narrows to its edge and
       widens again (scaleX), the back is swapped for the face at the edge-on moment - so it needs no 3-D support from the
       browser and cannot leave a guest with a blank card. The two rules are written here, sampled along the move's own easing. */
    img(A + 'back-' + designOf(data.v) + '.jpg', 'cback', null, card);
    el('div', 'cshade', null, card);
    (function () {
      var ease = bezier(0.45, 0, 0.2, 1), n = 20, i, t, u, c, turn = '@keyframes cardturn{', shade = '@keyframes cardshade{', mid = 50;
      for (i = 0; i <= n; i++) {
        t = i / n; u = ease(t); c = Math.cos(Math.PI * (1 - u));           // -1 (back) ... 0 (edge on) ... 1 (face)
        if (c < 0 && Math.cos(Math.PI * (1 - ease((i + 1) / n))) >= 0) mid = (t + (1 / n) * (-c) / (Math.cos(Math.PI * (1 - ease((i + 1) / n))) - c)) * 100;
        turn += (t * 100).toFixed(2) + '%{transform:rotate(' + (-90 * (1 - u)).toFixed(2) + 'deg) scaleX(' + Math.max(Math.abs(c), 0.012).toFixed(4) + ') scale(calc(var(--c0) + (var(--cm) - var(--c0)) * ' + u.toFixed(4) + '))}';
        shade += (t * 100).toFixed(2) + '%{opacity:' + (0.20 * (1 - Math.abs(c))).toFixed(3) + '}';
      }
      var st = document.getElementById('cardkf') || document.head.appendChild(document.createElement('style')); st.id = 'cardkf';
      st.textContent = turn + '}' + shade + '}@keyframes cardback{0%,' + mid.toFixed(2) + '%{opacity:1}' + (mid + 0.01).toFixed(2) + '%,100%{opacity:0}}';
    })();
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    img(A + 'env-flapshadow.png', 'full flapsh', null, envF);
    var flapF = el('div', 'flapF', null, el('div', 'flapFbox', null, envF));
    img(A + 'env-flap.webp', 'full', null, flapF);
    img(A + 'env-seal.webp', 'full seal', null, flapF);   // the heart wax seal is ON the flap from the start (lifts with it)

    /* ---- the red heart balloon: its own sheet of the same place, in the same .slide - it comes down with the envelope - but
       NOT tilted: it stands up from the table. Its ribbon is tied under the heart seal: .bal's origin is the heart's NOTCH,
       and it follows that point (root units = envelope units, un-tilted):
         as = the notch on the closed flap  ->  the hinge when the flap stands upright (90 deg)  ->  ao = the point of the
         open flap, lying flat above the envelope (the seal is under it now, the ribbon comes out from under the point).
       The flap is drawn turning in its own perspective (1600 px, from the hinge) and FLATTENED into the envelope's plane, so
       the point it carries is at v = d * cos(angle) * 1600 / (1600 - d * sin(angle)) from the hinge: the two keyframe rules
       below are that curve, sampled along the flap's own two easings (a straight line between the ends ran ahead of the flap).
       While the flap is closed the sheet is ABOVE the front pocket and the flap (z 6); once the flap is open it drops UNDER
       the card's sheet (z 2), because the card slides out over the open flap and over the ribbon. */
    function rootY(v, deg) { var t = deg * Math.PI / 180, y = v - ENV.H / 2; return ENV.H / 2 + y * Math.cos(t) * ENV.P / (ENV.P - y * Math.sin(t)); }
    var B = L.bal, bh = B.w * 536 / 480, RX = 16, NOTCH = ENV.seal[1] - 34;   // 24 Dec: just above the heart's two lobes - the page's ribbon starts ON the stub that comes out from under the wax between them (env-seal.webp). It began in the notch: at 8.6 units it is wider than the notch, and its end lay on the wax
    var TIPD = 171.8, aS = rootY(NOTCH, L.env.tilt), aO = rootY(-TIPD, L.env.tilt);
    function flapCurve(name, ease, d, opening) {
      var out = '@keyframes ' + name + '{', n = 16, i, t, a, v;
      for (i = 0; i <= n; i++) {
        t = i / n; a = (opening ? 1 - ease(t) : ease(t)) * Math.PI / 2;
        v = (opening ? -1 : 1) * d * Math.cos(a) * 1600 / (1600 - d * Math.sin(a));
        out += (t * 100).toFixed(2) + '%{transform:translate(215px,' + rootY(v, L.env.tilt).toFixed(2) + 'px)}';
      }
      return out + '}';
    }
    var kf = document.getElementById('balkf') || document.head.appendChild(document.createElement('style')); kf.id = 'balkf';
    kf.textContent = flapCurve('balflapa', bezier(0.5, 0, 0.9, 0.5), NOTCH, false) + flapCurve('balflapb', bezier(0.1, 0.5, 0.4, 1), TIPD, true);
    var pivot = aS - B.rl - bh * 0.5, DS = 1.15;                               // the rig swings and grows about the balloon
    var fy0 = ((port ? 46 : 30) - L.env.cy) / e + ENV.H / 2 - pivot - (ENV.H / 2 - pivot) * DS;   // start: the envelope's middle just under the stage's top edge - the seal and "You're invited" are in the very first frame (and in the video's)
    sv('--bw', px(B.w)); sv('--rl', px(B.rl)); sv('--boy', px(pivot)); sv('--fy0', px(fy0)); sv('--fds', DS);
    sv('--bsy', px(aS)); sv('--bty', px(aO)); sv('--sth', px(L.H));
    el('div', 'bshadow', null, shw);                                           // the balloon's soft shadow on the cloth
    var bal = el('div', 'bal', null, el('div', 'slide', null, root('rbl')));
    var sway = el('div', 'balsway', null, bal);
    /* The ribbon (24 Dec 2026; fresh eye 2/2: "a thin even line - a charging cable"): a flat white SATIN ribbon, 8.6 units wide
       like its two tails under the seal (a 3-4 mm ribbon on an A7 envelope). A helium balloon pulls its ribbon taut, so it
       runs almost straight; it turns over once on the way up - where it turns it narrows to its edge, above that it shows its
       duller back - it is TIED round the balloon's neck (a band, a knot, one short end) and throws a soft shadow near the seal. It is
       drawn over the balloon (it hangs in front of the neck's little bulb). */
    var KB = B.w / 270, RW = 8.6, RLT = B.rl + 36 * KB - 9;                    // up to the neck's waist, 36 units (at 270 wide) above the picture's lower edge
    var sx0 = 60, sy0 = RLT + 30, kx = sx0 + RX + 1.2 * KB, ky = sy0 - RLT;    // the knot
    var C0 = [sx0, sy0], C1 = [sx0 - 5, sy0 - RLT * 0.33], C2 = [kx + 5, sy0 - RLT * 0.66], C3 = [kx, ky];
    function cub(t, j) { var m = 1 - t; return m * m * m * C0[j] + 3 * m * m * t * C1[j] + 3 * m * t * t * C2[j] + t * t * t * C3[j]; }
    function dcub(t, j) { var m = 1 - t; return 3 * m * m * (C1[j] - C0[j]) + 6 * m * t * (C2[j] - C1[j]) + 3 * t * t * (C3[j] - C2[j]); }
    function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
    var NR = 80, rp = [], ri, rm = '', shp = '';
    for (ri = 0; ri <= NR; ri++) {
      var rt = ri / NR, dx = dcub(rt, 0), dy = dcub(rt, 1), dl = Math.sqrt(dx * dx + dy * dy) || 1;
      var cphi = Math.cos(Math.PI * sm((rt - 0.50) / 0.24));   // ONE slow half-turn in its upper half (two short ones read as a string of beads)
      rp.push({ x: cub(rt, 0), y: cub(rt, 1), nx: dy / dl, ny: -dx / dl, c: cphi, h: RW / 2 * Math.max(Math.abs(cphi), 0.24) });   // (nx, ny) points to the window side (left)
      if (rt <= 0.5) shp += (ri ? 'L' : 'M') + (rp[ri].x + 3.2 + 20 * rt).toFixed(1) + ' ' + (rp[ri].y + 4 + 26 * rt).toFixed(1);
    }
    function quad(a, b, f0, f1, fill) {   // a strip of the ribbon between two samples, from f0 to f1 of its half-width (1 = window side, -1 = far side)
      function P(q, f) { return (q.x + q.nx * q.h * f).toFixed(2) + ' ' + (q.y + q.ny * q.h * f).toFixed(2); }
      return '<path d="M' + P(a, f0) + 'L' + P(b, f0) + 'L' + P(b, f1) + 'L' + P(a, f1) + 'Z" fill="' + fill + '" stroke="' + fill + '" stroke-width=".3"/>';
    }
    function rgb(c, k) { return 'rgb(' + Math.round(c[0] * k) + ',' + Math.round(c[1] * k) + ',' + Math.round(c[2] * k) + ')'; }
    for (ri = 0; ri < NR; ri++) {
      var qa = rp[ri], qb = rp[ri + 1], cc = (qa.c + qb.c) / 2, ac = Math.abs(cc), lit = 0.80 + 0.20 * ac;
      if (cc >= 0) {   // the satin face: a band of light a little to the window side, a darker woven edge on the far side
        rm += quad(qa, qb, 1, -1, rgb([250, 241, 237], lit)) + quad(qa, qb, 0.8, -0.35, 'rgba(255,253,251,' + (0.8 * ac).toFixed(2) + ')') + quad(qa, qb, -0.72, -1, 'rgba(205,172,178,' + (0.24 * ac + 0.06).toFixed(2) + ')');   // FLAT: a wide soft band of light and only a narrow darker edge (a bright middle between two dark edges read as a tube)
      } else {         // its back: only a little duller
        rm += quad(qa, qb, 1, -1, rgb([240, 228, 225], lit)) + quad(qa, qb, 0.7, -0.3, 'rgba(252,246,243,' + (0.5 * ac).toFixed(2) + ')') + quad(qa, qb, -0.72, -1, 'rgba(200,168,174,' + (0.24 * ac + 0.06).toFixed(2) + ')');
      }
    }
    var wst = 19.5 * KB, kn = Math.max(0.82, KB);
    var tie =   // the band round the neck, the knot, one short free end
      '<path d="M' + (kx - wst / 2 - 0.6).toFixed(1) + ' ' + (ky - 1.6).toFixed(1) + ' Q' + kx.toFixed(1) + ' ' + (ky + 2.2).toFixed(1) + ' ' + (kx + wst / 2 + 0.6).toFixed(1) + ' ' + (ky - 0.4).toFixed(1) + '" stroke="rgba(96,14,30,.42)" stroke-width="' + (6.4 * kn).toFixed(1) + '" transform="translate(.5 1.5)"/>' +
      '<path d="M' + (kx - wst / 2 - 0.6).toFixed(1) + ' ' + (ky - 1.6).toFixed(1) + ' Q' + kx.toFixed(1) + ' ' + (ky + 2.2).toFixed(1) + ' ' + (kx + wst / 2 + 0.6).toFixed(1) + ' ' + (ky - 0.4).toFixed(1) + '" stroke="#eaddd9" stroke-width="' + (5.6 * kn).toFixed(1) + '"/>' +
      '<path d="M' + (kx - wst / 2 - 0.2).toFixed(1) + ' ' + (ky - 2.6).toFixed(1) + ' Q' + kx.toFixed(1) + ' ' + (ky + 1.2).toFixed(1) + ' ' + (kx + wst / 2 + 0.2).toFixed(1) + ' ' + (ky - 1.4).toFixed(1) + '" stroke="#fffbf8" stroke-width="' + (2.2 * kn).toFixed(1) + '"/>' +
      '<path d="M' + (kx + 2.4).toFixed(1) + ' ' + (ky + 2).toFixed(1) + ' q' + (7 * kn).toFixed(1) + ' ' + (5 * kn).toFixed(1) + ' ' + (5.2 * kn).toFixed(1) + ' ' + (15 * kn).toFixed(1) + '" stroke="rgba(96,14,30,.3)" stroke-width="' + (5.6 * kn).toFixed(1) + '" transform="translate(1 1.6)"/>' +
      '<path d="M' + (kx + 2.4).toFixed(1) + ' ' + (ky + 2).toFixed(1) + ' q' + (7 * kn).toFixed(1) + ' ' + (5 * kn).toFixed(1) + ' ' + (5.2 * kn).toFixed(1) + ' ' + (15 * kn).toFixed(1) + '" stroke="#ecdcd9" stroke-width="' + (5.4 * kn).toFixed(1) + '"/>' +
      '<path d="M' + (kx + 1.9).toFixed(1) + ' ' + (ky + 2).toFixed(1) + ' q' + (7 * kn).toFixed(1) + ' ' + (5 * kn).toFixed(1) + ' ' + (5.2 * kn).toFixed(1) + ' ' + (15 * kn).toFixed(1) + '" stroke="#fbf3f0" stroke-width="' + (2.2 * kn).toFixed(1) + '"/>' +
      '<ellipse cx="' + (kx + 0.4).toFixed(1) + '" cy="' + (ky + 1.2).toFixed(1) + '" rx="' + (4.9 * kn).toFixed(1) + '" ry="' + (4.1 * kn).toFixed(1) + '" fill="rgba(96,14,30,.35)" transform="translate(.6 1.2)"/>' +
      '<ellipse cx="' + (kx + 0.4).toFixed(1) + '" cy="' + (ky + 1.2).toFixed(1) + '" rx="' + (4.9 * kn).toFixed(1) + '" ry="' + (4.1 * kn).toFixed(1) + '" fill="#f3e6e2"/>' +
      '<ellipse cx="' + (kx - 0.8).toFixed(1) + '" cy="' + (ky + 0.1).toFixed(1) + '" rx="' + (2.5 * kn).toFixed(1) + '" ry="' + (1.7 * kn).toFixed(1) + '" fill="#fffdfb"/>';
    img(A + 'balloon-red.webp', 'balimg', 'left:' + (RX - B.w * 0.515) + 'px;top:' + (-B.rl - bh + 9) + 'px;width:' + B.w + 'px;height:' + bh.toFixed(1) + 'px', sway);
    svg('<defs><filter id="rbblur" x="-60%" y="-10%" width="220%" height="120%"><feGaussianBlur stdDeviation="1.7"/></filter>' +
        '<linearGradient id="rbfade" gradientUnits="userSpaceOnUse" x1="0" y1="' + (sy0 - 5) + '" x2="0" y2="' + (sy0 - RLT * 0.5).toFixed(1) + '"><stop offset="0" stop-color="#5a1022" stop-opacity="0"/><stop offset=".14" stop-color="#5a1022" stop-opacity=".42"/><stop offset="1" stop-color="#5a1022" stop-opacity="0"/></linearGradient>' +
        // the ribbon's first units melt into the stub that comes out from under the wax (its square end and its shadow lay on the stub: "a small grey collar")
        '<linearGradient id="rbendg" gradientUnits="userSpaceOnUse" x1="0" y1="' + (sy0 + 0.5) + '" x2="0" y2="' + (sy0 - 2.5) + '"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>' +
        '<mask id="rbend" maskUnits="userSpaceOnUse" x="-80" y="-80" width="360" height="' + (RLT + 260).toFixed(0) + '"><rect x="-80" y="-80" width="360" height="' + (RLT + 260).toFixed(0) + '" fill="url(#rbendg)"/></mask></defs>' +
        '<path d="' + shp + '" stroke="url(#rbfade)" stroke-width="' + (RW * 0.92) + '" filter="url(#rbblur)"/><g mask="url(#rbend)">' + rm + '</g>' + tie,
      120, RLT + 60, sway, 'position:absolute;left:' + (-sx0) + 'px;top:' + (-sy0) + 'px;overflow:visible');
    // ---- the finale's balloons: they rise from under the stage, behind the card (z 6 < the risen card's 7)
    [['pink', 'fb fb1', 7], ['red', 'fb fb2', -9], ['pink', 'fb fb3', 4]].forEach(function (x) {
      var d = el('div', x[1], null, cam), k = x[2];
      // its ribbon hangs from the knot and trails a little (drawn first, so the balloon's knot covers its start)
      var fp = 'M50 0 C' + (50 + k) + ' 26 ' + (50 - k * 1.4) + ' 54 ' + (50 + k * 0.6) + ' 84 S' + (50 - k) + ' 122 ' + (50 + k * 0.3) + ' 140';   // 24 Dec: the same flat satin ribbon as the red balloon's, not a thread
      svg('<path d="' + fp + '" stroke="rgba(110,30,50,.22)" stroke-width="4.4" transform="translate(1 1.2)"/>' +
          '<path d="' + fp + '" stroke="#eee0dc" stroke-width="4"/>' +
          '<path d="' + fp + '" stroke="#fffaf8" stroke-width="1.7" transform="translate(-.5 0)"/>', 100, 140, d);
      img(A + 'balloon-' + x[0] + '.webp', null, null, d);
    });

    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes up (one flat colour, no gradient); under the envelope (z 1): the envelope stays in the light (series, fresh eye 5 Dec)

    var hint = el('div', 'hint', 'top:' + L.hintY + 'px;font-size:' + L.hintSize + 'px;left:' + (L.env.cx - 300) + 'px;right:auto;width:600px', stageEl);
    var coarse = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    hint.textContent = (coarse ? 'Tap' : 'Click') + ' the envelope to open';

    state.face = face; state.card = card;
    scaleStage();
    whenReady(face);
  }

  /* ---------- states ---------- */
  function clearTimers() { state.timers.forEach(clearTimeout); state.timers = []; }
  function later(fn, ms) { state.timers.push(setTimeout(fn, ms)); }
  function controls(show) { if (ctl) ctl.classList.toggle('show', !!show); if (!show) closeChoice(); }

  function arrive() {   // the envelope is dropped onto the cloth (already sealed); called only when its pictures are decoded
    clearTimers();
    state.landed = false; state.opened = false; state.finished = false;
    stageEl.classList.remove('open', 'landed', 'still', 'instant', 'done', 'arrive', 'wait');
    controls(false);
    void stageEl.offsetWidth;
    stageEl.classList.add('arrive');
    demoMark(true);
    later(function () {
      state.landed = true; stageEl.classList.add('landed');
      if (state.pending) { state.pending = false; open(); }
    }, T.landed);
    if (state.autoplay) later(open, T.autoplay);
  }
  function still() {    // reduced motion: the sealed envelope already lies on the cloth
    clearTimers();
    stageEl.classList.remove('open', 'arrive', 'instant', 'done', 'wait');
    stageEl.classList.add('still', 'landed');
    state.landed = true; state.opened = false; state.finished = false;
    controls(false);
    demoMark(true);
  }
  function open() {
    if (state.opened || !state.ready) return;
    if (!state.landed) { state.pending = true; stageEl.classList.add('wait'); return; }
    state.opened = true;
    stageEl.classList.remove('wait');
    scaleStage();
    if (state.reduce) stageEl.classList.add('instant');
    stageEl.classList.add('open');
    demoMark(false);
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
  var FACE_FONTS = { a: ["400 30px 'Shrikhand'", "400 30px 'Oooh Baby'", "600 16px 'Figtree'", "700 16px 'Figtree'"] };
  function preload() {  // the arrival never starts with a half-loaded scene or envelope; the finale's pictures load meanwhile
    var S = state.L.scene, v = designOf(state.data.v);
    var first = IMAGES.concat(['bg' + S.sfx + '.jpg', 'front-' + v + '.jpg']);
    LATE.forEach(loadOne);
    var fonts = document.fonts && document.fonts.load ? Promise.all(FACE_FONTS[v].map(function (f) { return document.fonts.load(f); }).concat([document.fonts.ready])) : Promise.resolve();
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
    return yes ? who + 'Count me in' + when + ' for Galentine\u2019s ' + d.t + '. Can\u2019t wait!'
               : who + 'Thank you for inviting me to Galentine\u2019s ' + d.t + '. Sorry, I can\u2019t make it \u2014 have the best time!';
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function stamp(y, mo, d, h, mi) { return '' + y + pad(mo) + pad(d) + 'T' + pad(h) + pad(mi) + '00'; }
  function eventTimes(d) { // floating local time; 3 hours by default (a brunch, a dinner, a girls' night)
    var p = dp(d.d);
    if (!d.tm) { var nx = new Date(Date.UTC(p.y, p.m - 1, p.d + 1)); return { allDay: true, start: '' + p.y + pad(p.m) + pad(p.d), end: '' + nx.getUTCFullYear() + pad(nx.getUTCMonth() + 1) + pad(nx.getUTCDate()) }; }
    var t = d.tm.split(':').map(Number);
    var s = new Date(Date.UTC(p.y, p.m - 1, p.d, t[0], t[1])), e = new Date(s.getTime() + 3 * 3600 * 1000);   // 3 hours
    return { allDay: false, start: stamp(p.y, p.m, p.d, t[0], t[1]), end: stamp(e.getUTCFullYear(), e.getUTCMonth() + 1, e.getUTCDate(), e.getUTCHours(), e.getUTCMinutes()) };
  }
  function icsEsc(s) { return String(s || '').replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function evTitle(d) { return 'Galentine\u2019s ' + d.t; }
  function eventDetails(d) {
    var a = [];
    if (d.sc) a.push(d.sc);
    if (d.dc) a.push('Dress code: ' + d.dc);
    if (d.h) a.push('Hosted by ' + d.h);
    if (d.n) a.push(d.n);
    var r = rsvpText(d); if (r) a.push(r + (d.c ? ' \u2014 ' + d.c : ''));
    return a.join('\n');
  }
  function icsFile(d) {
    var t = eventTimes(d), now = new Date();
    var dtstamp = now.getUTCFullYear() + pad(now.getUTCMonth() + 1) + pad(now.getUTCDate()) + 'T' + pad(now.getUTCHours()) + pad(now.getUTCMinutes()) + pad(now.getUTCSeconds()) + 'Z';
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//WishberrystudioGifts//Invitation//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
      'UID:' + Date.now().toString(36) + Math.random().toString(36).slice(2) + '@wishberrystudiogifts.github.io', 'DTSTAMP:' + dtstamp,
      t.allDay ? 'DTSTART;VALUE=DATE:' + t.start : 'DTSTART:' + t.start, t.allDay ? 'DTEND;VALUE=DATE:' + t.end : 'DTEND:' + t.end,
      'SUMMARY:' + icsEsc(evTitle(d))];
    if (d.p) L.push('LOCATION:' + icsEsc(d.p));
    var det = eventDetails(d); if (det) L.push('DESCRIPTION:' + icsEsc(det));
    L.push('END:VEVENT', 'END:VCALENDAR');
    return L.join('\r\n') + '\r\n';
  }
  function googleCal(d) {
    var t = eventTimes(d);
    return 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(evTitle(d)) +
      '&dates=' + t.start + '/' + t.end + (d.p ? '&location=' + encodeURIComponent(d.p) : '') + '&details=' + encodeURIComponent(eventDetails(d));
  }
  function mapsUrl(place) {
    return isApple() ? 'https://maps.apple.com/?q=' + encodeURIComponent(place) : 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place);
  }

  var choiceEl = null;
  // 29 Dec 2026: while the reply form is open it has the whole window and the other buttons wait (shared/rsvp.css, .rsvpopen)
  function formOpen(on) { if (ctl) ctl.classList.toggle('rsvpopen', on); }
  function closeChoice() {
    if (choiceEl) { choiceEl.innerHTML = ''; choiceEl.hidden = true; }
    formOpen(false);
    if (ctl && ctl.classList.contains('chopen')) { ctl.classList.remove('chopen'); if (state.opened) scaleStage(); }   // the when/where block is back: keep the card above it
  }
  function choiceOpen() { choiceEl.hidden = false; if (ctl) ctl.classList.add('chopen'); }
  function showChoice(title, items) {
    if (!choiceEl) return;
    choiceEl.innerHTML = ''; formOpen(false);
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
    choiceOpen();
  }
  /* Guest list (shared/rsvp.js, 2 Dec 2026): with a list id in the invitation the reply is saved on the host's list;
     if that cannot be done, the old message (text / e-mail) is offered instead, so a reply is never lost. */
  function madeByOn(d) { return d.mb !== '0'; }
  function listingUrl() { return CFG.listingUrl || CFG.shopUrl || ''; }
  function rsvp(yes) {
    var d = state.data;
    if ((d.ev || state.demo) && window.WBRsvp) {
      choiceEl.innerHTML = ''; choiceOpen(); formOpen(true);
      var holder = el('div', 'rsvpform', null, choiceEl);
      // the one thing guests are asked (q, the host's choice on the buyer page) and the buyer's optional "made by" note (mb)
      var o = { inBox: true, event: d.ev, demo: state.demo, preset: yes, host: d.r || '', date: d.d || '', yesText: 'Count me in', noText: 'Can\u2019t make it',
        madeBy: madeByOn(d) && listingUrl() ? { url: listingUrl() } : undefined,
        fallback: function (a) { messageReply(a.yes); } };
      if (d.q === 'b') { o.words = 'bring'; o.wishLabel = 'What are you bringing? (optional)'; o.wishPlaceholder = 'Prosecco, dessert, my best playlist\u2026'; }
      else if (d.q === 'd') { o.words = 'drink'; o.wishLabel = 'Your go-to drink? (optional)'; o.wishPlaceholder = 'Aperol spritz, mocktail, coffee\u2026'; }
      else o.wishLabel = 'A note for ' + (d.r || 'the host') + ' (optional)';
      // 23 Dec 2026: a guest who can't come is not asked what she is bringing - she gets a note field instead
      if (d.q === 'b' || d.q === 'd') { o.noWishLabel = 'A note for ' + (d.r || 'the host') + ' (optional)'; o.noWishPlaceholder = 'So sorry to miss it\u2026'; }
      WBRsvp.form(holder, o);
      var x = el('button', 'cbtn ghost', null, choiceEl); x.type = 'button'; x.textContent = 'Close'; x.addEventListener('click', closeChoice);
      return;
    }
    messageReply(yes);
  }
  function messageReply(yes) {
    var d = state.data, kind = contactKind(d.c), msg = rsvpMessage(d, yes);
    var items = [];
    if (kind === 'phone') {
      var num = d.c.replace(/[^\d+]/g, ''), digits = num.replace(/\D/g, '').replace(/^00/, '');
      items.push({ label: 'Text message', href: 'sms:' + num + '?&body=' + encodeURIComponent(msg) });
      if (digits.length >= 8) items.push({ label: 'WhatsApp', href: 'https://wa.me/' + digits + '?text=' + encodeURIComponent(msg), blank: true });
    } else if (kind === 'email') {
      items.push({ label: 'Email', href: 'mailto:' + encodeURIComponent(d.c).replace(/%40/g, '@') + '?subject=' + encodeURIComponent('RSVP: ' + evTitle(d)) + '&body=' + encodeURIComponent(msg) });
    }
    if (!items.length) return;
    showChoice(yes ? 'Tell ' + (d.r || 'the host') + ' you\u2019re coming \u2014 your reply is ready to send:' : 'Let ' + (d.r || 'the host') + ' know \u2014 your reply is ready to send:', items);
  }
  function calendar() {
    var d = state.data, url = null;
    try { url = URL.createObjectURL(new Blob([icsFile(d)], { type: 'text/calendar;charset=utf-8' })); } catch (e) {}
    var items = [];
    if (url) items.push({ label: isApple() ? 'Apple Calendar' : 'Calendar file (.ics)', href: url, download: 'galentines.ics' });
    items.push({ label: 'Google Calendar', href: googleCal(d), blank: true });
    showChoice('Add the party to your calendar:', items);
  }
  function buildControls(d) {
    if (!ctl) return;
    ctl.innerHTML = ''; formOpen(false);
    choiceEl = el('div', 'choice', null, ctl); choiceEl.hidden = true;
    var rows = el('div', 'crows', null, ctl);
    whenWhere(d, rows);
    var kind = contactKind(d.c);
    if (kind || ((d.ev || state.demo) && window.WBRsvp)) {
      var r1 = el('div', 'crow', null, rows);
      var y = el('button', 'cbtn yes', null, r1); y.type = 'button'; y.textContent = 'Count me in'; y.addEventListener('click', function () { rsvp(true); });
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
    if (listingUrl() && madeByOn(d)) { var s = el('a', 'cbtn shop', null, r3); s.textContent = state.demo ? 'Get this invitation on Etsy' : 'Send an invitation like this'; s.href = listingUrl(); s.target = '_blank'; s.rel = 'noopener'; }
  }
  /* the demo's own mark: a small pill at the top - what this page is, and the way to the listing. It is there while the
     envelope waits; once the invitation is opened it goes (it stood over the card's top and over the reply box on a short
     phone) - the way to the listing is then the last button under the card. */
  function demoMark(on) { var t = document.getElementById('demotag'); if (t) t.classList.toggle('off', !on); }
  function demoTag(on) {
    var t = document.getElementById('demotag');
    if (!on) { if (t) t.remove(); return; }
    if (t) return;
    t = el('a', null, null, document.body); t.id = 'demotag';
    t.href = listingUrl() || '#'; t.target = '_blank'; t.rel = 'noopener';
    var a = el('span', 'dt1', null, t); a.textContent = 'Live demo';
    var b = el('span', 'dt2', null, t); b.textContent = 'Make it yours on Etsy \u2192';
  }
  /* The big WHEN / WHERE block (from the 20 Dec 2026 invitation): real text above the reply buttons, shown with the
     controls after the finale. It is the first part of .crows, so placeControls keeps the settled card above it exactly as it
     does for the buttons. "Sat · Feb 13 · 11:00 AM" / the place. */
  function whenWhere(d, parent) {
    var l1 = '';
    if (d.d) { var p = dp(d.d); l1 = DAYS[p.wd].slice(0, 3) + ' \u00b7 ' + MONTHS[p.m - 1].slice(0, 3) + ' ' + p.d + (d.tm ? ' \u00b7 ' + fmtTime(d.tm) : ''); }
    var l2 = '';   // two lines only (when + where): a third line cost the card 4% of its size (20 Dec 2026)
    if (!l1 && !l2 && !d.p) return null;
    var box = el('div', 'wwhen', null, parent);
    [[l1, 'w1'], [l2, 'w2'], [d.p, 'w3']].forEach(function (x) { if (x[0]) { var e = el('p', x[1], null, box); e.textContent = x[0]; } });
    return box;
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
    state.autoplay = h.autoplay; state.ready = false; state.pending = false; state.demo = h.demo;
    demoTag(h.demo);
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
