/* Lipstick writing on a canvas, for any words: crisp letters of a real script hand, uncovered along the way a hand would write them.
   var w = Lipstick.write(canvas, [{text,x,y,size,fit,align,slope,color}], {}); w.draw(t) paints up to progress t (0..1); w.tip = where the bullet is.
   Letters: letters.js (outline + strokes). 31 Dec 2026: outlines instead of a rough brush, so the edges stay sharp on every screen. */
(function () {
  'use strict';
  var FALL = { '’': "'", '‘': "'", '“': '"', '”': '"', '–': '-', '—': '-', 'ő': 'ö', 'ű': 'ü', 'ł': 'l', 'Ł': 'L', 'ą': 'a', 'ę': 'e', 'ń': 'n', 'ś': 's', 'ź': 'z', 'ż': 'z', 'ğ': 'g', 'ş': 's', 'ı': 'i', 'İ': 'I', 'đ': 'd', 'Đ': 'D' };
  function base(ch) { var L = window.LETTERS; if (L[ch]) return ch; if (FALL[ch] && L[FALL[ch]]) return FALL[ch]; var n = ch.normalize ? ch.normalize('NFD').charAt(0) : ch; return L[n] ? n : ' '; }
  function measure(text) { var w = 0; for (var i = 0; i < text.length; i++) w += window.LETTERS[base(text[i])][0]; return w; }
  var paths = {}, outline = function (ch) { return paths[ch] || (paths[ch] = new Path2D(window.LETTERS[ch][1])); };
  function even(p, step) { var o = [p[0]], l = 0; for (var i = 1; i < p.length; i++) { var a = p[i - 1], b = p[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]), k = step - l; while (k <= d) { o.push([a[0] + (b[0] - a[0]) * k / d, a[1] + (b[1] - a[1]) * k / d]); k += step; } l = d - (k - step); } o.push(p[p.length - 1]); return o; }
  function write(cv, lines, opt) {
    opt = opt || {}; var c = cv.getContext('2d'), G = [], S = [], total = 0, W = { tip: null, strokes: S };
    lines.forEach(function (L, n) {
      var size = L.fit ? Math.min(L.size, L.fit / measure(L.text) * 1000) : L.size, s = size / 1000, w = measure(L.text) * s, x = L.align === 'left' ? L.x : L.x - w / 2, sl = Math.tan((L.slope || 0) * Math.PI / 180);
      for (var i = 0; i < L.text.length; i++) {
        var ch = base(L.text[i]), a = window.LETTERS[ch], y = L.y - (x - L.x) * sl; if (!a[1]) { x += a[0] * s; continue; }
        var g = { ch: ch, m: [s, -s * sl, 0, -s, x, y], s: s, w: a[3] * s, k: [], size: size }; G.push(g);   // the line climbs, the letters lean with it
        a[2].forEach(function (q) { var p = []; for (var k = 0; k < q.length; k += 2) p.push([x + q[k] * s, y - q[k] * s * sl - q[k + 1] * s]); if (p.length === 1) p.push([p[0][0] + 1, p[0][1]]);
          var o = { p: even(p, 1.6), g: g, line: n }; g.k.push(o); S.push(o); });
        x += a[0] * s;
      }
    });
    S.forEach(function (s, q) { s.n = s.p.length; s.t0 = total; var nx = S[q + 1], e = s.p[s.n - 1], far = nx ? Math.hypot(nx.p[0][0] - e[0], nx.p[0][1] - e[1]) : 0; total += s.n + (nx ? (far < 12 ? 2 : 10 + far * .26) : 6); });
    W.total = total;
    /* one finished letter as a small picture: a rich red body, a darker rim, a soft shine */
    function sprite(g) {
      if (g.pic) return g.pic; var z = c.getTransform ? c.getTransform().a || 1 : 1, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      g.k.forEach(function (s) { s.p.forEach(function (p) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); }); });
      var m = g.w + (opt.glass ? 12 : 4); x0 = Math.floor(x0 - m); y0 = Math.floor(y0 - m); x1 = Math.ceil(x1 + m); y1 = Math.ceil(y1 + m); g.box = [x0, y0, x1 - x0, y1 - y0];
      var k = document.createElement('canvas'); k.width = Math.ceil((x1 - x0) * z); k.height = Math.ceil((y1 - y0) * z); var d = k.getContext('2d'), P = outline(g.ch);
      d.setTransform(z, 0, 0, z, -x0 * z, -y0 * z);
      if (opt.glass) { d.save(); d.translate(4, 6); d.transform.apply(d, g.m); d.fillStyle = 'rgba(120,20,44,.17)'; d.fill(P); d.restore(); }   /* on a mirror: the silver behind the glass shows the letter again */
      d.save(); d.transform.apply(d, g.m); var f = d.createLinearGradient(0, 760, 0, -260); f.addColorStop(0, '#ae0a2d'); f.addColorStop(.55, '#9c0726'); f.addColorStop(1, '#8b0520'); d.fillStyle = f; d.fill(P); d.clip(P);
      d.restore();
      d.save(); d.transform.apply(d, g.m); d.clip(P); d.setTransform(z, 0, 0, z, -x0 * z, -y0 * z); d.lineCap = d.lineJoin = 'round';
      /* wax: thin streaks that follow the hand, a little lighter or darker, and one soft shine */
      var r = 7 + g.ch.charCodeAt(0) * 31, rnd = function () { r = (r * 16807) % 2147483647; return r / 2147483647; };
      g.k.forEach(function (s) { if (s.n < 10) return; var h = g.w / 2.56;
        for (var j = 0; j < 9; j++) { var u = (j + .5) / 9 * 2 - 1, o = u * h, i = Math.floor(rnd() * 12);
          while (i < s.n - 3) { var len = 16 + Math.floor(rnd() * 46), e = Math.min(s.n - 1, i + len), light = rnd() > .5; d.strokeStyle = light ? 'rgba(236,72,104,' + (.10 + rnd() * .16) + ')' : 'rgba(84,0,20,' + (.08 + rnd() * .16) + ')'; d.lineWidth = Math.max(.8, g.w * (.035 + rnd() * .05)); d.beginPath();
            for (var q = i; q <= e; q += 2) { var A = s.p[Math.max(0, q - 5)], B = s.p[Math.min(s.n - 1, q + 5)], l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, X = s.p[q][0] - (B[1] - A[1]) / l * o, Y = s.p[q][1] + (B[0] - A[0]) / l * o; q === i ? d.moveTo(X, Y) : d.lineTo(X, Y); } d.stroke(); i = e + Math.floor(rnd() * 14); } } });
      d.restore(); return g.pic = k;
    }
    function put(g) { var k = sprite(g), b = g.box; c.drawImage(k, b[0], b[1], b[2], b[3]); }
    var tmp = document.createElement('canvas'), done = 0;   // letters before "done" are on the canvas for good
    function part(g, at) {
      var k = sprite(g), b = g.box, z = k.width / b[2]; tmp.width = k.width; tmp.height = k.height; var d = tmp.getContext('2d'); d.setTransform(z, 0, 0, z, -b[0] * z, -b[1] * z); d.lineCap = d.lineJoin = 'round'; d.lineWidth = g.w;
      g.k.forEach(function (s) { var n = Math.min(s.n - 1, Math.floor(at - s.t0)); if (n < 0) return; d.beginPath(); d.moveTo(s.p[0][0], s.p[0][1]); for (var i = 1; i <= n; i++) d.lineTo(s.p[i][0], s.p[i][1]); if (n < 1) d.lineTo(s.p[0][0] + .1, s.p[0][1]); d.stroke(); });
      d.setTransform(1, 0, 0, 1, 0, 0); d.globalCompositeOperation = 'source-in'; d.drawImage(k, 0, 0); d.globalCompositeOperation = 'source-over';
      c.drawImage(tmp, b[0], b[1], b[2], b[3]);
    }
    var last = null;
    W.draw = function (t) {
      var at = t * total, i; W.tip = null;
      if (last) { var b = last.box; c.save(); c.beginPath(); c.rect(b[0], b[1], b[2], b[3]); c.clip(); c.clearRect(b[0], b[1], b[2], b[3]); for (i = 0; i < done; i++) { var o = G[i].box; if (o[0] < b[0] + b[2] && o[0] + o[2] > b[0] && o[1] < b[1] + b[3] && o[1] + o[3] > b[1]) put(G[i]); } c.restore(); last = null; }
      while (done < G.length) { var g = G[done], e = g.k[g.k.length - 1]; if (at < e.t0 + e.n - 1) break; put(g); done++; }
      if (done < G.length && at >= G[done].k[0].t0) { part(G[done], at); last = G[done]; }
      for (i = S.length - 1; i >= 0; i--) if (at >= S[i].t0) { var s = S[i], nx = S[i + 1], q = at - s.t0 - s.n; W.tip = s.p[Math.min(s.n - 1, Math.floor(at - s.t0))]; W.lift = 0; W.down = q < 0;
        if (q > 0 && nx) { var f = Math.min(1, q / (nx.t0 - s.t0 - s.n)), e2 = s.p[s.n - 1], n0 = nx.p[0]; W.lift = Math.sin(Math.PI * f) * Math.min(1, Math.hypot(n0[0] - e2[0], n0[1] - e2[1]) / 60); f = f * f * (3 - 2 * f); W.tip = [e2[0] + (n0[0] - e2[0]) * f, e2[1] + (n0[1] - e2[1]) * f]; } break; }
    };
    return W;
  }
  window.Lipstick = { write: write, measure: measure };
})();
