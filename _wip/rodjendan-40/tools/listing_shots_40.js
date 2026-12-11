// 40th (11 Dec, from the 80th tool; the guest-list shots use the SONG words: &w=song): phone screenshots for the listing pictures (390 x 844 css, x3). Mode 'direct' local copy; the guest-list service is
// answered by Playwright with a sample list (nothing real is sent).  usage: NODE_PATH=/opt/npm-tools/node_modules node listing_shots_80.js OUTDIR (serve_series.sh running)
const { chromium } = require('playwright'); const fs = require('fs');
const OUT = process.argv[2]; const BASE = 'http://127.0.0.1:8771/'; const PR = BASE + 'product/birthday-40-invitation-1-2026-12-11/';
const EV = 'Smpl50aBcDeFgHiJkLmNo1', KEY = 'Kk50aBcDeFgHiJkLmNoPq2';
const DATA = { v: 'a', t: process.env.NAME || 'Michael', y: '1987', h: 'Sarah & friends', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago', sc: '8:00 Cocktails · 9:00 Dinner · 10:00 Dancing', n: 'Bring your dancing shoes', r: 'Sarah', rd: '2027-05-08', c: '+1 555 014 2233', ev: EV };
const NOW = Date.UTC(2027, 4, 2, 19, 0);
const LIST = { ok: true, partyAt: Date.UTC(2027, 4, 22, 12), deleteAt: Date.UTC(2027, 6, 21, 12), now: NOW, totals: { people: 14, no: 1, replies: 9 },
  replies: [
    { id: 'a1', name: 'Dave & Lisa', yes: true, n: 2, wish: 'September — Earth, Wind & Fire', at: NOW - 86400e3 * 6 },
    { id: 'a2', name: 'Chris Morgan', yes: true, n: 1, wish: 'Mr. Brightside — The Killers', at: NOW - 86400e3 * 5 },
    { id: 'a3', name: 'The Parkers', yes: true, n: 3, wish: 'Dancing Queen — ABBA', at: NOW - 86400e3 * 4 },
    { id: 'a4', name: 'Nina Lopez', yes: false, n: 0, wish: 'Happy 40th! Play one for me.', at: NOW - 86400e3 * 3 },
    { id: 'a5', name: 'Jake Turner', yes: true, n: 2, wish: 'Hey Ya! — OutKast', at: NOW - 86400e3 * 2 },
    { id: 'a6', name: 'Emma', yes: true, n: 1, wish: '', at: NOW - 86400e3 },
    { id: 'a7', name: 'Marcus Reed', yes: true, n: 2, wish: 'Uptown Funk — Mark Ronson ft. Bruno Mars', at: NOW - 3600e3 * 6 },
    { id: 'a8', name: 'Kelly & Tom', yes: true, n: 2, wish: 'Wannabe — Spice Girls', at: NOW - 3600e3 * 3 },
    { id: 'a9', name: 'Ben', yes: true, n: 1, wish: 'Livin\' on a Prayer — Bon Jovi', at: NOW - 3600e3 * 2 } ] };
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
  await at(3.3); await p.screenshot({ path: OUT + '/guest-spin.png' });   // the record spinning
  await at(4.05); await p.screenshot({ path: OUT + '/guest-stop.png' });   // the record has stopped, the glint over the 40
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }));
  await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/guest-done.png' });
  await p.click('.cbtn.yes'); await p.waitForTimeout(500);
  await p.fill('.wbr-form input.wbr-input', 'Chris Morgan');
  await p.fill('.wbr-form textarea', 'Mr. Brightside — The Killers'); await p.waitForTimeout(300);
  await p.evaluate(() => document.querySelector('.wbr-form textarea').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300);
  await p.screenshot({ path: OUT + '/guest-reply.png' });
  await p.goto(BASE + 'shared/guests.html#e=' + EV + '&k=' + KEY + '&w=song'); await p.waitForSelector('.wbr-mhead'); await p.waitForTimeout(400);
  await p.screenshot({ path: OUT + '/host-list.png' });
  await p.evaluate(() => document.querySelector('.wbr-mhead').scrollIntoView({ block: 'start' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/host-groups.png' });
  // the buyer's page
  await p.goto(PR + 'personalize-x4rv.html'); await p.waitForSelector('#t');
  for (const [k, v] of Object.entries(DATA)) if (!['v', 'ev'].includes(k)) await p.fill('#' + k, v);
  await p.waitForTimeout(1200); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({ path: OUT + '/buyer-top.png' });
  await p.evaluate(() => document.getElementById('sc').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-form.png' });
  await p.evaluate(() => document.getElementById('rd').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/buyer-replies.png' });
  console.log('ok'); await b.close();
})();
