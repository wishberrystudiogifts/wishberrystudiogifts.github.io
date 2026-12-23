// Galentine's "Love Is in the Air" (22 Dec 2026): the WHOLE path on a phone (390 x 844), all local - the buyer's order number,
// the form, the links, the guest's page with the reply buttons, the reply form, the screen after the reply, the host's list.
// Screenshots walk-1..9 in OUT; prints the sizes of the when/where block and of the smallest text on the guest's last screen.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/galentines/tools/walk_gal.mjs OUT [q: b|d|'']
// Starts its own service (8841) and pages server (8842) and stops them. Ports must be free (Self-check 12).
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const require = createRequire(import.meta.url);
const pw = require('playwright');
const OUT = process.argv[2] || '/tmp/gal-walk', Q = process.argv[3] === undefined ? 'b' : process.argv[3];
fs.mkdirSync(OUT, { recursive: true });
const REPO = path.join(SERVICE_DIR, '..');
const ENTRY = '/product/galentines-invitation-1-2026-12-21/personalize-g7lv.html';
const DGAL = { t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
  dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', h: 'Emma & Chloe' };
let svc, pages, browser, n = 0;
const shot = async (p, name, full) => { const f = path.join(OUT, 'walk-' + (++n) + '-' + name + '.png'); await p.screenshot({ path: f, fullPage: !!full }); return f; };
try {
  svc = await startService({ port: 8841, vars: { VERIFIER: 'mock', STAGE: 'walk-gal' } });
  const child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8842', '--root=' + REPO, '--keys=' + svc.url], { stdio: ['ignore', 'pipe', 'pipe'] });
  pages = { url: 'http://127.0.0.1:8842', stop: () => child.kill('SIGTERM') };
  for (let i = 0; i < 40; i++) { try { await fetch(pages.url + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctxOf = async () => {
    const c = await browser.newContext({ viewport: { width: 390, height: Number(process.env.H) || 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
    await c.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
    await c.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
    return c;
  };
  const errs = [];
  // 1-4 the buyer
  const bp = await (await ctxOf()).newPage();
  bp.on('pageerror', (e) => errs.push('buyer: ' + e.message));
  await bp.goto(pages.url + ENTRY + '?new=1');
  await bp.waitForSelector('#wb-order', { state: 'visible' });
  await shot(bp, 'buyer-gate');
  await bp.fill('#wb-order', '1000000943');
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  await sleep(1200);
  await shot(bp, 'buyer-empty', true);
  for (const [k, v] of Object.entries(DGAL)) await bp.fill('#' + k, v);
  if (Q !== 'b') await bp.selectOption('#q', Q);
  await sleep(1500);
  await shot(bp, 'buyer-filled', true);
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  await sleep(600);
  await shot(bp, 'buyer-links', true);
  const link = await bp.inputValue('#link'), hostUrl = await bp.getAttribute('#guestlink', 'href');
  const buyerText = await bp.evaluate(() => document.body.innerText);
  fs.writeFileSync(path.join(OUT, 'buyer-text.txt'), buyerText);
  // 5-8 the guest
  const gp = await (await ctxOf()).newPage();
  gp.on('pageerror', (e) => errs.push('guest: ' + e.message));
  await gp.goto(link.replace(/^https?:\/\/[^/]+/, pages.url) + '&autoplay=1');
  await gp.waitForSelector('#controls.show', { timeout: 30000 });   // the buttons come from a timer after the opening
  await sleep(1500);
  await shot(gp, 'guest-end');
  const sizes = await gp.evaluate(() => {
    const out = [];
    document.querySelectorAll('#controls *, #stage .itxt *').forEach((e) => {
      const own = Array.from(e.childNodes).some((c) => c.nodeType === 3 && c.textContent.trim());
      if (!own) return; const r = e.getBoundingClientRect(); if (!r.width || !r.height) return;
      const s = parseFloat(getComputedStyle(e).fontSize), k = e.offsetHeight ? r.height / e.offsetHeight : 1;   // what the eye gets: the laid-out size times the scale on screen
      out.push({ text: e.textContent.trim().slice(0, 40), px: +(s * k).toFixed(1), cls: String(e.className) });
    });
    return out;
  });
  fs.writeFileSync(path.join(OUT, 'guest-sizes.json'), JSON.stringify(sizes, null, 1));
  await gp.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await sleep(300);
  await shot(gp, 'guest-end-full', true);
  await gp.click('.cbtn.yes');
  await gp.waitForSelector('.wbr-form', { state: 'visible' });
  await gp.fill('.wbr-form input.wbr-input', 'Chloe');
  await gp.fill('.wbr-wish', Q === 'd' ? 'Aperol spritz, please!' : 'A tray of lemon bars');
  await sleep(400);
  await shot(gp, 'guest-form');
  await gp.click('.wbr-send');
  await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
  await sleep(900);
  await shot(gp, 'guest-after-reply');
  await shot(gp, 'guest-after-reply-full', true);
  fs.writeFileSync(path.join(OUT, 'guest-after-text.txt'), await gp.evaluate(() => document.body.innerText));
  // 9 the host
  const hp = await (await ctxOf()).newPage();
  hp.on('pageerror', (e) => errs.push('host: ' + e.message));
  await hp.goto(hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
  await shot(hp, 'host', true);
  fs.writeFileSync(path.join(OUT, 'host-text.txt'), await hp.evaluate(() => document.body.innerText));
  const small = sizes.filter((s) => s.px < 11).map((s) => s.px + ' ' + s.text);
  console.log(JSON.stringify({ errs, link, hostUrl, whenWhere: sizes.filter((s) => /when|where|ww/i.test(String(s.cls))), smallest: sizes.slice().sort((a, b) => a.px - b.px).slice(0, 6), under11: small.length }, null, 1));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
