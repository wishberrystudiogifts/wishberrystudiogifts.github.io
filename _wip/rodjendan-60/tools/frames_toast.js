// 60th "Zdravica": frames of the guest page at exact times (Web Animations paused and set), for checks.
// usage: node frames_toast.js OUTDIR [port|land] [t1,t2,... arrival s] [t1,... opening s]
const { chromium } = require('playwright');
const OUT = process.argv[2], MODE = process.argv[3] || 'port';
const TA = (process.argv[4] || '0.5,1.0,1.5,2.0,2.2,2.6,3.0').split(',').map(Number);
const TO = (process.argv[5] || '0.3,0.8,1.5,2.3,2.9,3.2,3.6,4.5,5.2').split(',').map(Number);
const BASE = 'http://127.0.0.1:8790/product/birthday-60-invitation-1-2026-12-02/';
const DATA = { k: 'Please join us for a dinner celebrating', t: 'Margaret', y: '1967', d: '2027-03-14', tm: '19:00', p: 'The Oak Room, 12 Harbor Street, Boston',
  sc: '7:00 Cocktails · 7:30 Dinner · 9:00 Toasts', dc: 'Black tie optional', h: 'Anna & David', r: 'Anna', rd: '2027-03-01', c: '+1 555 014 2233' };
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--autoplay-policy=no-user-gesture-required'] });
  const vp = MODE === 'port' ? { width: 390, height: 780 } : { width: 1280, height: 860 };
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  await p.goto(BASE + 'index.html');
  await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(BASE + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 15000 });
  // only the animations of the current phase are set (the arrival's are finished and left alone after the tap)
  async function at(t) { await p.evaluate(t => { document.getAnimations().forEach(a => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }); }, t); await p.waitForTimeout(120); }
  for (const t of TA) { await at(t); await p.screenshot({ path: `${OUT}/${MODE}-a-${t.toFixed(2)}.jpg`, quality: 82 }); }
  await p.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} a._old = true; }); });
  await p.evaluate(() => { const s = document.getElementById('stage'); s.classList.add('landed'); });
  await p.waitForTimeout(3200);   // the page's own timer marks it landed at 3.0 s
  await p.click('#stage');
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  for (const t of TO) { await at(t); await p.screenshot({ path: `${OUT}/${MODE}-o-${t.toFixed(2)}.jpg`, quality: 82 }); }
  await p.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }); });
  await p.waitForTimeout(5600);
  await p.screenshot({ path: `${OUT}/${MODE}-done.jpg`, quality: 85 });
  const fit = await p.evaluate(() => { const b = document.querySelector('#stage .itxt'); const i = b.querySelector('.iin'); return { font: b.style.fontSize, need: i.scrollHeight, have: b.clientHeight }; });
  console.log(JSON.stringify({ errs, fit }));
  await b.close();
})();
