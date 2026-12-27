// What the BUYER (the couple) sees after buying: order number -> form with a live preview -> their page -> links -> a guest replies -> guest list.
// All local (service with the mock verifier + pages), stop-motion from real screenshots; compose_wed.mjs puts it in a phone frame with captions.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/buyer_film.mjs OUT     -> OUT/0000.jpg…, OUT/events.json
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { createRequire } from 'node:module';
import { startService, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const REPO = path.join(SERVICE_DIR, '..'), DIR = '/product/wedding-tuscany-1-2026-12-26/', OUT = process.argv[2], FPS = 12; fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/src', { recursive: true });
const W = {}; new Function('window', fs.readFileSync(path.join(REPO, DIR, 'design.js'), 'utf8'))(W); const sample = W.WBDesign.sample(2);
let svc, child, browser, n = 0, k = 0; const caps = [], taps = [], now = () => n / FPS;
const snap = async (p, hold, wait = 140) => { await sleep(wait); const f = `${OUT}/src/${String(k++).padStart(4, '0')}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 90 }); for (let i = Math.max(1, Math.round(hold * FPS)); i > 0; i--) fs.symlinkSync(f, `${OUT}/${String(n++).padStart(4, '0')}.jpg`); };
const cap = (t) => { if (caps.length) caps[caps.length - 1][1] = now(); caps.push([now(), 0, t]); };
const tap = async (p, sel) => { const l = typeof sel === 'string' ? p.locator(sel).first() : sel, b = await l.boundingBox(); if (b) taps.push([now(), now() + .5, b.x + b.width / 2, b.y + b.height / 2]); await snap(p, .5, 60); await l.click(); };
const type = async (p, sel, text, per = 1) => { await p.locator(sel).click(); for (let i = 0; i < text.length; i += per) { await p.keyboard.type(text.slice(i, i + per)); await snap(p, .1, 110); } };
const glide = async (p, y, steps = 14) => { const a = await p.evaluate(() => scrollY); for (let i = 1; i <= steps; i++) { const u = i / steps, e = u * u * (3 - 2 * u); await p.evaluate((v) => scrollTo(0, v), a + (y - a) * e); await snap(p, 1 / FPS, 40); } };
const topOf = (p, sel, off = 14) => p.evaluate(([s, o]) => document.querySelector(s).getBoundingClientRect().top + scrollY - o, [sel, off]);
try {
  svc = await startService({ port: 8861, vars: { VERIFIER: 'mock', STAGE: 'walk-wed' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8862', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' }); const P = 'http://127.0.0.1:8862';
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  browser = await createRequire(import.meta.url)('playwright').chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  const c = await ctx.newPage(); c.on('pageerror', (e) => console.log('ERR', e.message));
  cap('Kupac otvori link iz Etsy fajla'); await c.goto(P + DIR + 'personalize-w9tk.html?new=1'); await c.waitForSelector('#wb-order'); await snap(c, 2.4, 500);
  cap('Upiše broj svoje porudžbine'); await type(c, '#wb-order', '1000000955'); await snap(c, .5); await tap(c, '#wb-gate button[type=submit]'); await c.waitForSelector('.wedc-ask'); await snap(c, .4, 400);
  cap('Nov sajt ili nastavak Save the Date'); await snap(c, 2.6); await tap(c, c.getByText('No — start our website')); await c.waitForSelector('#wedc-n1'); await snap(c, 1.6, 1600);
  cap('Upisuje imena: pregled se menja uživo'); await glide(c, await topOf(c, '#wedc-n1', 560), 10); await type(c, '#wedc-n1', 'Sofia'); await type(c, '#wedc-n2', 'Luca'); await snap(c, 1.2, 500);
  cap('Datum, vreme i mesto'); await glide(c, await topOf(c, '#wedc-date', 520), 10); await c.fill('#wedc-date', '2027-06-12'); await snap(c, .5, 300); await c.fill('#wedc-time', '17:00'); await snap(c, .5, 300); await type(c, '#wedc-city', 'Castellina in Chianti, Tuscany', 3); await type(c, '#wedc-venue', 'Villa Le Fontanelle', 3); await snap(c, .6, 400); await glide(c, 0, 14); await snap(c, 2.2, 600);
  // the rest of the sample wedding goes in the way the page itself keeps a draft (off camera), as walk_wed.mjs does
  await c.evaluate(({ s }) => { const x = JSON.parse(JSON.stringify(s.data)); x.days = x.days.map((y, i) => ({ ...y, rows: x.plan.filter((r) => r.d === i) })); delete x.plan; x.off = {}; localStorage.setItem('wedDraft-wedding-site-1', JSON.stringify({ v: null, date: s.date, d: x })); }, { s: sample });
  await c.reload(); await c.waitForSelector('.wedc-ask'); await c.click('text=No — start our website'); await c.waitForSelector('#wedc-n1'); await sleep(1800); await c.evaluate(() => document.querySelectorAll('.wedc-step').forEach((x) => { x.open = true; }));
  cap('Raspored, put, dress code, pokloni'); await c.evaluate((y) => scrollTo(0, y), await topOf(c, '.wedc-step:nth-of-type(3)')); await snap(c, 1.4, 300); await glide(c, await topOf(c, '.wedc-step:nth-of-type(5)'), 44); await snap(c, 1.0); await glide(c, await topOf(c, '.wedc-step:nth-of-type(7)', 300), 30); await snap(c, 1.2);
  cap('Preview: stranica kako je vidi gost'); await tap(c, '.wedc-see'); await snap(c, 3.2, 1600); await tap(c, '.wedc-back'); await snap(c, .4, 400);
  cap('„Make our page“ i sajt je gotov'); await tap(c, '.wedc-bar .wedc-primary'); await c.waitForSelector('#wedc-guest'); await snap(c, 3.4, 900);
  cap('Privatni link za izmene i spisak gostiju'); await glide(c, await topOf(c, '.wedc-keep'), 16); await snap(c, 3.4);
  const link = await c.inputValue('#wedc-guest'), host = await c.getAttribute('#wedc-guests', 'href');
  const g = await ctx.newPage(); cap('Gost otvori link koji mu je par poslao'); await g.goto(link); await g.waitForSelector('.wed-tap'); await g.waitForFunction(() => !document.querySelector('.t-filming'), null, { timeout: 12000 }).catch(() => {}); await g.addStyleTag({ content: '.wed-demo{display:none!important}' }); await snap(g, 1.6, 900);
  await tap(g, '.wed-open'); await g.waitForSelector('.wed-opened'); await snap(g, 2.2, 1200);
  cap('Gost odgovara na stranici'); await g.evaluate((y) => scrollTo(0, y), await topOf(g, '#wed-rsvp')); await g.fill('.wbr-form input', 'Emma Wright'); await g.click('.wbr-yes'); await g.click('.wbr-step >> nth=1'); await g.fill('.wbr-wish', 'One vegetarian, and two seats on the shuttle please!'); await g.evaluate((y) => scrollTo(0, y), await topOf(g, '#wed-rsvp')); await snap(g, 2.4, 500);
  await tap(g, '.wbr-send'); await g.waitForSelector('.wbr-done:visible', { timeout: 15000 }); await snap(g, 2.6, 900);
  const h = await ctx.newPage(); cap('Odgovor sam stiže u spisak gostiju'); await h.goto(host); await h.waitForSelector('.wbr-totals'); await snap(h, 4.5, 600);
  caps[caps.length - 1][1] = now();
  fs.writeFileSync(OUT + '/events.json', JSON.stringify({ fps: FPS, end: now(), tap: 0, send: 0, lead: 0, taps, captions: caps })); console.log(n, 'frames', now().toFixed(1), 's', k, 'shots');
} finally { if (browser) await browser.close(); if (child) child.kill('SIGTERM'); if (svc) await svc.stop(); }
