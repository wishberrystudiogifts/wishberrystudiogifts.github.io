// Surprise 40th (20 Dec 2026, from the series' frames_series.js): frames of the guest page at exact times (Web Animations paused
// and set), for checks. Needs serve_s40.sh running. NAME=... replaces the sample name (e.g. NAME='Christopher’s 40th').
// usage: NODE_PATH=/opt/npm-tools/node_modules node frames_s40.js FOLDER OUTDIR [port|land] [t1,t2,... arrival s] [t1,... opening s]
//   FOLDER = surprise-40-invitation-1-2026-12-20 (the DS40 sample words) or a birthday-series folder
const { chromium } = require('playwright');
const FOLDER = process.argv[2], OUT = process.argv[3], MODE = process.argv[4] || 'port';
const TA = (process.argv[5] || '0.5,1.0,1.5,2.0,2.2,2.6,3.0').split(',').map(Number);
const TO = (process.argv[6] || '0.3,0.8,1.5,2.3,2.9,3.2,3.6,4.5,5.2').split(',').map(Number);
const BASE = 'http://127.0.0.1:8771/product/' + FOLDER + '/';   // 80th (9 Dec): the 80th sample words when FOLDER is the 80th
const PNG = process.env.FMT === 'png';   // FMT=png: lossless frames for review
const shot = (path, q) => PNG ? { path: path.replace(/\.jpg$/, '.png') } : { path, quality: q };
const D80 = { k: 'Please join us to celebrate', s: 'Eighty Years of', t: process.env.NAME || 'Eleanor', y: '1947', d: '2027-05-15', tm: '15:00', p: 'The Garden Room, Savannah',
  sc: 'Afternoon tea · Toasts & stories · Cake', n: 'Please bring a favorite photograph', h: 'Anna, Peter & the grandchildren', r: 'Anna', rd: '2027-05-01', c: '+1 555 014 2233' };
const D70 = { k: 'Please join us for a long lunch celebrating', s: 'Seventy Years of', t: process.env.NAME || 'Thomas', y: '1957', d: '2027-04-18', tm: '13:00', p: 'Villa Rosa, 18 Garden Lane, Napa',
  sc: '1:00 Welcome drinks · 2:00 Lunch is served · 4:00 Cake & toasts', n: 'Your presence is the only gift', h: 'Anna, Peter & the grandchildren', r: 'Anna', rd: '2027-04-01', c: '+1 555 014 2233' };
const D40 = { k: 'Please join us to celebrate', s: 'The Greatest Hits of', t: process.env.NAME || 'Michael', y: '1987', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago',
  sc: '8:00 Cocktails · 9:00 Dinner · 10:00 Dancing', n: 'Bring your dancing shoes', h: 'Sarah & friends', r: 'Sarah', rd: '2027-05-08', c: '+1 555 014 2233' };
const DS40 = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: process.env.NAME || 'Sarah', d: '2027-02-13', tm: '18:30', tw: '19:00', p: 'The Blue Room, 12 King St, Austin',
  sc: process.env.SC || '', n: 'Don\u2019t tell ' + (process.env.NAME || 'Sarah').split(' ')[0] + '!', h: 'Emma', r: 'Emma', rd: '2027-02-05', c: '+1 555 014 2233' };
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--autoplay-policy=no-user-gesture-required'] });
  const vp = MODE === 'port' ? { width: 390, height: 780 } : { width: 1280, height: 860 };
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  // the browser's own favicon request (the site has no favicon; the local server answers 404) is not a page error
  await p.route('**/favicon.ico', r => r.fulfill({ status: 204, body: '' }));
  const DATA = /surprise-40/.test(FOLDER) ? DS40 : /birthday-40/.test(FOLDER) ? D40 : /birthday-80/.test(FOLDER) ? D80 : D70;
  await p.goto(BASE + 'index.html');
  await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(BASE + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 15000 });
  // only the animations of the current phase are set (the arrival's are finished and left alone after the tap)
  async function at(t) { await p.evaluate(t => { document.getAnimations().forEach(a => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }); }, t); await p.waitForTimeout(120); }
  for (const t of TA) { await at(t); await p.screenshot(shot(`${OUT}/${MODE}-a-${t.toFixed(2)}.jpg`, 82)); }
  await p.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} a._old = true; }); });
  await p.evaluate(() => { const s = document.getElementById('stage'); s.classList.add('landed'); });
  await p.waitForTimeout(3200);   // the page's own timer marks it landed at 3.0 s
  await p.click('#stage');
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  for (const t of TO) { await at(t); await p.screenshot(shot(`${OUT}/${MODE}-o-${t.toFixed(2)}.jpg`, 82)); }
  await p.evaluate(() => { document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }); });
  await p.waitForTimeout(5600);
  await p.screenshot(shot(`${OUT}/${MODE}-done.jpg`, 85));
  const fit = await p.evaluate(() => { const b = document.querySelector('#stage .itxt'); const i = b.querySelector('.iin'); return { font: i.style.fontSize || b.style.fontSize, need: i.scrollHeight, have: b.clientHeight }; });
  // the face as the guest sees it at the end, at the card's own size (for reading the words)
  const card = await p.$('#stage .card'); if (card) await card.screenshot(shot(`${OUT}/${MODE}-card.jpg`, 90));
  console.log(JSON.stringify({ errs, fit }));
  await b.close();
})();
