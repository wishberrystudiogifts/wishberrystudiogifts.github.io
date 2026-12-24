// Galentine's "Love Is in the Air" (21 Dec 2026, from frames_s40.js): frames of the guest page at exact times (Web Animations
// paused and set), and the buyer page, for checks. Needs serve_gal.sh running (PORT, default 8781).
// usage: NODE_PATH=/opt/npm-tools/node_modules node frames_gal.js OUTDIR [port|land|buyer] [t1,t2,... arrival s] [t1,... opening s]
//   port = phone 390 x 844, land = wide 1280 x 860; buyer = the buyer page at 390 wide (top + the whole form, filled with DGAL)
//   PNG frames: <mode>-a-<t>.png (arrival), <mode>-o-<t>.png (after the tap), <mode>-done.png, <mode>-card.png. A frame at or
//   after 5.3 s from the tap waits (real time) until the page has shown its buttons (they come from a timer, not an animation).
const { chromium } = require('playwright');
const OUT = process.argv[2], MODE = process.argv[3] || 'port';
const TA = (process.argv[4] || '1.0,2.9').split(',').map(Number);
const TO = (process.argv[5] || '1.5,3.0,5.6').split(',').map(Number);
const PORT = process.env.PORT || 8781;
const BASE = 'http://127.0.0.1:' + PORT + '/product/galentines-invitation-1-2026-12-21/';
const DGAL = { t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
  dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', h: 'Emma & Chloe', q: 'b' };
const FONTS = ["400 30px 'Shrikhand'", "400 30px 'Oooh Baby'", "600 16px 'Figtree'", "700 16px 'Figtree'"];
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const vp = MODE === 'land' ? { width: 1280, height: 860 } : { width: 390, height: +(process.env.VH || 844) };
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: +(process.env.DSF || 2), isMobile: MODE !== 'land', hasTouch: MODE !== 'land' });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  p.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)/.test(r.url())) errs.push('FAILED ' + r.url()); });
  await p.route('**/favicon.ico', r => r.fulfill({ status: 204, body: '' }));
  await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());   // the buyer page's Fraunces (Google Fonts) is not reachable here
  const fontsOk = () => p.evaluate(F => F.map(f => f + ': ' + document.fonts.check(f)), FONTS);
  if (MODE === 'buyer') {
    await p.goto(BASE + 'personalize-g7lv.html');
    await p.waitForSelector('#send', { state: 'visible', timeout: 15000 });
    for (const k of ['t', 's', 'd', 'tm', 'p', 'dc', 'n', 'r', 'rd', 'h']) await p.fill('#' + k, DGAL[k]);
    await p.selectOption('#q', DGAL.q);
    await p.waitForTimeout(400);
    const pv = p.frameLocator('#pv');
    await pv.locator('.iface .iin').waitFor(); await p.waitForTimeout(1200);
    await p.evaluate(() => window.scrollTo(0, 0));
    await p.screenshot({ path: `${OUT}/buyer-top.png` });
    await p.screenshot({ path: `${OUT}/buyer-form.png`, fullPage: true });
    const pvFonts = await p.frame({ url: /view=face/ }).evaluate(F => F.map(f => f + ': ' + document.fonts.check(f)), FONTS);
    console.log(JSON.stringify({ errs, previewFonts: pvFonts }));
    await b.close(); return;
  }
  await p.goto(BASE + 'index.html');
  await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DGAL);
  await p.goto('about:blank'); await p.goto(BASE + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 15000 });
  const fonts = await fontsOk();
  // only the animations of the current phase are set (the arrival's are finished and left alone after the tap)
  async function at(t) { await p.evaluate(t => { document.getAnimations().forEach(a => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }); }, t); await p.waitForTimeout(120); }
  for (const t of TA) { await at(t); await p.screenshot({ path: `${OUT}/${MODE}-a-${t.toFixed(2)}.png` }); }
  await p.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} a._old = true; }); });
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('landed'), null, { timeout: 8000 });   // the page's own timer (3.0 s)
  await p.click('#stage');
  const tap = Date.now();
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  for (const t of TO) {
    if (t >= 5.3) { const wait = t * 1000 - (Date.now() - tap); if (wait > 0) await p.waitForTimeout(wait); await p.waitForFunction(() => document.getElementById('controls').classList.contains('show')); }
    await at(t); await p.screenshot({ path: `${OUT}/${MODE}-o-${t.toFixed(2)}.png` });
  }
  const fit = await p.evaluate(() => { const b = document.querySelector('#stage .itxt'); const i = b.querySelector('.iin'); return { font: i.style.fontSize, title: (i.querySelector('.title') || {}).style.fontSize, need: i.scrollHeight, have: b.clientHeight }; });
  console.log(JSON.stringify({ mode: MODE, errs, fonts, fit }));
  await b.close();
})();
