// 80th (9 Dec, from the 70th tool; the guest-list shots use the DECADE words: &w=decade, prefixes "[1970s] "): phone screenshots for the listing pictures (390 x 844 css, x3). Mode 'direct' local copy; the guest-list service is
// answered by Playwright with a sample list (nothing real is sent).  usage: NODE_PATH=/opt/npm-tools/node_modules node listing_shots_80.js OUTDIR (serve_series.sh running)
const { chromium } = require('playwright'); const fs = require('fs');
const OUT = process.argv[2]; const BASE = 'http://127.0.0.1:8771/'; const PR = BASE + 'product/birthday-80-invitation-1-2026-12-09/';
const EV = 'Smpl50aBcDeFgHiJkLmNo1', KEY = 'Kk50aBcDeFgHiJkLmNoPq2';
const DATA = { v: 'a', t: process.env.NAME || 'Eleanor', y: '1947', h: 'Anna, Peter & the grandchildren', d: '2027-05-15', tm: '15:00', p: 'The Garden Room, Savannah', sc: 'Afternoon tea · Toasts & stories · Cake', n: 'Please bring a favorite photograph', r: 'Anna', rd: '2027-05-01', c: '+1 555 014 2233', ev: EV };
const NOW = Date.UTC(2027, 3, 24, 15, 0);
const LIST = { ok: true, partyAt: Date.UTC(2027, 4, 15, 12), deleteAt: Date.UTC(2027, 6, 14, 12), now: NOW, totals: { people: 11, no: 1, replies: 8 },
  replies: [
    { id: 'a1', name: 'Margaret & Joe Ellis', yes: true, n: 2, wish: '[1950s] From the school bus in 1953 to your 80th — still my best friend.', at: NOW - 86400e3 * 6 },
    { id: 'a2', name: 'Susan Miller', yes: true, n: 1, wish: '[1970s] You taught me to bake bread in your kitchen. Happy birthday!', at: NOW - 86400e3 * 5 },
    { id: 'a3', name: 'The Johnsons', yes: true, n: 3, wish: '[Family] We will bring the photo albums!', at: NOW - 86400e3 * 4 },
    { id: 'a4', name: 'Robert Hayes', yes: false, n: 0, wish: '[1960s] Sorry to miss it — a big hug from Florida.', at: NOW - 86400e3 * 3 },
    { id: 'a5', name: 'Karen Brooks', yes: true, n: 2, wish: '[1990s] Twenty-five years of Sunday walks. Here is to many more!', at: NOW - 86400e3 * 2 },
    { id: 'a6', name: 'Uncle Jim', yes: true, n: 1, wish: '[Family]', at: NOW - 86400e3 },
    { id: 'a7', name: 'Ruth Carter', yes: true, n: 1, wish: '[1950s] Dancing at the town hall, 1958 — I remember every song.', at: NOW - 3600e3 * 6 },
    { id: 'a8', name: 'Tom (grandson)', yes: true, n: 1, wish: '[Family] Can’t wait, Grandma!', at: NOW - 3600e3 * 2 } ] };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, hasTouch: true, isMobile: true });
  const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': 'POST, OPTIONS' };
  await ctx.route(/\/api\/guests/, r => r.request().method() === 'OPTIONS' ? r.fulfill({ status: 204, headers: CORS }) : r.fulfill({ status: 200, contentType: 'application/json', headers: CORS, body: JSON.stringify(LIST) }));
  const p = await ctx.newPage();
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  async function at(t) { await p.evaluate(t => document.getAnimations().forEach(a => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }), t); await p.waitForTimeout(150); }
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
  await at(2.2); await p.screenshot({ path: OUT + '/guest-stamp.png' });
  await at(3.0); await p.screenshot({ path: OUT + '/guest-sealed.png' });
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} a._old = true; }));
  await p.waitForTimeout(3300); await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  await at(1.5); await p.screenshot({ path: OUT + '/guest-out.png' });
  await at(3.3); await p.screenshot({ path: OUT + '/guest-pages.png' });   // the decades turning (40)
  await at(3.98); await p.screenshot({ path: OUT + '/guest-gold.png' });   // the golden 80 has just landed, before the words
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }));
  await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/guest-done.png' });
  await p.click('.cbtn.yes'); await p.waitForTimeout(500);
  await p.fill('.wbr-form input.wbr-input', 'Susan Miller'); await p.click('.wbr-dec[data-tag="1970s"]');
  await p.fill('.wbr-form textarea', 'You taught me to bake bread in your kitchen. Happy birthday!'); await p.waitForTimeout(300);
  await p.evaluate(() => document.querySelector('.wbr-decade').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300);
  await p.screenshot({ path: OUT + '/guest-reply.png' });
  await p.goto(BASE + 'shared/guests.html#e=' + EV + '&k=' + KEY + '&w=decade'); await p.waitForSelector('.wbr-group'); await p.waitForTimeout(400);
  await p.screenshot({ path: OUT + '/host-list.png' });
  await p.evaluate(() => document.querySelector('.wbr-mhead').scrollIntoView({ block: 'start' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/host-groups.png' });
  // the buyer's page
  await p.goto(PR + 'personalize-kz3w.html'); await p.waitForSelector('#t');
  for (const [k, v] of Object.entries(DATA)) if (!['v', 'ev'].includes(k)) await p.fill('#' + k, v);
  await p.waitForTimeout(1200); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({ path: OUT + '/buyer-top.png' });
  await p.evaluate(() => document.getElementById('sc').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-form.png' });
  await p.evaluate(() => document.getElementById('rd').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-replies.png' });
  console.log('ok'); await b.close();
})();
