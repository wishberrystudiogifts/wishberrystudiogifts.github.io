/* Surprise 40th birthday invitation "Top Secret" — guest view + shared codec (20 Dec 2026). Sixth of the birthday SERIES
   (built from the fifth, 40th "The Greatest Hits"): the landscape envelope, the wax seal pressed in front of the guest and the
   card that turns upright are the series' signature (geometry and timing unchanged, so the video template stays the same); the
   scene, palette, paper, wax, face, fonts and the finale belong to this number.
   ONE story — a top-secret surprise party, a classified dossier:
     1. ARRIVAL  — night, on a matte midnight-navy blotter among case files, a rubber stamp and a red ink pad, a magnifier and
                   "badly hidden" party things (gold balloons, a red present, champagne). A manila envelope is dropped onto it,
                   a drop of red wax falls on the point of the flap, a stamp with a black handle and a chrome head comes down,
                   presses and lifts: the "Shhh" seal stays in the wax. A red rubber stamp TOP SECRET appears on the pocket
                   (env-mark-2.webp; MARK-TODO: it will thump).
     2. OPENING  — tap: the flap lifts with its seal, the invitation slides out of the pocket lying on its side, rises from
                   the table and turns upright.
     3. FINALE   — FINALE-TODO: the TOP SECRET stamp thumps onto the file and black redaction bars slide off the details
                   (2.75-4.45 s after the tap). For now the stamp (fstamp.webp) is simply on the face.
     4. THE CARD — it steps forward and the details write in (4.5 s).
   The base video is recorded from this page (render_series.js), so page and video cannot differ. Details arrive inside the
   link (#m=...), are decoded in the browser and only ever inserted with textContent, so a crafted link cannot inject markup.
   Animation = CSS (transform / opacity only; one z-index step when the invitation leaves the envelope). This file builds the
   scene and switches the states. */
(function () {
  'use strict';
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  var AGE = String(CFG.age || '40'), WORD = 'Forty';
  var LIMITS = { k: 46, s: 26, t: 22, y: 4, h: 40, d: 10, tm: 5, tw: 5, p: 100, sc: 70, dc: 36, n: 64, r: 30, c: 40, rd: 10, ev: 22, mb: 1 };   // mb (20 Dec 2026): '0' = the buyer turned the "made by" note off; anything else / absent = on
  var DEF = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: 'Sarah' };   // t = the NAME alone: the face writes "<name>'s 40th", the calendar and the replies use the name
  var DESIGNS = { a: { name: 'Top Secret', paper: false } };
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
    if (!/^\d{2}:\d{2}$/.test(o.tw)) o.tw = '';   // surprise: when the guest of honour walks in (tm = when the guests must be there)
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


  /* ---------- the finale (FINALE-TODO) ----------
     Card units (480 x 672). The TOP SECRET stamp on the file is its own picture (fstamp.webp, box FSTAMP, mix-blend multiply).
     The 40th's finale ran 2.75-4.45 s after the tap (invite.css, FINALE-TODO); the new one (stamp thump + redaction bars)
     goes there and must be over by 4.45 s - the words come at 4.5 s. */
  var FSTAMP = { x: 296, y: 180, w: 150, h: 75 };   // fstamp.webp 450 x 225 px = x3 (20 Dec: smaller and to the right - it no longer covers KEEP IT QUIET)

  /* ---------- the invitation face: case file in the picture; the TOP SECRET stamp (its own layer) and the words over it ---------- */
  function buildFace(parent, data, print, live) {
    var v = designOf(data.v);
    var face = el('div', 'iface d-' + v, null, parent);
    img(A + (print ? 'print-' : 'front-') + v + '.jpg', 'art', null, face);
    // the TOP SECRET stamp on the file (page, face view, print); FINALE-TODO: on the guest page (live) it will thump on
    img(A + 'fstamp.webp', 'fstamp', 'left:' + FSTAMP.x + 'px;top:' + FSTAMP.y + 'px;width:' + FSTAMP.w + 'px;height:' + FSTAMP.h + 'px', face);
    // .itxt is the box the details must fit (fitFace and the video maker shrink everything in it together); the first line is
    // its first row (under the emblem and the stamp)
    var txt = el('div', 'itxt', null, face);
    var inner = el('div', 'iin', null, txt);
    var top = el('div', 'itop', null, inner); top.textContent = data.k;
    function line(cls, text) { if (!text) return null; var e = el('div', cls, null, inner); e.textContent = text; if (cls === 'rsvp' || cls === 'sched') e.setAttribute('data-text', text); return e; }
    line('scr', data.s);
    line('title', data.t + '\u2019s ' + AGE + 'th');
    var orn = el('div', 'orn', null, inner);   // a typed rule: 13 short dashes (shapes, so the video maker draws them too)
    for (var ob = 0; ob < 13; ob++) el('i', null, null, orn);
    line('date', fmtDate(data.d));
    // two times (surprise): the guests' time is the event's time (calendar); the second line is when the guest of honour walks in
    var first = (data.t.split(/\s+/)[0] || data.t);
    if (data.tw) { if (data.tm) line('time', 'Guests arrive by ' + fmtTime(data.tm)); line('time', first + ' walks in at ' + fmtTime(data.tw)); }
    else line('time', fmtTime(data.tm));
    line('place', data.p);
    line('sched', keepTogether(data.sc));
    line('dress', data.dc);
    line('note', data.n);
    var r = rsvpText(data);
    line('rsvp', r && data.h ? r + '  \u00b7  Hosted by ' + data.h : (r || (data.h ? 'Hosted by ' + data.h : '')));
    line('contact', data.c);
    return { root: face, txt: txt, inner: inner, live: !!live };
  }
  /* ---------- the finale, part 2: REDACTION BARS (guest page only) ----------
     The times and the place are blacked out like lines of a classified file; 0.5 s after the words appear the bars are wiped
     off one by one (invite.css .rbar / rwipe). One bar per LINE of text, as wide as that line's ink. The bars are laid out
     from layout sizes (offsetTop / offsetWidth), not from screen rectangles: the card is still turned while it is fitted. */
  function redact(f) {
    Array.prototype.forEach.call(f.inner.querySelectorAll('.rbar'), function (b) { b.parentNode.removeChild(b); });
    var n = 0;
    Array.prototype.forEach.call(f.inner.querySelectorAll('.time,.place'), function (e) {
      var cs = window.getComputedStyle(e), lh = parseFloat(cs.lineHeight) || e.offsetHeight, rows = Math.max(1, Math.round(e.offsetHeight / lh));
      var parts = e.textContent.split('\n'), m = document.createElement('span');
      m.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;left:0;top:0'; e.appendChild(m);
      var ws = parts.map(function (p) { m.textContent = p; return m.offsetWidth; }); e.removeChild(m);
      for (var i = 0; i < rows; i++) {
        var w = rows === parts.length ? ws[i] : Math.min(e.offsetWidth, Math.max.apply(null, ws) / rows * 1.08), bh = lh * 0.84;
        w = Math.min(w + lh * 0.7, f.inner.offsetWidth);
        var b = el('div', 'rbar', 'left:' + (e.offsetLeft + (e.offsetWidth - w) / 2).toFixed(1) + 'px;top:' + (e.offsetTop + i * lh + (lh - bh) / 2).toFixed(1) + 'px;width:' + w.toFixed(1) + 'px;height:' + bh.toFixed(1) + 'px', f.inner);
        b.style.setProperty('--rd', (5.0 + n * 0.17).toFixed(2) + 's'); b.style.setProperty('--rr', ((n % 3) - 1) * 0.35 + 'deg'); n++;
      }
    });
  }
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
    measureCtx.font = "400 100px 'Alfa Slab One', Georgia, serif";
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
    var go = function () { fitFace(f); if (f.live) redact(f); if (cb) cb(); };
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
      env: { e: 0.874, cx: 293.5, cy: 666, tilt: 45 }, drop: { y: -250, s: 1.42, rot: -7 },
      mid: { s: 0.84, cx: 300, cy: 668 }, fin: { s: 1.2, cx: 300, bottom: 902 }, hintY: 846, hintSize: 19, stamp: 64 },
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.6945, sx: 0, sy: 0,
      env: { e: 1.16, cx: 611, cy: 576, tilt: 50 }, drop: { y: -280, s: 1.4, rot: 6 },
      mid: { s: 0.84, cx: 600, cy: 530 }, fin: { s: 1.02, cx: 600, bottom: 790 }, hintY: 842, hintSize: 17, stamp: 82 }
  };
  var IMAGES = ['env-dropshadow.png', 'env-pocket.webp', 'env-mark-2.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-sprig.webp', 'env-wax0.webp', 'env-seal.webp', 'drop.webp', 'stamp.webp', 'glint.webp', 'fstamp.webp'];
  var LATE = ['env-flapin.webp'];
  var STAMP_H = 1154;   // stamp.webp is 240 x STAMP_H px (computed by _wip/surprise40/tools/build_assets_s40.py from the stamp picture)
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
    el('div', 'gloss', null, face.root);
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    img(A + 'env-mark-2.webp', 'full emark', null, envF);   // the red rubber stamp TOP SECRET on the pocket (above the pocket, under the flap)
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
    var sw = L.stamp, sh = sw * STAMP_H / 240;   // black handle + chrome head (240 x STAMP_H); head width and contact point as in the series
    var st = img(A + 'stamp.webp', 'stamp', 'left:' + (sealC[0] - sw / 2) + 'px;top:' + (sealC[1] - sh + sw * 0.22) + 'px;width:' + sw + 'px;height:' + sh + 'px', cam);
    st.style.setProperty('--sup', (-(sealC[1] + sw * 0.22 + 120)).toFixed(1) + 'px');   // from / back to fully above the stage (opaque all the way)

    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes up (one flat colour, no gradient); under the envelope (z 1): the envelope stays in the light - darkened it turned olive (fresh eye 5 Dec)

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
  var FACE_FONTS = { a: ["400 30px 'Alfa Slab One'", "400 30px 'Reenie Beanie'", "400 16px 'Cutive Mono'", "700 30px 'Stardos Stencil'"] };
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
  function firstName(d) { return (d.t.split(/\s+/)[0] || d.t); }
  function madeByOn(d) { return d.mb !== '0'; }
  function listingUrl() { return CFG.listingUrl || CFG.shopUrl || ''; }
  function rsvp(yes) {
    var d = state.data;
    if (d.ev && window.WBRsvp) {
      choiceEl.innerHTML = ''; choiceOpen(); formOpen(true);
      var holder = el('div', 'rsvpform', null, choiceEl);
      // 20 Dec 2026: words 'secret' ("Agent #N", "Not a word to {first name}.", "I swear"; from the party day "The secret’s out!")
      // and the buyer's optional "made by" note (mb)
      WBRsvp.form(holder, { inBox: true, event: d.ev, preset: yes, host: d.r || '', who: firstName(d), words: 'secret', date: d.d || '',
        madeBy: madeByOn(d) && listingUrl() ? { url: listingUrl() } : undefined,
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
    ctl.innerHTML = ''; formOpen(false);
    choiceEl = el('div', 'choice', null, ctl); choiceEl.hidden = true;
    var rows = el('div', 'crows', null, ctl);
    whenWhere(d, rows);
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
    if (listingUrl() && madeByOn(d)) { var s = el('a', 'cbtn shop', null, r3); s.textContent = 'Send an invitation like this'; s.href = listingUrl(); s.target = '_blank'; s.rel = 'noopener'; }
  }
  /* The big WHEN / WHERE block (20 Dec 2026, R8): real text above the reply buttons, shown with the controls after the finale -
     the guests' arrival time is what a surprise depends on. It is the first part of .crows, so placeControls keeps the
     settled card above it exactly as it does for the buttons. "Sat · Feb 13 · Arrive by 6:30 PM" / "Sarah walks in at 7:00 PM" /
     the place. */
  function whenWhere(d, parent) {
    var l1 = '';
    if (d.d) { var p = dp(d.d); l1 = DAYS[p.wd].slice(0, 3) + ' \u00b7 ' + MONTHS[p.m - 1].slice(0, 3) + ' ' + p.d + (d.tm ? ' \u00b7 Arrive by ' + fmtTime(d.tm) : ''); }
    var l2 = '';   // 20 Dec: two lines only (when the guests must be there + where) - the walk-in time is on the card; a third line cost the card 4% more of its size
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
