// Galentine's "Love Is in the Air" (22 Dec 2026): the GUEST'S phone at the end of the opening, for the cover picture - the
// card with the sample party, the when / where block and the reply buttons; the buyer-optional "made by" link is off (mb '0':
// a shop link on the guest's phone reads as an advert on the first picture - 20 Dec). 390 x 844 css at x3 = 1170 x 2532.
// The reply buttons need a guest-list id in the invitation: a made-up one is enough here (nothing is sent until a tap).
// Needs serve_gal.sh running (PORT, default 8781).   usage: NODE_PATH=/opt/npm-tools/node_modules node phone_shot_gal.js OUT.png [sealed]
const { chromium } = require('playwright');
const OUT = process.argv[2], SEALED = process.argv[3] === 'sealed';
const PR = 'http://127.0.0.1:' + (process.env.PORT || 8781) + '/product/galentines-invitation-1-2026-12-21/';
const DATA = { t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
  dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', h: 'Emma & Chloe', q: 'b', mb: '0', ev: 'AAAAAAAAAAAAAAAAAAAAAA' };
const FONTS = ["400 30px 'Shrikhand'", "400 30px 'Oooh Baby'", "600 16px 'Figtree'", "700 16px 'Figtree'"];
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: +(process.env.DSF || 3), isMobile: true, hasTouch: true });
  await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('landed'), null, { timeout: 20000 });
  const ok = await p.evaluate(F => F.every(f => document.fonts.check(f)), FONTS);
  if (!ok) { console.error('fonts are not loaded - no picture'); process.exit(1); }
  if (!SEALED) { await p.click('#stage'); await p.waitForSelector('#controls.show', { timeout: 15000 }); await p.waitForTimeout(1500); }
  else await p.waitForTimeout(700);
  await p.screenshot({ path: OUT });
  console.log('ok ' + OUT); await b.close();
})();
