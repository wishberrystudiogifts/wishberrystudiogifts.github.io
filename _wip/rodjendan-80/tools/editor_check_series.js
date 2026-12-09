// Birthday series: the buyer's page in mode 'direct' - fill it in, preview, send (service may be offline here), print view,
// and the face with the longest words (does everything fit?).  usage: NODE_PATH=/opt/npm-tools/node_modules node editor_check_series.js FOLDER ENTRY OUTDIR (serve_series.sh running)
const { chromium } = require('playwright');
const FOLDER = process.argv[2], ENTRY = process.argv[3], OUT = process.argv[4]; const BASE = 'http://127.0.0.1:8771/product/' + FOLDER + '/';
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(BASE + ENTRY);
  await p.waitForSelector('#t');
  const fill = /birthday-80/.test(FOLDER) ? { t: process.env.NAME || 'Eleanor', y: '1947', h: 'Anna, Peter & the grandchildren', d: '2027-05-15', tm: '15:00', p: 'The Garden Room, 12 Elm Street, Savannah', sc: '3:00 Afternoon tea · 4:00 Toasts & stories · 5:00 Cake', dc: 'Sunday best', n: 'Please bring a favorite photograph', r: 'Anna', rd: '2027-05-01', c: '+1 555 014 2233' }
    : { t: 'Thomas', y: '1957', h: 'Anna, Peter & the grandchildren', d: '2027-04-18', tm: '13:00', p: 'Villa Rosa, 18 Garden Lane, Napa', sc: '1:00 Welcome drinks · 2:00 Lunch is served · 4:00 Cake & toasts', dc: 'Garden casual', n: 'Your presence is the only gift', r: 'Anna', rd: '2027-04-01', c: '+1 555 014 2233' };
  for (const [k, v] of Object.entries(fill)) await p.fill('#' + k, v);
  await p.waitForTimeout(1500);
  await p.screenshot({ path: OUT + '/editor-top.jpg', quality: 80 });
  await p.screenshot({ path: OUT + '/editor-full.jpg', quality: 70, fullPage: true });
  const pv = p.frameLocator('#pv'); await p.waitForTimeout(800);
  await p.locator('#pv').screenshot({ path: OUT + '/preview.png' });
  await p.click('#send'); await p.waitForTimeout(4000);
  const sent = await p.evaluate(() => ({ link: document.getElementById('link').value, guest: !document.getElementById('guestbox').hidden, err: document.getElementById('linkerr').hidden ? '' : document.getElementById('linkerr').textContent }));
  // the longest words: every field at its limit
  const C = await p.evaluate(() => { const L = InviteCodec.limits; const o = { v: 'a' }; const W = 'Celebrating with Family and Dear Friends '; Object.keys(L).forEach(k => { if (['d', 'rd', 'tm', 'y', 'ev'].includes(k)) return; o[k] = (W.repeat(20)).slice(0, L[k]); }); o.d = '2027-09-25'; o.tm = '18:30'; o.rd = '2027-09-10'; o.y = '1957'; if (InviteCodec.age === '80') { o.y = '1947'; o.t = 'Grandma Dorothy'; } return InviteCodec.encode(o); });
  const q = await b.newPage({ viewport: { width: 480, height: 672 } });
  await q.goto(BASE + 'index.html#view=face&m=' + C); await q.waitForTimeout(1500);
  const fit = await q.evaluate(() => { const bx = document.querySelector('.itxt'), i = bx.querySelector('.iin'), t = document.querySelector('.itop'); return { font: i.style.fontSize || bx.style.fontSize, need: i.scrollHeight, have: bx.clientHeight, topNeed: t.scrollHeight, topHave: t.clientHeight }; });
  await q.screenshot({ path: OUT + '/face-longest.png' });
  const r = await b.newPage({ viewport: { width: 900, height: 1100 } });
  await r.goto(BASE + 'index.html#view=print&size=letter&m=' + C); await r.waitForTimeout(1200);
  await r.screenshot({ path: OUT + '/print-letter.jpg', quality: 70 });
  console.log(JSON.stringify({ errs, sent, fit }));
  await b.close();
})();
