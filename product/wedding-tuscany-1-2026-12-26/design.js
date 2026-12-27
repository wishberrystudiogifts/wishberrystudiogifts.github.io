/* "A Letter from Tuscany" — design 1 of the wedding websites. The engine is shared/wedding.js; its head comment describes this interface.
   THE ART (27 Dec 2026): a terracotta handmade envelope with a torn arch flap lies on the linen of the wedding table, in the table's own
   perspective; an ivory wax seal carries the couple's initials (a relief drawn from real text); after the tap the envelope is lifted to
   the reader, the arch opens on a painted Tuscan view, the letter comes out FOLDED and unfolds. Every movement is a function of time
   (frame) and uses transform / opacity only. Layers: assets/, built by _wip/wedding-1/tools/build_envelope_wed.py and build_card_wed.py.
   STILL TO COME (see the project document): the camera's arrival from the hills, the living evening and fireflies, the postcard face of
   the save the date. */
window.WBDesign = (function () {
  'use strict';
  var stage = null, E = {}, t0 = null, raf = 0, state = 'sealed', OPEN = 4.7, WIDE = '(min-aspect-ratio: 9 / 10)';
  /* where the envelope lies, in parts of the scene picture; its width there; the tilt of the table; how close the camera stands */
  var LIE = { u: { x: .365, y: .765, w: .285, rx: 62, rz: -5, zoom: 1.2, k: 1152 / 2048 }, s: { x: .40, y: .775, w: .17, rx: 66, rz: -4, zoom: 1.1, k: 1728 / 1296 } };
  function el(tag, cls, text, parent) { var e = document.createElement(tag); e.className = cls; if (text) e.textContent = text; parent.appendChild(e); return e; }
  function cl(x, a, b) { return Math.max(a === undefined ? 0 : a, Math.min(b === undefined ? 1 : b, x)); }
  function io(x) { x = cl(x); return x * x * (3 - 2 * x); }
  function mix(a, b, k) { return a + (b - a) * k; }

  /* the initials on the wax: a relief computed from the letters themselves (light from the far end of the table, a touch from the right) */
  function seal(cv, text) {
    var N = 240, c = document.createElement('canvas'); c.width = c.height = N; var x = c.getContext('2d');
    var size = text.length > 3 ? 50 : 62;
    x.font = size + 'px "Della Respira", "Cardo", Georgia, serif'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#fff';
    var m = x.measureText(text), room = 104; if (m.width > room) { size = size * room / m.width; x.font = size + 'px "Della Respira", "Cardo", Georgia, serif'; }
    x.fillText(text, N / 2, N / 2 + size * .345);
    var d = x.getImageData(0, 0, N, N).data, h = new Float32Array(N * N), b = new Float32Array(N * N), i, j, p, r;
    for (i = 0; i < N * N; i++) h[i] = d[i * 4 + 3] / 255;
    for (r = 0; r < 2; r++) {                                              // two small box blurs: the shoulders of raised letters
      for (j = 0; j < N; j++) for (i = 1; i < N - 1; i++) { p = j * N + i; b[p] = (h[p - 1] + h[p] + h[p + 1]) / 3; }
      for (j = 1; j < N - 1; j++) for (i = 0; i < N; i++) { p = j * N + i; h[p] = (b[p - N] + b[p] + b[p + N]) / 3; }
    }
    cv.width = cv.height = N; var o = cv.getContext('2d'), out = o.createImageData(N, N), q = out.data;
    for (j = 1; j < N - 1; j++) for (i = 1; i < N - 1; i++) {
      p = j * N + i; var gx = (h[p + 1] - h[p - 1]), gy = (h[p + N] - h[p - N]), lit = (-.24 * gx + .72 * gy) * 3.4, top = h[p];
      var a = lit > 0 ? Math.min(1, lit) * .85 : Math.min(1, -lit) * .62, k = p * 4;
      if (lit > 0) { q[k] = 255; q[k + 1] = 251; q[k + 2] = 240; } else { q[k] = 122; q[k + 1] = 92; q[k + 2] = 62; }
      if (top > .5 && a < .16) { q[k] = 252; q[k + 1] = 246; q[k + 2] = 232; a = .16 * top; }     // the flat top of a letter is a breath lighter
      q[k + 3] = a * 255;
    }
    o.putImageData(out, 0, 0);
  }

  /* the face of the letter (live text on the painted paper). The fold runs between the names and the rest. */
  function face(parent, v, level, copy) {
    var f = el('div', 't-face', '', parent), c = el('div', 't-in', '', f), top = el('div', 't-top', '', c), bot = el('div', 't-bot', '', c);
    if (copy) f.setAttribute('aria-hidden', 'true');
    if (level === 1) el('p', 't-cap', 'Save the date', top);
    var ns = el('div', 't-names', '', top), names = [el('p', 't-name', v.n1, ns)];
    el('p', 't-and', 'and', ns); names.push(el('p', 't-name', v.n2, ns));
    if (v.intro) el('p', 't-intro', v.intro, bot);
    el('span', 't-rule', '', bot);
    if (v.dateText) el('p', 't-date', v.dateText, bot);
    if (level === 2 && v.timeText) el('p', 't-time', v.timeText, bot);
    if (level === 2 && v.venue) { el('p', 't-place', v.venue, bot); if (v.city) el('p', 't-city', v.city, bot); }
    else if (v.city || v.venue) el('p', 't-place', v.city || v.venue, bot);
    return { box: c, names: names };
  }
  function fit(f) {                                                        // long names get smaller letters
    var room = f.box.clientWidth * .98, widest = Math.max.apply(null, f.names.map(function (n) { return n.scrollWidth; }));
    if (widest > room && room > 0) f.box.style.setProperty('--fit', (room / widest).toFixed(3));
  }

  function mount(stageEl, v, level) {
    cancelAnimationFrame(raf); raf = 0; t0 = null; state = 'sealed';
    stage = stageEl; stage.textContent = '';
    E = { scene: el('div', 't-scene', '', stage), dim: el('div', 't-dim', '', stage), sh: el('div', 't-esh', '', stage) };
    E.b = el('div', 't-eg t-eb', '', stage); el('i', 't-back', '', E.b); E.fi = el('i', 't-flapin', '', E.b);
    E.c = el('div', 't-card', '', stage);
    var f2 = face(el('div', 't-half t-h2', '', E.c), v, level, true); E.flip = el('div', 't-flip', '', E.c);
    E.h1 = el('div', 't-half t-h1', '', E.c); var f1 = face(E.h1, v, level, false);
    E.f = el('div', 't-eg t-ef', '', stage); el('i', 't-pocket', '', E.f); E.fl = el('i', 't-flap', '', E.f);
    var s = el('span', 't-seal', '', E.fl), cv = el('canvas', '', '', s), ini = (v.initials || []).filter(Boolean).join('\u00b7');
    cv.setAttribute('aria-hidden', 'true');
    try { seal(cv, ini); if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (cv.isConnected) seal(cv, ini); }); } catch (e) {}
    fit(f1); fit(f2);
    if (!mount.wired) { mount.wired = true; window.addEventListener('resize', function () { if (stage && !raf) frame(); }); }
    frame();
  }

  function geo() {
    var W = stage.clientWidth, H = stage.clientHeight, L = window.matchMedia && matchMedia(WIDE).matches ? LIE.s : LIE.u, sh = Math.max(H, W / L.k);
    return { W: W, H: H, L: L, sh: sh, sw: sh * L.k };
  }
  /* the camera: zoom z, with the envelope's place kept at the height fy of the screen as far as the picture allows */
  function cam(g, z, fy) {
    var mx = Math.max(0, (g.sw * z - g.W) / 2), my = Math.max(0, (g.sh * z - g.H) / 2);
    return { z: z, tx: cl(-(g.L.x - .5) * g.sw * z, -mx, mx), ty: cl((fy - .5) * g.H - (g.L.y - .5) * g.sh * z, -my, my) };
  }

  function frame() {
    raf = 0; if (!stage || !E.scene) return;
    var t = state === 'sealed' ? -1 : state === 'done' ? 99 : (performance.now() - t0) / 1000;
    var g = geo(), L = g.L, W = g.W, H = g.H;
    var c = cam(g, mix(L.zoom, 1, io((t - .15) / 3.0)), mix(.60, .5, io(t / 3.0)));
    E.scene.style.transform = 'translate(-50%,-50%) translate(' + c.tx.toFixed(1) + 'px,' + c.ty.toFixed(1) + 'px) scale(' + c.z.toFixed(4) + ')';
    E.dim.style.opacity = io((t - .1) / 1.6).toFixed(3);
    // the envelope: lies on the linen -> is lifted to the reader -> opens -> sinks away behind the letter
    var k = io(t / 1.05), gone = io((t - 2.75) / 1.0), u = Math.min(W * .84, H * .50) / 430;
    var lx = c.tx + (L.x - .5) * g.sw * c.z, ly = c.ty + (L.y - .5) * g.sh * c.z, ls = g.sw * c.z * L.w / 430;
    var ex = mix(lx, 0, k), ey0 = mix(ly, H * .04, k), ey = ey0 + gone * H * .8, es = mix(ls, u, k), rx = mix(L.rx, 0, k), rz = mix(L.rz, 0, k);
    var T = 'translate(' + ex.toFixed(1) + 'px,' + ey.toFixed(1) + 'px) scale(' + es.toFixed(4) + ') perspective(1300px) rotateX(' + rx.toFixed(2) + 'deg) rotateZ(' + rz.toFixed(2) + 'deg)';
    var vis = t < 3.9 ? 'visible' : 'hidden', op = (1 - io((t - 3.2) / .6)).toFixed(3), lum = 'brightness(' + mix(.80, 1, k).toFixed(3) + ') saturate(' + mix(.88, 1, k).toFixed(3) + ')';
    E.b.style.transform = E.f.style.transform = T; E.b.style.filter = E.f.style.filter = lum; E.b.style.opacity = E.f.style.opacity = op; E.b.style.visibility = E.f.style.visibility = vis;
    E.sh.style.transform = 'translate(' + lx.toFixed(1) + 'px,' + ly.toFixed(1) + 'px) scale(' + (ls * mix(1, .95, k)).toFixed(4) + ') perspective(1300px) rotateX(' + L.rx + 'deg) rotateZ(' + L.rz + 'deg) translate(-5px,11px)';   // light comes from the far end: the shadow falls toward the reader
    E.sh.style.opacity = (.8 * (1 - io(t / .8))).toFixed(3);
    // the arch flap turns over its fold (drawn flat: it narrows to the fold, then its painted inside rises above the envelope)
    var a = io((t - .95) / .85) * Math.PI, cs = Math.cos(a);
    E.fl.style.transform = 'scaleY(' + Math.max(cs, .0001).toFixed(4) + ')'; E.fl.style.visibility = cs > 0 ? 'inherit' : 'hidden'; E.fl.style.filter = 'brightness(' + (1 - .22 * (1 - Math.abs(cs))).toFixed(3) + ')';
    E.fi.style.transform = 'scaleY(' + Math.max(-cs, .0001).toFixed(4) + ')'; E.fi.style.visibility = cs <= 0 ? 'inherit' : 'hidden'; E.fi.style.filter = 'brightness(' + (1 - .26 * (1 - Math.abs(cs))).toFixed(3) + ')';
    // the letter: folded in the pocket -> slides out -> comes to its place -> unfolds
    var under = parseFloat(stage.style.getPropertyValue('--wed-under')) || 0, top = parseFloat(stage.style.getPropertyValue('--wed-top')) || 16;
    var ch = Math.min(H - under - top - 18, W * .88 * 1.4, 620), finY = top + (H - under - top - ch) / 2 + ch / 2 - H / 2;
    var out = io((t - 1.7) / 1.05), up = io((t - 2.6) / 1.2), inS = 392 * u * 1.4 / ch;
    var cy = mix(ey0 + (5 - out * 292) * es - ch / 4 * inS, finY, up), sc = mix(inS, 1, up);
    E.c.style.transform = 'translate(0px,' + (cy - finY).toFixed(1) + 'px) scale(' + sc.toFixed(4) + ')';
    E.c.style.visibility = t > 1.4 ? 'visible' : 'hidden'; E.c.style.zIndex = t > 2.72 ? 4 : 2;
    var o1 = io((t - 3.3) / .55), o2 = io((t - 3.85) / .65), c1 = Math.cos(o1 * Math.PI / 2), s2 = Math.sin(o2 * Math.PI / 2);
    E.flip.style.transform = 'scaleY(' + Math.max(c1, .0001).toFixed(4) + ')'; E.flip.style.visibility = o1 < 1 ? 'inherit' : 'hidden'; E.flip.style.filter = 'brightness(' + (.985 - .16 * o1).toFixed(3) + ')';
    E.h1.style.transform = 'scaleY(' + Math.max(s2, .0001).toFixed(4) + ')'; E.h1.style.visibility = o1 >= 1 ? 'inherit' : 'hidden'; E.h1.style.filter = o2 < 1 ? 'brightness(' + (.86 + .14 * o2).toFixed(3) + ')' : '';
    if (state === 'opening') { if (t < OPEN) raf = requestAnimationFrame(frame); else { state = 'done'; frame(); if (E.ok) { E.ok(); E.ok = null; } } }
  }
  function open() {
    if (state !== 'sealed') return Promise.resolve();
    state = 'opening'; t0 = performance.now();
    return new Promise(function (ok) { E.ok = ok; raf = requestAnimationFrame(frame); setTimeout(function () { if (E.ok) { state = 'done'; frame(); E.ok && E.ok(); E.ok = null; } }, OPEN * 1000 + 600); });   // the timer: a tab in the background gets no frames
  }
  function instant() { cancelAnimationFrame(raf); raf = 0; state = 'done'; if (E.ok) { E.ok(); E.ok = null; } frame(); }
  /* for films and pictures of single moments (tools only): WBDesign.at(seconds after the tap, or -1 = sealed) */
  function at(sec) { cancelAnimationFrame(raf); raf = 0; if (sec < 0) state = 'sealed'; else { state = 'opening'; t0 = performance.now() - sec * 1000; } var s = state; frame(); cancelAnimationFrame(raf); raf = 0; state = s === 'opening' && sec >= OPEN ? 'done' : s; }

  function sample(level) {
    // 12 June 2027; once its "reply by" day (1 April) is over, the second Saturday of the next June
    var now = new Date(), y = Math.max(2027, now.getFullYear() + (now.getMonth() >= 3 ? 1 : 0)), first = new Date(Date.UTC(y, 5, 1, 12)).getUTCDay();
    var day = function (n) { return new Date(Date.UTC(y, 5, 1 + (6 - first) + 7 + n, 12)).toISOString().slice(0, 10); };
    var d = { n1: 'Sofia', n2: 'Luca', intro: level === 1 ? 'are getting married' : 'together with their families', city: 'Castellina in Chianti, Tuscany', venue: 'Villa Le Fontanelle', host: '' };
    if (level === 1) return { date: day(0), data: d };
    d.time = '17:00'; d.addr = 'Castellina in Chianti, Siena, Italy'; d.rsvpBy = y + '-04-01';
    d.welcome = 'We can’t wait to have you all around one long table.\n\nCome for the day or stay for the whole weekend — everything you need is on this page, and we’ll keep it up to date.';
    d.days = [{ label: 'Welcome aperitivo', date: day(-1) }, { label: 'The wedding day', date: day(0) }, { label: 'Farewell brunch', date: day(1) }];
    d.plan = [
      { d: 0, t: '18:30', what: 'Spritz and small bites', where: 'Piazza del Comune, Castellina' }, { d: 0, t: '20:30', what: 'Pizza from the wood oven', where: 'Come as you are' },
      { d: 1, t: '17:00', what: 'Ceremony', where: 'The cypress lawn' }, { d: 1, t: '18:00', what: 'Aperitivo', where: 'The terrace' }, { d: 1, t: '20:00', what: 'Dinner under the stars', where: 'The long table' }, { d: 1, t: '22:30', what: 'Dancing', where: 'The old wine cellar' },
      { d: 2, t: '10:30', what: 'Brunch in the garden', where: 'Until the last coffee' }];
    d.travel = [
      { h: 'Getting there', text: 'Fly to Florence (FLR) or Pisa (PSA). The villa is about an hour from Florence and an hour and a half from Pisa by car.' },
      { h: 'Shuttle from Siena', text: 'A bus leaves Siena at 3:45 PM on Saturday and drives back at midnight and at 1:30 AM. Tell us in your reply if you’d like a seat.' },
      { h: 'Stay: Borgo Le Vigne', text: 'A small country inn, ten minutes from the villa. Mention our names for the wedding rate.' },
      { h: 'Stay: Albergo della Torre', text: 'In the middle of Castellina — cafés at the door, and the shuttle stops outside.' }];
    d.dress = 'Summer formal — linen and light colors welcome; the lawn is uneven, block heels are kind.';
    d.faq = [
      { q: 'Can I bring a plus-one?', a: 'If your invitation says so, yes! If you’re not sure, just ask us.' },
      { q: 'Are children welcome?', a: 'Very much. There will be a small table, crayons and early pasta.' },
      { q: 'What if it rains?', a: 'June is usually dry. If not, we move into the old cellar, which is just as lovely.' },
      { q: 'Do I need a car?', a: 'It’s a beautiful drive, but no — the shuttle covers Saturday, and taxis run from Castellina.' }];
    d.gifts = 'Your presence is our present. If you’d like to give something more, you can add to our honeymoon fund.'; d.giftsUrl = 'https://www.example.com/honeymoon';
    return { date: day(0), data: d };
  }

  return { mount: mount, open: open, instant: instant, at: at, sample: sample, stamps: {},
    fonts: ['20px "Della Respira"', '18px "Cardo"', 'italic 18px "Cardo"', '30px "Corinthia"'] };
})();
