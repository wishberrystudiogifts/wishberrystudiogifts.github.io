// Checks the film of the waiter's hand inside the real page: stills at chosen moments, then the hand-over to the live envelope.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/hand_check.mjs OUTDIR [WIDTH HEIGHT]
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import fs from 'node:fs'; import { serve } from './serve.mjs';
const OUT = process.argv[2], W = +process.argv[3] || 390, H = +process.argv[4] || 844, PORT = 8960 + Math.floor(Math.random() * 30), sleep = ms => new Promise(r => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const srv = await serve(PORT);
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, isMobile: W < 700, hasTouch: W < 700 }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
try {
  await p.addInitScript(() => { const o = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.__v = this; return o.call(this); }; });
  await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/`);
  await p.waitForFunction(() => window.__v && window.__v.classList.contains('t-on'), null, { timeout: 15000 });
  await p.evaluate(() => { window.__v.pause(); }); await p.addStyleTag({ content: '.wed-demo{display:none!important}' }); await sleep(500);
  console.log('video', await p.evaluate(() => { const v = window.__v, r = v.getBoundingClientRect(); return { d: v.duration, w: v.videoWidth, box: [r.x, r.y, r.width, r.height].map(Math.round), wait: document.querySelectorAll('.t-wait').length }; }));
  for (const t of [0, 0.75, 1.1, 1.5, 1.9, 2.3, 2.95]) {
    await p.evaluate(t => new Promise(r => { const v = window.__v; v.addEventListener('seeked', () => r(), { once: true }); v.currentTime = t; }), t); await sleep(250);
    await p.screenshot({ path: `${OUT}/t${String(Math.round(t * 100)).padStart(3, '0')}.png` });
  }
  await p.evaluate(() => window.__v.play()); await p.waitForFunction(() => !document.querySelector('video.t-film'), null, { timeout: 8000 }); await sleep(500);
  await p.screenshot({ path: `${OUT}/after.png` });
  console.log('after: wait', await p.evaluate(() => document.querySelectorAll('.t-wait').length), 'tap hint', await p.evaluate(() => !!document.querySelector('.wed-tap')));
} finally { await b.close(); srv.kill(); }
