/* New Year card 1 "Written in light" — recipient view + shared codec (31 Dec 2026).
   Text arrives inside the link (#m=...), is decoded in the browser and only ever drawn on the canvas or set with
   textContent, so a crafted link cannot inject markup.
   ONE story: a dark rooftop on New Year's Eve, champagne waiting. Tap: a sparkler takes its flame from the candle and
   WRITES the name and "Happy New Year" in light in the black sky (letters.js, stroke by stroke), gold fireworks bloom
   behind the writing, gold stars drift down, the glasses warm up, the sender's words fade in. The end is a calm picture.
   Everything that moves is drawn in ONE canvas and is a pure function of the time since the tap:
     window.__card.at(ms) renders exactly that frame, window.__card.end = length in ms. */
(function () {
  'use strict';
  try { if (window.top !== window.self) document.documentElement.className += ' framed'; } catch (e) {}   // the preview in the buyer's form: no buttons
  var CFG = window.CARD_CONFIG || {};
  var A = CFG.assetBase || 'assets/';
  var LIMITS = { t: 16, m: 160, s: 40 };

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
    function s(v, n) {
      if (typeof v !== 'string') return '';
      v = v.replace(/[\u200B-\u200F\u202A-\u202E\u2060-\u2069\uFEFF]/g, '').replace(/[\u0000-\u001F\u007F-\u009F]/g, ' ').replace(/\s+/g, ' ').trim();
      return Array.from(v).slice(0, n).join('').trim();
    }
    var y = s(d.y, 4);
    return { t: s(d.t, LIMITS.t), m: s(d.m, LIMITS.m), s: s(d.s, LIMITS.s), y: /^\d{4}$/.test(y) ? y : '' };
  }
  function readHash() {
    var p = new URLSearchParams(location.hash.replace(/^#/, ''));
    var data = {};
    if (p.get('m')) { try { data = decode(p.get('m')); } catch (e) { data = {}; } }
    data = clean(data);
    if (!data.m) data.m = clean({ m: CFG.defaultMessage || '' }).m;
    return { data: data, view: p.get('view') || '', autoplay: p.get('autoplay') === '1' };
  }
  window.CardCodec = { encode: encode, decode: decode, clean: clean, limits: LIMITS };

  /* ---------- small maths ---------- */
  function rng(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function hash(i, k) { var x = Math.imul(i * 8 + k + 1, 0x9E3779B1) ^ 0x5bd1e995; x = Math.imul(x ^ x >>> 15, 0x85EBCA6B); x = Math.imul(x ^ x >>> 13, 0xC2B2AE35); return ((x ^ x >>> 16) >>> 0) / 4294967296; }
  function cl(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function ss(a, b, x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }
  function wave(x, seed) { return (Math.sin(x * 1.0 + seed) + Math.sin(x * 2.3 + seed * 1.7) * .6 + Math.sin(x * 4.1 + seed * 2.9) * .3) / 1.9; }   // smooth, slow

  /* ---------- the hand: letters.js laid out, smoothed and joined into strokes ---------- */
  var FALL = { 'à':'a','á':'a','â':'a','ã':'a','ä':'a','å':'a','ç':'c','č':'c','ć':'c','è':'e','é':'e','ê':'e','ë':'e','ì':'i','í':'i','î':'i','ï':'i','ñ':'n','ò':'o','ó':'o','ô':'o','õ':'o','ö':'o','ø':'o','š':'s','ù':'u','ú':'u','û':'u','ü':'u','ý':'y','ž':'z','đ':'d','’':"'" };
  function glyph(ch) { var L = window.LETTERS || {}, sp = L[' '] || [378, []]; if (L[ch] && (L[ch][1].length || ch === ' ')) return L[ch]; var l = ch.toLowerCase(), f = FALL[l]; if (!f) return sp; return L[ch !== l ? f.toUpperCase() : f] || sp; }
  function measure(text) { var w = 0; for (var i = 0; i < text.length; i++) w += text[i] === ' ' ? 290 : glyph(text[i])[0]; return w; }
  function smooth(p, step) {
    var q = [], n = p.length, i, k; if (n < 2) return p.slice();
    for (i = 0; i < n - 1; i++) {
      var a = p[i ? i - 1 : 0], b = p[i], c = p[i + 1], d = p[i + 2 < n ? i + 2 : n - 1], m = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / step));
      for (k = 0; k < m; k++) { var t = k / m, t2 = t * t, t3 = t2 * t; q.push([0, 1].map(function (j) { return .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3); })); }
    }
    q.push(p[n - 1]); return q;
  }
  function lay(lines, step) {
    var out = [];
    lines.forEach(function (L, li) {
      var s = L.size / 1000, w = measure(L.text) * s, x = L.x - w / 2, sl = Math.tan((L.slope || 0) * Math.PI / 180), x0 = L.x;
      for (var i = 0; i < L.text.length; i++) {
        var ch = L.text[i]; if (ch === ' ') { x += 290 * s; continue; }
        var g = glyph(ch);
        g[1].forEach(function (a) {
          var p = []; for (var k = 0; k < a.length; k += 2) { var px = x + a[k] * s; p.push([px, L.y - a[k + 1] * s - (px - x0) * sl]); }
          if (p.length === 1) p.push([p[0][0] + .6, p[0][1] + .6]);
          out.push({ p: smooth(p, step), w: L.size * .108, line: li, size: L.size });
        });
        x += g[0] * s;
      }
    });
    return out;
  }
  function join(st) {
    var o = []; st.forEach(function (s) { var l = o[o.length - 1]; if (l && l.line === s.line) { var e = l.p[l.p.length - 1], b = s.p[0]; if (Math.hypot(e[0] - b[0], e[1] - b[1]) < l.w * .9) { l.p = l.p.concat(s.p); return; } } o.push({ p: s.p.slice(), w: s.w, line: s.line, size: s.size }); }); return o;
  }

  /* ---------- state ---------- */
  var stage = document.getElementById('stage'), cv = document.getElementById('fx'), controls = document.getElementById('controls');
  var ctx = null, img = null, S = null, data = null;
  var live = { mode: 'idle', t0: 0, tap: false, raf: 0, reduce: false, ready: false, autoplay: false, shown: false, still: false };
  var PH = { w: 1088, h: 2336, rim: 1338, crop: 215, candle: [16, 1462], glass: [[285, 1500], [622, 1490]],
    glints: [[128, 1400], [440, 1392], [478, 1378], [770, 1372], [285, 1452], [620, 1445], [700, 1420], [200, 1440], [292, 1838], [628, 1792], [345, 1975], [436, 1890]], table: [1900, 2150] };   // places in the photo (assets/scene.webp)
  var spk = [];                                     // three photographs of a burning sparkler on black (optional)
  var IGN = 950, FIN = 5300;

  function canv(w, h) { var c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; }
  function sprite(size, stops) {
    var c = canv(size, size), x = c.getContext('2d'), g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    stops.forEach(function (s) { g.addColorStop(s[0], s[1]); }); x.fillStyle = g; x.fillRect(0, 0, size, size); return c;
  }
  function flare(size) {            // a fine four-point glint
    var c = canv(size, size), x = c.getContext('2d'), h = size / 2; x.translate(h, h); x.globalCompositeOperation = 'lighter';
    for (var k = 0; k < 2; k++) {
      var len = k ? h * .6 : h, g = x.createLinearGradient(-len, 0, len, 0); g.addColorStop(0, 'rgba(255,190,90,0)'); g.addColorStop(.5, 'rgba(255,246,220,.9)'); g.addColorStop(1, 'rgba(255,190,90,0)');
      x.save(); x.rotate(k * Math.PI / 2); x.fillStyle = g; x.beginPath(); x.moveTo(0, -size * .03); x.lineTo(len, 0); x.lineTo(0, size * .03); x.lineTo(-len, 0); x.closePath(); x.fill(); x.restore();
    }
    var r = x.createRadialGradient(0, 0, 0, 0, 0, h * .34); r.addColorStop(0, 'rgba(255,250,235,1)'); r.addColorStop(.4, 'rgba(255,214,140,.4)'); r.addColorStop(1, 'rgba(255,190,90,0)'); x.fillStyle = r; x.fillRect(-h, -h, size, size);
    return c;
  }
  function starSprite(size, c1, c2) {   // five-point confetti star, like the ones on the marble
    var c = canv(size, size), x = c.getContext('2d'), h = size / 2; x.translate(h, h); x.beginPath();
    for (var k = 0; k < 10; k++) { var r = k % 2 ? h * .42 : h * .94, a = -Math.PI / 2 + k * Math.PI / 5; x[k ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
    x.closePath(); var g = x.createLinearGradient(-h, -h, h, h); g.addColorStop(0, c1); g.addColorStop(.5, c2); g.addColorStop(1, c1); x.fillStyle = g; x.fill(); return c;
  }
  var SPR = null;
  function sprites() {
    if (SPR) return SPR;
    SPR = {
      hot: sprite(160, [[0, 'rgba(255,252,240,1)'], [.08, 'rgba(255,244,214,.95)'], [.2, 'rgba(255,206,120,.5)'], [.45, 'rgba(255,160,50,.14)'], [1, 'rgba(255,140,30,0)']]),
      gold: sprite(128, [[0, 'rgba(255,214,140,.9)'], [.3, 'rgba(255,180,80,.32)'], [1, 'rgba(255,150,40,0)']]),
      dot: sprite(32, [[0, 'rgba(255,240,205,1)'], [.35, 'rgba(255,205,120,.5)'], [1, 'rgba(255,180,80,0)']]),
      flare: flare(128),
      starA: starSprite(40, '#f8dc97', '#c9983f'), starB: starSprite(40, '#fff3cf', '#e9c676')
    };
    return SPR;
  }

  /* ---------- layout: everything in css px of the window ---------- */
  function wrap(c, text, font, maxW) {
    c.font = font; var words = text.split(' '), lines = [], cur = '';
    words.forEach(function (w) {
      var t = cur ? cur + ' ' + w : w;
      if (c.measureText(t).width <= maxW || !cur) cur = t; else { lines.push(cur); cur = w; }
      while (c.measureText(cur).width > maxW && cur.length > 1) { var k = cur.length - 1; while (k > 1 && c.measureText(cur.slice(0, k)).width > maxW) k--; lines.push(cur.slice(0, k)); cur = cur.slice(k); }
    });
    if (cur) lines.push(cur); return lines;
  }
  function build() {
    var W = Math.max(200, window.innerWidth || 360), H = Math.max(260, window.innerHeight || 640), dpr = Math.min(2, window.devicePixelRatio || 1);
    if (window.__cardDpr) dpr = window.__cardDpr;          // for recording only
    var cw = Math.min(W, Math.round(H * .5625)), ox = Math.round((W - cw) / 2);
    var s = Math.max(cw / PH.w, H / PH.h), pw = PH.w * s, ph = PH.h * s, extra = ph - H, cropB = Math.min(extra, PH.crop * s), py = -(extra - cropB), px = ox + (cw - pw) / 2;
    function P(x, y) { return [px + x * s, py + y * s]; }
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx = cv.getContext('2d'); if (!ctx) throw new Error('no canvas');
    S = { W: W, H: H, dpr: dpr, cw: cw, ox: ox, s: s, P: P, k: cw / 390 };

    /* background, once: photo, extended sides, fine grain against banding */
    var bg = canv(cv.width, cv.height), b = bg.getContext('2d'); b.scale(dpr, dpr); b.fillStyle = '#030303'; b.fillRect(0, 0, W, H);
    b.imageSmoothingQuality = 'high';
    if (W > cw) {
      var tiny = canv(20, 44), tc = tiny.getContext('2d'); tc.drawImage(img, 0, -py / s, PH.w, H / s, 0, 0, 20, 44);
      var mid = canv(80, 176), mc = mid.getContext('2d'); mc.imageSmoothingQuality = 'high'; mc.drawImage(tiny, 0, 0, 80, 176);
      b.globalAlpha = .5; b.drawImage(mid, 0, 0, W, H); b.globalAlpha = 1;
      var card = canv(cw * dpr, H * dpr), cc = card.getContext('2d'); cc.scale(dpr, dpr); cc.imageSmoothingQuality = 'high'; cc.drawImage(img, px - ox, py, pw, ph);
      var f = Math.min(90, cw * .2), m = cc.createLinearGradient(0, 0, cw, 0); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(f / cw, '#000'); m.addColorStop(1 - f / cw, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)');
      cc.globalCompositeOperation = 'destination-in'; cc.fillStyle = m; cc.fillRect(0, 0, cw, H);
      b.drawImage(card, ox, 0, cw, H);
      var v = b.createLinearGradient(0, 0, W, 0), e1 = Math.max(.01, (ox - 10) / W), e2 = Math.min(.49, ox / W + .02); v.addColorStop(0, 'rgba(0,0,0,.72)'); v.addColorStop(e1, 'rgba(0,0,0,.22)'); v.addColorStop(e2, 'rgba(0,0,0,0)'); v.addColorStop(1 - e2, 'rgba(0,0,0,0)'); v.addColorStop(1 - e1, 'rgba(0,0,0,.22)'); v.addColorStop(1, 'rgba(0,0,0,.72)');
      b.fillStyle = v; b.fillRect(0, 0, W, H);
    } else b.drawImage(img, px, py, pw, ph);
    var n = canv(160, 160), nc = n.getContext('2d'), id = nc.createImageData(160, 160), r = rng(77);
    for (var i = 0; i < id.data.length; i += 4) { var g = r(); id.data[i] = 255; id.data[i + 1] = 244; id.data[i + 2] = 226; id.data[i + 3] = Math.floor(g * g * 9); }
    nc.putImageData(id, 0, 0); b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'lighter'; b.fillStyle = b.createPattern(n, 'repeat'); b.fillRect(0, 0, bg.width, bg.height);
    S.bg = bg;

    /* words */
    var d = data, rimY = P(0, PH.rim)[1], top = Math.max(22, H * .04), bottom = rimY - Math.max(16, H * .02), cx = ox + cw / 2;
    var mw = cw - 2 * Math.max(26, cw * .085), fm = Math.max(17, Math.min(22, cw * .051)), lines, serif = "'Cormorant Garamond', Georgia, 'Times New Roman', serif";
    var unitW = Math.max(measure('Happy'), measure('New Year')) / 1000, K = d.t ? 3.08 : 2.1, size, hMsg, hSig, hYear, tries = 0;
    do {
      lines = d.m ? wrap(ctx, d.m, '500 ' + fm + 'px ' + serif, mw) : [];
      hMsg = lines.length * fm * 1.3; hSig = d.s ? fm * 1.75 : 0; hYear = d.y ? Math.max(30, fm * 1.9) : fm * .7;
      size = Math.min((bottom - top - hMsg - hSig - hYear - fm * .5) / K, cw * .79 / unitW, cw * .3, H * .15);
      if (size >= cw * .15 || fm <= 17) break; fm = Math.max(17, fm - 1);
    } while (++tries < 8);
    size = Math.max(size, cw * .105);
    var total = size * K + hYear + hMsg + hSig, y0 = top + Math.max(0, bottom - top - total) * .40;
    var L = [], y = y0 + size * .70;
    if (d.t) { var ns = Math.min(size * 1.04, cw * .80 / (measure(d.t + ',') / 1000)); L.push({ text: /[,.!?;:]$/.test(d.t) ? d.t : d.t + ',', x: cx, y: y - (size - ns) * .2, size: ns, slope: 3 }); y += size * .99; }
    L.push({ text: 'Happy', x: cx - cw * .075, y: y, size: size, slope: 3 }); y += size * .99;
    L.push({ text: 'New Year', x: cx + cw * .02, y: y, size: size, slope: 3 }); y += size * .40;
    S.size = size; S.fm = fm; S.serif = serif; S.lines = lines; S.cx = cx; S.rimY = rimY;
    S.yYear = y + hYear * .55; S.yMsg = y + hYear + fm * .8; S.ySig = S.yMsg + hMsg + fm * .38; S.yEnd = y + hYear + hMsg + hSig;
    S.hintY = Math.min(rimY - 70, H * .40);

    L.forEach(function (ln) {                        // letters never closer than 26 px to the card's edge
      var lo = 1e9, hi = -1e9, pad = 26, room = cw - 2 * pad;
      function ext() { lo = 1e9; hi = -1e9; lay([ln], 6).forEach(function (q) { q.p.forEach(function (p) { if (p[0] < lo) lo = p[0]; if (p[0] > hi) hi = p[0]; }); }); }
      ext(); if (hi - lo > room) { ln.size *= room / (hi - lo); ext(); }
      if (lo < ox + pad) ln.x += ox + pad - lo; else if (hi > ox + cw - pad) ln.x -= hi - (ox + cw - pad);
    });
    /* strokes and their clock */
    var st = join(lay(L, 1.5)), tot = 0;
    st.forEach(function (q, i) { q.n = q.p.length; q.t0 = tot; var nx = st[i + 1], e = q.p[q.n - 1], far = nx ? Math.hypot(nx.p[0][0] - e[0], nx.p[0][1] - e[1]) : 0; tot += q.n + (nx ? 12 + Math.min(far * .3, nx.line !== q.line ? 110 : 46) : 4); q.done = 0; });
    S.st = st; S.total = tot; S.TW = IGN + (d.t ? 5300 : 4300); S.END = S.TW + FIN;
    S.wc = Math.max(1.45, size * .0235);
    S.ink = [canv(cw * dpr, H * dpr), canv(cw * dpr, H * dpr)]; S.g = [3, 6, 12].map(function (q) { return canv(cw * dpr / q, H * dpr / q); });
    S.inkU = 0; S.glowU = -1;
    var gr = rng(d.t.length * 7 + 5), gl = [], q, k;                    // glints that stay on the writing
    for (i = 0; i < 16; i++) { q = st[Math.floor(gr() * st.length)]; k = Math.floor(gr() * q.n); gl.push({ x: q.p[k][0], y: q.p[k][1], u: q.t0 + k, w: .5 + gr() * .9, ph: gr() * 6.28, sz: (12 + gr() * 14) * S.k }); }
    S.glints = gl;
    var fr = rng(31); S.fw = [[.24, .17, .30, 150], [.79, .12, .26, 880], [.55, .31, .33, 1650], [.15, .37, .22, 2350]].map(function (a) {
      var c = { x: ox + cw * a[0], y: Math.min(H * a[1], rimY * a[1] / .55), R: cw * a[2], t: S.TW + a[3], p: [] };
      for (var k = 0; k < 84; k++) { var z = fr() * 2 - 1, an = fr() * 6.283, rr = Math.sqrt(1 - z * z), sp = .86 + fr() * .16; c.p.push({ dx: Math.cos(an) * rr * sp, dy: Math.sin(an) * rr * sp, ph: fr() * 6.28, col: fr() < .45 ? 1 : 0 }); }
      return c;
    });
    var cr = rng(53); S.conf = [];
    for (i = 0; i < 38; i++) S.conf.push({ x: ox + cw * (.04 + cr() * .92), t: S.TW + 250 + cr() * 3300, v: (38 + cr() * 46) * H / 844, sw: 8 + cr() * 18, f: .7 + cr() * 1.1, ph: cr() * 6.28, sz: (3.6 + cr() * 4.2) * S.k, rot: cr() * 6.28, land: i < 12 ? P(0, PH.table[0] + cr() * (PH.table[1] - PH.table[0]))[1] : 0, b: cr() < .4 });
    var dr = rng(91); S.dust = [];
    for (i = 0; i < 38; i++) S.dust.push({ x: dr(), y: dr(), vx: (dr() - .5) * .006, vy: -.004 - dr() * .008, sz: (1.6 + dr() * 3.4) * S.k, a: .18 + dr() * .4, w: .4 + dr() * .9, ph: dr() * 6.28 });
    S.cand = P(PH.candle[0], PH.candle[1]); S.cand[0] = Math.max(ox + 14, S.cand[0]);
  }

  /* ---------- where the sparkler is ---------- */
  function strokeAt(u) { var st = S.st, lo = 0, hi = st.length - 1; while (lo < hi) { var m = (lo + hi + 1) >> 1; if (st[m].t0 <= u) lo = m; else hi = m - 1; } return lo; }
  function posU(u) {
    var i = strokeAt(u), q = S.st[i], w = u - q.t0;
    if (w <= q.n - 1) { var k = Math.max(0, Math.floor(w)), f = w - k, a = q.p[k], b = q.p[Math.min(q.n - 1, k + 1)]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 1]; }
    var nx = S.st[i + 1], e = q.p[q.n - 1]; if (!nx) return [e[0], e[1], 1];
    var g = cl((w - (q.n - 1)) / (nx.t0 - q.t0 - (q.n - 1))), lift = Math.sin(Math.PI * g); g = g * g * (3 - 2 * g);
    var bx = nx.p[0][0], by = nx.p[0][1], d = Math.hypot(bx - e[0], by - e[1]);
    return [e[0] + (bx - e[0]) * g, e[1] + (by - e[1]) * g - lift * Math.min(14, d * .12), 1 - .6 * lift];
  }
  function uAt(t) { var f = cl((t - IGN) / (S.TW - IGN)); return (f - Math.sin(6.2832 * f) / 6.2832 * .3) * S.total; }
  function tipAt(t) {              // [x, y, strength]
    if (t < IGN) {
      var c = S.cand, e = S.st[0].p[0], hold = 330, g = ss(hold, IGN, t), ig = ss(0, 260, t);
      var mx = c[0] + (e[0] - c[0]) * .15 + S.cw * .1, my = c[1] + (e[1] - c[1]) * .72, a = 1 - g;
      return [a * a * c[0] + 2 * a * g * mx + g * g * e[0], a * a * (c[1] - 10 * ig) + 2 * a * g * my + g * g * e[1], ig * (.85 + .15 * g)];
    }
    var p = posU(uAt(t)); if (t > S.TW) p[2] *= 1 - ss(S.TW, S.TW + 320, t); return p;
  }

  /* ---------- the written light ---------- */
  function inkTo(u) {
    var st = S.st, d = S.dpr, i, k;
    if (u < S.inkU) { S.ink.forEach(function (c) { var x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height); }); st.forEach(function (q) { q.done = 0; }); }
    if (u === S.inkU && S.glowU === u) return;
    S.inkU = u;
    var cs = S.ink.map(function (c) { var x = c.getContext('2d'); x.setTransform(d, 0, 0, d, -S.ox * d, 0); x.lineCap = 'round'; x.lineJoin = 'round'; return x; });
    cs[0].strokeStyle = '#d48c2a'; cs[1].strokeStyle = '#fff4d8';
    for (i = 0; i < st.length; i++) {
      var q = st[i]; if (u < q.t0) break; var n = Math.max(0, Math.min(q.n - 1, Math.floor(u - q.t0))); if (n <= q.done) continue;
      var lw = S.wc * q.size / S.size;
      for (k = q.done; k < n;) {                      // fixed blocks, so that the line is the same whatever the frame rate
        var e = Math.min(n, (Math.floor(k / 4) + 1) * 4), ends = Math.min(1, .55 + k / 10, .55 + (q.n - k) / 10), j, bi = i * 4096 + (k >> 2);
        var a0 = q.p[Math.max(0, k - 5)], a1 = q.p[k], a2 = q.p[Math.min(q.n - 1, k + 5)], bend = Math.abs(Math.atan2((a1[0] - a0[0]) * (a2[1] - a1[1]) - (a1[1] - a0[1]) * (a2[0] - a1[0]), (a1[0] - a0[0]) * (a2[0] - a1[0]) + (a1[1] - a0[1]) * (a2[1] - a1[1])));
        var knot = ss(.7, 1.7, bend), pr = 1 + .34 * wave(k * .11, i * 3.1) + .16 * wave(k * .43, i * 1.3) + .55 * knot, lum = cl(.8 + .3 * wave(k * .17, i * 5.7 + 2) + .3 * knot);   // the hand slows in the turns: a brighter, thicker knot
        for (var c = 0; c < 2; c++) { var x = cs[c]; x.globalAlpha = c ? lum : 1; x.lineWidth = (c ? lw : lw * 2.7) * pr * ends; x.beginPath(); x.moveTo(q.p[k][0], q.p[k][1]); for (j = k + 1; j <= e; j++) x.lineTo(q.p[j][0], q.p[j][1]); x.stroke(); }
        if (hash(bi, 1) < .34) {                        // fine needles of sparks caught leaving the line
          var x1 = cs[1], nn = 1 + (hash(bi, 2) < .3 ? 1 : 0), dxk = a2[0] - a0[0], dyk = a2[1] - a0[1], dl = Math.hypot(dxk, dyk) || 1;
          for (j = 0; j < nn; j++) { var sg = hash(bi, 3 + j) < .5 ? -1 : 1, an = Math.atan2(dyk, dxk) + sg * (1.0 + hash(bi, 5 + j) * 1.1), len = lw * (2.2 + 5.5 * hash(bi, 6 + j) * hash(bi, 7)); x1.globalAlpha = .34 + .4 * hash(bi, 4 - j); x1.lineWidth = Math.max(.6, lw * .3); x1.beginPath(); x1.moveTo(a1[0], a1[1]); x1.lineTo(a1[0] + Math.cos(an) * len, a1[1] + Math.sin(an) * len); x1.stroke(); }
          x1.globalAlpha = 1;
        }
        k = e;
      }
      q.done = n;
    }
    S.glowU = u; var src = S.ink[0];
    S.g.forEach(function (g) { var x = g.getContext('2d'); x.clearRect(0, 0, g.width, g.height); x.imageSmoothingQuality = 'high'; x.drawImage(src, 0, 0, g.width, g.height); src = g; });
  }
  function hotTrail(c, u) {                             // the freshest part of the line is still white-hot
    var i = strokeAt(u), q = S.st[i], n = Math.min(q.n - 1, Math.floor(u - q.t0)), left = 70, seg = [[], [], []], k, b, first;
    while (left > 0 && i >= 0) {
      q = S.st[i]; first = true;
      for (k = n; k >= 0 && left > 0; k--, left--) { b = left > 52 ? 0 : left > 26 ? 1 : 2; seg[b].push(first ? null : 0, q.p[k]); first = false; if (left === 53 || left === 27) { seg[b + 1].push(null, q.p[k]); } }
      i--; if (i >= 0) n = S.st[i].n - 1;
    }
    var al = [.85, .42, .18], wd = [2.3, 1.9, 1.5];
    for (b = 0; b < 3; b++) {
      c.globalAlpha = al[b]; c.strokeStyle = '#fff8e6'; c.lineWidth = S.wc * wd[b]; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      for (k = 0; k < seg[b].length; k += 2) { var p = seg[b][k + 1]; if (seg[b][k] === null) c.moveTo(p[0], p[1]); else c.lineTo(p[0], p[1]); }
      c.stroke();
    }
    c.globalAlpha = 1;
  }

  /* ---------- one frame: t = ms since the tap (t < 0: waiting), amb = slow clock for the calm twinkling ---------- */
  function render(t, amb) {
    var c = ctx, H = S.H, d = S.dpr, k = S.k, sp = sprites(), i, a, TW = S.TW, as = amb / 1000;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.drawImage(S.bg, 0, 0);
    c.setTransform(d, 0, 0, d, 0, 0);
    var tp = Math.max(0, t), fin = ss(TW, TW + 2600, tp), wr = ss(IGN * .3, TW, tp), tip = t >= 0 && t < TW + 320 ? tipAt(t) : null;

    /* how warm the table is: candle + the light being written + each bloom */
    var bloom = 0; S.fw.forEach(function (f) { var x = (tp - f.t) / 1000; if (x > 0 && x < 2.4) bloom += ss(0, .22, x) * (1 - ss(.3, 2.2, x)); });
    var warm = .25 * wr + .5 * fin + .22 * Math.min(1.2, bloom) + (tip ? .1 * tip[2] : 0);
    c.globalCompositeOperation = 'lighter';
    var fl = .5 + .14 * wave(as * 2.6, 1.3) + .06 * wave(as * 5.1, 4.2), cd = S.P(PH.candle[0], PH.candle[1]), r = 330 * S.s;
    c.globalAlpha = fl * .5; c.drawImage(sp.gold, cd[0] - r, cd[1] - r, r * 2, r * 2);
    PH.glass.forEach(function (g, gi) { var p = S.P(g[0], g[1]), rr = 330 * S.s; c.globalAlpha = Math.min(.5, warm * .42 * (1 + .06 * wave(as * 1.7, gi * 2.2))); c.drawImage(sp.gold, p[0] - rr, p[1] - rr * .8, rr * 2, rr * 1.6); });
    PH.glints.forEach(function (g, gi) { var tw = Math.pow(Math.max(0, Math.sin(as * (.9 + hash(gi, 1) * .9) + hash(gi, 2) * 6.28)), 5), p = S.P(g[0], g[1]), z = (10 + 16 * hash(gi, 3)) * k * (.7 + .5 * tw); c.globalAlpha = cl(warm * 1.15) * tw * .9; c.drawImage(sp.flare, p[0] - z, p[1] - z, z * 2, z * 2); });

    /* a soft shade behind the sender's words, so that they stay readable over the city lights */
    var ma = ss(TW + 1700, TW + 3100, tp), sa = ss(TW + 2500, TW + 3800, tp), ya = ss(TW + 700, TW + 1900, tp);
    c.globalCompositeOperation = 'source-over';
    if (ma > 0 && S.lines.length) {
      var y1 = S.yMsg - S.fm * 1.9, y2 = S.yEnd + S.fm * 1.3, hh = (y2 - y1) / 2, sh = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      sh.addColorStop(0, 'rgba(0,0,0,.58)'); sh.addColorStop(.55, 'rgba(0,0,0,.42)'); sh.addColorStop(1, 'rgba(0,0,0,0)');
      c.save(); c.translate(S.cx, y1 + hh); c.scale(S.cw * .6, hh * 1.25); c.globalAlpha = ma; c.fillStyle = sh; c.beginPath(); c.arc(0, 0, 1, 0, 6.2832); c.fill(); c.restore();
    }

    /* gold dust in the air */
    c.globalCompositeOperation = 'lighter';
    for (i = 0; i < S.dust.length; i++) {
      var du = S.dust[i], dx = (((du.x + du.vx * as + .02 * Math.sin(as * .3 + du.ph)) % 1) + 1) % 1, dy = (((du.y + du.vy * as) % 1) + 1) % 1;
      a = du.a * (.55 + .45 * Math.sin(as * du.w + du.ph)) * ss(0, .06, dy) * (1 - ss(.9, 1, dy)); c.globalAlpha = a;
      c.drawImage(sp.dot, S.ox + dx * S.cw - du.sz, dy * H - du.sz, du.sz * 2, du.sz * 2);
    }

    /* fireworks, behind the writing */
    if (t >= 0) S.fw.forEach(function (f) { firework(c, f, (t - f.t) / 1000, sp); });
    var keep = ss(TW + 2900, TW + 5000, tp);           // two blooms stay in the finished picture, dim, high behind the writing
    if (keep > 0) { firework(c, S.fw[0], .78, sp, .34 * keep * (1 + .08 * wave(as * .9, 1))); firework(c, S.fw[1], .92, sp, .3 * keep * (1 + .08 * wave(as * .8, 4))); }

    /* gold star confetti */
    c.globalCompositeOperation = 'source-over';
    if (t >= TW) for (i = 0; i < S.conf.length; i++) {
      var f = S.conf[i], x = (t - f.t) / 1000; if (x <= 0) continue;
      var cy = -12 + f.v * x, cxp = f.x + Math.sin(x * f.f + f.ph) * f.sw * k, flip = Math.cos(x * f.f * 2.6 + f.ph), ro = f.rot + Math.sin(x * f.f * .8 + f.ph) * .9, al = ss(0, .5, x);
      if (f.land) { if (cy >= f.land) { cy = f.land; cxp = f.x + Math.sin((f.land + 12) / f.v * f.f + f.ph) * f.sw * k; c.globalAlpha = .88; c.save(); c.translate(cxp, cy); c.rotate(f.rot); c.scale(1, .5); c.drawImage(f.b ? sp.starB : sp.starA, -f.sz, -f.sz, f.sz * 2, f.sz * 2); c.restore(); continue; } }
      else al *= 1 - ss(S.rimY - 70, S.rimY + 50, cy);
      if (al <= 0.01) continue;
      c.globalAlpha = al * (.72 + .28 * Math.abs(flip)); c.save(); c.translate(cxp, cy); c.rotate(ro); c.scale(Math.max(.14, Math.abs(flip)), 1);
      c.drawImage((flip > 0) === f.b ? sp.starB : sp.starA, -f.sz, -f.sz, f.sz * 2, f.sz * 2); c.restore();
    }

    c.globalCompositeOperation = 'lighter';

    /* the writing */
    if (t >= IGN) {
      var u = uAt(t); inkTo(u);
      var settle = 1 - .12 * ss(TW, TW + 2500, t), breathe = 1 + .05 * wave(as * 1.1, 2);
      c.globalAlpha = .8 * settle * breathe; c.drawImage(S.g[2], S.ox, 0, S.cw, H);
      c.globalAlpha = .5 * settle * breathe; c.drawImage(S.g[1], S.ox, 0, S.cw, H);
      c.globalAlpha = .36 * settle; c.drawImage(S.ink[0], S.ox, 0, S.cw, H);
      c.globalAlpha = settle; c.drawImage(S.ink[1], S.ox, 0, S.cw, H);
      if (t < TW) hotTrail(c, u); else if (t < TW + 500) { c.globalAlpha = 1 - ss(TW, TW + 500, t); }
      for (i = 0; i < S.glints.length; i++) {
        var g = S.glints[i]; if (g.u > u) continue;
        var tw = Math.pow(Math.max(0, Math.sin(as * g.w + g.ph)), 6), z = g.sz * (.6 + .5 * tw);
        c.globalAlpha = tw * .95; c.drawImage(sp.flare, g.x - z, g.y - z, z * 2, z * 2);
      }
    } else if (S.inkU > 0) inkTo(0);

    /* the sparkler: sparks with gravity, then the burning tip */
    if (t >= 0 && t < TW + 1100) sparks(c, t);
    if (tip && tip[2] > .01) drawTip(c, tip, t, sp);

    c.globalCompositeOperation = 'source-over';
    /* the year, the sender's words, the signature */
    c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    if (data.y && ya > 0) {
      var ys = Math.max(12, S.fm * .68); c.font = '500 ' + ys + 'px Cinzel, ' + S.serif; c.globalAlpha = ya; c.fillStyle = '#e6c583';
      var yw = spaced(c, data.y, S.cx, S.yYear + ys * .36, ys * .42), ln = S.cw * .13 * ya, gx = yw / 2 + ys * .9;
      [-1, 1].forEach(function (sg) { var lg = c.createLinearGradient(S.cx + sg * gx, 0, S.cx + sg * (gx + ln), 0); lg.addColorStop(0, 'rgba(230,197,131,.9)'); lg.addColorStop(1, 'rgba(230,197,131,0)'); c.fillStyle = lg; c.fillRect(Math.min(S.cx + sg * gx, S.cx + sg * (gx + ln)), S.yYear - .5, ln, 1); });
    }
    c.shadowColor = 'rgba(0,0,0,.9)'; c.shadowBlur = 10 * k;
    if (ma > 0) { c.font = '500 ' + S.fm + 'px ' + S.serif; c.fillStyle = '#f6ebd2'; for (i = 0; i < S.lines.length; i++) { c.globalAlpha = ss(0, 1, ma * 1.5 - i * .1); c.fillText(S.lines[i], S.cx, S.yMsg + i * S.fm * 1.3 + (1 - ma) * 6); } }
    if (data.s && sa > 0) { c.font = 'italic 500 ' + (S.fm * 1.22) + 'px ' + S.serif; c.fillStyle = '#ffe3a6'; c.globalAlpha = sa; c.save(); c.shadowColor = 'rgba(0,0,0,.9)'; c.shadowBlur = S.fm * .7 * S.dpr; c.fillText(data.s, S.cx, S.ySig + S.fm * .6 + (1 - sa) * 5); c.fillText(data.s, S.cx, S.ySig + S.fm * .6 + (1 - sa) * 5); c.restore(); }
    c.shadowBlur = 0; c.shadowColor = 'transparent';

    /* "Tap to light it" */
    var ha = t < 0 ? 1 : 1 - ss(0, 280, t);
    if (ha > 0 && !live.still) {
      var hs = Math.max(11, 11.5 * Math.min(1.25, k)), br = .78 + .22 * Math.sin(as * 2.1); c.font = '400 ' + hs + 'px "Josefin Sans", Figtree, system-ui, sans-serif';
      var tw2 = spacedW(c, 'TAP TO LIGHT IT', hs * .3), bw = tw2 + hs * 3.4, bh = hs * 3.3, by = S.hintY;
      c.globalAlpha = ha * .5; c.fillStyle = 'rgba(6,5,4,.8)'; pill(c, S.cx - bw / 2, by - bh / 2, bw, bh); c.fill();
      c.globalAlpha = ha * br; c.strokeStyle = 'rgba(233,203,138,.85)'; c.lineWidth = 1; pill(c, S.cx - bw / 2, by - bh / 2, bw, bh); c.stroke();
      c.fillStyle = '#f5e7c4'; spaced(c, 'TAP TO LIGHT IT', S.cx, by + hs * .38, hs * .3);
    }
    c.globalAlpha = 1;
  }
  function pill(c, x, y, w, h) { var r = h / 2; c.beginPath(); c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.arc(x + w - r, y + r, r, -Math.PI / 2, Math.PI / 2); c.lineTo(x + r, y + h); c.arc(x + r, y + r, r, Math.PI / 2, Math.PI * 1.5); c.closePath(); }
  function spacedW(c, text, gap) { var w = 0; for (var i = 0; i < text.length; i++) w += c.measureText(text[i]).width + (i ? gap : 0); return w; }
  function spaced(c, text, cx, y, gap) { var w = spacedW(c, text, gap), x = cx - w / 2, al = c.textAlign; c.textAlign = 'left'; for (var i = 0; i < text.length; i++) { c.fillText(text[i], x, y); x += c.measureText(text[i]).width + gap; } c.textAlign = al; return w; }

  function drawTip(c, tip, t, sp) {
    var k = S.k, q = tip[2] * (1 + .05 * wave(t * .012, 3)), r1 = 46 * k * (.7 + .3 * q), r2 = 13 * k;
    c.globalAlpha = .5 * q; c.drawImage(sp.gold, tip[0] - r1 * 1.6, tip[1] - r1 * 1.6, r1 * 3.2, r1 * 3.2);
    if (spk.length) {                               // the photographs, cross-faded, each turned a little; the core below keeps the brightness even
      var step = 175, n = Math.floor(t / step), f = ss(0, 85, t - n * step), D = S.cw * .64 * (.35 + .65 * ss(0, 600, t)) / 2;
      [[n - 1, 1 - f], [n, f]].forEach(function (e) {
        if (e[1] <= .003 || e[0] < 0) return; var im = spk[(e[0] * 7 + Math.floor(hash(e[0], 1) * 3)) % spk.length], z = D * (.92 + .16 * hash(e[0], 2));
        c.save(); c.translate(tip[0], tip[1]); c.rotate((hash(e[0], 3) - .5) * .7); if (hash(e[0], 4) < .0) c.scale(-1, 1);
        c.globalAlpha = e[1] * q; c.drawImage(im, -z, -z, z * 2, z * 2); c.restore();
      });
    }
    c.globalAlpha = q; c.drawImage(sp.hot, tip[0] - r1, tip[1] - r1, r1 * 2, r1 * 2);
    c.save(); c.translate(tip[0], tip[1]); c.rotate(t * .0011); var z2 = r2 * 3.4 * (.85 + .15 * q); c.globalAlpha = .9 * q; c.drawImage(sp.flare, -z2, -z2, z2 * 2, z2 * 2); c.restore();
  }

  function sparks(c, t) {
    var rate = .2, life0 = 520, k = S.k, i0 = Math.max(0, Math.floor((t - 1100) * rate)), i1 = Math.floor(Math.min(t, S.TW + 200) * rate), G = 560 * k;
    c.lineCap = 'round';
    for (var i = i0; i <= i1; i++) {
      var te = i / rate + hash(i, 0) * 5; if (te < 60 || te > t) continue;
      var life = life0 * (.45 + hash(i, 1) * 1.1), x = (t - te) / life; if (x >= 1) continue;
      var o = tipAt(te); if (o[2] < .05) continue;
      var an = hash(i, 2) * 6.2832, h3 = hash(i, 3), spd = (50 + 300 * h3 * h3) * k * (te < 420 ? 1.35 : 1), vx = Math.cos(an) * spd, vy = Math.sin(an) * spd - 40 * k;
      var s1 = (t - te) / 1000, s0 = Math.max(0, s1 - .034), d1 = (1 - Math.exp(-3.2 * s1)) / 3.2, d0 = (1 - Math.exp(-3.2 * s0)) / 3.2;
      var a = Math.pow(1 - x, 1.4) * (.35 + .65 * o[2]) * (.55 + .45 * hash(i, 4));
      c.globalAlpha = a; c.strokeStyle = x < .35 ? '#fff6de' : x < .7 ? '#ffd48a' : '#f7a23c'; c.lineWidth = (hash(i, 5) < .2 ? 1.7 : 1.05) * Math.max(1, k * .9);
      c.beginPath(); c.moveTo(o[0] + vx * d0, o[1] + vy * d0 + .5 * G * s0 * s0); c.lineTo(o[0] + vx * d1, o[1] + vy * d1 + .5 * G * s1 * s1); c.stroke();
      if (hash(i, 6) < .16 && x > .55) {             // a sparkler's sparks fork at the end
        var bx = o[0] + vx * d1, by = o[1] + vy * d1 + .5 * G * s1 * s1, len = 7 * k * (1 - x) + 2;
        for (var j = 0; j < 3; j++) { var a2 = an + (j - 1) * 1.1 + .4; c.beginPath(); c.moveTo(bx, by); c.lineTo(bx + Math.cos(a2) * len, by + Math.sin(a2) * len); c.stroke(); }
      }
    }
    c.globalAlpha = 1;
  }

  function firework(c, f, x, sp, m) {                 // x = seconds since the burst (negative: the shell is rising)
    var k = S.k, j, i, p; m = m || 1;
    if (x > -.62 && x < .12) {                     // the rising shell: a thin gold thread
      var g = ss(-.62, 0, x), e = 1 - (1 - g) * (1 - g), y = f.y + (1 - e) * S.H * .24, sx = f.x + Math.sin(g * 5) * 2 * k, a = (1 - ss(-.08, .12, x)) * ss(-.62, -.5, x);
      var lg = c.createLinearGradient(0, y, 0, y + 34 * k); lg.addColorStop(0, 'rgba(255,226,160,.8)'); lg.addColorStop(1, 'rgba(255,190,90,0)');
      c.globalAlpha = a * .8 * m; c.fillStyle = lg; c.fillRect(sx - .7, y, 1.4, 34 * k); c.drawImage(sp.dot, sx - 4 * k, y - 4 * k, 8 * k, 8 * k);
    }
    if (x <= 0 || x > 2.7) return;
    var fade = 1 - ss(1.0, 2.5, x), R = f.R, KD = 2.3, GR = R * .11;
    c.globalAlpha = m * .34 * ss(0, .1, x) * (1 - ss(.1, .9, x)); var r0 = R * .9; c.drawImage(sp.gold, f.x - r0, f.y - r0, r0 * 2, r0 * 2);
    function pos(q, s) { if (s < 0) s = 0; var dd = 1 - Math.exp(-KD * s); return [f.x + q.dx * R * dd, f.y + q.dy * R * dd + GR * s * s]; }
    c.lineCap = 'round';
    for (var col = 0; col < 2; col++) {
      c.strokeStyle = col ? '#fff0cf' : '#ffc564';
      for (j = 0; j < 7; j++) {
        c.globalAlpha = m * fade * (1 - j / 7) * .78; c.lineWidth = Math.max(.8, (1.5 - j * .1) * Math.max(1, k * .9)); c.beginPath();
        for (i = 0; i < f.p.length; i++) { p = f.p[i]; if (p.col !== col) continue; var a1 = pos(p, x - j * .05), a2 = pos(p, x - (j + 1) * .05); c.moveTo(a1[0], a1[1]); c.lineTo(a2[0], a2[1]); }
        c.stroke();
      }
    }
    for (i = 0; i < f.p.length; i++) {            // glitter left hanging along the trails, slowly falling
      p = f.p[i];
      for (j = 0; j < 4; j++) {
        var te = .3 + j * .2 + (p.ph % 1) * .12; if (x < te) break;
        var age = x - te, al = (1 - ss(.5, 1.25, age)) * (.5 + .5 * Math.sin(age * 12 + p.ph * (j + 1))); if (al <= .02) continue;
        var q = pos(p, te), sz = (j % 2 ? 1.5 : 2.1) * Math.max(1, k * .9); c.globalAlpha = m * al * .85; c.drawImage(sp.dot, q[0] - sz, q[1] + 16 * k * age * age - sz, sz * 2, sz * 2);
      }
    }
    c.globalAlpha = 1;
  }

  /* ---------- running ---------- */
  function showControls(on) { if (controls && live.shown !== on) { live.shown = on; controls.classList.toggle('show', on); } }
  function frame(ts) {
    live.raf = 0; if (!S) return;
    if (live.mode === 'at') return;
    if (live.tap) { live.tap = false; live.mode = 'play'; live.t0 = ts; }
    var t = live.mode === 'play' ? ts - live.t0 : live.mode === 'still' ? S.END + 14000 : -1;
    live.still = live.mode === 'still';
    render(t, live.mode === 'still' ? ts + 20000 : live.mode === 'play' ? t + 5000 : ts);
    showControls(live.mode === 'still' || (live.mode === 'play' && t >= S.END));
    if (!(live.reduce && live.mode === 'still')) live.raf = requestAnimationFrame(frame);
  }
  function kick() { if (!live.raf) live.raf = requestAnimationFrame(frame); }
  function tap() { if (!live.ready || live.mode !== 'idle') return; live.tap = true; kick(); }
  function replay() {
    if (!live.ready) return; showControls(false);
    if (live.reduce) { showControls(true); return; }
    cv.classList.add('dim');
    setTimeout(function () { live.mode = 'idle'; live.still = false; live.tap = true; cv.classList.remove('dim'); kick(); }, 400);
  }
  function fallback(d) {
    document.body.classList.add('nocanvas'); var f = document.getElementById('fallback'); if (!f) return; f.hidden = false;
    function put(c, v) { var e = f.querySelector(c); if (e) { e.textContent = v || ''; e.hidden = !v; } }
    put('.fb-name', d.t); put('.fb-year', d.y); put('.fb-msg', d.m); put('.fb-sig', d.s); showControls(true);
  }
  function fonts() {
    if (!document.fonts || !document.fonts.load) return Promise.resolve();
    var want = ["500 20px 'Cormorant Garamond'", "italic 500 20px 'Cormorant Garamond'", "500 14px Cinzel", "400 12px 'Josefin Sans'"];
    return Promise.race([Promise.all(want.map(function (f) { return document.fonts.load(f).catch(function () {}); })), new Promise(function (r) { setTimeout(r, 2500); })]);
  }
  function picture(name) { return new Promise(function (ok, no) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = no; im.src = A + name; }); }

  var bootId = 0;
  function boot() {
    var h = readHash(), id = ++bootId; data = h.data;
    live.reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    live.autoplay = h.autoplay; live.ready = false; showControls(false);
    var still = h.view === 'face' || h.view === 'inside' || live.reduce;
    Promise.all([img ? Promise.resolve(img) : picture('scene.webp'), fonts(), spk.length ? 0 : Promise.all([1, 2, 3].map(function (n) { return picture('sparkler-' + n + '.webp'); })).then(function (a) { spk = a; }, function () { spk = []; })]).then(function (r) {
      if (id !== bootId) return; img = r[0];
      if (!window.LETTERS) throw new Error('letters');
      build(); document.body.classList.remove('nocanvas'); var f = document.getElementById('fallback'); if (f) f.hidden = true;
      live.ready = true; live.mode = still ? 'still' : 'idle'; live.tap = false;
      window.__card = {
        end: S.END,
        at: function (t) { if (live.raf) { cancelAnimationFrame(live.raf); live.raf = 0; } live.mode = 'at'; live.still = false; render(t, t + 5000); showControls(t >= S.END); },
        still: function () { live.mode = 'still'; kick(); }
      };
      if (!still && live.autoplay) setTimeout(tap, 700);
      kick();
    }).catch(function () { if (id === bootId) fallback(data); });
  }
  if (stage && cv) {
    stage.addEventListener('click', tap);
    stage.setAttribute('role', 'button'); stage.setAttribute('tabindex', '0'); stage.setAttribute('aria-label', 'Tap to light the sparkler');
    stage.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tap(); } });
    var rp = document.getElementById('replay'); if (rp) rp.addEventListener('click', replay);
    var shop = document.getElementById('shop');
    if (shop && CFG.shopUrl) { shop.href = CFG.shopUrl; shop.target = '_blank'; shop.rel = 'noopener'; shop.hidden = false; }
    var rz = 0;
    window.addEventListener('resize', function () {
      clearTimeout(rz); rz = setTimeout(function () {
        if (!live.ready || !img) return; var was = live.mode;
        try { build(); } catch (e) { return; }
        if (was === 'play' || was === 'at') live.mode = 'still';      // a turned phone in mid-show goes to the finished picture
        kick();
      }, 120);
    });
    // NEW STANDARD: shown only for a link that may be shown (mode 'hash': a signed link or the buyer's own preview;
    // mode 'direct': every link). If the shared code did not load, the page stays closed.
    var start = window.ProductLink ? window.ProductLink.guard(boot) : function () { document.body.textContent = 'This page could not load completely. Please reload it.'; };
    window.addEventListener('hashchange', start);
    start();
  }
})();
