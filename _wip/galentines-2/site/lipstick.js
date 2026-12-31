/* Lipstick writing on a canvas, for any words. Letters: letters.js (stroke order of a real hand).
   var w = Lipstick.write(canvas, [{text,x,y,size,align,slope,width}], {color}); w.draw(t) paints up to progress t (0..1); w.tip = where the bullet is. */
(function () {
  'use strict';
  function rng(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function noise(r, n) { var a = []; for (var i = 0; i < n; i++) a.push(r()); return function (x) { x = ((x % n) + n) % n; var i = Math.floor(x), f = x - i; f = f * f * (3 - 2 * f); return a[i] * (1 - f) + a[(i + 1) % n] * f; }; }
  var FALL = { 'à':'a','á':'a','â':'a','ã':'a','ä':'a','å':'a','ç':'c','č':'c','ć':'c','è':'e','é':'e','ê':'e','ë':'e','ì':'i','í':'i','î':'i','ï':'i','ñ':'n','ò':'o','ó':'o','ô':'o','õ':'o','ö':'o','ø':'o','š':'s','ù':'u','ú':'u','û':'u','ü':'u','ý':'y','ž':'z','’':"'" };
  function glyph(ch) { var L = window.LETTERS; if (L[ch] && (L[ch][1].length || ch === ' ')) return L[ch]; var l = ch.toLowerCase(), f = FALL[l]; if (!f) return L[' ']; return L[ch !== l ? f.toUpperCase() : f] || L[' ']; }
  function measure(text) { var w = 0; for (var i = 0; i < text.length; i++) w += text[i] === ' ' ? 290 : glyph(text[i])[0]; return w; }
  function smooth(p, step) {                       // Catmull-Rom through the points, even steps
    var q = [], n = p.length, i, k; if (n < 2) return p.slice();
    for (i = 0; i < n - 1; i++) {
      var a = p[i ? i - 1 : 0], b = p[i], c = p[i + 1], d = p[i + 2 < n ? i + 2 : n - 1], m = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / step));
      for (k = 0; k < m; k++) { var t = k / m, t2 = t * t, t3 = t2 * t; q.push([0, 1].map(function (j) { return .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3); })); }
    }
    q.push(p[n - 1]); return q;
  }
  function lay(lines) {                            // -> strokes in canvas pixels
    var out = [];
    lines.forEach(function (L) {
      if (L.fit) L.size = Math.min(L.size, L.fit / measure(L.text) * 1000);
      var s = L.size / 1000, w = measure(L.text) * s, x = L.align === 'left' ? L.x : L.x - w / 2, sl = Math.tan((L.slope || 0) * Math.PI / 180), x0 = L.x;
      for (var i = 0; i < L.text.length; i++) {
        var ch = L.text[i]; if (ch === ' ') { x += 290 * s; continue; }
        var g = glyph(ch);
        g[1].forEach(function (a) {
          var p = []; for (var k = 0; k < a.length; k += 2) { var px = x + a[k] * s; p.push([px, L.y - a[k + 1] * s - (px - x0) * sl]); }
          if (p.length === 1) p.push([p[0][0] + 1, p[0][1] + 1]);
          out.push({ p: smooth(p, 1.6), w: Math.min(L.width || 999, L.size * (L.thick || 0.108)) });
        });
        x += g[0] * s;
      }
    });
    return out;
  }
  function join(st) {                              // letters that touch become one movement of the hand
    var o = []; st.forEach(function (s) { var l = o[o.length - 1]; if (l && l.w === s.w) { var e = l.p[l.p.length - 1], b = s.p[0]; if (Math.hypot(e[0] - b[0], e[1] - b[1]) < l.w * .9) { l.p = l.p.concat(s.p); return; } } o.push({ p: s.p.slice(), w: s.w }); }); return o;
  }
  function write(cv, lines, opt) {
    opt = opt || {}; var T = opt.tones || ['#6d0315', '#c8203a', '#7b0418']; var c = cv.getContext('2d'), st = join(lay(lines)), r = rng(opt.seed || 11), total = 0, W = { tip: null, strokes: st };
    st.forEach(function (s, q) {
      s.n = s.p.length; s.t0 = total; var nx = st[q + 1], e = s.p[s.p.length - 1], far = nx ? Math.hypot(nx.p[0][0] - e[0], nx.p[0][1] - e[1]) : 0;   // the hand needs time to reach the next letter (31 Dec: it used to jump)
      total += s.n + (nx ? 14 + far * .26 : 6); s.done = 0;
      var B = Math.max(9, Math.round(s.w / 1.5)); s.b = [];
      for (var i = 0; i < B; i++) { var u = (i + .5) / B * 2 - 1; s.b.push({ u: u, f: noise(r, 64), g: noise(r, 64), o: r() * 60, tone: r() }); }
      s.edge = noise(r, 64); s.press = noise(r, 32);
    });
    W.total = total;
    function seg(s, i, top) {
      var a = s.p[i - 1], b = s.p[i], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, ang = Math.atan2(dy, dx);
      var nx = Math.cos(ang * .72 + 2.05 * .28 + Math.PI / 2 * .0), pr = .86 + .28 * s.press(i / 26), k = s.p.length;
      var end = Math.min(1, .55 + i / 9, .5 + (k - i) / 8), side = .80 + .20 * Math.abs(Math.sin(ang + .7));   // slanted bullet: thinner on one diagonal
      var h = s.w / 2 * pr * end * side * (1 + .10 * (s.edge(i / 5) - .5)), px = -dy / l, py = dx / l;
      if (!top) { c.lineCap = 'round';
      c.globalAlpha = .9; c.strokeStyle = opt.color || '#97091f'; c.lineWidth = h * 1.86; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); c.globalAlpha = 1; return; }
      c.lineCap = 'butt';
      for (var j = 0; j < s.b.length; j++) {
        var q = s.b[j], v = q.f(i / 17 + q.o), z = q.g(i / 6 + q.o), e = Math.abs(q.u), o = q.u * h * (1 + .06 * (z - .5));
        var lw = s.w / s.b.length * 1.35, ex = dx / l * .8, ey = dy / l * .8, col, al;
        if (e > .86) { col = T[0]; al = .30 + .35 * v; }
        else if (v > .66 && q.tone > .35) { col = T[1]; al = (v - .66) * 1.9; }
        else if (v < .30) { col = T[2]; al = (.30 - v) * 2; }
        else continue;
        c.globalAlpha = Math.min(.75, al); c.strokeStyle = col; c.lineWidth = lw; c.beginPath();
        c.moveTo(a[0] + px * o - ex, a[1] + py * o - ey); c.lineTo(b[0] + px * o + ex, b[1] + py * o + ey); c.stroke();
      }
      if (s.w > 10) { var hv = s.edge(i / 9 + 20); if (hv > .56) { var ho = -h * .42 * Math.sign(px * -.5 + py * -.8 || 1) * -1; c.globalAlpha = (hv - .56) * .9; c.strokeStyle = '#ff9aa6'; c.lineWidth = Math.max(1, s.w * .05); c.beginPath(); c.moveTo(a[0] + px * ho, a[1] + py * ho); c.lineTo(b[0] + px * ho, b[1] + py * ho); c.stroke(); } }
      c.globalAlpha = 1;
    }
    W.draw = function (t) {
      var at = t * total; W.tip = null;
      for (var i = 0; i < st.length; i++) {
        var s = st[i], n = Math.max(0, Math.min(s.n - 1, Math.floor(at - s.t0)));
        var lag = Math.ceil(s.w * .5 / 1.6) + 2, over = at >= s.t0 + s.n - 1;
        for (var k = s.done + 1; k <= n; k++) { seg(s, k, 0); if (k - lag > 0) seg(s, k - lag, 1); s.top = Math.max(s.top || 0, k - lag); }
        if (n > s.done) s.done = n;
        if (over && !s.fin) { s.fin = 1; for (k = (s.top || 0) + 1; k < s.n; k++) seg(s, k, 1); }
        if (at >= s.t0) { W.tip = s.p[n]; W.lift = 0; W.down = at < s.t0 + s.n; if (at > s.t0 + s.n && st[i + 1]) { var f = Math.min(1, (at - s.t0 - s.n) / (st[i + 1].t0 - s.t0 - s.n)); W.lift = Math.sin(Math.PI * f); f = f * f * (3 - 2 * f); var e = s.p[s.n - 1], b = st[i + 1].p[0]; W.tip = [e[0] + (b[0] - e[0]) * f, e[1] + (b[1] - e[1]) * f]; } }
      }
    };
    return W;
  }
  window.Lipstick = { write: write, measure: measure };
})();
