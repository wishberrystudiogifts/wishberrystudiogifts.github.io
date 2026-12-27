/* PREVIEW FILM ONLY (27 Dec 2026): stands in for the product's design.js while the real envelope is being painted. All movement is a function of time: WBDemo.frame(now). */
window.WBDesign = (function () {
  'use strict';
  var stage, bg, draw, E = {}, t0 = null, SPEC, readyDraw, ready = new Promise(function (ok) { readyDraw = ok; }), OPEN = 5.0;
  var A = '/_wip/wedding-1/demo/art/';
  function el(tag, cls, text, parent) { var e = document.createElement(tag); e.className = cls; if (text) e.textContent = text; parent.appendChild(e); return e; }
  function img(n, cls, parent) { var i = el('img', cls, '', parent); i.src = A + n + '.webp'; return i; }
  function cl(x) { return Math.max(0, Math.min(1, x)); }
  function io(x) { x = cl(x); return x * x * (3 - 2 * x); }
  function ou(x) { x = cl(x); return 1 - Math.pow(1 - x, 3); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function mount(stageEl, v) {
    stage = stageEl; stage.textContent = '';
    if (!bg) {
      bg = document.createElement('canvas'); bg.id = 'living'; bg.width = 864; bg.height = 1536; document.body.insertBefore(bg, document.body.firstChild);
      fetch('/_wip/wedding-1/candles/scene-u-261223.json').then(function (r) { return r.json(); }).then(function (s) { return WBLiving.start(bg, '/_wip/wedding-1/src/T-terrace-u-261223.webp', '/_wip/wedding-1/candles/out/flames.webp', s); }).then(function (d) { draw = d; readyDraw(); });
    } else document.body.insertBefore(bg, document.body.firstChild);
    var w = el('div', 'd3', '', stage); E.sh = el('div', 'esh', '', w);
    E.b = el('div', 'env eb', '', w); img('env-back', 'lay', E.b); E.fi = img('env-flapin', 'flapin', E.b);
    E.c = el('div', 'dcard', '', w);
    var c = el('div', 't-in', '', E.c);
    var n1 = el('p', 't-name', v.n1, c); el('p', 't-and', 'and', c); el('p', 't-name', v.n2, c); if (v.intro) el('p', 't-intro', v.intro, c); el('span', 't-rule', '', c);
    if (v.dateText) el('p', 't-date', v.dateText, c); if (v.timeText) el('p', 't-date', v.timeText, c); el('p', 't-place', v.venue || v.city, c);
    E.f = el('div', 'env ef', '', w); img('env-pocket', 'lay', E.f); E.fl = el('div', 'flap', '', E.f); img('env-flap', 'lay', E.fl); img('seal', 'seal', E.fl);
  }
  function open() { t0 = performance.now() / 1000; return new Promise(function (ok) { setTimeout(ok, OPEN * 1000); }); }
  function frame(now) {
    if (!draw || !stage) return;
    var W = stage.clientWidth, H = stage.clientHeight, t = t0 === null ? -1 : now - t0, sc = cl(scrollY / (H * .8));
    var night = .62 * io((t - .4) / 3.4) + .38 * io(sc), zoom = 1.0 + .07 * io(now / 5) + .10 * io((t - .2) / 4);
    draw(now, { n: night, zoom: zoom });
    // the envelope: lies on the linen, is lifted to the reader, opens, sinks away behind the card
    var k = io(t / 1.05), u = W * .86 / 430, sceneH = Math.max(H, W * 2048 / 1152), lieS = sceneH / 2048 * 1.04 * zoom, gone = io((t - 3.15) / 1.0);
    var ex = 0, ey = mix(sceneH * .165 * zoom, H * .075, k) + gone * H * .75, es = mix(lieS, u, k), rx = mix(57, 0, k), rz = mix(-5, 0, k);
    var T = 'translate(-50%,-50%) translate(' + ex + 'px,' + ey + 'px) scale(' + es + ') rotateX(' + rx + 'deg) rotateZ(' + rz + 'deg)', lum = 'brightness(' + mix(.86, 1.0 - night * .22, k) + ')';
    E.b.style.transform = E.f.style.transform = T; E.b.style.filter = E.f.style.filter = lum; E.b.style.opacity = E.f.style.opacity = 1 - io((t - 3.5) / .6);
    E.sh.style.transform = 'translate(-50%,-50%) translate(' + (ex + 4 * es + k * 8) + 'px,' + (mix(ey, sceneH * .2, k) + 7 * es) + 'px) scale(' + es * mix(1, .95, k) + ') rotateX(57deg) rotateZ(-5deg)'; E.sh.style.opacity = .72 * (1 - io(t / .8));
    var f = io((t - .95) / .85) * 180;                                       // flap: over the hinge
    E.fl.style.transform = 'rotateX(' + f + 'deg)'; E.fl.style.visibility = f < 90 ? 'visible' : 'hidden'; E.fi.style.transform = 'rotateX(' + (f - 180) + 'deg)'; E.fi.style.visibility = f >= 90 ? 'visible' : 'hidden';
    // the card: on its side in the envelope, slides out, turns upright, comes to its place
    var under = parseFloat(stage.style.getPropertyValue('--wed-under')) || 0, top = 16, ch = Math.min(H - under - top - 18, W * .88 * 1.4, 620), finY = top + (H - under - top - ch) / 2 + ch / 2 - H / 2;
    var out = io((t - 1.75) / 1.15), up = io((t - 2.75) / 1.45), inS = 404 * u / ch, cy = ey - gone * H * .75 + (6 - out * 300) * u;
    E.c.style.height = ch + 'px'; E.c.style.width = ch / 1.4 + 'px';
    E.c.style.transform = 'translate(-50%,-50%) translateY(' + mix(cy, finY, up) + 'px) scale(' + mix(inS, 1, up) + ') rotate(' + mix(-90, 0, up) + 'deg)';
    E.c.style.visibility = t > 1.2 ? 'visible' : 'hidden'; E.c.style.zIndex = t > 2.85 ? 9 : 2; E.c.style.filter = 'brightness(' + mix(.9, 1, up) + ')';
  }
  window.WBDemo = { frame: frame, ready: ready };
  return { mount: mount, open: open, instant: function () { t0 = -99; }, sample: window.__sample, stamps: {}, fonts: ['20px "Della Respira"', '18px "Cardo"', 'italic 18px "Cardo"', '30px "Corinthia"'] };
})();
