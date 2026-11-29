// the three faces with the sample details at 3x (1440 x 2016) - for the listing images
const { chromium } = require('/opt/npm-tools/node_modules/playwright'); const { execFileSync } = require('child_process');
(async () => { const out = process.argv[2]; const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const ctx = await b.newContext({ viewport: { width: 480, height: 672 }, deviceScaleFactor: 3 });
  for (const which of ['sample', 'short']) for (const v of ['a', 'b', 'c']) { const m = execFileSync('python3', [__dirname + '/delivered-sample-data.py', which, v]).toString().trim(); const p = await ctx.newPage();
    await p.goto('http://127.0.0.1:8771/product/friendsmas-invitation-1-2026-11-29/index.html#view=face&m=' + m, { waitUntil: 'load' }); await p.waitForSelector('.iface .iin'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
    await p.screenshot({ path: `${out}/face-${which}-${v}.png` }); await p.close(); }
  await b.close(); })();
