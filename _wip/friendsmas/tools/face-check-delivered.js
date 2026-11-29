// the three faces with sample / long / short details (480x672 face view), side by side — to check the new line and the fit
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const { execFileSync } = require('child_process');
(async () => {
  const out = process.argv[2]; const base = 'http://127.0.0.1:8771/';
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD';
  const ctx = await b.newContext({ viewport: { width: 480, height: 672 }, deviceScaleFactor: 1 });
  let css = ''; for (const st of ['normal', 'italic']) css += `@font-face{font-family:'Fraunces';font-style:${st};font-weight:100 900;font-display:block;src:url(${base}video/fonts/fraunces-latin-full-${st}.woff2) format('woff2');unicode-range:${LAT}}\n`;
  await ctx.route(/fonts\.googleapis\.com/, r => r.fulfill({ status: 200, contentType: 'text/css', body: css })); await ctx.route(/fonts\.gstatic\.com/, r => r.abort());
  const res = [];
  for (const which of ['sample', 'nogift', 'long', 'short']) for (const v of ['a', 'b', 'c']) {
    const m = execFileSync('python3', [__dirname + '/delivered-sample-data.py', which, v], { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim();
    const p = await ctx.newPage();
    await p.goto(base + 'product/friendsmas-invitation-1-2026-11-29/index.html#view=face&m=' + m, { waitUntil: 'load' });
    await p.waitForSelector('.iface .iin'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
    const st = await p.evaluate(() => { const t = document.querySelector('.itxt'), i = document.querySelector('.iin'); return { fs: t.style.fontSize, fits: i.scrollHeight <= t.clientHeight + 1, gift: (document.querySelector('.iin .gift') || {}).textContent || '' }; });
    res.push(which + '-' + v + ' ' + JSON.stringify(st));
    await p.screenshot({ path: `${out}/face-${which}-${v}.png` }); await p.close();
  }
  console.log(res.join('\n')); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
