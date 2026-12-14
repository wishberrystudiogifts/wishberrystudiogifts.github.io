// VIDEO INVITE: exact frames of the rig page at absolute times (same clock stepping as render_series.js), no words.
// usage: node shots_vi.js OUTDIR t1,t2,... [extraCss]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const BASE = 'http://127.0.0.1:8771/product/birthday-40-invitation-1-2026-12-11/';
const D = { k: 'x', s: 'x', t: 'x', d: '2027-05-22', tm: '20:00', p: 'x' };
(async () => {
  const [out, times, extraCss] = process.argv.slice(2); const TS = times.split(',').map(Number); const last = Math.max(...TS);
  require('fs').mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctx = await b.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(BASE + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), D);
  await p.goto('about:blank');
  await p.clock.install({ time: 0 }); await p.clock.pauseAt(1000);
  await p.goto(BASE + 'index.html#m=' + m + '&autoplay=1', { waitUntil: 'load' });
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 20000 });
  await p.addStyleTag({ content: '.hint{display:none!important}#stage{transform:translate(-50%,-50%) scale(1.8)!important}.itxt *{visibility:hidden!important}.crows,.choice,#controls{display:none!important}' + (extraCss || '') });
  await p.evaluate(() => { window.__seen = new Map(); });
  let vt = 0; const N = Math.round(last * 30) + 1;
  for (let i = 0; i < N; i++) {
    const t = Math.round((i * 1000) / 30 * 1000) / 1000;
    if (t > vt) { await p.clock.runFor(t - vt); vt = t; }
    await p.evaluate(t => { for (const a of document.getAnimations()) { if (!window.__seen.has(a)) window.__seen.set(a, t); a.pause(); a.currentTime = Math.max(0, t - window.__seen.get(a)); } }, t);
    const hit = TS.find(x => Math.abs(x * 1000 - t) < 16.7);
    if (hit !== undefined) await p.screenshot({ path: `${out}/f-${hit.toFixed(2)}.jpg`, quality: 90, type: 'jpeg' });
  }
  const rect = await p.evaluate(() => { const r = document.querySelector('#stage .iface').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
  console.log(JSON.stringify({ errs, rect }));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
