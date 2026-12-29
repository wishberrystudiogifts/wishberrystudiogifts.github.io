// What the guest SEES when the reply form opens (29 Dec 2026), on the seven invitations whose form opens in a box over the card.
//   node service/test/rsvp-visible.test.mjs
//   ONLY=birthday-80 node service/test/rsvp-visible.test.mjs           one product
//   SHOTS_DIR=/some/folder SHOTS_TAG=after node service/test/rsvp-visible.test.mjs     pictures <product>-<WxH>-<tag>.png
// Measured 28 Dec 2026: on five of them the top of the form was above the screen, on all seven "Send my reply" could not be seen,
// and "Close" threw the typed name away. The other tests did not notice: they fill and click by selector, and Playwright scrolls to
// whatever it needs. So here the page is opened as a guest opens it and measured right after the real tap: NOTHING is scrolled,
// resized or typed before the first measurement.
// Then: "Close" keeps what was typed · the buttons and the card come back · an error is seen · the thank-you screen starts at its
// first line · a screen shortened as by an on-screen keyboard (a simulation, not a real phone) · a wide desktop window.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch (e) { console.log('Playwright is not installed here.'); process.exit(2); }
const REPO = path.join(SERVICE_DIR, '..');
const SHOTS = process.env.SHOTS_DIR || path.join(SERVICE_DIR, 'test', 'shots');
const TAG = process.env.SHOTS_TAG || 'now';
fs.mkdirSync(SHOTS, { recursive: true });

const P = [
  { id: 'birthday-40', key: 'birthday-40-1', entry: 'birthday-40-invitation-1-2026-12-11/personalize-x4rv.html', t: 'Michael' },
  { id: 'birthday-50', key: 'birthday-50-1', entry: 'birthday-50-invitation-1-2026-12-03/personalize-f5zq.html', t: 'Jennifer' },
  { id: 'birthday-60', key: 'birthday-60-1', entry: 'birthday-60-invitation-1-2026-12-02/personalize-r6xk.html', t: 'Margaret' },
  { id: 'birthday-70', key: 'birthday-70-1', entry: 'birthday-70-invitation-1-2026-12-06/personalize-qobu.html', t: 'Thomas' },
  { id: 'birthday-80', key: 'birthday-80-1', entry: 'birthday-80-invitation-1-2026-12-09/personalize-kz3w.html', t: 'Eleanor' },
  { id: 'surprise-40', key: 'surprise-40-1', entry: 'surprise-40-invitation-1-2026-12-20/personalize-s4hq.html', t: 'Sarah Jones' },
  { id: 'galentines', key: 'galentines-1', entry: 'galentines-invitation-1-2026-12-21/personalize-g7lv.html', t: 'Brunch' },
].map((p, i) => ({ ...p, order: String(2000000101 + i) })).filter((p) => !process.env.ONLY || p.id.includes(process.env.ONLY));
const PHONES = [[390, 664], [360, 640]];   // 390 x 664 = an iPhone with the browser's bars showing
const KEYBOARD = { 664: 364, 640: 360 };
const NO = '.crows .cbtn:not(.yes):not(.again):not(.shop):not(.ghost)', CLOSE = '.choice > .cbtn.ghost';

async function startPages(port, keysFrom) {
  const child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + port, '--root=' + REPO, '--keys=' + keysFrom], { stdio: ['ignore', 'pipe', 'pipe'] });
  for (let i = 0; i < 40; i++) { try { await fetch('http://127.0.0.1:' + port + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  return { url: 'http://127.0.0.1:' + port, stop: () => child.kill('SIGTERM') };
}
async function context(browser, svc, w, h, desktop) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: !desktop, hasTouch: !desktop });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc);
  return ctx;
}
async function invitation(browser, p) {   // the buyer makes one invitation; both phones open the same link
  const ctx = await context(browser, svc.url, 390, 844), bp = await ctx.newPage();
  await bp.goto(pages.url + '/product/' + p.entry + '?new=1');
  await bp.fill('#wb-order', p.order);
  await bp.click('#wb-gate button[type=submit]');
  await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
  for (const [k, v] of Object.entries({ t: p.t, d: '2027-05-22', tm: '18:30', p: 'The Garden Room, 12 King Street, Austin', r: 'Emma' })) await bp.fill('#' + k, v);
  await bp.click('#send');
  await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
  const link = await bp.inputValue('#link');
  await ctx.close();
  return link;
}
/** Where things are on the screen now, and what a finger would really touch at their centres. Reads only, moves nothing. */
const look = (gp) => gp.evaluate(() => {
  const vh = window.innerHeight, vw = window.innerWidth;
  const at = (e) => {
    if (!e) return null;
    const b = e.getBoundingClientRect(), hit = b.height ? document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2) : null;
    return { top: Math.round(b.top), bottom: Math.round(b.bottom), seen: b.height > 0 && b.top >= 0 && b.left >= 0 && b.bottom <= vh && b.right <= vw && !!hit && (hit === e || e.contains(hit)) };
  };
  const q = (s) => at(document.querySelector(s));
  // a field that shows between "Send my reply" and the bottom edge of the box (it slid under the button); the privacy line belongs there
  const under = [], sb = document.querySelector('.wbr-send'), bx = document.querySelector('.rsvpform');
  if (sb && bx && sb.offsetParent) {
    const s = sb.getBoundingClientRect(), b = bx.getBoundingClientRect();
    for (let y = s.bottom + 1; y < b.bottom - 1; y += 2) for (const f of [0.1, 0.3, 0.5, 0.7, 0.9]) {
      const h = document.elementFromPoint(s.left + s.width * f, y);
      if (h && h.closest('.wbr-form') && !h.closest('.wbr-send, .wbr-err, .wbr-privacy') && !h.matches('.wbr-form')) under.push(h.className);
    }
  }
  const bg = (e) => e && getComputedStyle(e).backgroundColor;   // the strip behind the button must be the box's own, solid colour
  const solid = !!sb && bg(sb) === bg(bx) && /^rgb\(/.test(bg(bx));
  return { vh, solid, under: [...new Set(under)], title: q('.wbr-form .wbr-title'), label: q('label[for^="wbr-name-"]'), name: q('.wbr-form input.wbr-input'), send: q('.wbr-send'), wish: q('.wbr-wish'),
    err: q('.wbr-err'), close: q('.choice > .cbtn.ghost'), done: q('.wbr-done .wbr-title'), yes: q('.crows .cbtn.yes'), box: q('.rsvpform'), scroll: (document.querySelector('.rsvpform') || {}).scrollTop };
});
const card = (gp) => gp.evaluate(() => { const b = document.querySelector('.iface').getBoundingClientRect(); return [b.left, b.top, b.width, b.height].map(Math.round).join(' '); });
const typed = (gp) => gp.evaluate(() => { const q = (s) => document.querySelector(s); return { name: q('.wbr-form input.wbr-input').value, yes: q('.wbr-yes').getAttribute('aria-pressed'), no: q('.wbr-no').getAttribute('aria-pressed'), n: q('.wbr-num').textContent, wish: q('.wbr-wish').value }; });
async function open(gp, sel) { await gp.click(sel || '.crows .cbtn.yes'); await gp.waitForSelector('.wbr-form', { state: 'visible' }); }
async function guest(browser, link, w, h, desktop) {
  const ctx = await context(browser, svc.url, w, h, desktop), gp = await ctx.newPage();
  gp.errors = []; gp.on('pageerror', (e) => gp.errors.push(e.message));
  await gp.goto(link + '&autoplay=1');
  await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
  await gp.waitForFunction(() => getComputedStyle(document.getElementById('controls')).opacity === '1', null, { timeout: 25000 });
  return gp;
}
const shot = (gp, p, size, tail) => gp.screenshot({ path: path.join(SHOTS, p.id + '-' + size + '-' + TAG + (tail || '') + '.png') });
const row = (p, size, m) => rows.push('| ' + [p.id, size, m.title.top, m.name.top + ' / ' + m.name.bottom, m.send.top + ' / ' + m.send.bottom, m.vh, m.title.seen && m.label.seen && m.name.seen && m.send.seen ? 'yes' : 'no'].join(' | ') + ' |');

const rows = [];
let browser, svc, pages;
try {
  svc = await startService({ port: 8861, vars: { VERIFIER: 'mock', STAGE: 'e2e-visible', CONFIG_OVERRIDES: { mock: { orders: Object.fromEntries(P.map((p) => [p.order, { status: 'paid', products: [p.key] }])) } } } });
  pages = await startPages(8862, svc.url);
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  for (const p of P) {
    const link = await invitation(browser, p);
    for (const [w, h] of PHONES) {
      const size = w + 'x' + h;
      section(p.id + ', ' + size);
      const gp = await guest(browser, link, w, h);
      const card0 = await card(gp);
      await open(gp);
      const m = await look(gp);   // right after the tap - nothing above this line scrolls, resizes or types
      await shot(gp, p, size);
      row(p, size, m);
      check('the title is on the screen', m.title.seen, m.title);
      check('"Your name" and its whole field are on the screen', m.label.seen && m.name.seen, { label: m.label, name: m.name });
      check('the whole "Send my reply" is on the screen', m.send.seen, { ...m.send, vh: m.vh });
      check('no field shows behind or under "Send" (solid, in the box’s own colour)', m.solid && m.under.length === 0, { solid: m.solid, under: m.under });
      check('"Close" is on the screen, and nothing was scrolled', m.close.seen && m.scroll === 0, { close: m.close, scroll: m.scroll });

      await gp.click('.wbr-send');
      const e = await look(gp);
      check('"Send" without a name: the guest sees what is missing', e.err.seen && e.name.seen && e.send.seen, { err: e.err, name: e.name });

      await gp.fill('.wbr-form input.wbr-input', 'Laura Bennett');
      await gp.click('.wbr-step[aria-label="One more"]'); await gp.click('.wbr-step[aria-label="One more"]');
      await gp.fill('.wbr-wish', 'See you soon');
      const decade = p.id === 'birthday-80' ? '.wbr-dec[data-tag="1970s"]' : '';
      const f = await look(gp);
      check('the field for words can be reached and is not under "Send"', f.wish.seen && f.wish.bottom <= f.send.top, { wish: f.wish, send: f.send });
      if (decade) await gp.click(decade);
      await gp.click(CLOSE);
      const c = await look(gp);
      check('"Close" closes the form and the buttons are back', !c.box && c.yes.seen, c);
      check('...and the card stands where it stood', (await card(gp)) === card0, [card0, await card(gp)]);
      await open(gp);
      let v = await typed(gp);
      check('reopened: name, answer, count and words are kept', JSON.stringify(v) === JSON.stringify({ name: 'Laura Bennett', yes: 'true', no: 'false', n: '3', wish: 'See you soon' }), v);
      if (decade) check('...and so is the decade', (await gp.getAttribute(decade, 'aria-pressed')) === 'true');
      const again = await look(gp);
      check('reopened: title, name and "Send" are on the screen', again.title.seen && again.name.seen && again.send.seen, again);
      await gp.click('.wbr-no'); await gp.click(CLOSE); await open(gp, NO);
      v = await typed(gp);
      check('changed to "Can’t make it", closed and reopened: kept too', v.no === 'true' && v.yes === 'false' && v.name === 'Laura Bennett' && v.wish === 'See you soon', v);
      await gp.click(CLOSE); await open(gp);

      // the keyboard, simulated: the same width, a window 280-300 px shorter, the name field focused
      await gp.focus('.wbr-form input.wbr-input');
      await gp.setViewportSize({ width: w, height: KEYBOARD[h] });
      await gp.waitForTimeout(200);
      const k = await look(gp);
      await shot(gp, p, size, '-keyboard');
      console.log('  keyboard ' + p.id + ' ' + size + ' -> ' + KEYBOARD[h] + ': title ' + k.title.top + ', name ' + k.name.top + '/' + k.name.bottom + (k.name.seen ? ' seen' : ' NOT seen') + ', Send ' + k.send.top + '/' + k.send.bottom + (k.send.seen ? ' seen' : ' NOT seen') + ', box scrolled ' + k.scroll);
      check('window of ' + KEYBOARD[h] + ' px (as with a keyboard): the name field and "Send" are on the screen, nothing shows under "Send"', k.name.seen && k.send.seen && k.under.length === 0, k);
      await gp.setViewportSize({ width: w, height: h });
      await gp.waitForTimeout(200);

      await gp.fill('.wbr-form input.wbr-input', 'Laura Bennett');
      await gp.click('.wbr-send');
      await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
      const d = await look(gp);
      check('after "Send": the guest’s own answer is on the screen, from its first line', d.done.seen && d.scroll === 0, { done: d.done, scroll: d.scroll });
      await gp.click(CLOSE);
      check('closed after the reply: the buttons are back, the card where it stood', (await look(gp)).yes.seen && (await card(gp)) === card0, [card0, await card(gp)]);
      check('no script errors', gp.errors.length === 0, gp.errors);
      await gp.context().close();
    }
    section(p.id + ', a wide window (1440 x 810)');
    const wp = await guest(browser, link, 1440, 810, true);
    await open(wp);
    const m = await look(wp);
    await shot(wp, p, '1440x810', '-wide');
    row(p, '1440x810', m);
    check('title, name and "Send" are on the screen, and so are the other buttons', m.title.seen && m.label.seen && m.name.seen && m.send.seen && m.yes.seen, m);
    await wp.context().close();
  }
} catch (e) {
  check('the test ran to the end', false, String(e && e.stack || e));
} finally {
  if (browser) await browser.close();
  if (pages) pages.stop();
  if (svc) await svc.stop();
}
console.log('\n| product | window | title top | name top / bottom | Send top / bottom | window height | all three seen |\n|---|---|---|---|---|---|---|\n' + rows.join('\n'));
process.exit(summary() ? 0 : 1);
