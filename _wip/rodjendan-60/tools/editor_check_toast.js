// 60th: the buyer's page in mode 'direct' - fill it in, preview, send (service may be offline here), print view,
// and the face with the longest words (does everything fit?).  usage: node editor_check_toast.js OUTDIR
const { chromium } = require('playwright');
const OUT = process.argv[2]; const BASE = 'http://127.0.0.1:8795/product/birthday-60-invitation-1-2026-12-02/';
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(BASE + 'personalize-r6xk.html');
  await p.waitForSelector('#t');
  const fill = { t: 'Margaret', y: '1967', h: 'Anna & David', d: '2027-03-13', tm: '19:00', p: 'The Oak Room, 12 Harbor Street, Boston', sc: '7:00 Cocktails · 7:30 Dinner · 9:00 Toasts', dc: 'Black tie optional', n: 'Your presence is the only gift we need', r: 'Anna', rd: '2027-03-01', c: '+1 555 014 2233' };
  for (const [k, v] of Object.entries(fill)) await p.fill('#' + k, v);
  await p.waitForTimeout(1500);
  await p.screenshot({ path: OUT + '/editor-top.jpg', quality: 80 });
  await p.screenshot({ path: OUT + '/editor-full.jpg', quality: 70, fullPage: true });
  const pv = p.frameLocator('#pv'); await p.waitForTimeout(800);
  await p.locator('#pv').screenshot({ path: OUT + '/preview.png' });
  await p.click('#send'); await p.waitForTimeout(4000);
  const sent = await p.evaluate(() => ({ link: document.getElementById('link').value, guest: !document.getElementById('guestbox').hidden, err: document.getElementById('linkerr').hidden ? '' : document.getElementById('linkerr').textContent }));
  // the longest words: every field at its limit
  const C = await p.evaluate(() => { const L = InviteCodec.limits; const o = { v: 'a' }; const W = 'Celebrating with Family and Dear Friends '; Object.keys(L).forEach(k => { if (['d', 'rd', 'tm', 'y', 'ev'].includes(k)) return; o[k] = (W.repeat(20)).slice(0, L[k]); }); o.d = '2027-09-25'; o.tm = '18:30'; o.rd = '2027-09-10'; o.y = '1967'; return InviteCodec.encode(o); });
  const q = await b.newPage({ viewport: { width: 480, height: 672 } });
  await q.goto(BASE + 'index.html#view=face&m=' + C); await q.waitForTimeout(1500);
  const fit = await q.evaluate(() => { const bx = document.querySelector('.itxt'), i = bx.querySelector('.iin'), t = document.querySelector('.itop'); return { font: bx.style.fontSize, need: i.scrollHeight, have: bx.clientHeight, topNeed: t.scrollHeight, topHave: t.clientHeight }; });
  await q.screenshot({ path: OUT + '/face-longest.png' });
  const r = await b.newPage({ viewport: { width: 900, height: 1100 } });
  await r.goto(BASE + 'index.html#view=print&size=letter&m=' + C); await r.waitForTimeout(1200);
  await r.screenshot({ path: OUT + '/print-letter.jpg', quality: 70 });
  console.log(JSON.stringify({ errs, sent, fit }));
  await b.close();
})();
