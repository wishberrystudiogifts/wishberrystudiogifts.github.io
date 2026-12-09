// Browser test of the guest list "decade" words (9 Dec 2026, 80th birthday "The Family Album"), phone 390 px, all local.
//   node service/test/rsvp-decade.test.mjs
// The 80th asks a coming guest "How long have you known {name}?" (Family, 1950s … 2020s, one tap, optional). The choice
// travels as a prefix of the same field as a wish ("[1970s] text"), so the service, the API and the stored data are
// unchanged; the host link carries &w=decade and the host page groups the coming guests under "Friends from every decade".
// A host page without &w=decade shows such a message as it is. The LAB product (default words) must stay exactly as before.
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
const ENTRY = '/product/birthday-80-invitation-1-2026-12-09/personalize-kz3w.html';
const LAB = '/product/lab-party-1-2026-11-24/personalize-l4b7.html';
const ID = '[A-Za-z0-9_-]{22}';
const WISH = 'You taught me to dance the foxtrot in your kitchen in 1974 — happy birthday!';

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
async function buyer(browser, svcUrl, pagesUrl, entry, order, name) {
  const ctx = await phone(browser, svcUrl);
  const bp = await ctx.newPage();
  await bp.goto(pagesUrl + entry + '?new=1');
  await bp.fill('#wb-order', order);
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  await bp.fill('#t', name); await bp.fill('#d', '2027-05-15'); await bp.fill('#tm', '15:00'); await bp.fill('#p', 'The Garden Room, 12 Elm Street, Savannah'); await bp.fill('#r', 'Anna');
  await bp.fill('#c', 'anna@example.com').catch(() => {});
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  return { bp, link: await bp.inputValue('#link'), hostUrl: await bp.getAttribute('#guestlink', 'href') };
}
// one guest on their own phone: taps "I'll be there" / "Can't make it", a decade (or none), writes words, sends
async function guest(browser, svcUrl, link, { name, yes, tag, words, shot }) {
  const ctx = await phone(browser, svcUrl);
  const gp = await ctx.newPage();
  const errors = []; gp.on('pageerror', (e) => errors.push(e.message));
  await gp.goto(link + '&autoplay=1');
  await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  await gp.click(yes ? '.cbtn.yes' : '.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
  await gp.waitForSelector('.wbr-form', { state: 'visible' });
  await gp.fill('.wbr-form input.wbr-input', name);
  if (tag) await gp.click('.wbr-dec[data-tag="' + tag + '"]');
  if (words) await gp.fill('.wbr-wish', words);
  if (shot) await gp.screenshot({ path: path.join(SHOTS, shot) });
  await gp.click('.wbr-send');
  await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
  return { gp, ctx, errors };
}

let browser, svc, pages;
try {
  svc = await startService({ port: 8807, vars: { VERIFIER: 'mock', STAGE: 'e2e-decade' } });
  pages = await startPages(8808, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  section('80th buyer: the host link asks for the decade words');
  const b = await buyer(browser, svc.url, pages.url, ENTRY, '1000000981', 'Eleanor');
  check('the invitation link is signed', new RegExp('#m=[A-Za-z0-9_-]+&s=[A-Za-z0-9_-]+$').test(b.link), b.link);
  check('the host link ends with &w=decade', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '&w=decade$').test(b.hostUrl || ''), b.hostUrl);

  section('80th guest: "How long have you known Eleanor?"');
  {
    const ctx = await phone(browser, svc.url); const gp = await ctx.newPage();
    const errors = []; gp.on('pageerror', (e) => errors.push(e.message));
    await gp.goto(b.link + '&autoplay=1');
    await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
    await gp.click('.cbtn.yes');
    await gp.waitForSelector('.wbr-form', { state: 'visible' });
    const q = await gp.textContent('.wbr-decade .wbr-label');
    check('the question names the guest of honor', q === 'How long have you known Eleanor?', q);
    const chips = await gp.$$eval('.wbr-dec', (bs) => bs.map((x) => { const r = x.getBoundingClientRect(); return { t: x.textContent, h: r.height, l: r.left, r: r.right }; }));
    check('nine choices in order: Family, 1950s … 2020s', chips.map((c) => c.t).join(',') === 'Family,1950s,1960s,1970s,1980s,1990s,2000s,2010s,2020s', chips.map((c) => c.t));
    check('every choice is at least 48 px high', chips.every((c) => c.h >= 48), chips.map((c) => c.h));
    check('the choices wrap inside the 390 px screen (three in a row)', chips.every((c) => c.l >= 0 && c.r <= 390) && new Set(chips.map((c) => Math.round(c.l))).size === 3, chips);
    const after = await gp.evaluate(() => { const c = document.querySelector('.wbr-count'), d = document.querySelector('.wbr-decade'), w = document.querySelector('.wbr-wish'); return !!(c.compareDocumentPosition(d) & 4) && !!(d.compareDocumentPosition(w) & 4); });
    check('it sits after "How many of you?" and before the message', after);
    check('the message placeholder is "A birthday wish or a favorite memory (optional)"', (await gp.getAttribute('.wbr-wish', 'placeholder')) === 'A birthday wish or a favorite memory (optional)');
    check('the guest’s own words are at most 191 characters (prefix + words stay within 200)', (await gp.getAttribute('.wbr-wish', 'maxlength')) === '191');
    await gp.click('.wbr-dec[data-tag="1970s"]');
    check('one tap selects the decade', (await gp.getAttribute('.wbr-dec[data-tag="1970s"]', 'aria-pressed')) === 'true');
    await gp.click('.wbr-dec[data-tag="1960s"]');
    check('only one choice at a time', (await gp.getAttribute('.wbr-dec[data-tag="1970s"]', 'aria-pressed')) === 'false' && (await gp.getAttribute('.wbr-dec[data-tag="1960s"]', 'aria-pressed')) === 'true');
    await gp.click('.wbr-dec[data-tag="1960s"]');
    check('tapping it again takes the choice back', (await gp.$$eval('.wbr-dec[aria-pressed="true"]', (x) => x.length)) === 0);
    await gp.click('.wbr-pick.wbr-no');
    check('the question is hidden for a guest who can’t come', await gp.isHidden('.wbr-decade'));
    await gp.click('.wbr-pick.wbr-yes');
    await gp.fill('.wbr-form input.wbr-input', 'Laura'); await gp.click('.wbr-dec[data-tag="1970s"]'); await gp.fill('.wbr-wish', WISH);
    await gp.screenshot({ path: path.join(SHOTS, 'decade-1-guest-form.png'), fullPage: true });
    await gp.click('.wbr-send');
    await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
    check('the reply is saved on the list', /Laura/.test(await gp.textContent('.wbr-done')));
    await gp.click('.wbr-done .wbr-link');
    check('“Change my reply” brings back the chosen decade and the words without the prefix',
      (await gp.getAttribute('.wbr-dec[data-tag="1970s"]', 'aria-pressed')) === 'true' && (await gp.inputValue('.wbr-wish')) === WISH);
    check('no script errors on the 80th guest page', errors.length === 0, errors);
    const strict = await gp.evaluate(() => ['[1970s] a', '[Family]', '[1970s]x', '[1945s] a', ' [Family] a', '[family] a', '[2020s] [1950s] b'].map((w) => { const x = WBRsvp.splitDecade(w); return x.tag + '|' + x.text; }));
    check('strict parsing: only the exact tokens at the very start count', JSON.stringify(strict) === JSON.stringify(['1970s|a', 'Family|', '|[1970s]x', '|[1945s] a', '| [Family] a', '|[family] a', '2020s|[1950s] b']), strict);
    await ctx.close();
  }
  const g2 = await guest(browser, svc.url, b.link, { name: 'Peter', yes: true, tag: 'Family' });
  const long = 'x'.repeat(191);
  const g3 = await guest(browser, svc.url, b.link, { name: 'Ruth', yes: true, tag: '1950s', words: long });
  const g4 = await guest(browser, svc.url, b.link, { name: 'Tom', yes: true, words: 'See you there!' });
  const g5 = await guest(browser, svc.url, b.link, { name: 'Clara', yes: false, words: 'So sorry to miss it.' });
  for (const g of [g2, g3, g4, g5]) await g.ctx.close();

  const ev = /#e=([^&]+)/.exec(b.hostUrl)[1], key = /&k=([^&]+)/.exec(b.hostUrl)[1];
  const api = await call(svc.url, 'POST', '/api/guests', { event: ev, key });
  const byName = Object.fromEntries((api.body.replies || []).map((r) => [r.name, r.wish]));
  check('the service stores the choice as a prefix of the same field', byName.Laura === '[1970s] ' + WISH, byName.Laura);
  check('a choice without words is stored as the prefix alone', byName.Peter === '[Family]', byName.Peter);
  check('191 characters of words + the prefix are kept whole (200 in all)', byName.Ruth === '[1950s] ' + long, (byName.Ruth || '').length);
  check('no choice = the words only; a guest who can’t come sends no prefix', byName.Tom === 'See you there!' && byName.Clara === 'So sorry to miss it.', [byName.Tom, byName.Clara]);

  section('80th host: "Friends from every decade"');
  const hctx = await phone(browser, svc.url);
  await hctx.addInitScript(() => { window.__copied = null; try { Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copied = t; return Promise.resolve(); } } }); } catch (e) {} });
  const hp = await hctx.newPage();
  const herr = []; hp.on('pageerror', (e) => herr.push(e.message));
  await hp.goto(b.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await hp.waitForSelector('.wbr-totals', { timeout: 10000 });
  check('the heading is "Friends from every decade"', (await hp.textContent('.wbr-mhead')) === 'Friends from every decade');
  const groups = await hp.$$eval('.wbr-group', (gs) => gs.map((g) => ({ h: g.querySelector('.wbr-ghead span').textContent, n: g.querySelector('.wbr-gcount').textContent, names: Array.from(g.querySelectorAll('.wbr-name')).map((x) => x.textContent), lines: Array.from(g.querySelectorAll('.wbr-wishline')).map((x) => x.textContent) })));
  check('groups in order: Family, Since the 1950s, Since the 1970s, More guests, Can’t come', groups.map((g) => g.h).join(' | ') === 'Family | Since the 1950s | Since the 1970s | More guests | Can’t come', groups.map((g) => g.h));
  check('each group has its guests', JSON.stringify(groups.map((g) => g.names)) === JSON.stringify([['Peter'], ['Ruth'], ['Laura'], ['Tom'], ['Clara']]), groups.map((g) => g.names));
  check('the head count of a group is shown', groups[2].n === '1 person', groups[2].n);
  check('the words are shown without the prefix', groups[2].lines[0] === '“' + WISH + '”' && groups[0].lines.length === 0, groups.map((g) => g.lines));
  const ht = await hp.textContent('#wbr-host');
  check('no prefix is visible anywhere on the page', !/\[(Family|19[5-9]0s|20[0-2]0s)\]/.test(ht));
  check('totals as before: 4 coming, 1 can’t come', (await hp.textContent('.wbr-total-yes .wbr-big')) === '4' && /1\s*can’t come/.test(await hp.textContent('.wbr-totals')));
  check('Refresh, Copy the list and Remove are there', (await hp.locator('.wb-btns button').count()) === 2 && (await hp.locator('.wbr-remove').count()) === 5);
  check('the deletion note is there', /names and messages are deleted on/.test(ht), ht.slice(-240));
  await hp.click('.wb-btns .wb-ghost');
  await hp.waitForFunction(() => window.__copied, null, { timeout: 5000 });
  const copied = await hp.evaluate(() => window.__copied);
  check('“Copy the list” gives the grouped list as plain text', /^Friends from every decade\n\nFamily\n• Peter\n\nSince the 1950s\n• Ruth — “x+”\n\nSince the 1970s\n• Laura — “You taught me[^\n]*”\n\nMore guests\n• Tom — “See you there!”\n\nCan’t come\n• Clara — “So sorry to miss it\.”\n\nComing: 4 people \(4 replies\) · Can’t come: 1$/.test(copied), copied);
  await hp.screenshot({ path: path.join(SHOTS, 'decade-2-host.png'), fullPage: true });
  const rmBtn = hp.locator('.wbr-group').nth(3).locator('.wbr-remove');
  await rmBtn.click(); await rmBtn.click();
  await hp.waitForFunction(() => !Array.from(document.querySelectorAll('.wbr-ghead span')).some((s) => s.textContent === 'More guests'), null, { timeout: 10000 });
  check('Remove (two taps) works in a group; an empty group disappears', (await hp.locator('.wbr-name').allTextContents()).join(',') === 'Peter,Ruth,Laura,Clara');
  check('no script errors on the host page', herr.length === 0, herr);

  section('the same list opened WITHOUT &w=decade: messages shown as they are');
  const plain = await (await phone(browser, svc.url)).newPage();
  await plain.goto(b.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url).replace(/&w=decade$/, ''));
  await plain.waitForSelector('.wbr-totals', { timeout: 10000 });
  check('no groups, the prefix stays visible in the reply row', (await plain.locator('.wbr-group').count()) === 0 && (await plain.locator('.wbr-wishline').allTextContents()).some((t) => t.startsWith('“[1970s] ')));

  section('LAB (default words) unchanged');
  const lb = await buyer(browser, svc.url, pages.url, LAB, '1000001981', 'Thomas');
  check('the LAB host link has no &w', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '$').test(lb.hostUrl || ''), lb.hostUrl);
  const lctx = await phone(browser, svc.url); const lg = await lctx.newPage();
  await lg.goto(lb.link + '&autoplay=1');
  await lg.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  await lg.click('.cbtn.yes');
  await lg.waitForSelector('.wbr-form', { state: 'visible' });
  check('the LAB form has no decade question and the wish still takes 200 characters', (await lg.locator('.wbr-decade').count()) === 0 && (await lg.getAttribute('.wbr-wish', 'maxlength')) === '200');
  const lp = await (await phone(browser, svc.url)).newPage();
  await lp.goto(lb.hostUrl.replace(/^https?:\/\/[^/]+/, pages.url));
  await lp.waitForSelector('.wbr-totals', { timeout: 10000 });
  check('the LAB host page has no groups and says "names and wishes"', (await lp.locator('.wbr-group').count()) === 0 && /names and wishes are deleted on/.test(await lp.textContent('#wbr-host')));
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
