// Browser test of the PUBLIC DEMO (22 Dec 2026, Galentine's "Love Is in the Air"), phone 390 px, all local.
//   node service/test/rsvp-demo.test.mjs
// The product's bare address (no #m) shows the whole invitation with SAMPLE details (shared/config.js: allowBare). Its reply
// form is shared/rsvp.js in demo mode: no guest list, nothing stored in the browser, NOTHING sent to the service. A link that
// carries details is still shown only with a valid signature. A product without allowBare (the 40th) still refuses its bare address.
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch (e) { console.log('Playwright is not installed here.'); process.exit(2); }
const REPO = path.join(SERVICE_DIR, '..');
const GAL = '/product/galentines-invitation-1-2026-12-21/';
const P40 = '/product/birthday-40-invitation-1-2026-12-11/';

let browser, svc, pagesChild;
try {
  svc = await startService({ port: 8851, vars: { VERIFIER: 'mock', STAGE: 'e2e-demo' } });
  pagesChild = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8852', '--root=' + REPO, '--keys=' + svc.url], { stdio: ['ignore', 'pipe', 'pipe'] });
  const pages = 'http://127.0.0.1:8852';
  for (let i = 0; i < 40; i++) { try { await fetch(pages + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);

  section('Galentine’s bare address: the demo with sample details');
  const p = await ctx.newPage();
  const errors = [], toService = [];
  p.on('pageerror', (e) => errors.push(e.message));
  p.on('request', (r) => { if (r.url().startsWith(svc.url)) toService.push(r.method() + ' ' + r.url().slice(svc.url.length)); });
  await p.goto(pages + GAL);
  await p.waitForFunction(() => document.getElementById('stage') && document.getElementById('stage').classList.contains('landed'), null, { timeout: 25000 });
  check('the envelope arrives (the page is shown, not "This link isn’t complete")', true);
  check('the demo mark is shown while the envelope waits', await p.evaluate(() => { const t = document.getElementById('demotag'); return !!t && !t.classList.contains('off') && /Live demo/i.test(t.textContent); }));
  await p.click('#stage');
  await p.waitForSelector('#controls.show', { timeout: 15000 });
  const face = (await p.textContent('#stage .itxt')).replace(/\u00a0/g, ' ');   // 23 Dec 2026: the card holds the words of an address part together (no-break spaces)
  check('the card carries the sample party (Brunch, Emma’s Place)', /Brunch/.test(face) && /Emma\u2019s Place/.test(face), face);
  const ww = await p.textContent('.wwhen');
  check('the when / where block shows the next 13 February at 11:00 AM', /Feb 13 \u00b7 11:00 AM/.test(ww), ww);
  check('the demo mark is gone once the invitation is open', await p.evaluate(() => document.getElementById('demotag').classList.contains('off')));
  check('the last button leads to the listing: "Get this invitation on Etsy"', (await p.textContent('.cbtn.shop')) === 'Get this invitation on Etsy');
  check('the reply buttons are there', (await p.textContent('.cbtn.yes')) === 'Count me in');

  section('the demo reply form: nothing stored, nothing sent');
  await p.click('.cbtn.yes');
  await p.waitForSelector('.wbr-form', { state: 'visible' });
  check('the sample question is "What are you bringing? (optional)"', (await p.textContent('label[for^="wbr-wish-"]')) === 'What are you bringing? (optional)');
  check('the line under the form says it is a demo', /This is a demo \u2014 nothing is sent or saved\./.test(await p.textContent('.wbr-privacy')));
  await p.click('.wbr-send');
  check('an empty name is still asked for', /Please type your name/.test(await p.textContent('.wbr-err')));
  await p.fill('.wbr-form input.wbr-input', 'Chloe'); await p.fill('.wbr-wish', 'A tray of lemon bars');
  const before = toService.length;
  await p.click('.wbr-send');
  await p.waitForSelector('.wbr-done', { state: 'visible', timeout: 5000 });
  const done = await p.textContent('.wbr-done');
  check('the thank-you screen says nothing was sent', /See you there, Chloe!/.test(done) && /This is a demo \u2014 nothing was sent\./.test(done), done);
  check('the "made by" note with its button is there', (await p.locator('.wbr-mblink').count()) === 1);
  await sleep(600);
  check('no request went to the service for the reply', toService.length === before && !toService.some((u) => /\/api\/rsvp/.test(u)), toService);
  const keys = await p.evaluate(() => Object.keys(localStorage).filter((k) => k.indexOf('wb.rsvp.') === 0));
  check('nothing about the reply is kept in the browser', keys.length === 0, keys);
  check('no script errors', errors.length === 0, errors);

  section('links with details still need their signature; other products are as before');
  const p2 = await ctx.newPage();
  const m = await p.evaluate(() => InviteCodec.encode({ t: 'Free party', d: '2027-02-13', p: 'Anywhere' }));
  await p2.goto(pages + GAL + '#m=' + m);
  await p2.waitForSelector('.wb-msg, .wb-box, [class*="wb-"]', { timeout: 10000 });
  const t2 = await p2.evaluate(() => document.body.innerText);
  check('details without a signature are refused ("This link isn’t complete")', /This link isn\u2019t complete/.test(t2) && !/Free party/.test(t2), t2.slice(0, 200));
  const p3 = await ctx.newPage();
  await p3.goto(pages + P40);
  await sleep(1500);
  const t3 = await p3.evaluate(() => document.body.innerText);
  check('the 40th (no allowBare) still refuses its bare address', /This link isn\u2019t complete/.test(t3), t3.slice(0, 200));
} catch (e) {
  check('the test ran to the end', false, String(e && e.stack || e));
} finally {
  if (browser) await browser.close();
  if (pagesChild) pagesChild.kill('SIGTERM');
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
