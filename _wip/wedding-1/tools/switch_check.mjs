// Checks the website's switch "Save the date / The whole website": preview, saved page as guests see it, and switching back through the edit link.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/switch_check.mjs [OUTDIR]
//   the test copy:  DIR=/product/lab-wedding-1-2026-12-27/ ENTRY=personalize-t3wd.html ORDER=1000002001 KEY=lab-wedding-1 node …/switch_check.mjs
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { createRequire } from 'node:module';
import { startService, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const REPO = path.join(SERVICE_DIR, '..'), DIR = process.env.DIR || '/product/wedding-tuscany-1-2026-12-26/', ENTRY = process.env.ENTRY || 'personalize-w9tk.html', ORDER = process.env.ORDER || '1000000955', KEY = process.env.KEY || 'wedding-site-1', OUT = process.argv[2] || '/tmp/switch'; fs.mkdirSync(OUT, { recursive: true });
const W = {}; new Function('window', fs.readFileSync(path.join(REPO, DIR, 'design.js'), 'utf8'))(W); const sample = W.WBDesign.sample(2); let svc, child, browser; const out = [], bad = [];
const ok = (name, v) => { out.push((v ? 'ok   ' : 'FAIL ') + name); if (!v) bad.push(name); };
try {
  svc = await startService({ port: 8861, vars: { VERIFIER: 'mock', STAGE: 'walk-wed' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8862', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' }); const P = 'http://127.0.0.1:8862';
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  browser = await createRequire(import.meta.url)('playwright').chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  const c = await ctx.newPage(); c.on('pageerror', (e) => bad.push('page error: ' + e.message));
  await c.goto(P + DIR + ENTRY + '?new=1'); await c.waitForSelector('#wb-order'); await c.screenshot({ path: OUT + '/1-gate.png' });
  ok('gate speaks of a website, not of printing', await c.evaluate(() => { const t = document.querySelector('#wb-gate').innerText; return /one link to all your guests/.test(t) && !/print it/.test(t) && !/files are yours/.test(t); }));
  ok('gate button is olive', await c.evaluate(() => getComputedStyle(document.querySelector('#wb-gate .wb-primary')).backgroundColor === 'rgb(76, 84, 54)'));
  await c.fill('#wb-order', ORDER); await c.click('#wb-gate button[type=submit]'); await c.waitForSelector('.wedc-ask'); await c.click('text=No — start our website'); await c.waitForSelector('#wedc-n1');
  await c.evaluate(({ s, k }) => { const x = JSON.parse(JSON.stringify(s.data)); x.days = x.days.map((y, i) => ({ ...y, rows: x.plan.filter((r) => r.d === i) })); delete x.plan; x.off = {}; localStorage.setItem('wedDraft-' + k, JSON.stringify({ v: null, date: s.date, d: x })); }, { s: sample, k: KEY });
  await c.reload(); await c.waitForSelector('.wedc-ask'); await c.click('text=No — start our website'); await c.waitForSelector('.wedc-mode'); await sleep(1800);
  const lvl = () => c.frameLocator('.wedc-phone iframe').locator('body').getAttribute('class');
  ok('starts as the whole website', /wed-level2/.test(await lvl())); await c.screenshot({ path: OUT + '/2-form-website.png' }); await c.evaluate(() => scrollTo(0, (document.querySelector('.wb-status') || {}).offsetHeight || 0)); await sleep(300); await c.screenshot({ path: OUT + '/2b-form-website.png' }); await c.evaluate(() => scrollTo(0, 0));   // 2b: for the listing picture — without the bar about the SETUP page's 30 days, which a shopper reads as the website's life
  await c.click('.wedc-modebtn >> nth=0'); await sleep(2500); ok('preview turns into the save the date', /wed-level1/.test(await lvl())); await c.screenshot({ path: OUT + '/3-form-std.png' });
  await c.click('.wedc-bar .wedc-primary'); await c.waitForSelector('#wedc-guest'); const link = await c.inputValue('#wedc-guest'); const edit = await c.inputValue('#wedc-edit').catch(() => '');
  const g = await ctx.newPage(); await g.goto(link); await g.waitForSelector('.wed-tap'); ok('guests get the save the date', /wed-level1/.test(await g.locator('body').getAttribute('class')));
  await g.click('.wed-open', { force: true }); await g.waitForSelector('.wed-opened'); await sleep(1200); await g.screenshot({ path: OUT + '/4-guest-std.png' });
  ok('no schedule on the save the date', (await g.locator('#wed-days').count()) === 0);
  // the couple switches the whole website on (same page, after saving)
  await c.evaluate(() => scrollTo(0, 0)); const back = c.locator('.wedc-modebtn >> nth=1');
  if (!(await back.count())) { await c.goto(edit || link); await c.waitForSelector('.wedc-mode'); }
  await c.locator('.wedc-modebtn >> nth=1').click(); await sleep(600); await c.click('.wedc-bar .wedc-primary'); await sleep(2500);
  await g.reload(); await g.waitForSelector('.wed-tap, .wed-opened'); ok('same link now shows the whole website', /wed-level2/.test(await g.locator('body').getAttribute('class')));
  if (await g.locator('.wed-open:visible').count()) { await g.click('.wed-open', { force: true }); await g.waitForSelector('.wed-opened'); } await sleep(1200); ok('schedule is there', (await g.locator('#wed-days').count()) === 1); await g.screenshot({ path: OUT + '/5-guest-website.png' });
} catch (e) { bad.push('stopped: ' + String(e.message).slice(0, 300)); } finally { if (browser) await browser.close(); if (child) child.kill('SIGTERM'); if (svc) await svc.stop(); }
console.log(out.join('\n')); console.log(bad.length ? 'PROBLEMS:\n' + bad.join('\n') : 'all good'); process.exit(bad.length ? 1 : 0);
