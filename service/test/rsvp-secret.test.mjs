// Browser test of the guest list "secret" words (20 Dec 2026, Surprise 40th "Top Secret"), phone 390 x 780, all local.
//   node service/test/rsvp-secret.test.mjs            (screenshots: service/test/shots/secret-*.png; SHOTS_DIR=... to change)
// The surprise 40th keeps the plain birthday wish, and adds (opt-in, words 'secret'): "You’re in, Agent #N." (the service's
// "no"), "Not a word to {first name}." and "I swear" -> the oath is stored as the exact prefix token "⟦sworn⟧" of the same
// field; "SWORN TO SECRECY" badge; "Still — not a word to …" after a no; "The secret’s out!" from the party day on. The host
// link carries &w=secret: "sworn" badges + "N of the M who said yes have sworn to keep the secret", the token never shown. Option
// madeBy: the "made by Wishberry Studio" note (buyer can turn it off: codec key mb = '0').
// Other products must be EXACTLY as before: the 40th ('song') done screen and host page are compared, as text, with the
// previous shared/rsvp.js (git HEAD~ version given in OLD_RSVP, default: the committed file before 20 Dec).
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
const ENTRY = '/product/surprise-40-invitation-1-2026-12-20/personalize-s4hq.html';
const E40 = '/product/birthday-40-invitation-1-2026-12-11/personalize-x4rv.html';
const ID = '[A-Za-z0-9_-]{22}';
const TOKEN = '\u27E6sworn\u27E7';
// the shared/rsvp.js before words 'secret' (for the "other products unchanged" comparison)
let OLD = null;
try { OLD = execFileSync('git', ['-C', REPO, 'show', (process.env.OLD_RSVP || 'f7e055b') + ':shared/rsvp.js'], { encoding: 'utf8' }); } catch (e) { OLD = null; }

async function startPages(port, keysFrom) {
  const child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + port, '--root=' + REPO, '--keys=' + keysFrom], { stdio: ['ignore', 'pipe', 'pipe'] });
  for (let i = 0; i < 40; i++) { try { await fetch('http://127.0.0.1:' + port + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  return { url: 'http://127.0.0.1:' + port, stop: () => child.kill('SIGTERM') };
}
async function phone(browser, svc, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: opts.h || 780 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc);
  if (opts.oldRsvp) await ctx.route(/\/shared\/rsvp\.js/, (r) => r.fulfill({ status: 200, contentType: 'text/javascript; charset=utf-8', body: OLD }));
  if (opts.now) await ctx.clock.setFixedTime(new Date(opts.now));
  return ctx;
}
async function buyer(bp, pagesUrl, entry, order, fill) {
  await bp.goto(pagesUrl + entry + '?new=1');
  await bp.fill('#wb-order', order);
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  for (const [k, v] of Object.entries(fill)) await bp.fill('#' + k, v);
  return send(bp);
}
async function send(bp) {
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  return { link: await bp.inputValue('#link'), hostUrl: await bp.getAttribute('#guestlink', 'href') };
}
async function openGuest(ctx, link, yes) {
  const gp = await ctx.newPage();
  gp.errors = []; gp.on('pageerror', (e) => gp.errors.push(e.message));
  await gp.goto(link + '&autoplay=1');
  await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  await gp.click(yes ? '.cbtn.yes' : '.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
  return gp;
}
async function reply(gp, { name, n, words }) {
  await gp.waitForSelector('.wbr-form', { state: 'visible' });
  await gp.fill('.wbr-form input.wbr-input', name);
  if (n) for (let i = 1; i < n; i++) await gp.click('.wbr-step[aria-label="One more"]');
  if (words !== undefined) await gp.fill('.wbr-wish', words);
  await gp.click('.wbr-send');
  await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
}
const doneText = (gp) => gp.$$eval('.wbr-done > *', (xs) => xs.filter((x) => x.offsetParent !== null).map((x) => x.textContent));
async function shot(gp, name) {   // 23 Dec 2026: the picture is taken AS THE GUEST SEES IT - the test no longer scrolls the box itself (that hid a bug: the title was above the box)
  await gp.waitForTimeout(450);
  await gp.screenshot({ path: path.join(SHOTS, name) });
}
const sizes = (gp, sel) => gp.$$eval(sel, (xs) => xs.map((x) => { const r = x.getBoundingClientRect(), cs = getComputedStyle(x); return { t: x.textContent, fs: parseFloat(cs.fontSize), h: r.height, color: cs.color, bg: cs.backgroundColor, border: cs.borderTopColor }; }));

let browser, svc, pages;
try {
  svc = await startService({ port: 8821, vars: { VERIFIER: 'mock', STAGE: 'e2e-secret' } });
  pages = await startPages(8822, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  section('Surprise 40th buyer: &w=secret, the caution line, the "made by" choice');
  const bctx = await phone(browser, svc.url);
  const bp = await bctx.newPage();
  const b = await buyer(bp, pages.url, ENTRY, '1000000942', { t: 'Sarah Jones', d: '2027-02-13', tm: '18:30', tw: '19:00', p: 'The Blue Room, 12 King St, Austin', r: 'Emma' });
  check('the invitation link is signed', new RegExp('#m=[A-Za-z0-9_-]+&s=[A-Za-z0-9_-]+$').test(b.link), b.link);
  check('the host link ends with &w=secret', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '&w=secret$').test(b.hostUrl || ''), b.hostUrl);
  const careful = await bp.textContent('#careful');
  check('the caution line names the first word of the name', careful === 'Careful: don’t send this link to Sarah — it’s the surprise.', careful);
  const cbox = await bp.evaluate(() => { const c = document.getElementById('careful').getBoundingClientRect(), s = document.getElementById('share').hidden ? document.getElementById('wa').getBoundingClientRect() : document.getElementById('share').getBoundingClientRect(); return { cb: c.bottom, st: s.top, fs: parseFloat(getComputedStyle(document.getElementById('careful')).fontSize) }; });
  check('it stands right above the share buttons, 18 px', cbox.cb <= cbox.st && cbox.st - cbox.cb < 30 && cbox.fs >= 16, cbox);
  check('the "made by" checkbox is there and checked by default', await bp.isChecked('#mb') && /Show a small “made by Wishberry Studio” note to guests after they reply/.test(await bp.textContent('label.mbopt')));
  await bp.evaluate(() => document.getElementById('sendbox').scrollIntoView({ block: 'start' }));
  await bp.screenshot({ path: path.join(SHOTS, 'secret-0-buyer-caution.png') });
  const md = await bp.evaluate(() => { const l = document.getElementById('link').value; return InviteCodec.decode(/#m=([^&]+)/.exec(l)[1]); });
  check('the default link carries no "mb" (the note is on)', md.mb === undefined, md);

  section('guest 1 (yes): "You’re in, Agent #1." -> I swear -> SWORN TO SECRECY');
  const g1 = await phone(browser, svc.url);
  let gp = await openGuest(g1, b.link, true);
  check('the words field stays a plain "A birthday wish (optional)" (192 characters: room for the oath)', (await gp.textContent('label[for^="wbr-wish-"]')) === 'A birthday wish (optional)' && (await gp.getAttribute('.wbr-wish', 'maxlength')) === '192');
  await reply(gp, { name: 'Laura', words: 'Happy 40th, you legend!' });
  let t = await doneText(gp);
  check('title, secret line, oath button, host line, change link, made-by note',
    JSON.stringify(t) === JSON.stringify(['You’re in, Agent #1.', 'Not a word to Sarah.', 'I swear', 'Only Emma sees your reply.', 'Change my reply', 'Planning one of your own? Wishberry Studio made this.See it on Etsy →']), t);
  // 23 Dec 2026: right after the real tap on "Send my reply", nothing scrolled by the test - the guest must read the title and "I swear" first
  const seen = (page) => page.evaluate(() => { const f = document.querySelector('.rsvpform').getBoundingClientRect(); const r = (q) => { const e = document.querySelector(q); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top - f.top), bottom: Math.round(b.bottom - f.top) }; }; return { box: Math.round(f.height), win: innerHeight, boxTop: Math.round(f.top), boxBottom: Math.round(f.bottom), scroll: document.querySelector('.rsvpform').scrollTop, title: r('.wbr-done .wbr-title'), swear: r('.wbr-swear'), made: r('.wbr-madeby') }; });
  const s780 = await seen(gp);
  check('390 x 780: the thank-you screen opens at its first line (box not scrolled; title and "I swear" inside the box and the window)', s780.scroll === 0 && s780.title.top >= 0 && s780.swear.bottom <= s780.box && s780.boxTop >= 0 && s780.boxTop + s780.swear.bottom <= s780.win, s780);
  check('390 x 780: the made-by note comes after them', s780.made.top > s780.swear.bottom, s780);
  const mbl = await gp.$eval('.wbr-mblink', (a) => ({ href: a.href, target: a.target, rel: a.rel }));
  check('"See it on Etsy →" opens the shop (listingUrl is empty yet) in a new tab', mbl.href.startsWith('https://wishberrystudiogifts.etsy.com') && mbl.target === '_blank' && mbl.rel === 'noopener', mbl);
  const sw = (await sizes(gp, '.wbr-swear'))[0];
  check('"I swear" is at least 48 px high, red (#b0261e), 16 px or more', sw.h >= 48 && sw.fs >= 16 && sw.bg === 'rgb(176, 38, 30)', sw);
  const txt = await sizes(gp, '.wbr-done p, .wbr-done a, .wbr-done button');
  check('every text on the thank-you screen is 16 px or more', txt.every((x) => x.fs >= 16), txt.map((x) => x.fs));
  check('the "made by" link is at least 48 px high', (await sizes(gp, '.wbr-mblink'))[0].h >= 48);
  await shot(gp, 'secret-1-yes-agent1.png');
  await gp.click('.wbr-swear');
  await gp.waitForSelector('.wbr-sworn', { timeout: 10000 });
  const badge = (await sizes(gp, '.wbr-sworn'))[0];
  check('the button turns into the SWORN TO SECRECY stamp (not a button, red)', badge.t === 'SWORN TO SECRECY' && (await gp.locator('.wbr-swear').count()) === 0 && badge.color === 'rgb(176, 38, 30)', badge);
  check('...with the thump animation', await gp.$eval('.wbr-sworn', (x) => x.classList.contains('wbr-thump') && getComputedStyle(x).animationName === 'wbr-thump'));
  await gp.waitForTimeout(500);
  await shot(gp, 'secret-2-sworn.png');
  const ev = /#e=([^&]+)/.exec(b.hostUrl)[1], key = /&k=([^&]+)/.exec(b.hostUrl)[1];
  let api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
  check('the oath is stored as the exact prefix token of the same field', api.body.replies[0].wish === TOKEN + ' Happy 40th, you legend!', api.body.replies[0]);
  check('no script errors on the guest page', gp.errors.length === 0, gp.errors);

  section('guest 1 comes back (reload): the badge is still there; "Change my reply" keeps number and oath');
  await gp.close();
  gp = await openGuest(g1, b.link, true);
  await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
  t = await doneText(gp);
  check('the thank-you screen comes at once, with Agent #1 and the badge (no button)', t[0] === 'You’re in, Agent #1.' && t[2] === 'SWORN TO SECRECY' && (await gp.locator('.wbr-swear').count()) === 0, t);
  check('...and the badge does not thump again', !(await gp.$eval('.wbr-sworn', (x) => x.classList.contains('wbr-thump'))));
  await shot(gp, 'secret-3-reload-badge.png');
  await gp.click('.wbr-done .wbr-link');
  check('"Change my reply": the words come back without the token', (await gp.inputValue('.wbr-wish')) === 'Happy 40th, you legend!');
  await gp.click('.wbr-step[aria-label="One more"]');
  await gp.click('.wbr-send');
  await gp.waitForFunction(() => /answered for 2 people/.test(document.querySelector('.wbr-done').textContent), null, { timeout: 10000 });
  t = await doneText(gp);
  check('after the change: still Agent #1, still sworn', t[0] === 'You’re in, Agent #1.' && t[2] === 'SWORN TO SECRECY', t);
  api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
  check('the changed reply keeps the oath in the service', api.body.replies[0].n === 2 && api.body.replies[0].wish === TOKEN + ' Happy 40th, you legend!', api.body.replies[0]);

  section('guest 2 (yes, no oath) and guest 3 (no)');
  const g2 = await phone(browser, svc.url, { h: 664 });   // 23 Dec 2026: an iPhone with the browser bars showing - the height where the title used to be above the box
  const gp2 = await openGuest(g2, b.link, true);
  await reply(gp2, { name: 'Peter' });
  t = await doneText(gp2);
  check('the second guest is Agent #2', t[0] === 'You’re in, Agent #2.' && t[1] === 'Not a word to Sarah.' && t[2] === 'I swear', t);
  const s664 = await seen(gp2);
  check('390 x 664: the title and "I swear" are the first thing the guest sees after the real tap (box not scrolled)', s664.scroll === 0 && s664.title.top >= 0 && s664.swear.bottom <= s664.box && s664.boxTop >= 0 && s664.boxTop + s664.swear.bottom <= s664.win, s664);
  await shot(gp2, 'secret-4a-664-agent2.png');
  const g3 = await phone(browser, svc.url);
  const gp3 = await openGuest(g3, b.link, false);
  await reply(gp3, { name: 'Clara', words: 'So sorry to miss it!' });
  t = await doneText(gp3);
  check('a "no": "Thank you, Clara." + "Still — not a word to Sarah.", no number, no oath', t[0] === 'Thank you, Clara.' && t[1] === 'Still — not a word to Sarah.' && (await gp3.locator('.wbr-swear, .wbr-sworn').count()) === 0, t);
  check('...the made-by note is there after a no too', (await gp3.locator('.wbr-madeby').count()) === 1);
  await shot(gp3, 'secret-4-no.png');
  const g4 = await phone(browser, svc.url);
  const gp4 = await openGuest(g4, b.link, true);
  await reply(gp4, { name: 'Tom', words: TOKEN + ' I typed the token myself' });
  api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
  check('a token typed into the words is dropped (only "I swear" swears)', api.body.replies.find((r) => r.name === 'Tom').wish === 'I typed the token myself', api.body.replies.find((r) => r.name === 'Tom'));
  check('Tom is Agent #3', (await doneText(gp4))[0] === 'You’re in, Agent #3.');

  section('host page (&w=secret): sworn badges and "N of M"');
  const hctx = await phone(browser, svc.url);
  await hctx.addInitScript(() => { window.__copied = null; try { Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } } }); } catch (e) {} });
  const hp = await hctx.newPage();
  const herr = []; hp.on('pageerror', (e) => herr.push(e.message));
  await hp.goto(b.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
  check('"1 of the 3 who said yes have sworn to keep the secret" above the list', (await hp.textContent('.wbr-swornsum')) === '1 of the 3 who said yes have sworn to keep the secret');
  const pos = await hp.evaluate(() => !!(document.querySelector('.wbr-swornsum').compareDocumentPosition(document.querySelector('.wbr-list')) & 4));
  check('...it stands before the list', pos);
  const rows = await hp.$$eval('.wbr-row', (rs) => rs.map((r) => ({ name: r.querySelector('.wbr-name').firstChild.textContent, badge: !!r.querySelector('.wbr-swornbadge'), wish: (r.querySelector('.wbr-wishline') || {}).textContent || '' })));
  check('only Laura has the badge', rows.filter((r) => r.badge).map((r) => r.name).join(',') === 'Laura', rows);
  check('the words are shown without the token', rows.find((r) => r.name === 'Laura').wish === '“Happy 40th, you legend!”', rows);
  check('the token is shown nowhere on the page', !(await hp.textContent('#wbr-host')).includes('⟦'));
  check('the badge text is 16 px or more', (await sizes(hp, '.wbr-swornbadge')).every((x) => x.fs >= 16 && x.t === 'sworn'));
  await hp.click('.wb-btns .wb-ghost');
  await hp.waitForFunction(() => window.__copied, null, { timeout: 5000 });
  const copied = await hp.evaluate(() => window.__copied);
  check('"Copy the list": the N of M line, "· sworn", no token', /^1 of the 3 who said yes have sworn to keep the secret\n\n/.test(copied) && /Laura — coming \(2\) · sworn — “Happy 40th, you legend!”/.test(copied) && !copied.includes('⟦'), copied);
  await hp.screenshot({ path: path.join(SHOTS, 'secret-5-host.png'), fullPage: true });
  check('no script errors on the host page', herr.length === 0, herr);

  section('from the party day on: "The secret’s out!"');
  const g5 = await phone(browser, svc.url, { now: '2027-02-13T20:00:00' });
  const gp5 = await openGuest(g5, b.link, true);
  await reply(gp5, { name: 'Late Larry' });
  t = await doneText(gp5);
  check('party day: "The secret’s out!" and no oath', t[1] === 'The secret’s out!' && (await gp5.locator('.wbr-swear').count()) === 0, t);
  await shot(gp5, 'secret-6-secret-out.png');

  section('"made by" turned off by the buyer (mb = 0)');
  await bp.uncheck('#mb');
  const b2 = await send(bp);
  const md2 = await bp.evaluate(() => { const l = document.getElementById('link').value; return InviteCodec.decode(/#m=([^&]+)/.exec(l)[1]); });
  check('the link carries mb = "0"', md2.mb === '0', md2);
  const g6 = await phone(browser, svc.url);
  const gp6 = await openGuest(g6, b2.link, false);
  check('no "Send an invitation like this" link at the bottom', (await gp6.locator('.cbtn.shop').count()) === 0);
  await reply(gp6, { name: 'Nora' });
  check('no made-by note after the reply', (await gp6.locator('.wbr-madeby').count()) === 0 && (await doneText(gp6))[0] === 'Thank you, Nora.');
  const g7 = await phone(browser, svc.url);
  const gp7 = await openGuest(g7, b.link, false);
  check('with the note on, the bottom link is there', (await gp7.locator('.cbtn.shop').count()) === 1);

  section('other products unchanged: the 40th ("song") with the old and the new shared/rsvp.js');
  if (!OLD) check('the previous shared/rsvp.js could be read from git', false);
  else {
    const o40 = await (await phone(browser, svc.url)).newPage();
    const b40 = await buyer(o40, pages.url, E40, '1000000941', { t: 'Michael', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago', r: 'Sarah' });
    const run = async (old, name, yes) => {
      const ctx = await phone(browser, svc.url, { oldRsvp: old });
      const p = await openGuest(ctx, b40.link, yes);
      await reply(p, { name, words: 'September — Earth, Wind & Fire' });
      const d = await p.$eval('.wbr-done', (x) => x.innerHTML);
      const madeBy = await p.locator('.wbr-madeby, .wbr-oath').count();
      await ctx.close();
      return { d, madeBy };
    };
    const n1 = await run(false, 'Ann', true), o1 = await run(true, 'Ann', true);
    const n2 = await run(false, 'Bob', false), o2 = await run(true, 'Bob', false);
    check('the 40th thank-you screen (yes) is the same HTML with the new and the old file', n1.d === o1.d && n1.madeBy === 0, [n1.d, o1.d]);
    check('the 40th thank-you screen (no) is the same HTML with the new and the old file', n2.d === o2.d && n2.madeBy === 0, [n2.d, o2.d]);
    const host = async (old) => {
      const ctx = await phone(browser, svc.url, { oldRsvp: old });
      const p = await ctx.newPage();
      await p.goto(b40.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
      await p.waitForSelector('.wbr-totals', { timeout: 10000 });
      const h = await p.$eval('#wbr-host', (x) => x.innerHTML.replace(/updated [^<]*/, 'updated …'));
      await ctx.close();
      return h;
    };
    const hn = await host(false), ho = await host(true);
    check('the 40th host page is the same HTML with the new and the old file', hn === ho, [hn.length, ho.length]);
    // the same list opened as a default (no &w) host page
    const hostPlain = async (old) => {
      const ctx = await phone(browser, svc.url, { oldRsvp: old });
      const p = await ctx.newPage();
      await p.goto(b40.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url).replace(/&w=song$/, ''));
      await p.waitForSelector('.wbr-totals', { timeout: 10000 });
      const h = await p.$eval('#wbr-host', (x) => x.innerHTML.replace(/updated [^<]*/, 'updated …'));
      await ctx.close();
      return h;
    };
    check('the default host page (no &w) is the same HTML with the new and the old file', (await hostPlain(false)) === (await hostPlain(true)));
  }
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
