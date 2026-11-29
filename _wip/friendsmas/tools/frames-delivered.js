// Friendsmas "Delivered": single frames of the guest page at given times (ms from the start; the page plays by itself,
// the tap is at 3000 ms) - for checking a change without rendering a video (PRAVILA 0, 4).
// node frames-delivered.js <m> <out prefix> <w> <h> <t1,t2,...> [extraCss]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => {
  const [m, out, w, h, ts, extra] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctx = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(process.env.DSF || 1) });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); }); p.on('console', c => { if (c.type() === 'error') errs.push(c.text()); });
  await p.clock.install({ time: 0 }); await p.clock.pauseAt(1000);
  await p.goto('http://127.0.0.1:8771/product/friendsmas-invitation-1-2026-11-29/index.html#autoplay=1&m=' + m, { waitUntil: 'load' });
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 20000 });
  if (extra) await p.addStyleTag({ content: extra });
  await p.evaluate(() => { window.__seen = new Map(); });
  let vt = 0; const want = ts.split(',').map(Number), last = Math.max(...want);
  for (let t = 0; t <= last; t += 50) {       // every animation is met on its first 100 ms step, as in the video render
    if (t > vt) { await p.clock.runFor(t - vt); vt = t; }
    await p.evaluate(t => { for (const a of document.getAnimations()) { if (!window.__seen.has(a)) window.__seen.set(a, t); a.pause(); a.currentTime = Math.max(0, t - window.__seen.get(a)); } }, t);
    if (want.includes(t)) await p.screenshot({ path: `${out}-${String(t).padStart(5, '0')}.png` });
  }
  console.log('errors:', errs.length ? errs.join(' | ') : 0);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
