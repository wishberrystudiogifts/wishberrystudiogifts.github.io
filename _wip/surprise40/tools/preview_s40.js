// Surprise 40th (20 Dec 2026): copy of the series' preview_jpg.js (needs serve_s40.sh running).
// Link-preview picture (og:image, 1200 x 630) of a series guest page: the wide layout, the envelope sealed and landed,
// without the "tap" hint - what a guest sees in WhatsApp / iMessage before opening. 
// usage: NODE_PATH=/opt/npm-tools/node_modules node preview_jpg.js <product folder name> OUT.jpg
const { chromium } = require('playwright');
const FOLDER = process.argv[2], OUT = process.argv[3];
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
  await p.goto('http://127.0.0.1:' + (process.env.PORT || 8771) + '/product/' + FOLDER + '/index.html');
  await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'), null, { timeout: 15000 });
  await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }));
  await p.addStyleTag({ content: '.hint{display:none!important}' });
  await p.waitForTimeout(400);
  await p.screenshot({ path: OUT, type: 'jpeg', quality: 86, clip: { x: 0, y: 230, width: 1200, height: 630 } });   // the wide stage is 1200 x 900 at scale 1: a band around the envelope, no side bars
  console.log(JSON.stringify({ errs }));
  await b.close();
})();
