  /* ---------- scene, box and envelope geometry ----------
     Scene numbers are in the picture's own pixels (project/tools/build-scene-delivered.py -> scene-geom.json); the rest
     is in stage units. Two pictures of the same table: upright for phones, wide for wide screens. The box's lid is a
     layer of its own: lid = its box when CLOSED [x, y, w, h]; it turns about its lower edge (the hinge) and comes to
     lie below the base. */
  var ENV = { W: 312, H: 430, cardS: 281 / 480, cardX: 156, cardBottom: 424, out: 356, mid: [156, 215] };
  var SCENES = {
    tall: { sfx: '', w: 1152, h: 2048, lid: [206, 441, 689, 651], pad: 110, persp: 3300, bare: [79, 350, 949, 899], by0: 1520 },
    wide: { sfx: '-land', w: 1728, h: 1296, lid: [647.62, 197.28, 427.18, 403.62], pad: 68.2, persp: 2050, bare: [601, 173, 524, 493], by0: 1080 }
  };
  /* env: e = size of the envelope lying in the box, (cx, cy) = where it lies, rot = its turn;
     fin: where the invitation settles (s = size, cx = centre, bottom = lower edge) - moved up, and made smaller only
     if it must, so the buttons never cover it */
  var LAYOUTS = {
    port: { W: 600, H: 1100, scene: SCENES.tall, sk: 0.64, sx: -55.2, sy: -105,
      env: { e: 0.68, cx: 298, cy: 410, rot: -5, tilt: 0 },
      cam0: [26, 1.05], fin: { s: 1.1, cx: 300, bottom: 962 }, hintY: 622, hintSize: 27 },
    land: { W: 1200, H: 900, scene: SCENES.wide, sk: 0.764, sx: -60.1, sy: -9.2,
      env: { e: 0.504, cx: 601, cy: 314, rot: -5, tilt: 0 },
      cam0: [18, 1.05], fin: { s: 0.95, cx: 600, bottom: 772 }, hintY: 472, hintSize: 22 }
  };
  /* two more strips of tape are slapped onto the invitation at the end (too much tape, to the last frame), in the card's
     own units (480 x 672): [picture, left, top, width, turn, delay s] */
  var STICKERS = [['st-tape-a.webp', 356, -30, 168, 0, 4.5], ['st-tape-b.webp', -50, 560, 164, 0, 4.74]];
  var IMAGES = ['lid-out.webp', 'lid-in.webp', 'lid-shadow.png', 'lid-cast.png', 'env-dropshadow.png', 'env-pocket.webp', 'env-back.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-tape1.webp', 'env-tape2.webp', 'env-tape3.webp', 'env-tape4.webp', 'env-tape5.webp'];
  var LATE = ['env-flapin.webp', 'hat.webp', 'st-tape-a.webp', 'st-tape-b.webp'];
  var T = { landed: 2600, autoplay: 3000, controls: 5600 };   // ms; all on the 100 ms grid (frame-by-frame video render)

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
      var maxBottom = (top - 12 - offY) / s, minTop = (10 - offY) / s + 34;      // 34: the little hat sits above the card's corner
      if (rr && rr.height > 0 && fin.bottom > maxBottom) fin.bottom = maxBottom;
      if (fin.bottom - 672 * fin.s < minTop) fin.s = Math.max(0.55, (fin.bottom - minTop) / 672);
    }
    state.fin = fin;
    setCardVars();
  }
  function curFin() { return state.fin || state.L.fin; }
  // where the invitation comes to rest, in the envelope's own units (the envelope is scaled and turned about its centre)
  function setCardVars() {
    var L = state.L; if (!L) return;
    var F = curFin(), e = L.env.e, th = L.env.rot * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
    var ax = (ENV.cardX - ENV.W / 2) * e, ay = (ENV.cardBottom - ENV.H / 2) * e;
    var sx = L.env.cx + ax * cs - ay * sn, sy = L.env.cy + ax * sn + ay * cs;        // the card's bottom centre while it is in the envelope (stage)
    var dx = (F.cx - sx) / e, dy = (F.bottom - sy) / e;
    stageEl.style.setProperty('--fx', (dx * cs + dy * sn).toFixed(2) + 'px');
    stageEl.style.setProperty('--fy', (-dx * sn + dy * cs).toFixed(2) + 'px');
    stageEl.style.setProperty('--c1', (F.s / e).toFixed(5));
  }

  function build(data) {
    var L = pickLayout(); state.L = L; state.data = data;
    stageEl.innerHTML = ''; stageEl.className = L === LAYOUTS.port ? 'tall' : 'wide';
    var S = L.scene, sfx = S.sfx, e = L.env.e, port = L === LAYOUTS.port;
    var th = L.env.rot * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
    function out(u, v) { var x = (u - ENV.W / 2) * e, y = (v - ENV.H / 2) * e; return [L.env.cx + x * cs - y * sn, L.env.cy + x * sn + y * cs]; }   // envelope point -> stage
    function px(v) { return v.toFixed(2) + 'px'; }
    var sceneT = 'width:' + S.w + 'px;height:' + S.h + 'px;transform:translate(' + L.sx + 'px,' + L.sy + 'px) scale(' + L.sk + ')';

    var cam = el('div', 'cam', null, stageEl);
    // ---- scene (the picture's own pixels, scaled once) and the shadow the open lid casts on the table
    var sc = el('div', 'scene', sceneT, cam);
    img(A + 'bg' + sfx + '.jpg', 'bg', 'width:' + S.w + 'px;height:' + S.h + 'px', sc);
    // the empty table where the box will stand - shown until the box has slid in and stopped (the box is "delivered")
    img(A + 'bare' + sfx + '.webp', 'bare', 'left:' + S.bare[0] + 'px;top:' + S.bare[1] + 'px;width:' + S.bare[2] + 'px;height:' + S.bare[3] + 'px', sc);
    var lid = S.lid, hinge = lid[1] + lid[3];
    img(A + 'lid-shadow.png', 'lidsh', 'left:' + (lid[0] - S.pad) + 'px;top:' + (hinge - S.pad) + 'px;width:' + (lid[2] + 2 * S.pad) + 'px;height:' + (lid[3] + 2 * S.pad) + 'px', sc);

    stageEl.style.setProperty('--tilt', L.env.tilt + 'deg');
    stageEl.style.setProperty('--by0', S.by0 + 'px'); stageEl.style.setProperty('--cy0', L.cam0[0] + 'px'); stageEl.style.setProperty('--cs0', L.cam0[1]);   // the picture starts a little closer to the closed box
    stageEl.style.setProperty('--out', '-' + ENV.out + 'px');
    stageEl.style.setProperty('--c0', ENV.cardS.toFixed(5));
    stageEl.style.setProperty('--unrot', (-L.env.rot) + 'deg');
    var mid = out(ENV.mid[0], ENV.mid[1] - 60);
    stageEl.style.setProperty('--camo', px(mid[0]) + ' ' + px(mid[1]));

    // ---- envelope: three sheets of the same place, so the invitation can leave the middle one and come to the lens:
    //      1 inside back (+ shadow in the box)  2 invitation  3 FRONT POCKET, flap, the three strips of tape
    function root(cls) {
      return el('div', 'envroot ' + cls, 'left:' + (L.env.cx - ENV.W / 2) + 'px;top:' + (L.env.cy - ENV.H / 2) + 'px;transform:rotate(' + L.env.rot + 'deg) scale(' + e + ')', cam);
    }
    var rb = root('rb');
    var sb = el('div', 'slide', null, rb);
    img(A + 'env-dropshadow.png', 'eshadow', null, el('div', 'eg tl', null, sb));
    var envB = el('div', 'eg tl envB', null, sb);
    img(A + 'env-back.webp', 'full', null, envB);
    img(A + 'env-flapin.webp', 'flapin', null, el('div', 'flapBbox', null, envB));
    var rc = root('rc');
    var cbox = el('div', 'eg tl cardbox', null, el('div', 'slide', null, rc));
    var rig = el('div', 'cardrig', null, cbox);
    var card = el('div', 'card', null, rig);
    var face = buildFace(card, data, false);
    el('div', 'gloss', null, face.root);
    // the finale lives on the invitation itself: a little Santa hat drops onto its corner, then two more strips of tape are slapped on
    img(A + 'hat.webp', 'hat', null, card);
    STICKERS.forEach(function (s, k) {
      img(A + s[0], 'stk', 'left:' + s[1] + 'px;top:' + s[2] + 'px;width:' + s[3] + 'px;--r:' + s[4] + 'deg;--r0:' + (s[4] + (k % 2 ? -26 : 24)) + 'deg;--dl:' + s[5] + 's', card);
    });
    var rf = root('rf');
    var envF = el('div', 'eg tl envF', null, el('div', 'slide', null, rf));
    img(A + 'env-pocket.webp', 'full', null, envF);
    img(A + 'env-flapshadow.png', 'full flapsh', null, envF);
    img(A + 'env-flap.webp', 'full flapF', null, el('div', 'flapFbox', null, envF));
    TAPES.forEach(function (t, k) {
      img(A + 'env-tape' + (k + 1) + '.webp', 'full tp tp' + (k + 1), 'transform-origin:' + t[0] + 'px ' + t[1] + 'px', envF);
    });

    // ---- the box's lid: above the envelope until it has turned over and lies on the table
    var top = el('div', 'scene top', sceneT, cam);
    var lb = el('div', 'lidbox', 'left:' + lid[0] + 'px;top:' + lid[1] + 'px;width:' + lid[2] + 'px;height:' + lid[3] + 'px;perspective:' + S.persp + 'px', top);
    var lidEl = el('div', 'lid', null, lb);
    img(A + 'lid-cast.png', 'lsh0', 'left:-5.5%;top:-3%;width:114%;height:113%', lb);   // the closed box's own shadow while it slides in
    img(A + 'lid-cast.png', 'lcast', null, lb);      // the shadow the lid throws while it is in the air (under the lid, over the box)
    lb.appendChild(lidEl);
    img(A + 'lid-out.webp', 'lout', null, lidEl);
    img(A + 'lid-in.webp', 'lin', null, lidEl);

    el('div', 'veil', null, cam);     // the table falls into shade when the invitation comes to the lens (one flat colour, no gradient)

    var hint = el('div', 'hint', 'top:' + L.hintY + 'px;font-size:' + L.hintSize + 'px;left:' + (L.env.cx - 300) + 'px;right:auto;width:600px', stageEl);
    var coarse = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    el('span', null, null, hint).textContent = (coarse ? 'Tap' : 'Click') + ' the envelope';

    state.face = face; state.card = card;
    scaleStage();
    whenReady(face);
  }

  /* ---------- states ---------- */
  function clearTimers() { state.timers.forEach(clearTimeout); state.timers = []; }
  function later(fn, ms) { state.timers.push(setTimeout(fn, ms)); }
  function controls(show) { if (ctl) ctl.classList.toggle('show', !!show); if (!show) closeChoice(); }

  function arrive() {   // the box knocks, its lid flips open; called only when its pictures are decoded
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
  function still() {    // reduced motion: the box already lies open, the envelope in it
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
  var FACE_FONTS = { a: ["400 30px 'Caprasimo'", "600 14px 'Outfit'", "400 14px 'Outfit'"], b: ["400 30px 'Covered By Your Grace'", "400 14px 'Courier Prime'", "700 14px 'Courier Prime'"], c: ["700 30px 'Pixelify Sans'", "500 14px 'Fredoka'", "600 14px 'Fredoka'"] };
  function preload() {  // the arrival never starts with a half-loaded scene, box or envelope; the finale's pictures load meanwhile
    var S = state.L.scene, v = designOf(state.data.v);
    var first = IMAGES.concat(['bg' + S.sfx + '.jpg', 'bare' + S.sfx + '.webp', 'front-' + v + '.jpg']);
    LATE.forEach(loadOne);
    var fonts = document.fonts && document.fonts.load ? Promise.all(FACE_FONTS[v].concat(["400 20px 'Covered By Your Grace'", "600 16px 'Outfit'"]).map(function (f) { return document.fonts.load(f); }).concat([document.fonts.ready])) : Promise.resolve();
    var limit = new Promise(function (res) { setTimeout(res, 6000); });
    return Promise.race([Promise.all(first.map(loadOne).concat([fonts])), limit]);
  }
