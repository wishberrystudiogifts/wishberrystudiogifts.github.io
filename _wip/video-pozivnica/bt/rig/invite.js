/* 40th birthday invitation "The Greatest Hits" — guest view + shared codec (11 Dec 2026). Fifth of the birthday SERIES
   (built from the fourth, 80th): the landscape envelope, the wax seal pressed in front of the guest and the card that turns
   upright are the series' signature (geometry and timing unchanged, so the video template stays the same); the scene,
   palette, paper, wax, face, fonts and the finale belong to this number.
   ONE story — forty years of greatest hits, a night with friends:
     1. ARRIVAL  — night, on deep petrol-teal felt like a turntable mat: a record with a tangerine label, two old fashioned
                   cocktails, a copper jigger, warm city lights far away. A tangerine envelope is dropped onto it, a drop of
                   petrol-teal wax falls on the point of the flap, a copper stamp with an amber handle comes down, presses and
                   lifts: 40 stays in the wax, inside a ring of record grooves. "You're invited" writes in teal ink.
     2. OPENING  — tap: the flap lifts with its seal, the invitation slides out of the pocket lying on its side, rises from
                   the table and turns upright.
     3. THE RECORD SPINS — the record printed on the card spins up like a turntable starting, then slows and stops with the
                   40 upright; the lamp's sheen on the grooves stays where it is (it does not turn with the record - that is
                   what makes it read as vinyl); one sweep of light crosses the 40. No particles of any kind.
     4. THE CARD — it steps forward and the details write in.
   SPIN (below) is the ONLY definition of the finale: the base video is recorded from this page (render_series.js), so page
   and video cannot differ. Details arrive inside the link (#m=...), are decoded in the browser and only ever inserted with
   textContent, so a crafted link cannot inject markup. Animation = CSS (transform / opacity only; one z-index step when the
   invitation leaves the envelope). This file builds the scene and switches the states. */
(function () {
  'use strict';
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  var AGE = String(CFG.age || '40'), WORD = 'Forty';
  var LIMITS = { k: 46, s: 26, t: 22, y: 4, h: 40, d: 10, tm: 5, p: 100, sc: 70, dc: 36, n: 64, r: 30, c: 40, rd: 10, ev: 22 };
  var DEF = { k: 'Please join us to celebrate', s: 'The Greatest Hits of', t: 'Michael' };
  var DESIGNS = { a: { name: 'The Greatest Hits', paper: false } };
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
    if (!/^\d{4}$/.test(o.y)) o.y = '';
    if (!/^[A-Za-z0-9_-]{22}$/.test(o.ev)) o.ev = ''; // guest list id (shared/rsvp.js)
    o.h = o.h.replace(/^hosted\s+by\s+/i, '');
    o.v = typeof d.v === 'string' && Object.prototype.hasOwnProperty.call(DESIGNS, d.v) ? d.v : '';
    return o;
  }
  function full(d) { // what the invitation shows: defaults for the two heading lines
    var x = {}; Object.keys(d).forEach(function (k) { x[k] = d[k]; });
    if (!x.k) x.k = DEF.k;
    if (!x.s) x.s = DEF.s;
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
  window.InviteCodec = { encode: encode, decode: decode, clean: clean, full: full, limits: LIMITS, defaults: DEF, designs: DESIGNS, defaultDesign: DEF_DESIGN, age: AGE, fmtDate: fmtDate, fmtTime: fmtTime, fmtShort: fmtShort, rsvpText: rsvpText };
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


  /* ---------- the finale "the record spins" (one definition for the page AND the video: the base video is this page) ----------
     Card units (480 x 672). The record (disc.webp, box DISC) turns clockwise: it starts from rest at SPIN.at, is at full speed
     by about a third of the way, then slows and stops at SPIN.stop exactly upright (a whole number of turns, SPIN.turns). While
     it is fast, its motion-blurred twin (disc-blur.webp) takes over, so the video never shows a strobing number. The sheen
     (vsheen.webp) does not turn. At SPIN.stop one sweep of light crosses the number (0.5 s, invite.css .sweep, masked by
     num-40.webp). Everything is over by 4.45 s - the words come at 4.5 s. Times are mirrored in invite.css (.open .drot,
     .dblur, .sweep i). */
  var SPIN = { at: 2.75, stop: 3.95, turns: 3 };
  var DISC = { x: 128, y: 46, w: 224, h: 224 };   // the box of disc.webp / disc-blur.webp / vsheen.webp / num-40.webp (672 x 672 px = x3)
  window.GreatestHitsFinale = { spin: SPIN, disc: DISC };   // read by the checks in _wip/rodjendan-40/tools

  /* ---------- the invitation face: paper in the picture; the record (spinning on the guest page) and the words over it ---------- */
  function buildFace(parent, data, print, live) {
    var v = designOf(data.v);
    var face = el('div', 'iface d-' + v, null, parent);
    img(A + (print ? 'print-' : 'front-') + v + '.jpg', 'art', null, face);
    // VIDEO INVITE: a gold hairline frame that draws itself (two halves from the top centre to the bottom centre), the
    // watercolor anemones over it (they break the top line), one sweep of light when the line closes
    var NS = 'http://www.w3.org/2000/svg', sv = document.createElementNS(NS, 'svg');
    sv.setAttribute('class', 'frame'); sv.setAttribute('viewBox', '0 0 480 672');
    sv.innerHTML = '<defs><linearGradient id="gf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B98C3C"/><stop offset=".22" stop-color="#F1DC9E"/><stop offset=".45" stop-color="#C39647"/><stop offset=".7" stop-color="#EBD28C"/><stop offset="1" stop-color="#B28435"/></linearGradient></defs>' +
      '<path class="fr" pathLength="1" d="M240 20 H442 V38 H460 V634 H442 V652 H240" /><path class="fr" pathLength="1" d="M240 20 H38 V38 H20 V634 H38 V652 H240" />' +
      '<path class="fr2" pathLength="1" d="M240 26 H436 V44 H454 V628 H436 V646 H240" /><path class="fr2" pathLength="1" d="M240 26 H44 V44 H26 V628 H44 V646 H240" />' +
      '<g class="cdots" fill="url(#gf)"><path d="M451 23.5 l2.2 5.3 5.3 2.2 -5.3 2.2 -2.2 5.3 -2.2 -5.3 -5.3 -2.2 5.3 -2.2z"/><path d="M29 23.5 l2.2 5.3 5.3 2.2 -5.3 2.2 -2.2 5.3 -2.2 -5.3 -5.3 -2.2 5.3 -2.2z"/><path d="M451 633.5 l2.2 5.3 5.3 2.2 -5.3 2.2 -2.2 5.3 -2.2 -5.3 -5.3 -2.2 5.3 -2.2z"/><path d="M29 633.5 l2.2 5.3 5.3 2.2 -5.3 2.2 -2.2 5.3 -2.2 -5.3 -5.3 -2.2 5.3 -2.2z"/></g>';
    face.appendChild(sv);
    img(A + 'flora.webp', 'flora', null, face);
    if (live) { var sw = el('div', 'sweep', 'left:0;top:0;width:480px;height:672px', face); el('i', null, null, sw); el('b', 's2', null, sw); el('b', 's3', null, sw); img(A + 'glint.webp', 'fglint', null, face); img(A + 'glint.webp', 'fglint g2', null, face); }
    // .itxt is the box the details must fit (fitFace and the video maker shrink everything in it together); the first line is
    // its first row (40th: under the record); the year on the record's label is its child too, placed absolutely (px size)
    var txt = el('div', 'itxt', null, face);
    var inner = el('div', 'iin', null, txt);
    var top = el('div', 'itop', null, inner); top.textContent = data.k;
    if (data.y) { var yrs = el('div', 'iyrs', null, inner); yrs.textContent = yearsLine(data.y); }   // "EST. 1987" on the label, under the 40
    function line(cls, text) { if (!text) return null; var e = el('div', cls, null, inner); e.textContent = text; if (cls === 'rsvp' || cls === 'sched') e.setAttribute('data-text', text); return e; }
    line('scr', data.s);
    line('title', data.t);
    var orn = el('div', 'orn', null, inner); el('i', null, null, orn);   // two hairlines and a little level meter of five bars between them
    for (var ob = 0; ob < 5; ob++) el('b', 'b' + ob, null, orn);
    el('i', null, null, orn);
    line('date', fmtDate(data.d));
    line('time', fmtTime(data.tm));
    line('place', data.p);
    line('sched', keepTogether(data.sc));
    line('dress', data.dc);
    line('note', data.n);
    var r = rsvpText(data);
    line('rsvp', r && data.h ? r + '  \u00b7  Hosted by ' + data.h : (r || (data.h ? 'Hosted by ' + data.h : '')));
    line('contact', data.c);
    return { root: face, txt: txt, inner: inner };
  }
  function yearsLine(y) { return 'Est. ' + y; }
  // a schedule like "3:00 Afternoon tea · 4:00 Toasts & stories · 5:00 Cake" must not break inside a part (series, 6 Dec): the words of
  // each short part are held together (no-break spaces), so a line can only break at a dot
  function keepTogether(t) {
    if (!t || t.indexOf(' \u00b7 ') < 0) return t;
    return t.split(' \u00b7 ').map(function (p) { return p.length <= 24 ? p.replace(/ /g, '\u00a0') : p; }).join(' \u00b7 ');
  }
  /* ---------- fitting the details (80th, 9 Dec, phase 2): guests are 60-90 years old, so the LARGEST type that fits wins ----------
     Sizes are tried from FIT.max down: at each size every dotted line (schedule, RSVP) that does not fit on one line breaks
     at EVERY dot (breakAtDot, all-or-nothing), the name gets its largest em that keeps its INK in x 78..402 (flourishes
     included), and the first size at which everything fits the zone (.itxt: y 270..590, x 78..402) is kept. Before going
     under FIT.keep px the name gives way first (down to FIT.nameMin em). The chosen size is set on .iin in px - not on .itxt
     - so the video maker's measuring frame (which refits .itxt from 10 px down) reads exactly these lines: guest page = face =
     print = video. */
  var FIT = { max: 11, keep: 9.25, min: 6.5, step: 0.25, name: 6.2, nameMin: 4.8 };
  var measureCtx = null;
  function nameNeed(t) {   // half-width of the name's ink per px of font size, from the centre (advance-centred)
    measureCtx = measureCtx || document.createElement('canvas').getContext('2d');
    measureCtx.font = "400 100px 'Young Serif', Georgia, serif";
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
     of table: upright for phones, 4:3 for wide screens. The envelope (430 x 312 units, landscape) lies on the napkin
     with the table's own perspective: tilt = how far the table leans away from the lens. */
  var ENV = { W: 430, H: 312, seal: [215, 168], c0: 400 / 672, out: 300, P: 2400 };
  var SCENES = { tall: { sfx: '', w: 1152, h: 2048 }, wide: { sfx: '-land', w: 1728, h: 1296 } };
  /* env: e = size of the envelope on the table, (cx, cy) = where it lies; drop: where it is let go (offset up the
     screen, its size and turn there); mid: where the invitation stands for the finale; fin: where it settles
     (s = size, cx = centre, bottom = lower edge) - moved up, and made smaller only if it must, so the buttons never
     cover it. Nothing else lies beside the envelope (nothing moves at the landing). The numbers are the series' own, unchanged
     (series signature: the video template's geometry depends on them). */
  var LAYOUTS = {
    port: { W: 600, H: 1100, scene: SCENES.tall, sk: 0.5372, sx: -9.4, sy: 0,
      env: { e: 1.24, cx: 300, cy: 668, tilt: 30 }, drop: { y: -250, s: 1.3, rot: -7 },
      mid: { s: 0.86, cx: 300, cy: 600 }, fin: { s: 1.12, cx: 300, bottom: 934 }, hintY: 846, hintSize: 19, stamp: 92 },
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.6945, sx: 0, sy: 0,
      env: { e: 1.16, cx: 611, cy: 576, tilt: 50 }, drop: { y: -280, s: 1.4, rot: 6 },
      mid: { s: 0.84, cx: 600, cy: 530 }, fin: { s: 1.02, cx: 600, bottom: 790 }, hintY: 842, hintSize: 17, stamp: 82 }
  };
  var IMAGES = ['env-dropshadow.png', 'env-pocket.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'drop.webp', 'stamp.webp', 'glint.webp', 'flora.webp'];
  var LATE = ['env-flapin.webp'];
  var STAMP_H = 896;   // stamp.webp is 240 x STAMP_H px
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
  // where the invitation stands for the finale and where it settles, in the envelope's own units (by then its sheet lies flat to the lens)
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
    var face = buildFace(card, data, false, true);
    buildSparkler(card, face);
    el('div', 'gloss', null, face.root);
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    var label = el('div', 'elabel', null, envF); label.textContent = '';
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
    var sw = L.stamp, sh = sw * STAMP_H / 240;   // 40th: copper head + amber handle (240 x STAMP_H); head width and contact point as in the series
    var st = img(A + 'stamp.webp', 'stamp', 'left:' + (sealC[0] - sw / 2) + 'px;top:' + (sealC[1] - sh + sw * 0.22) + 'px;width:' + sw + 'px;height:' + sh + 'px', cam);
    st.style.setProperty('--sup', (-(sealC[1] + sw * 0.22 + 120)).toFixed(1) + 'px');   // from / back to fully above the stage (opaque all the way)

    el('div', 'flick', null, cam);
    buildFlakes(cam, sealC, L);
    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes up (one flat colour, no gradient); under the envelope (z 1): the envelope stays in the light - darkened it turned olive (fresh eye 5 Dec)

    var hint = el('div', 'hint', 'top:' + L.hintY + 'px;font-size:' + L.hintSize + 'px;left:' + (L.env.cx - 300) + 'px;right:auto;width:600px', stageEl);
    var coarse = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    hint.textContent = (coarse ? 'Tap' : 'Click') + ' the envelope to open';

    state.face = face; state.card = card;
    scaleStage();
    whenReady(face);
  }

  /* ---------- BLACK TIE: gold-leaf flakes. (1) a few drift down through the whole film; (2) a burst flies out of the envelope when
     the flap opens. Deterministic (seeded), transform / opacity only. Each flake: .fk (x drift) > i (fall or arc) > b (tumble). */
  function buildFlakes(cam, sealC, L) {
    var seed = 20261215; function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    var SH = ['polygon(8% 12%,92% 0,100% 78%,30% 100%)', 'polygon(0 30%,60% 0,100% 55%,45% 100%)', 'polygon(15% 0,100% 20%,80% 100%,0 70%)', 'polygon(0 0,100% 35%,70% 100%,10% 80%)'];
    function flake(box, cls, size, blurpx) {
      var f = el('div', 'fk ' + cls, null, box), i = el('i', null, null, f), b = el('b', null, null, i);
      b.style.width = size.toFixed(1) + 'px'; b.style.height = (size * (0.55 + rnd() * 0.5)).toFixed(1) + 'px';
      b.style.clipPath = SH[Math.floor(rnd() * SH.length)];
      b.style.animationDuration = (0.9 + rnd() * 1.6).toFixed(2) + 's'; b.style.animationDelay = (-rnd() * 2).toFixed(2) + 's';
      if (blurpx) b.style.filter = 'blur(' + blurpx + 'px)';
      return { f: f, i: i, b: b };
    }
    var k, o, far = el('div', 'flakes far', null, cam), near = el('div', 'flakes near', null, cam);
    for (k = 0; k < 38; k++) {            // drifting down, whole film
      var big = k % 6 === 0, box = k % 3 === 0 ? near : far;
      o = flake(box, 'fall', big ? 16 + rnd() * 9 : 7.5 + rnd() * 7.5, big ? 1.6 : 0);
      var dur = 6.5 + rnd() * 5.5, x0 = rnd() * L.W;
      o.f.style.left = x0.toFixed(1) + 'px'; o.f.style.setProperty('--sx', ((rnd() - 0.5) * 150).toFixed(1) + 'px');
      o.f.style.animationDuration = dur.toFixed(2) + 's'; o.i.style.animationDuration = dur.toFixed(2) + 's';
      var dl = (-rnd() * dur).toFixed(2) + 's'; o.f.style.animationDelay = dl; o.i.style.animationDelay = dl;
      o.i.style.setProperty('--fh', (L.H + 80) + 'px');
    }
    var mx = L.env.cx, my = L.env.cy - 90;   // the envelope's mouth
    for (k = 0; k < 130; k++) {            // the burst
      o = flake(k % 3 === 0 ? near : far, 'burst', 7 + rnd() * 12, 0);
      var ang = -Math.PI / 2 + (rnd() - 0.5) * 2.5, pw = 150 + rnd() * 330;
      o.f.style.left = (mx + (rnd() - 0.5) * 220).toFixed(1) + 'px'; o.f.style.top = (my + (rnd() - 0.5) * 30).toFixed(1) + 'px';
      o.f.style.setProperty('--bx', (Math.cos(ang) * pw * 1.05).toFixed(1) + 'px');
      o.i.style.setProperty('--by', (Math.sin(ang) * pw * 1.25).toFixed(1) + 'px'); o.i.style.setProperty('--bf', (380 + rnd() * 420).toFixed(1) + 'px');
      var d = (0.5 + rnd() * 0.3).toFixed(2) + 's', du = (2.6 + rnd() * 1.6).toFixed(2) + 's';
      o.f.style.setProperty('--bd', d); o.f.style.setProperty('--bt', du);
    }
  }

  /* ---------- BLACK TIE (Nikola, 15 Dec 12:02): the gold frame is drawn by two SPARKLERS - a bright crackling head runs along each
     half of the outer line exactly where the line is being drawn (same path, same timing: 1.4 s from 2.75 s, cubic-bezier(.45,0,.3,1)),
     throwing sparks and leaving crackles behind; where the two meet at the bottom, a last burst. Deterministic, transform/opacity. */
  function buildSparkler(card, face) {
    var seed = 15122026; function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    function ease(x) {   // cubic-bezier(.45,0,.3,1): y for x
      var x1 = 0.45, y1 = 0, x2 = 0.3, y2 = 1, lo = 0, hi = 1, t = x, i;
      for (i = 0; i < 40; i++) { t = (lo + hi) / 2; var bx = 3 * (1 - t) * (1 - t) * t * x1 + 3 * (1 - t) * t * t * x2 + t * t * t; if (bx < x) lo = t; else hi = t; }
      return 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t;
    }
    var T0 = 2.75, D = 1.4, box = el('div', 'sparks', null, card);
    function spark(x, y, at, far) {
      var pop = rnd() < 0.34, a = rnd() * Math.PI * 2, d = (pop ? 4 + rnd() * 12 : 12 + rnd() * 30) * (far || 1);
      var e = el('i', pop ? 'spk pop' : 'spk', 'left:' + x.toFixed(2) + 'px;top:' + y.toFixed(2) + 'px', box);
      e.style.setProperty('--sx', (Math.cos(a) * d).toFixed(1) + 'px'); e.style.setProperty('--sy', (Math.sin(a) * d + (pop ? 2 : 7)).toFixed(1) + 'px');
      e.style.setProperty('--sr', (a * 180 / Math.PI).toFixed(1) + 'deg');
      e.style.animationDelay = (at + (pop ? rnd() * 0.34 : 0)).toFixed(3) + 's';
      e.style.animationDuration = (pop ? 0.26 + rnd() * 0.3 : 0.3 + rnd() * 0.34).toFixed(3) + 's';
    }
    var paths = face.root.querySelectorAll('.frame path.fr'), i, k, N = 160;
    for (k = 0; k < paths.length; k++) {
      var p = paths[k], len = p.getTotalLength();
      var hd = el('div', 'sphead', null, box); hd.style.offsetPath = "path('" + p.getAttribute('d') + "')"; el('b', null, null, hd); el('u', null, null, hd);
      for (i = 0; i < N; i++) { var u = (i + rnd()) / N, pt = p.getPointAtLength(ease(u) * len); spark(pt.x, pt.y, T0 + u * D); }
    }
    for (i = 0; i < 44; i++) spark(240, 652, T0 + D - 0.03 + rnd() * 0.08, 1.7);
  }

  /* ---------- states ---------- */
  function clearTimers() { state.timers.forEach(clearTimeout); state.timers = []; }
  function later(fn, ms) { state.timers.push(setTimeout(fn, ms)); }
  function controls(show) { if (ctl) ctl.classList.toggle('show', !!show); if (!show) closeChoice(); }

  function arrive() {   // the envelope is dropped onto the napkin and sealed; called only when its pictures are decoded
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
  function still() {    // reduced motion: the sealed envelope already lies on the napkin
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
  var FACE_FONTS = { a: ["400 30px 'Young Serif'", "400 30px 'Grand Hotel'", "500 16px 'Space Grotesk'", "600 16px 'Space Grotesk'"] };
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
    return yes ? who + 'Yes, I\u2019ll be there' + when + ' to celebrate ' + d.t + '. Looking forward to the celebration!'
               : who + 'Thank you for the invitation to ' + d.t + '\u2019s ' + AGE + 'th birthday celebration. Sorry, I can\u2019t make it \u2014 please give ' + d.t + ' a big hug from me!';
  }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function stamp(y, mo, d, h, mi) { return '' + y + pad(mo) + pad(d) + 'T' + pad(h) + pad(mi) + '00'; }
  function eventTimes(d) { // floating local time; 4 hours by default (an afternoon celebration)
    var p = dp(d.d);
    if (!d.tm) { var nx = new Date(Date.UTC(p.y, p.m - 1, p.d + 1)); return { allDay: true, start: '' + p.y + pad(p.m) + pad(p.d), end: '' + nx.getUTCFullYear() + pad(nx.getUTCMonth() + 1) + pad(nx.getUTCDate()) }; }
    var t = d.tm.split(':').map(Number);
    var s = new Date(Date.UTC(p.y, p.m - 1, p.d, t[0], t[1])), e = new Date(s.getTime() + 4 * 3600 * 1000);   // an afternoon celebration: 4 hours
    return { allDay: false, start: stamp(p.y, p.m, p.d, t[0], t[1]), end: stamp(e.getUTCFullYear(), e.getUTCMonth() + 1, e.getUTCDate(), e.getUTCHours(), e.getUTCMinutes()) };
  }
  function icsEsc(s) { return String(s || '').replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function evTitle(d) { return d.t + '\u2019s ' + AGE + 'th Birthday'; }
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
  /* Guest list (shared/rsvp.js, 2 Dec 2026): with a list id in the invitation the reply is saved on the host's list;
     if that cannot be done, the old message (text / e-mail) is offered instead, so a reply is never lost. */
  function rsvp(yes) {
    var d = state.data;
    if (d.ev && window.WBRsvp) {
      choiceEl.innerHTML = ''; choiceEl.hidden = false;
      var holder = el('div', 'rsvpform', null, choiceEl);
      // 40th: the message is a SONG REQUEST for the party playlist (the host's list collects them)
      WBRsvp.form(holder, { event: d.ev, preset: yes, host: d.r || '', who: d.t, wishLabel: 'Add a song to the playlist (optional)',
        wishPlaceholder: 'Song \u2014 artist, or a birthday wish',
        fallback: function (a) { messageReply(a.yes); } });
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
    if (url) items.push({ label: isApple() ? 'Apple Calendar' : 'Calendar file (.ics)', href: url, download: AGE + 'th-birthday.ics' });
    items.push({ label: 'Google Calendar', href: googleCal(d), blank: true });
    showChoice('Add the celebration to your calendar:', items);
  }
  function buildControls(d) {
    if (!ctl) return;
    ctl.innerHTML = '';
    choiceEl = el('div', 'choice', null, ctl); choiceEl.hidden = true;
    var rows = el('div', 'crows', null, ctl);
    var kind = contactKind(d.c);
    if (kind || (d.ev && window.WBRsvp)) {
      var r1 = el('div', 'crow', null, rows);
      var y = el('button', 'cbtn yes', null, r1); y.type = 'button'; y.textContent = 'I\u2019ll be there'; y.addEventListener('click', function () { rsvp(true); });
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
