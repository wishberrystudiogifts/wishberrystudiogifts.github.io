/* "A Seat at the Long Table" — design 1 of the wedding websites (art direction 27 Dec 2026: _wip/wedding-1/fable/, IZBOR-2.md).
   The engine is shared/wedding.js; its head comment describes this interface. What the guest sees:
   a long wedding table after sunset, with one empty place. A waiter's gloved hand lays a terracotta envelope there (assets/hand*.mp4; without
   the film the envelope simply lies there). A tap lifts it to the reader (the evening behind goes soft, like behind something held close), the wax
   lets go in one piece and turns over with the arched flap, the letter comes out folded and unfolds. Day turns into night while the guest reads; "Joyfully accept" lights the bulbs over the arch one by one.
   One picture lies behind the whole page (evening.js draws it live: flames, breeze, dusk, stars, bulbs). Sound: sound.js, only after the tap.
   Every movement of the opening is a function of time (frame). Layers: assets/, built by _wip/wedding-1/table/. */
window.WBDesign = (function () {
  'use strict';
  var FILM = { u: { src: 'assets/hand.mp4?v=20261228m', box: [320, 1290, 832, 752] }, s: { src: 'assets/hand-wide.mp4?v=20261228m', box: [640, 704, 1408, 448] } };   // the hand's films and their place on the scene picture (x, y, width, height)
  var HAND = true;                                                // the waiter's hand brings the envelope (false = the envelope already lies there)
  var stage = null, root = null, E = {}, V = null, LV = 2, t0 = null, raf = 0, state = 'sealed', OPEN = 5.1, CRACK = .1, EW = 430, EH = 307, FH = 160, WIDE = '(min-aspect-ratio: 9 / 10)';
  /* the four corners of the lying envelope in the pixels of the scene picture (upright, wide) */
  var LIE = { u: [[375, 1581], [715, 1569], [739, 1741], [363, 1755]], s: [[742, 958], [1014, 948], [1052, 1047], [712, 1059]] };
  function el(tag, cls, text, parent) { var e = document.createElement(tag); e.className = cls; if (text) e.textContent = text; parent.appendChild(e); return e; }
  function cl(x, a, b) { return Math.max(a === undefined ? 0 : a, Math.min(b === undefined ? 1 : b, x)); }
  function io(x) { x = cl(x); return x * x * (3 - 2 * x); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function calm() { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }

  /* ---------- the evening behind the whole page ---------- */
  var Sky = { box: null, pic: null, cv: null, draw: null, kind: '', n: 0, aim: 0, dim: 1, dimAim: 1, lit: null, soft: null, blur: 0, blurAim: 0, bulbs: 0, last: 0, on: false };
  function skyKind() { return window.matchMedia && matchMedia(WIDE).matches ? 's' : 'u'; }
  function skyMount() {
    root = stage.closest('.wed') || document.body;
    if (!Sky.box) {
      Sky.box = document.createElement('div'); Sky.box.className = 't-sky'; Sky.box.setAttribute('aria-hidden', 'true'); Sky.pic = el('div', 't-scene', '', Sky.box); Sky.soft = document.createElement('canvas'); Sky.soft.className = 't-soft'; Sky.sx = Sky.soft.getContext('2d');
      window.addEventListener('scroll', function () { aim(); if (calm()) skyFrame(1); }, { passive: true });
      window.addEventListener('resize', function () { if (Sky.kind !== skyKind()) skyLoad(); place(); if (E.film) { if (E.film.kind !== skyKind()) E.film.swap(); else E.film.lay(); } if (calm()) skyFrame(1); });
      requestAnimationFrame(loop);
    }
    root.insertBefore(Sky.box, root.firstChild); place();
    if (Sky.kind !== skyKind()) skyLoad();
  }
  function skyLoad() {
    var k = Sky.kind = skyKind(), spec = (window.WBScenes || {})[k], f = k === 's' ? '-wide' : ''; Sky.draw = null; Sky.failed = false;
    if (Sky.cv) { Sky.cv.remove(); Sky.cv = null; }
    Sky.pic.className = 't-scene t-' + k;
    if (!spec || !window.WBEvening) { Sky.failed = true; return; }
    var cv = document.createElement('canvas'), big = Math.min(1, Math.max(.6, (window.devicePixelRatio || 1) * Math.max(window.innerHeight, window.innerWidth) / 2048));   // never sharper than the screen can show
    cv.width = Math.round(spec.sceneW * big); cv.height = Math.round(spec.sceneH * big);
    WBEvening.start(cv, { photo: 'assets/scene' + f + '.webp?v=20261228l', mask: 'assets/scene' + f + '-mask.webp', sheet: 'assets/flames' + f + '.webp', spec: spec }).then(function (draw) {
      if (Sky.kind !== k) return;
      Sky.cv = cv; Sky.draw = draw; Sky.count = spec.bulbs.length; Sky.soft.width = k === 's' ? 384 : 216; Sky.soft.height = k === 's' ? 216 : 384; skyFrame(1); cv.className = 't-cv'; Sky.pic.insertBefore(cv, Sky.pic.firstChild); Sky.pic.appendChild(Sky.soft);
      cv.addEventListener('webglcontextlost', function () { Sky.draw = null; cv.remove(); });
    }).catch(function (e) { if (window.console) console.warn('still picture:', e && e.message); if (Sky.kind === k) Sky.failed = true; });
  }
  /* scene pixels -> pixels of the screen. The picture covers the screen; the envelope's column stays in the middle where it can */
  function geo() {
    var W = Sky.box ? Sky.box.clientWidth : stage.clientWidth, H = Sky.box ? Sky.box.clientHeight : stage.clientHeight, k = skyKind(), sw = k === 's' ? 2048 : 1152, sh = k === 's' ? 1152 : 2048, z = Math.max(W / sw, H / sh), q = LIE[k];
    var cx = (q[0][0] + q[1][0] + q[2][0] + q[3][0]) / 4;
    return { W: W, H: H, k: k, z: z, x: cl(W / 2 - cx * z, W - sw * z, 0), y: cl(H - sh * z, H - sh * z, 0) * (k === 's' ? 1 : .5), sw: sw, sh: sh };   // upright: evenly cut above and below; wide: the table stays, the sky is cut
  }
  function place() {
    if (!Sky.pic || !stage) return; var g = geo();
    root.style.setProperty('--t-off', g.k === 's' ? (g.x + 880 * g.z - g.W / 2).toFixed(0) + 'px' : '0px');
    Sky.pic.style.cssText = 'left:' + g.x.toFixed(1) + 'px;top:' + g.y.toFixed(1) + 'px;width:' + (g.sw * g.z).toFixed(1) + 'px;height:' + (g.sh * g.z).toFixed(1) + 'px;';
  }
  /* how much night: a first step with the letter, then with the reading; full night where the guest replies */
  function aim() {
    var y = window.scrollY || 0, H = window.innerHeight, r = document.getElementById('wed-rsvp'), end = r ? r.getBoundingClientRect().top + y : document.body.scrollHeight - H, k = cl(y / Math.max(H, end - H * .35));
    var first = state === 'sealed' ? 0 : .27; Sky.aim = y < 4 ? first : first + (1 - first) * io(k * .9 + .1 * k);
    Sky.blurAim = state === 'opening' ? 1 : state === 'done' && y < H * .25 && !(Sky.lit && Sky.lit.show) ? 1 : 0;
    Sky.dimAim = Sky.lit && Sky.lit.show ? 1 : state === 'sealed' ? 1 : y < H * .6 ? .62 : k >= .995 ? 1 : .8;
    var f = document.querySelector('.wed-foot'); if (f && f.getBoundingClientRect().top < H * .5) { Sky.dimAim = 1; if (window.WBSound) WBSound.ending(); }
  }
  function covered() {                                // a sheet of paper hides the whole screen: nothing to draw
    if (window.innerWidth > 640 || window.scrollY < 10) return false; var H = window.innerHeight;
    return Array.prototype.some.call(root.querySelectorAll('.wed-panel'), function (p) { var r = p.getBoundingClientRect(); return r.top < 0 && r.bottom > H; }) && window.innerWidth <= 380;
  }
  function loop(now) {
    requestAnimationFrame(loop);
    if (document.hidden || calm() || now - Sky.last < 31 || !stage || !stage.isConnected) return;
    var gap = now - Sky.last, dt = Math.min(.1, gap / 1000); Sky.last = now; aim(); if (covered()) return;
    if (Sky.draw && gap < 400) {                      // a phone that cannot keep up gets a smaller picture, never a stuttering one
      Sky.seen = (Sky.seen || 0) + 1; if (gap > 52) Sky.slow = (Sky.slow || 0) + 1;
      if (Sky.seen >= 45) { if (Sky.slow > 18 && Sky.cv.width > 500) { Sky.cv.width = Math.round(Sky.cv.width * .75); Sky.cv.height = Math.round(Sky.cv.height * .75); } Sky.seen = Sky.slow = 0; }
    }
    skyFrame(1 - Math.exp(-dt * 1.7));
  }
  function skyFrame(k) {
    if (calm()) aim();
    Sky.n += (Sky.aim - Sky.n) * k; Sky.dim += (Sky.dimAim - Sky.dim) * Math.min(1, k * 2.2);
    var t = calm() ? 3 : performance.now() / 1000 % 3600, L = Sky.lit, b = [], fl = 1, i;
    if (!Sky.draw) { Sky.pic.style.filter = 'brightness(' + ((1 - .62 * Sky.n) * Sky.dim).toFixed(3) + ')'; return; }
    Sky.pic.style.filter = '';
    for (i = 0; i < Sky.count; i++) {                 // the bulbs: 30 % until the guest says yes; then one by one, each a moment brighter
      if (!L || !L.yes) { b.push(.30); continue; }
      var q = (performance.now() - L.t) / 1000 - i * .9 / Sky.count; b.push(L.now || calm() ? 1 : q < 0 ? .3 : q < .12 ? .3 + .9 * q / .12 : 1 + .2 * Math.exp(-(q - .12) * 5));
    }
    if (L && L.yes && !L.now) fl = 1 + .15 * cl(1 - Math.abs((performance.now() - L.t) / 1000 - 1.2) / .8);
    Sky.draw(t, { n: Sky.n, dim: Sky.dim, bulbs: b, flame: fl });
    Sky.blur += (Sky.blurAim - Sky.blur) * Math.min(1, k * 2.6);      // what is held close is sharp, the evening behind it is not: a tiny copy of the picture, spread out (cheap on every phone)
    if (Sky.blur > .01 && Sky.cv) { Sky.sx.imageSmoothingQuality = 'high'; Sky.sx.drawImage(Sky.cv, 0, 0, Sky.soft.width, Sky.soft.height); }
    Sky.soft.style.opacity = Sky.blur > .01 ? Sky.blur.toFixed(3) : 0;
  }

  /* ---------- letters pressed into wax or paper: a relief computed from the letters themselves (light from the far end of the table) ---------- */
  function relief(cv, text, paper) {
    var N = 240, c = document.createElement('canvas'); c.width = c.height = N; var x = c.getContext('2d', { willReadFrequently: true });
    var size = text.length > 3 ? 76 : 98, fam = 'px "Della Respira", "Cardo", Georgia, serif'; if (paper) size *= .74;
    x.font = size + fam; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = x.strokeStyle = '#fff';
    var m = x.measureText(text), room = paper ? 128 : 158; if (m.width > room) { size = size * room / m.width; x.font = size + fam; }
    x.fillText(text, N / 2, N / 2 + size * .345);
    if (paper) { x.lineWidth = 3.2; x.beginPath(); x.arc(N / 2, N / 2, 96, 0, 7); x.stroke(); x.lineWidth = 1.6; x.beginPath(); x.arc(N / 2, N / 2, 87, 0, 7); x.stroke(); }
    var d = x.getImageData(0, 0, N, N).data, h = new Float32Array(N * N), b = new Float32Array(N * N), i, j, p, r;
    for (i = 0; i < N * N; i++) h[i] = d[i * 4 + 3] / 255;
    for (r = 0; r < 2; r++) {
      for (j = 0; j < N; j++) for (i = 1; i < N - 1; i++) { p = j * N + i; b[p] = (h[p - 1] + h[p] + h[p + 1]) / 3; }
      for (j = 1; j < N - 1; j++) for (i = 0; i < N; i++) { p = j * N + i; h[p] = (b[p - N] + b[p] + b[p + N]) / 3; }
    }
    cv.width = cv.height = N; var o = cv.getContext('2d'), out = o.createImageData(N, N), q = out.data, up = paper ? 1 : -1;   // raised on the paper, sunk into the wax
    for (j = 1; j < N - 1; j++) for (i = 1; i < N - 1; i++) {
      p = j * N + i; var lit = up * (.45 * (h[p + 1] - h[p - 1]) + .72 * (h[p + N] - h[p - N])) * -3.2, a = Math.min(1, Math.abs(lit)) * (lit < 0 ? (paper ? .95 : .8) : (paper ? .40 : .85)), k = p * 4;
      if (lit < 0) { q[k] = 255; q[k + 1] = 253; q[k + 2] = 246; } else { q[k] = 112; q[k + 1] = 92; q[k + 2] = 68; }
      if (!paper && h[p] > .5 && a < .24) { q[k] = 136; q[k + 1] = 116; q[k + 2] = 90; a = .32 * h[p]; }   // the bottom of a sunk letter is darker
      q[k + 3] = a * 255;
    }
    o.putImageData(out, 0, 0);
  }
  function stampInto(parent, cls, paper) {
    var cv = el('canvas', cls, '', parent); cv.setAttribute('aria-hidden', 'true'); var ini = (V.initials || []).filter(Boolean).join('\u00b7');
    try { relief(cv, ini, paper); if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (cv.isConnected) relief(cv, ini, paper); }); } catch (e) {}
    return cv;
  }
  function mono(f) { stampInto(f, 't-mono', true); }

  /* the face of the letter (live text on the painted paper). The fold runs between the names and the rest. */
  function face(parent, v, level, copy) {
    var f = el('div', 't-face', '', parent), c = el('div', 't-in', '', f), top = el('div', 't-top', '', c), bot = el('div', 't-bot', '', c);
    if (copy) f.setAttribute('aria-hidden', 'true');
    mono(f, v);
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
    if (E.film) E.film.drop();
    cancelAnimationFrame(raf); raf = 0; t0 = null; state = 'sealed'; V = v; LV = level;
    stage = stageEl; stage.textContent = ''; skyMount(); Sky.lit = Sky.lit && Sky.lit.keep ? Sky.lit : null; Sky.n = 0; Sky.dim = 1;
    E = { film: null, sw: el('div', 't-esh t-esw', '', stage), sh: el('div', 't-esh', '', stage) };
    E.b = el('div', 't-eg t-eb', '', stage); E.hs = el('i', 't-held', '', E.b); E.th = el('i', 't-thick', '', E.b); el('i', 't-back', '', E.b); E.fi = el('div', 't-fi', '', E.b); el('span', 't-sealback', '', E.fi); el('i', 't-flapin', '', E.fi);
    E.c = el('div', 't-card', '', stage);
    var f2 = face(el('div', 't-half t-h2', '', E.c), v, level, true); E.flip = el('div', 't-flip', '', E.c); stampInto(E.flip, 't-mono t-monoback', true);
    E.h1 = el('div', 't-half t-h1', '', E.c); var f1 = face(E.h1, v, level, false);
    E.f = el('div', 't-eg t-ef', '', stage); el('i', 't-pocket', '', E.f); E.fl = el('i', 't-flap', '', E.f);
    E.s = el('span', 't-seal', '', E.fl); stampInto(E.s, '', false);      // one whole seal, on the flap
    fit(f1); fit(f2);
    if (!mount.wired) { mount.wired = true; window.addEventListener('resize', function () { if (stage && !raf) frame(); }); }
    if (HAND && !calm() && !/[?&]preview=1/.test(location.search)) film();
    frame(); aim(); if (calm()) skyFrame(1);
    if (window.WBSound) WBSound.button(root);
  }

  /* ---------- the waiter's hand lays the envelope at the guest's place: every time the opening is played ----------
     A silent film of the hand, the envelope and their shadow ALONE (assets/hand*.mp4: three pictures one under another: colour, solidity, shadow at half size; _wip/wedding-1/table/hand_film.py),
     drawn over the living scene: nothing of a film's own table is ever on the page. Its last picture is the page's own envelope.
     The table is EMPTY until the hand comes, however long that takes. A slow line: it waits. A phone that starts no film by itself (battery saver): 'Tap to open' brings the hand, then the envelope opens.
     A tap before the envelope lies: the hand hurries, then it opens. Only a film that cannot be had at all leaves the envelope simply lying there. */
  function film() {
    var k = skyKind(), F = FILM[k], c = document.createElement('canvas'), gl = c.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false }), done = false, on = false, asked = false, seenAt = -1, guard, ok, ended = new Promise(function (r) { ok = r; });
    if (!F || !gl) return;
    var v = document.createElement('video'); v.className = 't-handsrc'; v.muted = v.defaultMuted = v.playsInline = true; ['playsinline', 'muted', 'webkit-playsinline'].forEach(function (a) { v.setAttribute(a, ''); }); v.setAttribute('aria-hidden', 'true'); v.disablePictureInPicture = true; v.preload = 'auto'; v.src = F.src;
    c.className = 't-film'; c.width = F.box[2]; c.height = F.box[3]; gl.viewport(0, 0, c.width, c.height); c.setAttribute('aria-hidden', 'true');
    var P = gl.createProgram();
    [[gl.VERTEX_SHADER, 'precision highp float;attribute vec2 a;varying vec2 p;void main(){p=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'],
     [gl.FRAGMENT_SHADER, 'precision highp float;varying vec2 p;uniform sampler2D T;uniform float S;void main(){float y=clamp(p.y,H0,H1)*.4;vec3 k=texture2D(T,vec2(p.x,y)).rgb;float a=clamp((texture2D(T,vec2(p.x,y+.4)).g-.016)/.968,0.,1.);float s=clamp((texture2D(T,vec2(clamp(p.x,W0,W1)*.5,.8+clamp(p.y,.004,.996)*.2)).g-.016)/.968,0.,1.);gl_FragColor=vec4(k*a,a+(1.-a)*s*S);}'.replace('H0', '.0015').replace('H1', '.9985').replace('W0', '.004').replace('W1', '.996')]].forEach(function (q) { var h = gl.createShader(q[0]); gl.shaderSource(h, q[1]); gl.compileShader(h); gl.attachShader(P, h); });
    gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return; gl.useProgram(P);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(P, 'a'), 2, gl.FLOAT, false, 0, 0);
    var uS = gl.getUniformLocation(P, 'S'); gl.uniform1f(uS, 1);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (q) { gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]); });
    function draw() { if (v.readyState < 2) return; try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, v); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); c.classList.add('t-on'); } catch (e) { end(); } }
    // the couple's initials ride on the seal while the envelope is carried: the film has bare wax, its corners for every picture are in the .json next to it
    var Q = null, ini = el('div', 't-eg t-ini', '', stage); ini.setAttribute('aria-hidden', 'true'); stampInto(el('span', 't-seal', '', ini), '', false);
    fetch(F.src.replace('.mp4', '.json')).then(function (x) { return x.json(); }).then(function (x) { Q = x; }).catch(function () {});
    function letters(at) { if (!Q || done) return; var q = Q[Math.max(0, Math.min(Q.length - 1, Math.floor(at * 32 + .02)))], g = geo(); ini.style.transform = carry(q.map(function (p) { return [g.x + p[0] * g.z, g.y + p[1] * g.z]; })); ini.classList.add('t-on'); }
    function tick(now, m) { if (done) return; if (on) { if (v.currentTime !== seenAt) { seenAt = v.currentTime; clearTimeout(guard); guard = setTimeout(end, 6000); } draw(); letters(m && m.mediaTime !== undefined ? m.mediaTime : v.currentTime); } if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(tick); else requestAnimationFrame(tick); }
    function lay() { var g = geo(); c.style.cssText = 'left:' + (g.x + F.box[0] * g.z) + 'px;top:' + (g.y + F.box[1] * g.z) + 'px;width:' + F.box[2] * g.z + 'px;height:' + F.box[3] * g.z + 'px;'; }
    function tidy(slow) { done = true; if (slow === true) setTimeout(function () { ini.remove(); }, 1000); else ini.remove(); clearTimeout(guard); document.removeEventListener('visibilitychange', seen); if (E.film === me) E.film = null; setTimeout(function () { c.remove(); v.pause(); v.remove(); v.removeAttribute('src'); var x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }, 1200); }
    function end(ev) {                                 // the film's own end melts into the page's envelope; a film cut short is gone at once: the hand never fades
      if (done) return; root.classList.remove('t-filming', 't-ask'); [E.b, E.f, E.sh, E.sw].forEach(function (e) { e.classList.remove('t-wait'); });
      var own = !!ev && ev.type === 'ended'; tidy(own);
      var sh = E.sh, sw = E.sw, o1 = +sh.style.opacity || 0, o2 = +sw.style.opacity || 0, t1 = performance.now();
      function hand() {                                // the shadow passes from the film to the page little by little, its depth stays the same all the while; then the film's paper melts into the page's
        if (state !== 'sealed' || !stage || !sh.isConnected) { c.style.display = 'none'; return; }
        var n = Math.min(1, (performance.now() - t1) / 600); sh.style.opacity = (o1 * n).toFixed(3); sw.style.opacity = (o2 * n).toFixed(3); gl.uniform1f(uS, (1 - n) / (1 - .45 * n)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        if (n < 1) requestAnimationFrame(hand); else c.classList.add('t-off');
      }
      if (own) hand(); else c.style.display = 'none'; ok();
    }
    function swap() { if (done) return; c.style.display = 'none'; tidy(); root.classList.remove('t-ask'); film(); if (E.film) E.film.ended.then(ok); else ok(); if (asked && E.film) E.film.hurry(); }   // the screen was turned: the other film, from its start
    function start() {
      var p = v.play(); if (p && p.catch) p.catch(function (e) { if (done || on) return; if (asked && e && e.name !== 'AbortError') end(); else root.classList.add('t-ask'); });
    }
    function hurry() { asked = true; if (window.WBSound && WBSound.wake) WBSound.wake(); root.classList.remove('t-ask'); v.playbackRate = 1.5; if (!on) { start(); clearTimeout(guard); guard = setTimeout(end, 3500); } }   // called from the guest's own tap, so any phone may play
    function seen() { if (done) return; if (document.hidden) { clearTimeout(guard); if (on) v.pause(); } else if (on) { guard = setTimeout(end, 9000); start(); } }
    var me = E.film = { v: v, end: end, lay: lay, swap: swap, drop: tidy, hurry: hurry, ended: ended, kind: k }; root.classList.add('t-filming'); root.classList.remove('t-ask'); [E.b, E.f, E.sh, E.sw].forEach(function (e) { e.classList.add('t-wait'); });
    lay(); stage.appendChild(v); stage.appendChild(c); document.addEventListener('visibilitychange', seen);
    v.addEventListener('seeked', function () { draw(); letters(v.currentTime); }); v.addEventListener('ended', end); v.addEventListener('error', end);
    v.addEventListener('playing', function () { if (on) return; on = true; clearTimeout(guard); guard = setTimeout(end, 9000); root.classList.remove('t-ask'); v.classList.add('t-on'); tick(); });
    var tries = 0; (function go() {                    // the table first, then the hand; never in a tab nobody looks at
      if (done || on || asked) return; if (document.hidden) return void setTimeout(go, 200);
      if (tries++ < 120 && (!(Sky.draw || Sky.failed) || v.readyState < (tries < 30 ? 4 : 3) && tries < 60)) return void setTimeout(go, 100);
      start(); setTimeout(function () { if (!done && !on) root.classList.add('t-ask'); }, 5000);
    })();
  }
  /* resolves when the envelope lies at its place (at once when no film runs) */
  function arrived() { return E.film ? E.film.ended : Promise.resolve(); }

  /* the matrix that carries the flat envelope (EW x EH) to four corners on the screen */
  function carry(q) {
    var x0 = q[0][0], y0 = q[0][1], x1 = q[1][0], y1 = q[1][1], x2 = q[2][0], y2 = q[2][1], x3 = q[3][0], y3 = q[3][1], sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, a = x1 - x2, b = x3 - x2, c = y1 - y2, d = y3 - y2, D = a * d - b * c, g = (sx * d - b * sy) / D, h = (a * sy - sx * c) / D;
    var m = [(x1 - x0 + g * x1) / EW, (y1 - y0 + g * y1) / EW, 0, g / EW, (x3 - x0 + h * x3) / EH, (y3 - y0 + h * y3) / EH, 0, h / EH, 0, 0, 1, 0, x0, y0, 0, 1];
    return 'matrix3d(' + m.map(function (v) { return Math.abs(v) < 1e-7 ? 0 : +v.toFixed(8); }).join(',') + ')';
  }
  function frame() {
    raf = 0; if (!stage || !E.b) return;
    var T = state === 'sealed' ? -1 : state === 'done' ? 99 : (performance.now() - t0) / 1000, t = T - CRACK, g = geo(), W = stage.clientWidth, H = stage.clientHeight;
    // the envelope: lies on the linen -> is lifted to the reader -> opens -> sinks away behind the letter
    var k = io(t / 1.05), gone = io((t - 3.15) / 1.0), u = Math.min(W * .84, H * .50) / EW, ey0 = H / 2 + H * .06, ey = ey0 + gone * H * .8;
    var turn = -.021 + .005 * Math.sin(Math.max(0, t) * 1.7), cT = Math.cos(turn), sT = Math.sin(turn);                    // held, not pinned: a slight turn that breathes, the far edge a little smaller
    var to = [[-.488, -.496], [.488, -.496], [.504, .5], [-.504, .5]].map(function (p) { var px = p[0] * EW * u, py = p[1] * EH * u; return [W / 2 + px * cT - py * sT, ey + px * sT + py * cT]; });
    var lie = LIE[g.k].map(function (p) { return [g.x + p[0] * g.z, g.y + p[1] * g.z]; }), kn = io(k * 1.12), kf = io(k * .92 + .08 * k);     // the far edge rises first, like something picked up by its top
    var q = [0, 1, 2, 3].map(function (i) { var kk = i < 2 ? kn : kf; return [mix(lie[i][0], to[i][0], kk), mix(lie[i][1], to[i][1], kk)]; }), M = carry(q);
    var vis = t < 4.3 ? 'visible' : 'hidden', op = (1 - io((t - 3.6) / .6)).toFixed(3), lum = 'brightness(' + mix(.84, 1, k).toFixed(3) + ') saturate(' + mix(.84, 1, k).toFixed(3) + ')';
    E.b.style.transform = E.f.style.transform = M; E.b.style.filter = E.f.style.filter = lum; E.b.style.opacity = E.f.style.opacity = op; E.b.style.visibility = E.f.style.visibility = vis;
    // its shadow on the linen: a dark thin line where the paper touches, and a wide soft one toward the reader (the light is at the far end); both stay behind and melt as it is lifted
    var kl = io(t / .85); E.sh.style.transform = carry(lie.map(function (p, i) { return [p[0] + (i % 3 ? 2 : -2) * g.z, p[1] + (i < 2 ? 3 : 7) * g.z]; })); E.sh.style.opacity = (.72 * (1 - io(t / .35))).toFixed(3);
    E.sw.style.transform = carry(lie.map(function (p, i) { return [p[0] + (i % 3 ? 1 : -1) * (7 + 34 * kl) * g.z, p[1] + (i < 2 ? 10 : 26 + 60 * kl) * g.z]; })); E.sw.style.opacity = (.58 * (1 - kl)).toFixed(3);
    E.th.style.transform = 'translateY(' + mix(6.5, 2.6, k).toFixed(2) + 'px)'; E.hs.style.opacity = k.toFixed(3);
    // the arched flap turns over its fold, toward the reader and up; the seal goes with it
    var a = Math.max(io((t - 1.3) / .95) * Math.PI, .10 * cl((t - 1.24) / .06)), cs = Math.cos(a);      // the wax holds, then lets go with a little jump
    E.fl.style.transform = 'perspective(900px) rotateX(' + Math.min(a, 1.57).toFixed(4) + 'rad)'; E.fl.style.visibility = cs > 0 ? 'inherit' : 'hidden'; E.fl.style.filter = 'brightness(' + (1 - .22 * (1 - Math.abs(cs))).toFixed(3) + ') drop-shadow(0 ' + (1.4 + 9 * (1 - cs)).toFixed(1) + 'px ' + (1.6 + 7 * (1 - cs)).toFixed(1) + 'px rgba(58,18,6,.55))';
    E.fi.style.transform = 'perspective(900px) rotateX(' + Math.max(a - Math.PI, -1.57).toFixed(4) + 'rad)'; E.fi.style.visibility = cs <= 0 ? 'inherit' : 'hidden'; E.fi.style.filter = 'brightness(' + (1 - .26 * (1 - Math.abs(cs))).toFixed(3) + ')';
    // the letter: folded in the pocket -> slides out -> comes to its place -> unfolds
    var under = parseFloat(stage.style.getPropertyValue('--wed-under')) || 0, top = parseFloat(stage.style.getPropertyValue('--wed-top')) || 16;
    var ch = Math.min(H - under - top - 18, W * .88 * 1.4, 620), finY = top + (H - under - top - ch) / 2 + ch / 2;
    var out = io((t - 2.1) / 1.05), up = io((t - 3.0) / 1.2), inS = 392 * u * 1.4 / ch;
    var cy = mix(ey0 + (5 - out * 288) * u - ch / 4 * inS, finY, up), sc = mix(inS, 1, up);
    E.c.style.transform = 'translate(0px,' + (cy - finY).toFixed(1) + 'px) rotate(' + (turn * (1 - up)).toFixed(4) + 'rad) scale(' + sc.toFixed(4) + ')';
    E.c.style.visibility = t > 1.2 ? 'visible' : 'hidden'; E.c.style.zIndex = t > 3.12 ? 4 : 2;
    var o1 = io((t - 3.7) / .55), o2 = io((t - 4.25) / .65);
    E.flip.style.transform = 'perspective(3200px) rotateX(' + (o1 * 90).toFixed(2) + 'deg)'; E.flip.style.visibility = o1 < 1 ? 'inherit' : 'hidden'; E.flip.style.filter = 'brightness(' + (.985 - .16 * o1).toFixed(3) + ') drop-shadow(0 1px 1.2px rgba(70, 50, 28, .45))';
    E.h1.style.transform = o2 >= 1 ? 'none' : 'perspective(3200px) rotateX(' + ((o2 - 1) * 90).toFixed(2) + 'deg)'; E.h1.style.visibility = o1 >= 1 ? 'inherit' : 'hidden'; E.h1.style.filter = o2 < 1 ? 'brightness(' + (.86 + .14 * o2).toFixed(3) + ')' : '';
    if (state === 'opening') { if (T < OPEN) raf = requestAnimationFrame(frame); else { state = 'done'; frame(); if (E.ok) { E.ok(); E.ok = null; } } }
  }
  function open() {
    if (state !== 'sealed') return Promise.resolve();
    if (E.film) { var f = E.film; f.hurry(); return f.ended.then(open); }      // the hand first, always
    state = 'opening'; t0 = performance.now(); if (window.WBSound) WBSound.opening(CRACK); aim();
    return new Promise(function (ok) { E.ok = ok; raf = requestAnimationFrame(frame); setTimeout(function () { if (E.ok) { state = 'done'; frame(); E.ok && E.ok(); E.ok = null; } }, OPEN * 1000 + 600); });   // the timer: a tab in the background gets no frames
  }
  function instant() { if (E.film) E.film.end(); cancelAnimationFrame(raf); raf = 0; state = 'done'; if (E.ok) { E.ok(); E.ok = null; } frame(); aim(); Sky.n = Sky.aim; Sky.dim = Sky.dimAim; if (calm()) skyFrame(1); }
  /* for films and pictures of single moments (tools only): WBDesign.at(seconds after the tap, or -1 = sealed) */
  function at(sec) { if (E.film) E.film.end(); cancelAnimationFrame(raf); raf = 0; if (sec < 0) state = 'sealed'; else { state = 'opening'; t0 = performance.now() - sec * 1000; } var s = state; frame(); cancelAnimationFrame(raf); raf = 0; state = s === 'opening' && sec >= OPEN ? 'done' : s; }

  /* the guest has replied. The papers step aside for a moment, the lights come on over the arch, then the papers return.
     before = an answer from an earlier visit (the lights are simply on). Ends when the page may move again. */
  function replied(yes, before) {
    if (before) { Sky.lit = yes ? { yes: true, now: true, keep: true } : null; return Promise.resolve(); }
    var line = root.querySelector('.t-line') || el('p', 't-line', '', root), was = Sky.lit && Sky.lit.yes; line.textContent = yes ? 'The lights are on for you.' : 'We’ll save you a story.';
    Sky.lit = yes ? { yes: true, t: performance.now() + (was ? 0 : 750), show: true, keep: true, now: was } : { yes: false, show: true };
    if (window.WBSound) WBSound.reply(yes && !was, Sky.count || 10, .75);
    root.classList.add('t-aside'); aim();
    return new Promise(function (ok) { setTimeout(function () { root.classList.remove('t-aside'); if (Sky.lit) Sky.lit.show = false; setTimeout(function () { line.remove(); }, 900); ok(); }, yes ? (calm() ? 1800 : 3900) : 2400); });
  }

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
      { q: 'Can I bring a plus-one?', a: 'Of course. Just tell us how many of you are coming when you reply.' },
      { q: 'Are children welcome?', a: 'Very much. There will be a small table, crayons and early pasta.' },
      { q: 'What if it rains?', a: 'June is usually dry. If not, we move into the old cellar, which is just as lovely.' },
      { q: 'Do I need a car?', a: 'It’s a beautiful drive, but no — the shuttle covers Saturday, and taxis run from Castellina.' }];
    d.gifts = 'Your presence is our present. If you’d like to give something more, you can add to our honeymoon fund.';
    return { date: day(0), data: d };
  }

  return { mount: mount, arrived: arrived, open: open, instant: instant, at: at, replied: replied, sample: sample, samplePhoto: 'assets/couple.webp', stamps: {}, sky: Sky,
    fonts: ['20px "Della Respira"', '18px "Cardo"', 'italic 18px "Cardo"', '30px "Corinthia"'] };
})();
