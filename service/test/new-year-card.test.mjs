// Browser test of the NEW YEAR CARD "Written in Light" (31 Dec 2026): order number -> the buyer's page -> a signed link -> the recipient's page.
//   node service/test/new-year-card.test.mjs [folder for pictures]
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch (e) { try { pw = require(path.join(process.env.NPM_GLOBAL || '/home/claude/.npm-global/lib/node_modules', 'playwright')); } catch (x) { console.log('Playwright is not installed here.'); process.exit(2); } }
const DIR = '/product/new-year-card-1-2026-12-31/', PORT = 8876, P = 'http://127.0.0.1:' + PORT, OUT = process.argv[2] || '';
let browser, svc, child; const errors = [], outside = [];
async function phone(o = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 812 }, deviceScaleFactor: Number(process.env.DPR) || 1, isMobile: true, hasTouch: true, reducedMotion: o.move ? 'no-preference' : 'reduce' });
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  const p = await ctx.newPage(); p.on('pageerror', (e) => errors.push(e.message)); p.on('request', (r) => { if (/^http/.test(r.url()) && !r.url().startsWith(P) && !r.url().startsWith(svc.url) && !/fonts\.(googleapis|gstatic)\.com/.test(r.url())) outside.push(r.url()); }); return p;
}
const shot = async (p, n) => { if (OUT) await p.screenshot({ path: path.join(OUT, n + '.png') }); };
try {
  svc = await startService({ port: 8875, vars: { VERIFIER: 'mock', STAGE: 'e2e-ny' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + PORT, '--root=' + path.join(SERVICE_DIR, '..'), '--keys=' + svc.url], { stdio: 'ignore' });
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  try { browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); }
  section('the buyer');
  const b = await phone(); await b.goto(P + DIR + 'personalize-n5yr.html?new=1'); await b.fill('#wb-order', '1000000945'); await b.click('#wb-gate button[type=submit]');
  await b.waitForSelector('#to', { state: 'visible', timeout: 15000 }); check('the page opens after the order number', true);
  await b.fill('#to', 'Mia'); await b.fill('#msg', process.env.DPR ? 'To late nights, good friends and a year that sparkles.' : 'To late nights & <b>good friends</b>.'); await b.fill('#sign', 'Love, Sophie'); await sleep(2500); await b.evaluate(() => window.scrollTo(0, 268)); await sleep(300); await shot(b, 'forma');
  await b.click('#send'); await b.waitForSelector('#sendbox', { state: 'visible', timeout: 15000 }); await sleep(300); await shot(b, 'slanje');
  const link = await b.inputValue('#link'); check('a link comes back', /new-year-card-1-2026-12-31\/#/.test(link), link);
  check('no sideways scroll', await b.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth));
  section('the recipient');
  const g = await phone({ move: true }); await g.goto(link.replace(/^https?:\/\/[^/]+/, P)); await g.waitForFunction(() => window.__card, null, { timeout: 15000 }); await sleep(1500); await shot(g, 'pre-dodira');
  await g.tap('body', { position: { x: 195, y: 420 } }); await sleep(4000); await shot(g, 'pise'); const end = await g.evaluate(() => window.__card.end); await sleep(Math.max(0, end) + 6000); await shot(g, 'kraj');
  check('the shop link is there', /wishberrystudiogifts\.etsy\.com/.test(await g.getAttribute('#shop', 'href') || '')); check('words are never markup', await g.locator('b').count() === 0);
  const x = await phone(); await x.goto(link.replace(/^https?:\/\/[^/]+/, P).replace(/([A-Za-z0-9_-])$/, (c) => (c === 'A' ? 'B' : 'A'))); await sleep(2500); check('a changed link does not open the card', !(await x.evaluate(() => !!window.__card)), await x.textContent('body'));
  const d = await phone(); await d.goto(P + DIR); await d.waitForFunction(() => window.__card, null, { timeout: 15000 }); check('the bare address shows the sample card', true);
  check('nothing else is loaded from other websites (the order-number screen, shared by all products, asks for its font)', outside.length === 0, outside.slice(0, 3)); check('no script errors', errors.length === 0, errors);
} catch (e) { check('the test ran to its end', false, String(e && e.stack || e).slice(0, 700) + ' | ' + errors.join(' ; ')); }
finally { if (browser) await browser.close(); if (child) child.kill(); if (svc) await svc.stop(); }
process.exit(summary() ? 0 : 1);
