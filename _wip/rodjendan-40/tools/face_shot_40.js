// 40th (11 Dec): the composed face with words EXACTLY as the page sets them (view=face, 480 x 672 css at x3.125 = 1500 x 2100).
// usage: NODE_PATH=/opt/npm-tools/node_modules node face_shot_40.js OUT.jpg [NAME]   (serve_series.sh running)
const { chromium } = require('playwright');
const [OUT, NAME] = process.argv.slice(2);
const PR = 'http://127.0.0.1:8771/product/birthday-40-invitation-1-2026-12-11/';
const DATA = { k: 'Please join us to celebrate', s: 'The Greatest Hits of', t: NAME || 'Michael', y: '1987', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago',
  sc: '8:00 Cocktails · 9:00 Dinner · 10:00 Dancing', n: 'Bring your dancing shoes', h: 'Sarah & friends', r: 'Sarah', rd: '2027-05-08', c: '+1 555 014 2233' };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 480, height: 672 }, deviceScaleFactor: 3.125 });
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m + '&view=face');
  await p.waitForSelector('#ivwrap .iface'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(900);
  await p.addStyleTag({ content: 'body.inside-view .iface{box-shadow:none!important}' });
  await p.screenshot({ path: OUT, type: 'jpeg', quality: 93 });
  console.log(await p.evaluate(() => document.querySelector('.iin').style.fontSize));
  await b.close();
})();
