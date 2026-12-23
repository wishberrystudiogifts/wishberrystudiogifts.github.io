// Galentine's "Love Is in the Air" (21 Dec 2026, from face_shot_s40.js): the composed face with words EXACTLY as the page sets
// them (view=face, 480 x 672 css at x3.125 = 1500 x 2100). Needs serve_gal.sh running (PORT, default 8781).
// usage: NODE_PATH=/opt/npm-tools/node_modules node face_shot_gal.js OUT.(png|jpg) [KIND HOST]   (default Brunch / Emma & Chloe)
const { chromium } = require('playwright');
const [OUT, KIND, HOST] = process.argv.slice(2);
const PR = 'http://127.0.0.1:' + (process.env.PORT || 8781) + '/product/galentines-invitation-1-2026-12-21/';
const DATA = { t: KIND || 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
  dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', h: HOST || 'Emma & Chloe', q: 'b' };
// 23 Dec: FACE='{"t":"...","dc":""}' (env, JSON) overrides any of the details (picture 6: three different parties)
if (process.env.FACE) Object.assign(DATA, JSON.parse(process.env.FACE));
const FONTS = ["400 30px 'Shrikhand'", "400 30px 'Oooh Baby'", "600 16px 'Figtree'", "700 16px 'Figtree'"];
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
  await p.screenshot(/\.png$/.test(OUT) ? { path: OUT } : { path: OUT, type: 'jpeg', quality: 93 });
  console.log(JSON.stringify({ size: await p.evaluate(() => document.querySelector('.iin').style.fontSize),
    title: await p.evaluate(() => document.querySelector('.title').style.fontSize),
    fonts: await p.evaluate(F => F.map(f => f + ': ' + document.fonts.check(f)), FONTS) }));
  await b.close();
})();
