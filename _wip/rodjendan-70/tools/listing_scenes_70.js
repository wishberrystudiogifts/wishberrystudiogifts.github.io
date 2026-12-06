// 50th (series tool, from the 60th): wide scene shots for the listing pictures (the guest page itself, landscape, 1200 x 900 css x 2.25 = 2700 x 2025).
// usage: NODE_PATH=/opt/npm-tools/node_modules node listing_scenes_50.js OUTDIR (serve_series.sh running)
const { chromium } = require('playwright');
const OUT = process.argv[2]; const PR = 'http://127.0.0.1:8771/product/birthday-50-invitation-1-2026-12-03/';
const DATA = { v: 'a', t: 'Thomas', y: '1957', h: 'Anna, Peter & the grandchildren', d: '2027-04-18', tm: '13:00', p: 'Villa Rosa, 18 Garden Lane, Napa', sc: '1:00 Welcome drinks · 2:00 Lunch is served · 4:00 Cake & toasts', n: 'Your presence is the only gift', r: 'Anna', rd: '2027-04-01', c: '+1 555 014 2233' };
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2.25 });
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
  await p.addStyleTag({ content: '.hint{display:none!important}' });
  async function at(t) { await p.evaluate(t => document.getAnimations().forEach(a => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }), t); await p.waitForTimeout(200); }
  await at(2.05); await p.screenshot({ path: OUT + '/land-stamp.png' });
  await at(3.0); await p.screenshot({ path: OUT + '/land-sealed.png' });
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} a._old = true; }));
  await p.waitForTimeout(3300); await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  await at(0.95); await p.screenshot({ path: OUT + '/land-open.png' });
  await at(3.45); await p.screenshot({ path: OUT + '/land-disco.png' });   // the disco spots over the card, one on the number
  console.log('ok'); await b.close();
})();
