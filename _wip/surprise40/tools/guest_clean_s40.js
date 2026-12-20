// Surprise 40th (20 Dec 2026): the guest's finished screen WITHOUT the buyer-optional "made by" note (codec mb '0') - for the cover,
// where a shop link on the guest's phone would read as an advert. Same page, data and timing as guest-done.png of listing_shots_s40.js.
// usage: NODE_PATH=/opt/npm-tools/node_modules node guest_clean_s40.js OUTDIR   (needs serve_s40_l.sh, port 8773)
const { chromium } = require('playwright'); const path = require('path');
const OUT = path.resolve(process.argv[2]);
const DIRECT = 'http://127.0.0.1:' + (process.env.PORT || 8773) + '/product/surprise-40-invitation-1-2026-12-20/';
const DATA = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: 'Sarah', d: '2027-02-13', tm: '18:30', tw: '19:00',
  p: 'The Blue Room, 12 King St, Austin', n: 'Don\u2019t tell Sarah!', h: 'Emma', r: 'Emma', rd: '2027-02-05', mb: '0', ev: 'Smpl40sBcDeFgHiJkLmNo1' };
const VP = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctx = await b.newContext(VP); await ctx.route(/fonts\.(googleapis|gstatic)\.com|accounts\.google/, (r) => r.abort());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(DIRECT + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate((d) => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(DIRECT + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
  await p.waitForTimeout(3600); await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} }));
  await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/guest-done-clean.png' });
  console.log('errs', JSON.stringify(errs), await p.evaluate(() => document.body.innerText.includes('invitation like this')));
  await b.close();
})();
