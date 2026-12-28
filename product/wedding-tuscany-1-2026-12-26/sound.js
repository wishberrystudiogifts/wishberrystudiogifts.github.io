/* The sound of the evening. Nothing plays before the guest's tap; the button is always there and remembers the choice.
   sound/: our own recordings, computed by _wip/wedding-1/table/sound.py (crickets and wind, a far bell, the mandolin serenade). Small sounds are made live. */
window.WBSound = (function () {
  'use strict';
  var A = null, out, amb = null, song = null, songEnd = 0, again = false, bufs = {}, b = null, KEY = 'wb.wed.sound', on = true, started = false;
  try { on = localStorage.getItem(KEY) !== '0'; } catch (e) {}
  function ctx() {
    if (!A) { var C = window.AudioContext || window.webkitAudioContext; if (!C) return null; A = new C(); out = A.createGain(); out.gain.value = on ? 1 : 0; out.connect(A.destination);
      document.addEventListener('visibilitychange', function () { if (document.hidden) A.suspend(); else if (on) A.resume(); }); }
    if (on && A.state === 'suspended') A.resume();
    return A;
  }
  function load(n) { return bufs[n] || (bufs[n] = fetch('sound/' + n + '.m4a').then(function (r) { return r.arrayBuffer(); }).then(function (d) { return new Promise(function (ok, no) { A.decodeAudioData(d, ok, no); }); })); }
  function play(n, when, g, loop, from) {
    return load(n).then(function (d) { var s = A.createBufferSource(), v = A.createGain(), t = Math.max(A.currentTime, when); s.buffer = d; s.loop = !!loop; v.gain.setValueAtTime(loop ? 0 : g, t); if (loop) v.gain.linearRampToValueAtTime(g, t + 2.5); if (from) { v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + .5); } s.connect(v); v.connect(out); s.start(t, from || 0); return { s: s, g: v }; }).catch(function () { return null; });
  }
  function noise(sec) { var d = A.createBuffer(1, Math.ceil(A.sampleRate * sec), A.sampleRate), x = d.getChannelData(0); for (var i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1; var s = A.createBufferSource(); s.buffer = d; return s; }
  function hiss(t, sec, f0, f1, g, q) { var s = noise(sec), f = A.createBiquadFilter(), v = A.createGain(); f.type = 'bandpass'; f.Q.value = q || .8; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + sec); v.gain.setValueAtTime(.0001, t); v.gain.exponentialRampToValueAtTime(g, t + sec * .3); v.gain.exponentialRampToValueAtTime(.0001, t + sec); s.connect(f); f.connect(v); v.connect(out); s.start(t); }
  function tone(t, f, sec, g, to) { var o = A.createOscillator(), v = A.createGain(); o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + sec); v.gain.setValueAtTime(.0001, t); v.gain.exponentialRampToValueAtTime(g, t + .004); v.gain.exponentialRampToValueAtTime(.0001, t + sec); o.connect(v); v.connect(out); o.start(t); o.stop(t + sec + .05); }
  function evening() { if (started) return; started = true; play('evening', A.currentTime, .34, true).then(function (x) { amb = x; }); }
  /* the tap on the envelope: the wax, the paper, then the evening and, with the letter, the serenade */
  function opening(crack) {
    if (!on || !ctx()) return; var t = A.currentTime + .02;
    hiss(t + .05, .45, 900, 2400, .05); var w = t + crack + 1.24; hiss(w, .05, 3200, 2200, .42, .7); tone(w, 90, .09, .34, 60);      // picked up; then the wax lets go
    hiss(t + crack + 1.34, .42, 1500, 5000, .11); hiss(t + crack + 2.1, .7, 1200, 3800, .09); hiss(t + crack + 3.7, .3, 2200, 4200, .06); hiss(t + crack + 4.25, .35, 1800, 4600, .06);
    evening(); play('bell', t + .5, .16); if (song) { try { song.s.stop(); } catch (e) {} } songEnd = t + crack + 2.3 + 44; again = false; play('serenade', t + crack + 2.3, .24).then(function (x) { song = x; });
  }
  /* one soft glass tone for every bulb that comes on, and two glasses that meet */
  function reply(lights, count, wait) {
    if (!on || !ctx()) return; var t = A.currentTime + wait, P = [74, 76, 78, 81, 83, 86, 88, 90, 93, 95, 98, 100, 102];
    if (!lights) { hiss(t - wait + .1, .5, 1400, 3200, .05); return; }
    for (var i = 0; i < count; i++) { var f = 440 * Math.pow(2, (P[i % P.length] - 69) / 12), a = t + i * .9 / count; tone(a, f, .5, .05); tone(a, f * 2, .3, .018); }
    [[2100, 1.35], [2900, 1.41]].forEach(function (q) { [1, 2.32, 4.25].forEach(function (r, k) { tone(t + q[1], q[0] * r, .9 / (1 + k), .035 / (1 + k)); }); });
  }
  /* the end of the page: the second half of the serenade once more, quietly (bars 9-16 stand alone) */
  function ending() { if (!on || !A || !started || again || A.currentTime < songEnd) return; again = true; play('serenade', A.currentTime + .1, .14, false, 19.23); }
  function show() { if (b) { b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', on ? 'Turn the sound off' : 'Turn the sound on'); } }
  function button(root) {
    if (b && b.isConnected) return;
    b = document.createElement('button'); b.type = 'button'; b.className = 't-snd'; if (root.querySelector('.wed-demo')) root.classList.add('t-demo');
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5v5h3.6L12.5 19V5L7.6 9.5z"/><path class="t-w" d="M15.6 9.2a4 4 0 0 1 0 5.6M18 6.8a7.4 7.4 0 0 1 0 10.4"/><path class="t-x" d="M16 9.6l4.8 4.8M20.8 9.6L16 14.4"/></svg>';
    b.addEventListener('click', function (e) {
      e.stopPropagation(); on = !on || (!started && !!root.querySelector('.wed-open[hidden]')); try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (x) {}
      show(); if (on) { ctx(); if (!A) return; out.gain.setTargetAtTime(1, A.currentTime, .1); if (root.querySelector('.wed-open[hidden]')) evening(); } else if (A) { out.gain.setTargetAtTime(0, A.currentTime, .08); setTimeout(function () { if (!on) A.suspend(); }, 500); }
    });
    root.appendChild(b); show();
  }
  return { wake: ctx, opening: opening, reply: reply, ending: ending, button: button };
})();
