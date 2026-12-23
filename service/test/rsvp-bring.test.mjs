// Browser test of the guest list "bring" / "drink" words (21 Dec 2026, Galentine's "Love Is in the Air"), phone 390 px, all local.
//   node service/test/rsvp-bring.test.mjs            (screenshots: service/test/shots/bring-*.png)
// On the Galentine's buyer page the host picks ONE question for the guests (codec key q): '' a note for the host,
// 'b' "What are you bringing?", 'd' "Your go-to drink?". Same field and API as the wish - only the words differ: guest form
// label + placeholder, the host link carries &w=bring / &w=drink and the host page gathers the answers under
// "Who’s bringing what" / "Drink orders" (shown like memories and songs). Other products must be EXACTLY as before: the 40th
// ('song') thank-you screen and host page are compared, as HTML, with the previous shared/rsvp.js (OLD_RSVP, default: the
// commit before 21 Dec).
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, call, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch (e) { console.log('Playwright is not installed here.'); process.exit(2); }
const REPO = path.join(SERVICE_DIR, '..');
const SHOTS = process.env.SHOTS_DIR || path.join(SERVICE_DIR, 'test', 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const ENTRY = '/product/galentines-invitation-1-2026-12-21/personalize-g7lv.html';
const E40 = '/product/birthday-40-invitation-1-2026-12-11/personalize-x4rv.html';
const ID = '[A-Za-z0-9_-]{22}';
let OLD = null;
try { OLD = execFileSync('git', ['-C', REPO, 'show', (process.env.OLD_RSVP || '11427f7') + ':shared/rsvp.js'], { encoding: 'utf8' }); } catch (e) { OLD = null; }

async function startPages(port, keysFrom) {
  const child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + port, '--root=' + REPO, '--keys=' + keysFrom], { stdio: ['ignore', 'pipe', 'pipe'] });
  for (let i = 0; i < 40; i++) { try { await fetch('http://127.0.0.1:' + port + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  return { url: 'http://127.0.0.1:' + port, stop: () => child.kill('SIGTERM') };
}
async function phone(browser, svc, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc);
  if (opts.oldRsvp) await ctx.route(/\/shared\/rsvp\.js/, (r) => r.fulfill({ status: 200, contentType: 'text/javascript; charset=utf-8', body: OLD }));
  return ctx;
}
async function buyer(browser, svcUrl, pagesUrl, entry, order, fill, q) {
  const ctx = await phone(browser, svcUrl);
  const bp = await ctx.newPage();
  await bp.goto(pagesUrl + entry + '?new=1');
  await bp.fill('#wb-order', order);
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  for (const [k, v] of Object.entries(fill)) await bp.fill('#' + k, v);
  if (q !== undefined) await bp.selectOption('#q', q);
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  return { bp, link: await bp.inputValue('#link'), hostUrl: await bp.getAttribute('#guestlink', 'href') };
}
async function guest(browser, svcUrl, link, opts) {
  const g = await phone(browser, svcUrl, opts);
  const gp = await g.newPage();
  gp.errors = []; gp.on('pageerror', (e) => gp.errors.push(e.message));
  await gp.goto(link + '&autoplay=1');
  await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  return gp;
}
const GAL = { t: 'Brunch', d: '2027-02-13', tm: '11:00', p: 'Emma’s Place, 24 Maple Street, Austin', r: 'Emma' };

let browser, svc, pages;
try {
  svc = await startService({ port: 8831, vars: { VERIFIER: 'mock', STAGE: 'e2e-bring' } });
  pages = await startPages(8832, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  const CASES = [
    { q: 'b', w: 'bring', label: 'What are you bringing? (optional)', ph: 'Prosecco, dessert, my best playlist…', head: 'Who’s bringing what', noun: 'answers', words: 'A tray of lemon bars' },
    { q: 'd', w: 'drink', label: 'Your go-to drink? (optional)', ph: 'Aperol spritz, mocktail, coffee…', head: 'Drink orders', noun: 'drink orders', words: 'Aperol spritz, please!' }
  ];
  let order = 0;
  for (const C of CASES) {
    section('Galentine’s buyer (q = "' + C.q + '"): the host link asks for the "' + C.w + '" words');
    const b = await buyer(browser, svc.url, pages.url, ENTRY, '1000000943', GAL, C.q === 'b' ? undefined : C.q);   // 'b' is what a new host gets without choosing (Nikola, 21 Dec)
    check('the invitation link is signed', new RegExp('#m=[A-Za-z0-9_-]+&s=[A-Za-z0-9_-]+$').test(b.link), b.link);
    check('the host link ends with &w=' + C.w, new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '&w=' + C.w + '$').test(b.hostUrl || ''), b.hostUrl);
    const md = await b.bp.evaluate(() => { const l = document.getElementById('link').value; return InviteCodec.decode(/#m=([^&]+)/.exec(l)[1]); });
    check('the link carries q = "' + C.q + '"', md.q === C.q, md);

    section('Galentine’s guest (q = "' + C.q + '"): "' + C.label + '"');
    const gp = await guest(browser, svc.url, b.link);
    check('the reply buttons say "Count me in" / "Can’t make it"', (await gp.textContent('.cbtn.yes')) === 'Count me in');
    await gp.click('.cbtn.yes');
    await gp.waitForSelector('.wbr-form', { state: 'visible' });
    const lab = await gp.textContent('label[for^="wbr-wish-"]');
    check('the field is labelled "' + C.label + '"', lab === C.label, lab);
    check('its placeholder is "' + C.ph + '"', (await gp.getAttribute('.wbr-wish', 'placeholder')) === C.ph);
    check('the field still takes 200 characters (same field as the wish)', (await gp.getAttribute('.wbr-wish', 'maxlength')) === '200');
    check('the form’s answer buttons say "Count me in" / "Can’t make it"', (await gp.textContent('.wbr-yes')) === 'Count me in' && (await gp.textContent('.wbr-no')) === 'Can’t make it');
    await gp.fill('.wbr-form input.wbr-input', 'Chloe'); await gp.fill('.wbr-wish', C.words);
    await gp.screenshot({ path: path.join(SHOTS, 'bring-' + (++order) + '-guest-' + C.w + '.png') });
    await gp.click('.wbr-send');
    await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
    check('the reply is saved on the list', /Chloe/.test(await gp.textContent('.wbr-done')));
    check('no script errors on the guest page', gp.errors.length === 0, gp.errors);

    section('Galentine’s host (&w=' + C.w + '): "' + C.head + '"');
    const hp = await (await phone(browser, svc.url)).newPage();
    await hp.goto(b.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
    await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
    const ht = await hp.textContent('#wbr-host');
    check('the answers are gathered under "' + C.head + '"', (await hp.textContent('.wbr-mhead')) === C.head, await hp.textContent('.wbr-mhead'));
    // the same order = the same guest list for both questions (one list per purchase), so every answer so far is gathered
    const mems = await hp.locator('.wbr-memory').allTextContents();
    check('the answer and who gave it are there', mems.some((m) => m.includes(C.words) && /— Chloe/.test(m)), mems);
    check('the answer is not repeated in the reply row of a guest who comes', (await hp.locator('.wbr-row-yes .wbr-wishline').count()) === 0);
    check('the privacy line says "names and ' + C.noun + '"', new RegExp('names and ' + C.noun + ' are deleted on').test(ht), ht.slice(-260));
    await hp.screenshot({ path: path.join(SHOTS, 'bring-' + (++order) + '-host-' + C.w + '.png'), fullPage: true });
    const ev = /#e=([^&]+)/.exec(b.hostUrl)[1], key = /&k=([^&]+)/.exec(b.hostUrl)[1];
    const api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
    check('the service stores it in the same field as a wish', api.body.replies.some((r) => r.name === 'Chloe' && r.wish === C.words), api.body);

    // 23 Dec 2026: a guest who can't come is not asked the question - she writes a note, and the host reads it in her row
    section('Galentine’s guest who can’t come (q = "' + C.q + '"): a note, not the question');
    const gn = await guest(browser, svc.url, b.link);
    await gn.click('.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
    await gn.waitForSelector('.wbr-form', { state: 'visible' });
    check('"Can’t make it": the field is labelled "A note for Emma (optional)"', (await gn.textContent('label[for^="wbr-wish-"]')) === 'A note for Emma (optional)', await gn.textContent('label[for^="wbr-wish-"]'));
    check('...with the hint "So sorry to miss it…"', (await gn.getAttribute('.wbr-wish', 'placeholder')) === 'So sorry to miss it…');
    await gn.click('.wbr-yes');
    check('back to "Count me in": the question and its hint return', (await gn.textContent('label[for^="wbr-wish-"]')) === C.label && (await gn.getAttribute('.wbr-wish', 'placeholder')) === C.ph);
    await gn.click('.wbr-no');
    const NOTE = 'Out of town that weekend (' + C.w + ')';
    await gn.fill('.wbr-form input.wbr-input', 'Hannah ' + C.w); await gn.fill('.wbr-wish', NOTE);
    await gn.click('.wbr-send');
    await gn.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
    check('no script errors on that guest page', gn.errors.length === 0, gn.errors);
    await hp.reload(); await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
    const mems2 = await hp.locator('.wbr-memory').allTextContents();
    check('her note is NOT gathered under "' + C.head + '"', !mems2.some((m) => m.includes(NOTE)) && mems2.some((m) => m.includes(C.words)), mems2);
    const rowNote = await hp.locator('.wbr-row-no .wbr-wishline').allTextContents();
    check('...it stands in her own row', rowNote.some((t) => t.includes(NOTE)), rowNote);
    await hp.evaluate(() => { window.__copied = null; try { Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } }, configurable: true }); } catch (e) {} });
    await hp.click('text=Copy the list');
    const copied = await hp.evaluate(() => window.__copied || '');
    check('"Copy the list": the note is in her line, not under the answers', new RegExp('Hannah ' + C.w + ' — can’t come — “' + NOTE.replace(/[()]/g, '\\$&') + '”').test(copied) && !new RegExp('“' + NOTE.replace(/[()]/g, '\\$&') + '” — Hannah').test(copied), copied);
    await hp.screenshot({ path: path.join(SHOTS, 'bring-' + (++order) + '-host-' + C.w + '-with-a-no.png'), fullPage: true });
  }

  section('Galentine’s without a question (q = ""): a note for the host, plain host link');
  const bd = await buyer(browser, svc.url, pages.url, ENTRY, '1000000943', GAL, '');
  check('the host link has no &w', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '$').test(bd.hostUrl || ''), bd.hostUrl);
  const gd = await guest(browser, svc.url, bd.link);
  await gd.click('.cbtn.yes');
  await gd.waitForSelector('.wbr-form', { state: 'visible' });
  const ld = await gd.textContent('label[for^="wbr-wish-"]');
  check('the field is labelled "A note for Emma (optional)"', ld === 'A note for Emma (optional)', ld);

  section('other products unchanged: the 40th ("song") with the old and the new shared/rsvp.js');
  if (!OLD) check('the previous shared/rsvp.js could be read from git', false);
  else {
    const b40 = await buyer(browser, svc.url, pages.url, E40, '1000000941', { t: 'Michael', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago', r: 'Sarah' });
    const run = async (old, name, yes) => {
      const p = await guest(browser, svc.url, b40.link, { oldRsvp: old });
      await p.click(yes ? '.cbtn.yes' : '.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
      await p.waitForSelector('.wbr-form', { state: 'visible' });
      const form = await p.$eval('.wbr-form', (x) => x.innerHTML.replace(/wbr-(name|wish)-[A-Za-z0-9_-]{6}/g, 'wbr-$1-…'));
      await p.fill('.wbr-form input.wbr-input', name); await p.fill('.wbr-wish', 'September — Earth, Wind & Fire');
      await p.click('.wbr-send');
      await p.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
      const d = await p.$eval('.wbr-done', (x) => x.innerHTML);
      await p.context().close();
      return { form, d };
    };
    const n1 = await run(false, 'Ann', true), o1 = await run(true, 'Ann', true);
    const n2 = await run(false, 'Bob', false), o2 = await run(true, 'Bob', false);
    check('the 40th guest form is the same HTML with the new and the old file', n1.form === o1.form);
    check('the 40th thank-you screen (yes) is the same HTML with the new and the old file', n1.d === o1.d, [n1.d, o1.d]);
    check('the 40th thank-you screen (no) is the same HTML with the new and the old file', n2.d === o2.d, [n2.d, o2.d]);
    const host = async (old, strip) => {
      const ctx = await phone(browser, svc.url, { oldRsvp: old });
      const p = await ctx.newPage();
      await p.goto(b40.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url).replace(strip ? /&w=song$/ : /$^/, ''));
      await p.waitForSelector('.wbr-totals', { timeout: 10000 });
      const h = await p.$eval('#wbr-host', (x) => x.innerHTML.replace(/updated [^<]*/, 'updated …'));
      await ctx.close();
      return h;
    };
    check('the 40th host page (&w=song) is the same HTML with the new and the old file', (await host(false, false)) === (await host(true, false)));
    check('the default host page (no &w) is the same HTML with the new and the old file', (await host(false, true)) === (await host(true, true)));
  }
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
