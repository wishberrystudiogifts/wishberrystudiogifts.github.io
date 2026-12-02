// Browser test of the GUEST LIST on the LAB product (phone 390 px), all local — 2 Dec 2026.
//   node service/test/rsvp-site.test.mjs
// Buyer makes an invitation -> gets the guest list link; two guests reply on their phones (one changes the reply);
// the host page shows the totals; a guest of a list that is gone gets the old message instead; the host removes a reply.
// Screenshots land in service/test/shots/rsvp-*.png.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, call, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch (e) { console.log('Playwright is not installed here.'); process.exit(2); }
const REPO = path.join(SERVICE_DIR, '..');
const SHOTS = path.join(SERVICE_DIR, 'test', 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const ENTRY = '/product/lab-party-1-2026-11-24/personalize-l4b7.html';
const ID = '[A-Za-z0-9_-]{22}';

async function startPages(port, keysFrom) {
  const child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + port, '--root=' + REPO, '--keys=' + keysFrom], { stdio: ['ignore', 'pipe', 'pipe'] });
  for (let i = 0; i < 40; i++) { try { await fetch('http://127.0.0.1:' + port + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  return { url: 'http://127.0.0.1:' + port, stop: () => child.kill('SIGTERM') };
}
async function phone(browser, svc) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc);
  return ctx;
}
async function guestReply(ctx, link, { tap, name, n, wish }) {
  const p = await ctx.newPage();
  const errors = [];
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(link + '&autoplay=1');
  await p.waitForSelector(tap === 'yes' ? '.cbtn.yes' : '.crow .cbtn:not(.yes)', { state: 'visible', timeout: 25000 });
  await p.click(tap === 'yes' ? '.cbtn.yes' : '.crow .cbtn:not(.yes) >> nth=0');
  await p.waitForSelector('.wbr-form', { state: 'visible' });
  await p.fill('.wbr-form input.wbr-input', name);
  if (n) { for (let i = 1; i < n; i++) await p.click('.wbr-step[aria-label="One more"]'); }
  if (wish) await p.fill('.wbr-wish', wish);
  return { p, errors };
}

let browser, svc, pages;
try {
  svc = await startService({ port: 8803, vars: { VERIFIER: 'mock', STAGE: 'e2e-rsvp' } });
  pages = await startPages(8804, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  section('buyer: the invitation and the guest list link');
  const buyer = await phone(browser, svc.url);
  const bp = await buyer.newPage();
  await bp.goto(pages.url + ENTRY + '?new=1');
  await bp.fill('#wb-order', '1000001777');
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  await bp.fill('#h', 'Ana'); await bp.fill('#d', '2027-03-14'); await bp.fill('#tm', '19:00'); await bp.fill('#p', 'Hotel Moskva, Belgrade'); await bp.fill('#r', 'Ana');
  await bp.fill('#c', 'ana@example.com').catch(() => {});
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  const link = await bp.inputValue('#link');
  const hostUrl = await bp.getAttribute('#guestlink', 'href');
  check('the invitation link is signed', new RegExp('#m=[A-Za-z0-9_-]+&s=[A-Za-z0-9_-]+$').test(link), link);
  check('the buyer sees "Your guest list" with a host link', await bp.isVisible('#guestbox') && new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '$').test(hostUrl || ''), hostUrl);
  const ev = /#e=([^&]+)/.exec(hostUrl)[1];
  const m = /#m=([^&]+)/.exec(link)[1];
  const data = JSON.parse(Buffer.from(m, 'base64url').toString('utf8'));
  check('the guest list id is inside the signed invitation data', data.ev === ev, data);
  await bp.locator('#guestbox').scrollIntoViewIfNeeded();
  await bp.screenshot({ path: path.join(SHOTS, 'rsvp-1-buyer.png') });
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden, null, { timeout: 15000 });
  check('making the link again keeps the SAME guest list', (await bp.getAttribute('#guestlink', 'href')) === hostUrl);

  section('guests reply on their phones');
  const g1 = await phone(browser, svc.url);
  const r1 = await guestReply(g1, link, { tap: 'yes', name: 'Marko', n: 2, wish: 'Happy 60th, Ana! 🎉' });
  await r1.p.screenshot({ path: path.join(SHOTS, 'rsvp-2-guest-form.png') });
  await r1.p.click('.wbr-send');
  await r1.p.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
  const done1 = await r1.p.textContent('.wbr-done');
  check('guest 1 is thanked and told the host will see it (2 people)', /See you there, Marko!/.test(done1) && /2 people/.test(done1), done1);
  await r1.p.screenshot({ path: path.join(SHOTS, 'rsvp-3-guest-done.png') });
  // the same phone changes its reply: 3 people
  await r1.p.click('.wbr-link');
  await r1.p.click('.wbr-step[aria-label="One more"]');
  await r1.p.click('.wbr-send');
  await r1.p.waitForSelector('.wbr-done', { state: 'visible' });
  check('the same phone changes its reply (3 people)', /3 people/.test(await r1.p.textContent('.wbr-done')));
  check('no script errors on the guest page', r1.errors.length === 0, r1.errors);
  const g2 = await phone(browser, svc.url);
  const r2 = await guestReply(g2, link, { tap: 'no', name: 'Jelena' });
  check('"Can\'t make it" opens the form with that answer chosen', (await r2.p.getAttribute('.wbr-no', 'aria-pressed')) === 'true' && await r2.p.isHidden('.wbr-count'));
  await r2.p.click('.wbr-send');
  await r2.p.waitForSelector('.wbr-done', { state: 'visible' });
  check('guest 2 ("no") is thanked', /Thank you, Jelena/.test(await r2.p.textContent('.wbr-done')));
  const empty = await phone(browser, svc.url);
  const r3 = await guestReply(empty, link, { tap: 'yes', name: '' });
  await r3.p.click('.wbr-send');
  check('no name -> "Please type your name." and nothing is sent', /type your name/.test(await r3.p.textContent('.wbr-err')));

  section('host page');
  const host = await phone(browser, svc.url);
  const hp = await host.newPage();
  await hp.goto(hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
  const htext = await hp.textContent('#wbr-host');
  check('the host sees the party day', /March 14, 2027/.test(htext), htext.slice(0, 120));
  check('totals: 3 people coming, 1 can\'t come, 2 replies', /3\s*people coming/.test(htext) && /1\s*can.t come/.test(htext) && /2 replies/.test(htext), htext.slice(0, 300));
  check('Marko with his note, Jelena as "can\'t come"', /Marko/.test(htext) && /Happy 60th, Ana! 🎉/.test(htext) && /Jelena/.test(htext));
  check('the deletion date is promised: May 13, 2027 (60 days after)', /May 13, 2027/.test(htext), htext.slice(-300));
  await hp.screenshot({ path: path.join(SHOTS, 'rsvp-4-host.png'), fullPage: true });
  await hp.locator('.wbr-row', { hasText: 'Jelena' }).locator('.wbr-remove').click();
  check('remove asks for a second tap', /Tap again/.test(await hp.locator('.wbr-row', { hasText: 'Jelena' }).locator('.wbr-remove').textContent()));
  await hp.locator('.wbr-row', { hasText: 'Jelena' }).locator('.wbr-remove').click();
  await hp.waitForFunction(() => !/Jelena/.test(document.getElementById('wbr-host').textContent), null, { timeout: 8000 });
  check('after the second tap the reply is gone', /1 reply/.test(await hp.textContent('#wbr-host')));
  const bad = await host.newPage();
  await bad.goto(pages.url + '/shared/guests.html#e=' + ev + '&k=' + 'x'.repeat(22));
  await bad.waitForFunction(() => { const h = document.querySelector('h1'); return h && !/Opening/.test(h.textContent); }, null, { timeout: 10000 });
  check('a wrong host key shows "This guest list isn\'t available"', /isn.t available/.test(await bad.textContent('h1')));

  section('when the list cannot take the reply, the old message is offered');
  const svcRows = await call(svc.url, 'POST', '/api/guests', { event: ev, key: /&k=([^&]+)/.exec(hostUrl)[1] });
  check('(the service agrees: 1 reply left)', svcRows.body.totals.replies === 1);
  await svc.stop(); svc = null; // the service is down
  const g4 = await phone(browser, 'http://127.0.0.1:8803');
  const r4 = await guestReply(g4, link, { tap: 'yes', name: 'Petar' });
  await r4.p.click('.wbr-send');
  await r4.p.waitForSelector('.wbr-done, .choice a.cbtn', { timeout: 15000 });
  const t4 = await r4.p.textContent('.choice');
  check('service down: the guest is offered the old e-mail reply to the host', /ready to send/.test(t4) && (await r4.p.locator('.choice a[href^="mailto:"]').count()) === 1, t4);
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
