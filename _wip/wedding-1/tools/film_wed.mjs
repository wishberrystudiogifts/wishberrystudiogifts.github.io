// Films the real demo page as a guest goes through it, frame by frame on a stopped clock (every movement is exact, however slow the machine).
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/film_wed.mjs OUTDIR [FPS]     -> OUTDIR/0000.jpg…, OUTDIR/events.json (taps, times)
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { spawn } from 'node:child_process'; import fs from 'node:fs';
const OUT = process.argv[2], FPS = +process.argv[3] || 24, END = 35, PORT = 8910 + Math.floor(Math.random() * 50), sleep = ms => new Promise(r => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const TAP = 2.6, FILL = 22.3, SEND = 23.8, srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { stdio: 'ignore' }); await sleep(900);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
try {
  await p.clock.install({ time: new Date('2026-12-27T17:00:00') }); await p.clock.pauseAt(new Date('2026-12-27T17:00:01'));
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/`);
  for (let i = 0; i < 150; i++) { await p.clock.runFor(100); if (await p.evaluate(() => !!(window.WBDesign && WBDesign.sky && WBDesign.sky.draw && document.querySelector('.wed-tap')))) break; await sleep(100); }
  await p.addStyleTag({ content: '.wed-demo{display:none!important}.t-demo .t-snd{top:10px!important}' });   // as a real guest sees it
  await p.evaluate(() => document.fonts.ready); for (let i = 0; i < 10; i++) { await p.clock.runFor(100); await sleep(30); }
  const top = sel => p.evaluate(q => { const e = document.querySelector(q); return e ? e.getBoundingClientRect().top + scrollY - 40 : null; }, sel);
  const mid = f => p.evaluate(f).then(r => r && [r.x + r.width / 2, r.y + r.height / 2]);
  const ease = x => { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }, ev = { fps: FPS, end: END, tap: TAP, send: SEND, taps: [] };
  ev.taps.push([TAP - .55, TAP + .1, ...(await mid(() => document.querySelector('.t-ef').getBoundingClientRect().toJSON()))]);
  let tapped = false, filled = 0, st = null, cur = 0, k = 0; const N = Math.round(END * FPS);
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    if (!tapped && t >= TAP) { tapped = true; await p.evaluate(() => document.querySelector('.wed-open').click()); }
    if (t >= 10.4 && !st) st = [0, await top('#wed-countdown'), await top('#wed-days'), await top('#wed-travel'), await top('#wed-rsvp'), 0];
    if (st) { const T = [[10.5, 13.6], [14.6, 16.0], [17.2, 18.6], [19.6, 21.4], [28.6, 31.2]]; if (t >= 28.5 && !st[5]) st[5] = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight); let y = 0; T.forEach(([a, z], i) => { if (st[i + 1]) y += (st[i + 1] - st[i]) * ease((t - a) / (z - a)); }); cur = y; }
    if (!filled && t >= FILL - .6) { filled = 1; ev.taps.push([FILL - .5, FILL + .1, ...(await mid(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /accept/i.test(e.textContent)).getBoundingClientRect().toJSON()))]); }
    if (filled === 1 && t >= FILL) { filled = 2; await p.evaluate(() => { const q = document.querySelector('#wed-rsvp'), i = q.querySelector('input'); i.value = 'Emma Wright'; i.dispatchEvent(new Event('input', { bubbles: true })); [...q.querySelectorAll('button')].find(e => /accept/i.test(e.textContent)).click(); }); }
    if (filled === 2 && t >= SEND - .6) { filled = 3; ev.taps.push([SEND - .5, SEND + .1, ...(await mid(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)).getBoundingClientRect().toJSON()))]); }
    if (filled === 3 && t >= SEND) { filled = 4; await p.evaluate(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)).click()); for (let i = 0; i < 12; i++) { await sleep(60); await p.clock.runFor(1); } }
    await p.evaluate(([y, dt]) => { scrollTo(0, y); document.getAnimations().forEach(a => { try { if (a.playState !== 'paused') { a.pause(); a.__t = 0; } a.__t = (a.__t || 0) + dt; a.currentTime = a.__t; if (a.__t >= a.effect.getComputedTiming().endTime) a.finish(); } catch (e) {} }); }, [cur, 1000 / FPS]);
    await p.screenshot({ path: `${OUT}/${String(k++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
    await p.clock.runFor(Math.round((f + 1) * 1000 / FPS) - Math.round(f * 1000 / FPS));
  }
  fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev)); console.log(k, 'frames', JSON.stringify(ev.taps));
} finally { await b.close(); srv.kill(); }
