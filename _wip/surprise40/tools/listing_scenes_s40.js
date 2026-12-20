// Surprise 40th "Top Secret" (20 Dec 2026, from listing_scenes_40.js): frames of the guest page in the format of the 12-second vertical
// video ("Make it a video" / file 05): 540 x 960 css x2 = 1080 x 1920, the stage scaled as render_s40.js does with FILL=0.9, the
// "tap" hint hidden. Times: the sealed envelope (arrival 3.0 s = video ~3 s), the black bars (opening 4.92 s = video ~7.9 s, just
// before the wipe), the details (end). Plus one wide frame of the details (1200 x 900 css x2.25). Needs serve_s40_l.sh (port 8773).
// usage: NODE_PATH=/opt/npm-tools/node_modules node listing_scenes_s40.js OUTDIR
const { chromium } = require('playwright');
const OUT = process.argv[2]; const PR = 'http://127.0.0.1:' + (process.env.PORT || 8773) + '/product/surprise-40-invitation-1-2026-12-20/';
const DATA = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: 'Sarah', d: '2027-02-13', tm: '18:30', tw: '19:00',
  p: 'The Blue Room, 12 King St, Austin', n: 'Don\u2019t tell Sarah!', h: 'Emma', r: 'Emma', rd: '2027-02-05' };
const EV = 'Smpl40sBcDeFgHiJkLmNo1';   // a sample guest-list id for the direct-mode page: the reply buttons show as on a real link (nothing is sent)
async function run(b, vp, dsf, css, shots) {
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: dsf });
  await p.route(/fonts\.(googleapis|gstatic)\.com|accounts\.google/, (r) => r.abort());
  await p.goto(PR + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
  const m = await p.evaluate((d) => InviteCodec.encode(d), Object.assign({ ev: EV }, DATA));
  await p.goto('about:blank'); await p.goto(PR + 'index.html#m=' + m);
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
  await p.addStyleTag({ content: '.hint{display:none!important}' + css });
  const at = async (t) => { await p.evaluate((t) => document.getAnimations().forEach((a) => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }), t); await p.waitForTimeout(200); };
  if (shots.sealed) { await at(3.0); await p.screenshot({ path: OUT + '/' + shots.sealed }); }
  await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} a._old = true; }));
  await p.waitForTimeout(3300); await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
  if (shots.bars) { await at(4.92); await p.screenshot({ path: OUT + '/' + shots.bars }); }
  await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} }));
  await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/' + shots.done });
  await p.close();
}
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  await run(b, { width: 540, height: 960 }, 2, '#stage{transform:translate(-50%,-50%) scale(0.9)!important}', { sealed: 'v-sealed.png', bars: 'v-bars.png', done: 'v-done.png' });
  await run(b, { width: 1200, height: 900 }, 2.25, '', { done: 'land-done.png' });
  console.log('ok'); await b.close();
})();
