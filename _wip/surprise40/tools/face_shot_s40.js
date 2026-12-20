// Surprise 40th (20 Dec 2026, from face_shot_40.js): the composed face with words EXACTLY as the page sets them
// (view=face, 480 x 672 css at x3.125 = 1500 x 2100). Needs serve_s40_l.sh running (port 8773).
// usage: NODE_PATH=/opt/npm-tools/node_modules node face_shot_s40.js OUT.jpg [NAME HOST]   (default Sarah / Emma; picture 2: Michael Anna)
const { chromium } = require('playwright');
const [OUT, NAME, HOST] = process.argv.slice(2);
const PR = 'http://127.0.0.1:' + (process.env.PORT || 8773) + '/product/surprise-40-invitation-1-2026-12-20/';
const nm = NAME || 'Sarah', hs = HOST || 'Emma';
const DATA = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: nm, d: '2027-02-13', tm: '18:30', tw: '19:00',
  p: 'The Blue Room, 12 King St, Austin', n: 'Don\u2019t tell ' + nm + '!', h: hs, r: hs, rd: '2027-02-05' };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 480, height: 672 }, deviceScaleFactor: 3.125 });
  await p.route(/fonts\.(googleapis|gstatic)\.com|accounts\.google/, r => r.abort());
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate(d => InviteCodec.encode(d), DATA);
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m + '&view=face');
  await p.waitForSelector('#ivwrap .iface'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(900);
  await p.addStyleTag({ content: 'body.inside-view .iface{box-shadow:none!important}' });
  await p.waitForTimeout(200);
  await p.screenshot({ path: OUT, type: 'jpeg', quality: 93 });
  console.log(await p.evaluate(() => document.querySelector('.iin').style.fontSize));
  await b.close();
})();
