// 70th (series tool, from the 50th; data updated 6 Dec, the guest-list shot must open the host link with &w=memory): phone screenshots for the listing pictures (390 x 844 css, x3). Mode 'direct' local copy; the guest-list service is
// answered by Playwright with a sample list (nothing real is sent).  usage: NODE_PATH=/opt/npm-tools/node_modules node listing_shots_70.js OUTDIR (serve_series.sh running)
const { chromium } = require('playwright'); const fs = require('fs');
const OUT = process.argv[2]; const BASE = 'http://127.0.0.1:8771/'; const PR = BASE + 'product/birthday-70-invitation-1-2026-12-06/';
const EV = 'Smpl50aBcDeFgHiJkLmNo1', KEY = 'Kk50aBcDeFgHiJkLmNoPq2';
const DATA = { v: 'a', t: 'Thomas', y: '1957', h: 'Anna, Peter & the grandchildren', d: '2027-04-18', tm: '13:00', p: 'Villa Rosa, 18 Garden Lane, Napa', sc: '1:00 Welcome drinks · 2:00 Lunch is served · 4:00 Cake & toasts', n: 'Your presence is the only gift', r: 'Anna', rd: '2027-04-01', c: '+1 555 014 2233', ev: EV };
const NOW = Date.UTC(2027, 2, 25, 15, 0);
const LIST = { ok: true, partyAt: Date.UTC(2027, 3, 18, 12), deleteAt: Date.UTC(2027, 5, 17, 12), now: NOW, totals: { people: 9, no: 1, replies: 6 },
  replies: [
    { id: 'a1', name: 'Linda & Tom Parker', yes: true, n: 2, wish: 'The summer you taught me to sail on the lake — I still hear you laughing.', at: NOW - 86400e3 * 5 },
    { id: 'a2', name: 'Susan Miller', yes: true, n: 1, wish: '', at: NOW - 86400e3 * 4 },
    { id: 'a3', name: 'The Johnsons', yes: true, n: 3, wish: 'Sunday lunches at your table, and every story that began with \'When I was your age…\'', at: NOW - 86400e3 * 3 },
    { id: 'a4', name: 'Robert Hayes', yes: false, n: 0, wish: 'Our road trip to the coast in 1979, singing all the way.', at: NOW - 86400e3 * 2 },
    { id: 'a5', name: 'Karen Brooks', yes: true, n: 2, wish: 'You fixed my first bike and never told Mom I broke it.', at: NOW - 86400e3 },
    { id: 'a6', name: 'Uncle Jim', yes: true, n: 1, wish: '', at: NOW - 3600e3 * 3 } ] };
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
  await at(4.35); await p.screenshot({ path: OUT + '/guest-paint.png' });
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }));
  await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/guest-done.png' });
  await p.click('.cbtn.yes'); await p.waitForTimeout(500);
  await p.fill('.wbr-form input.wbr-input', 'Linda & Tom Parker'); await p.click('.wbr-step:last-of-type');
  await p.fill('.wbr-form textarea', 'The summer you taught me to sail on the lake — I still hear you laughing.'); await p.waitForTimeout(300);
  await p.screenshot({ path: OUT + '/guest-reply.png' });
  await p.goto(BASE + 'shared/guests.html#e=' + EV + '&k=' + KEY + '&w=memory'); await p.waitForSelector('.wbr-list'); await p.waitForTimeout(400);
  await p.screenshot({ path: OUT + '/host-list.png' });
  // the buyer's page
  await p.goto(PR + 'personalize-qobu.html'); await p.waitForSelector('#t');
  for (const [k, v] of Object.entries(DATA)) if (!['v', 'ev'].includes(k)) await p.fill('#' + k, v);
  await p.waitForTimeout(1200); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({ path: OUT + '/buyer-top.png' });
  await p.evaluate(() => document.getElementById('sc').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-form.png' });
  await p.evaluate(() => document.getElementById('rd').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-replies.png' });
  console.log('ok'); await b.close();
})();
