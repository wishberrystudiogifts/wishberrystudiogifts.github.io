// node render-writein-delivered.js <v> <img> <out.png>   -> 1500x2100 write-in face with the heading "Friendsmas"
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [v, img, out] = process.argv.slice(2);
  const html = fs.readFileSync(path.join(__dirname, 'writein-template-delivered.html'), 'utf8').replace('__V__', v).replace('__IMG__', 'file://' + path.resolve(img)).split('__F__').join('file://' + path.resolve(__dirname, '../fonts/web') + '/');
  const tmp = path.join(__dirname, '.writein-' + v + '.html'); fs.writeFileSync(tmp, html);
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 480, height: 672 }, deviceScaleFactor: 3.125 });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
  const fit = await p.evaluate(() => { const t = document.querySelector('.txt'), i = document.querySelector('.iin'); const ff = getComputedStyle(document.querySelector('.title')).fontFamily; return { inner: i.scrollHeight, box: t.clientHeight, title: document.fonts.check('40px ' + ff.split(',')[0]) }; });
  if (fit.inner > fit.box || !fit.title) throw new Error('does not fit or font missing: ' + JSON.stringify(fit));
  await p.locator('.card').screenshot({ path: out });
  console.log(out, JSON.stringify(fit));
  await b.close(); fs.unlinkSync(tmp);
})().catch(e => { console.error(e); process.exit(1); });
