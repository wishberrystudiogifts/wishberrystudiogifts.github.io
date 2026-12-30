// SAVE THE DATE version of film_wed.mjs (product save-the-date-1, level 1): GUEST=1 node film_std.mjs OUT 24 3.9
// Films the real demo page as a guest goes through it, frame by frame on a stopped clock (every movement is exact, however slow the machine).
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/film_wed.mjs OUTDIR [FPS] [LEAD]     -> OUTDIR/0000.jpg…, OUTDIR/events.json (taps, times)
//   LEAD: seconds added at the start for the film of the waiter's hand (3.6 when design.js has HAND set; 0 = the envelope already lies there)
//   GUEST=1 …film_wed.mjs OUTDIR 24 0    films a REAL guest's page (#w=<site>, a local service, the reply is really sent) — the listing pictures and videos
//                                        are made from this one: the demo shows "Make it yours on Etsy" and "This is a demo", which a couple's guests never see
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import fs from 'node:fs'; import { serve } from './serve.mjs'; import { startService, call } from '../../../service/test/helpers.mjs';
const OUT = process.argv[2], FPS = +process.argv[3] || 24, LEAD = +process.argv[4] || 0, END = 30 + LEAD, PORT = 8910 + Math.floor(Math.random() * 50), sleep = ms => new Promise(r => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const TAP = 2.6 + LEAD, FILL = 19.0 + LEAD, SEND = 20.6 + LEAD, HAND0 = .45, srv = await serve(PORT), GUEST = !!process.env.GUEST;
let svc = null, site = '';
if (GUEST) {   // a real wedding page of the sample couple, made the way a buyer makes it
  svc = await startService({ port: 8865, vars: { VERIFIER: 'mock', STAGE: 'film-std' } });
  const w = {}; new Function('window', fs.readFileSync('product/wedding-tuscany-1-2026-12-26/design.js', 'utf8'))(w); const sm = w.WBDesign.sample(1);
  const h = (await call(svc.url, 'POST', '/api/activate', { order: '1000000952', product: 'save-the-date-1' })).body.links[0].hash; await call(svc.url, 'POST', '/api/open/' + h, null);
  site = (await call(svc.url, 'POST', '/api/site', { hash: h, date: sm.date, data: sm.data })).body.site; if (!site) throw new Error('no site');
  const made = (await call(svc.url, 'POST', '/api/site', { hash: h, date: sm.date, data: sm.data })).body, up = await fetch(svc.url + '/api/site/' + site + '/photo?k=' + made.edit, { method: 'PUT', headers: { 'content-type': 'image/jpeg' }, body: fs.readFileSync('_wip/wedding-1/src/par-za-sajt.jpg') }); if (up.status !== 200) throw new Error('photo ' + up.status + ' ' + await up.text()); console.log('guest page #w=' + site);
}
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
try {
  if (GUEST) await c.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  await p.addInitScript(() => { const o = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { const r = o.call(this); if (this.classList.contains('t-handsrc')) { window.__hand = this; r.then(() => { this.pause(); this.currentTime = 0; }); } return r; }; });
  await p.clock.install({ time: new Date('2026-12-30T17:00:00') }); await p.clock.pauseAt(new Date('2026-12-30T17:00:01'));
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/` + (GUEST ? '#w=' + site : ''));
  for (let i = 0; i < 150; i++) { await p.clock.runFor(100); if (await p.evaluate(() => !!(window.WBDesign && WBDesign.sky && WBDesign.sky.draw && document.querySelector('.wed-tap')))) break; await sleep(100); }
  await p.addStyleTag({ content: '.wed-demo{display:none!important}.t-demo .t-snd{top:10px!important}' });   // as a real guest sees it
  const hand = LEAD ? await p.evaluate(() => new Promise(r => { const v = window.__hand; if (!v || !v.isConnected) return r(0); const go = () => { v.pause(); v.currentTime = 0; r(v.duration); }; v.classList.contains('t-on') ? go() : v.addEventListener('playing', go, { once: true }); setTimeout(() => r(0), 6000); })) : 0; if (LEAD) console.log('hand film', hand, 's');
  await p.evaluate(() => document.fonts.ready); for (let i = 0; i < 10; i++) { await p.clock.runFor(100); await sleep(30); }
  const top = sel => p.evaluate(q => { const e = document.querySelector(q); return e ? e.getBoundingClientRect().top + scrollY - 40 : null; }, sel);
  const mid = f => p.evaluate(f).then(r => r && [r.x + r.width / 2, r.y + r.height / 2]);
  const ease = x => { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }, ev = { fps: FPS, end: END, tap: TAP, send: SEND, lead: LEAD, taps: [] };
  ev.taps.push([TAP - .55, TAP + .1, ...(await mid(() => document.querySelector('.t-ef').getBoundingClientRect().toJSON()))]);
  let tapped = false, filled = 0, st = null, cur = 0, k = 0; const N = Math.round(END * FPS);
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    if (hand && t >= HAND0) await p.evaluate(([u, d]) => new Promise(r => { const v = window.__hand; if (!v || !v.isConnected || v.__over) return r(); if (u >= d) { v.__over = 1; v.dispatchEvent(new Event('ended')); return r(); } v.addEventListener('seeked', () => r(), { once: true }); v.currentTime = u; }), [t - HAND0, hand]).then(() => sleep(60));   // the page's clock is stopped: no timers or animation frames in here
    if (!tapped && t >= TAP) { tapped = true; await p.evaluate(() => document.querySelector('.wed-open').click()); }
    if (t >= 10.4 + LEAD && !st) st = [0, await top('#wed-countdown'), await top('#wed-photo'), await top('#wed-rsvp'), 0];
    if (st) { const T = [[10.6, 12.1], [13.6, 14.9], [16.3, 17.8], [25.2, 27.6]].map(x => [x[0] + LEAD, x[1] + LEAD]); if (t >= 25.1 + LEAD && !st[4]) st[4] = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight); let y = 0; T.forEach(([a, z], i) => { if (st[i + 1]) y += (st[i + 1] - st[i]) * ease((t - a) / (z - a)); }); cur = y; }
    if (!filled && t >= FILL - .6) { filled = 1; ev.taps.push([FILL - .5, FILL + .1, ...(await mid(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /hope to come/i.test(e.textContent)).getBoundingClientRect().toJSON()))]); }
    if (filled === 1 && t >= FILL) { filled = 2; await p.evaluate(() => { const q = document.querySelector('#wed-rsvp'), i = q.querySelector('input'); i.value = 'Emma Wright'; i.dispatchEvent(new Event('input', { bubbles: true })); [...q.querySelectorAll('button')].find(e => /hope to come/i.test(e.textContent)).click(); }); }
    if (filled === 2 && t >= SEND - .6) { filled = 3; ev.taps.push([SEND - .5, SEND + .1, ...(await mid(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)).getBoundingClientRect().toJSON()))]); }
    if (filled === 3 && t >= SEND) { filled = 4; await p.evaluate(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)).click()); for (let i = 0; i < (GUEST ? 40 : 12); i++) { await sleep(60); await p.clock.runFor(1); } }
    await p.evaluate(([y, dt]) => { scrollTo(0, y); document.getAnimations().forEach(a => { try { if (a.playState !== 'paused') { a.pause(); a.__t = 0; } a.__t = (a.__t || 0) + dt; a.currentTime = a.__t; if (a.__t >= a.effect.getComputedTiming().endTime) a.finish(); } catch (e) {} }); }, [cur, 1000 / FPS]);
    await p.screenshot({ path: `${OUT}/${String(k++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
    await p.clock.runFor(Math.round((f + 1) * 1000 / FPS) - Math.round(f * 1000 / FPS));
  }
  fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev)); console.log(k, 'frames', JSON.stringify(ev.taps));
} finally { await b.close(); srv.kill(); if (svc) await svc.stop(); }
