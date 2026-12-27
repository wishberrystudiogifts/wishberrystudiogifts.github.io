// The rest of the guest's way: scrolling into the night, the reply that lights the bulbs, the end; also a wide screen.
//   NODE_PATH=/opt/npm-tools/node_modules CHROME=/usr/bin/google-chrome node _wip/wedding-1/tools/journey_wed.mjs OUT [W] [H]
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { spawn } from 'node:child_process'; import fs from 'node:fs';
const OUT = process.argv[2], W = +process.argv[3] || 390, H = +process.argv[4] || 844, PORT = 8850 + Math.floor(Math.random() * 60), sleep = ms => new Promise(r => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { stdio: 'ignore' }); await sleep(900);
const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: W < 700 ? 2 : 1, isMobile: W < 700, hasTouch: W < 700 }), p = await c.newPage(), miss = [];
p.on('pageerror', e => console.log('ERR', e.message)); p.on('response', r => { if (r.status() >= 400) miss.push(r.url()); }); p.on('console', m => { if (m.type() === 'warning' && /still|audio/i.test(m.text())) console.log(m.text()); });
let n = 0; const shot = async t => p.screenshot({ path: `${OUT}/${String(n++).padStart(2, '0')}-${t}.png` });
await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/`); await p.waitForSelector('.wed-tap'); await sleep(1500); await shot('sealed');
await p.click('.wed-open', { position: { x: W / 2, y: H * .8 } }); await sleep(2600); await shot('opening'); await p.waitForSelector('.wed-opened', { timeout: 20000 }); await sleep(2500); await shot('letter');
const go = async (sel, t, block = 'start') => { await p.evaluate(([s, b]) => document.querySelector(s).scrollIntoView({ block: b, behavior: 'instant' }), [sel, block]); await sleep(3500); await shot(t); };
await go('#wed-welcome', 'welcome'); await go('#wed-countdown', 'countdown', 'center'); await go('#wed-days', 'days', 'end'); await go('#wed-travel', 'travel'); await go('#wed-rsvp', 'rsvp');
await p.evaluate(() => { const y = [...document.querySelectorAll('.wed-reply button, .wed-reply label')].find(e => /Joyfully accept/.test(e.textContent)); y.click(); }); await sleep(400);
const inp = await p.$$('.wed-reply input[type=text], .wed-reply input:not([type])'); if (inp[0]) await inp[0].fill('Emma Collins'); await shot('answer');
await p.evaluate(() => { const s = document.querySelector('.wed-reply .wbr-send'); s.click(); });
await p.waitForSelector('.t-aside', { timeout: 8000 }).catch(() => console.log('no aside')); await sleep(1000); await shot('lights-1'); await sleep(450); await shot('lights-2'); await sleep(1300); await shot('lights-3'); await sleep(3200); await shot('after');
await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await sleep(3500); await shot('end');
console.log(await p.evaluate(() => ({ n: WBDesign.sky.n.toFixed(2), live: !!WBDesign.sky.draw, high: document.body.scrollHeight })), 'missing:', miss.filter(u => !/favicon/.test(u)));
await b.close(); srv.kill();
