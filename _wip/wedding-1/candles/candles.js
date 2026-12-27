/* Living candle flames on a still photo: no video file, works in low-power mode, stands still for "reduce motion".
   WBCandles.start(img, sheetUrl, spec) lays two small canvases over <img> (img must sit in a positioned parent and share its box):
   the flames (each = the background behind it + the flame, bent row by row from the wick up) and their light on what is around them.
   Everything else is the untouched photo; with no movement the picture is the photo itself.
   spec.loop (seconds): all movement repeats after that time. WBCandles.draw(t) draws one moment (for filming). */
window.WBCandles = (function () {
  'use strict';
  var R = 3, Q = 4, G = .25, AIR = 250, TAU = Math.PI * 2, st = null;     // R, G: canvas pixels per photo pixel (flames, light)
  function wave(t, T, seed, list) {          // sum of sines whose periods all fit in T
    for (var s = 0, i = 0; i < list.length; i++) s += list[i][1] * Math.sin(TAU * Math.max(1, Math.round(list[i][0] * T)) * t / T + seed * (i * 1.7 + 2.3) + i);
    return s;
  }
  function canvas(w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
  // one patch of the sheet on its own canvas, q times larger; nothing from the neighbouring patches can leak in. fade: [side, top, bottom from, bottom to]
  function cut(sheet, sx, sy, w, h, q, fade) {
    var a = canvas(w, h), z = canvas(w * q, h * q), c = z.getContext('2d'); a.getContext('2d').drawImage(sheet, sx, sy, w, h, 0, 0, w, h);
    c.imageSmoothingQuality = 'high'; c.drawImage(a, 0, 0, w * q, h * q);
    if (fade) {
      c.globalCompositeOperation = 'destination-in';
      [[z.width, 0, fade[0], 1 - fade[0], 1], [0, z.height, fade[1], fade[2], fade[3]]].forEach(function (f) {
        var l = c.createLinearGradient(0, 0, f[0], f[1]); l.addColorStop(0, 'transparent'); l.addColorStop(f[2], '#000'); l.addColorStop(f[3], '#000'); l.addColorStop(f[4], 'transparent');
        c.fillStyle = l; c.fillRect(0, 0, z.width, z.height);
      });
    }
    return z;
  }
  function start(img, sheetUrl, spec) {
    return new Promise(function (ok, no) { var s = new Image(); s.onload = function () { ok(s); }; s.onerror = no; s.src = sheetUrl; }).then(function (sheet) {
      var F = spec.flames, H = spec.h - spec.below, xs = F.map(function (f) { return Math.round(f.x); }), ys = F.map(function (f) { return Math.round(f.y); });
      function layer(l, t, r, b, k, blend) {
        var x0 = Math.min.apply(0, xs) - l, y0 = Math.min.apply(0, ys) - t, w = Math.max.apply(0, xs) + r - x0, h = Math.max.apply(0, ys) + b - y0, c = canvas(Math.round(w * k), Math.round(h * k));
        c.setAttribute('aria-hidden', 'true');
        c.style.cssText = 'position:absolute;pointer-events:none;left:' + x0 / spec.sceneW * 100 + '%;top:' + y0 / spec.sceneH * 100 + '%;width:' + w / spec.sceneW * 100 + '%;height:' + h / spec.sceneH * 100 + '%' + (blend ? ';mix-blend-mode:' + blend : '');
        img.parentNode.appendChild(c); return { c: c, x: c.getContext('2d'), x0: x0, y0: y0 };
      }
      var glow = canvas(256, 256), g = glow.getContext('2d'), rg = g.createRadialGradient(128, 128, 0, 128, 128, 128);
      [[0, .55], [.12, .36], [.3, .16], [.6, .04], [1, 0]].forEach(function (s) { rg.addColorStop(s[0], 'rgba(255,150,62,' + s[1] + ')'); }); g.fillStyle = rg; g.fillRect(0, 0, 256, 256);
      st = { spec: spec, glow: glow, xs: xs, ys: ys,
        back: F.map(function (f, i) { return cut(sheet, 0, i * spec.h, spec.w, spec.h, R, [.12, .12, (H + .5) / spec.h, (H + 3.5) / spec.h]); }),
        fire: F.map(function (f, i) { return cut(sheet, spec.w, i * spec.h, spec.w, spec.h, Q); }),
        air: layer(AIR, AIR, AIR, AIR, G, 'screen'), top: layer(spec.w, H + 6, spec.w, spec.below, R) };
      draw(0);
      if (!spec.manual && !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) run();
    });
  }
  function draw(t) {
    var S = st.spec, T = S.loop || 60, x = st.top.x, g = st.air.x, H = S.h - S.below, on = S.still ? 0 : 1;
    x.globalAlpha = 1; x.clearRect(0, 0, st.top.c.width, st.top.c.height); g.globalAlpha = 1; g.clearRect(0, 0, st.air.c.width, st.air.c.height);
    S.flames.forEach(function (f, i) {
      var lag = i * .16, gust = on * Math.pow(.5 + .5 * wave(t - lag, T, 4, [[.13, .65], [.27, .35]]), 2.2);             // one breeze passes the candles one after the other
      var lean = 6.5 * gust * (.55 + .45 * wave(t - lag, T, 1.1, [[.5, .6], [.9, .4]])) + on * 1.5 * wave(t, T, 5 + i * 3.1, [[.38, .55], [.75, .3], [1.6, .15]]);   // px at the tip
      var rip = on * (.35 + 1.1 * gust), tall = 1 + on * .075 * wave(t, T, 9 + i * 2.3, [[.63, .45], [1.5, .3], [3.9, .25]]) - .13 * gust, slim = 1 + (1 - tall) * .45;
      var lum = 1 - on * .06 + on * .06 * wave(t, T, 13 + i * 1.9, [[.88, .4], [2.6, .35], [5.6, .25]]) - .1 * gust;
      var up = f.height, L = st.fire[i], left = st.xs[i] - S.w / 2 - st.top.x0, foot = st.ys[i] - st.top.y0, mid = f.x - st.xs[i] + S.w / 2;
      x.globalAlpha = 1; x.drawImage(st.back[i], left * R, (foot - H) * R);
      x.globalAlpha = Math.max(0, Math.min(1, lum));
      for (var yy = Math.floor((foot - H * tall) * R), end = (foot + 1) * R; yy < end; yy++) {     // whole canvas rows, so strips never overlap or leave gaps
        var a = (foot - (yy + .5) / R) / up, src = H - a * up / (a > 0 ? tall : 1), k = Math.max(0, Math.min(a, 1.7));     // k: 0 at the wick, 1 at the tip
        if (src < 0) continue;
        var dx = lean * Math.pow(k, 1.75) + rip * k * Math.sin(TAU * (Math.round(2.4 * T) * t / T - k * .6) + i * 2), wide = 1 + (slim - 1) * Math.min(1, k * 2);
        x.drawImage(L, 0, Math.max(0, src * Q - Q / R / 2), S.w * Q, Q / R, (left + mid + dx - mid * wide) * R, yy, S.w * wide * R, 1);
      }
      // the same light in the air, on the wax, the flowers and the linen
      var gx = st.xs[i] - st.air.x0 + lean * .4, gy = st.ys[i] - st.air.y0 - up * .5, p = on * Math.max(0, lum - .74);
      [[58, .5], [120, .34], [235, .26]].forEach(function (q) { g.globalAlpha = q[1] * p; g.drawImage(st.glow, (gx - q[0]) * G, (gy - q[0]) * G, q[0] * 2 * G, q[0] * 2 * G); });
    });
  }
  function run() {
    var last = 0, seen = true;
    if (window.IntersectionObserver) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; }).observe(st.top.c);
    requestAnimationFrame(function f(n) { requestAnimationFrame(f); if (!seen || n - last < 31) return; last = n; draw(n / 1000); });
  }
  return { start: start, draw: function (t) { draw(t); } };
})();
