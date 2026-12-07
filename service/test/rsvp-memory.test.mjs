// Browser test of the guest list "memory" words (6 Dec 2026, 70th birthday "The Long Lunch"), phone 390 px, all local.
//   node service/test/rsvp-memory.test.mjs
// The 70th asks guests for a favorite MEMORY instead of a birthday wish - same field and API, only the words differ:
// guest form label + placeholder, the host link carries &w=memory and the host page gathers the memories under
// "Memories from your guests". The LAB product (default words) must stay exactly as before.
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
const ENTRY = '/product/birthday-70-invitation-1-2026-12-06/personalize-qobu.html';
const LAB = '/product/lab-party-1-2026-11-24/personalize-l4b7.html';
const ID = '[A-Za-z0-9_-]{22}';
const MEMORY = 'The summer you taught me to sail on the lake — I still hear you laughing.';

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
async function buyer(browser, svcUrl, pagesUrl, entry, order) {
  const ctx = await phone(browser, svcUrl);
  const bp = await ctx.newPage();
  await bp.goto(pagesUrl + entry + '?new=1');
  await bp.fill('#wb-order', order);
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  await bp.fill('#t', 'Thomas'); await bp.fill('#d', '2027-04-18'); await bp.fill('#tm', '13:00'); await bp.fill('#p', 'Villa Rosa, 18 Garden Lane, Napa'); await bp.fill('#r', 'Anna');
  await bp.fill('#c', 'anna@example.com').catch(() => {});
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  return { bp, link: await bp.inputValue('#link'), hostUrl: await bp.getAttribute('#guestlink', 'href') };
}

let browser, svc, pages;
try {
  svc = await startService({ port: 8805, vars: { VERIFIER: 'mock', STAGE: 'e2e-memory' } });
  pages = await startPages(8806, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  section('70th buyer: the host link asks for the memory words');
  const b = await buyer(browser, svc.url, pages.url, ENTRY, '1000000971');
  check('the invitation link is signed', new RegExp('#m=[A-Za-z0-9_-]+&s=[A-Za-z0-9_-]+$').test(b.link), b.link);
  check('the host link ends with &w=memory', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '&w=memory$').test(b.hostUrl || ''), b.hostUrl);

  section('70th guest: "Share a favorite memory"');
  const g = await phone(browser, svc.url);
  const gp = await g.newPage();
  const errors = []; gp.on('pageerror', (e) => errors.push(e.message));
  await gp.goto(b.link + '&autoplay=1');
  await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  await gp.click('.cbtn.yes');
  await gp.waitForSelector('.wbr-form', { state: 'visible' });
  const lab = await gp.textContent('label[for^="wbr-wish-"]');
  check('the field is labelled "Share a favorite memory (optional)"', lab === 'Share a favorite memory (optional)', lab);
  check('its placeholder is "A moment you’ll never forget…"', (await gp.getAttribute('.wbr-wish', 'placeholder')) === 'A moment you’ll never forget…');
  check('the field still takes 200 characters (same field as the wish)', (await gp.getAttribute('.wbr-wish', 'maxlength')) === '200');
  await gp.fill('.wbr-form input.wbr-input', 'Laura'); await gp.fill('.wbr-wish', MEMORY);
  await gp.screenshot({ path: path.join(SHOTS, 'memory-1-guest-form.png') });
  await gp.click('.wbr-send');
  await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
  check('the reply is saved on the list', /Laura/.test(await gp.textContent('.wbr-done')));
  check('no script errors on the 70th guest page', errors.length === 0, errors);

  section('70th host: "Memories from your guests"');
  const hp = await (await phone(browser, svc.url)).newPage();
  await hp.goto(b.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
  const ht = await hp.textContent('#wbr-host');
  check('the memories are gathered under "Memories from your guests"', (await hp.textContent('.wbr-mhead')) === 'Memories from your guests');
  check('the memory and its author are there', (await hp.textContent('.wbr-memory')).includes(MEMORY) && /— Laura/.test(await hp.textContent('.wbr-memory')));
  check('the memory is not repeated in the reply row', (await hp.locator('.wbr-row .wbr-wishline').count()) === 0);
  check('the privacy line says "names and memories"', /names and memories are deleted on/.test(ht), ht.slice(-260));
  await hp.screenshot({ path: path.join(SHOTS, 'memory-2-host.png'), fullPage: true });
  const ev = /#e=([^&]+)/.exec(b.hostUrl)[1], key = /&k=([^&]+)/.exec(b.hostUrl)[1];
  const api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
  check('the service stores it in the same field as a wish', api.body.replies.length === 1 && api.body.replies[0].wish === MEMORY, api.body);

  section('LAB (default words) unchanged');
  const lb = await buyer(browser, svc.url, pages.url, LAB, '1000001971');
  check('the LAB host link has no &w', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '$').test(lb.hostUrl || ''), lb.hostUrl);
  const lp = await (await phone(browser, svc.url)).newPage();
  await lp.goto(lb.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await lp.waitForSelector('.wbr-totals', { timeout: 10000 });
  check('the LAB host page has no memories section and says "names and wishes"', (await lp.locator('.wbr-memories').count()) === 0 && /names and wishes are deleted on/.test(await lp.textContent('#wbr-host')));
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
