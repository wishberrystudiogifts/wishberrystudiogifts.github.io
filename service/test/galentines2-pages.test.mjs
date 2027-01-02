// Browser test of the SECOND GALENTINE'S (31 Dec 2026): the hostess fills in the form and adds three photos -> one strip is saved -> a guest opens
// her own link, sees her name and the strip, replies -> the hostess changes one photo and a word with the edit link -> the same guest link shows it
// -> without photos there is no strip -> the public sample sends nothing.      node service/test/galentines2-pages.test.mjs [folder for pictures]
import path from 'node:path';
import fs from 'node:fs';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, call, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch (e) { try { pw = require(path.join(process.env.NPM_GLOBAL || '/home/claude/.npm-global/lib/node_modules', 'playwright')); } catch (x) { console.log('Playwright is not installed here.'); process.exit(2); } }
const DIR = '/product/galentines-lipstick-1-2026-12-31/', PORT = 8874, P = 'http://127.0.0.1:' + PORT, ID = '[A-Za-z0-9_-]{22}', OUT = process.argv[2] || '';
let browser, svc, child; const errors = [];
const D1 = new Date(Date.now() + 44 * 864e5).toISOString().slice(0, 10);
async function phone(o = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: o.h || 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, reducedMotion: o.move ? 'no-preference' : 'reduce', permissions: ['clipboard-write'] });
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  const p = await ctx.newPage(); p.on('pageerror', (e) => errors.push(e.message)); p.api = []; p.on('request', (r) => { if (r.url().startsWith(svc.url)) p.api.push(r.method() + ' ' + r.url().slice(svc.url.length)); }); return p;
}
const shot = async (p, n, o = {}) => { if (OUT) await p.screenshot({ path: path.join(OUT, n + '.png'), ...o }); };
const text = (p, s) => p.textContent(s), has = async (p, s) => (await p.locator(s).count()) > 0;
// three test pictures made here: plain colours with a mark in the middle, portrait and landscape
async function photos(p) { return p.evaluate(async () => { const o = []; for (const [w, h, c] of [[1200, 1600, '#b06a50'], [1600, 1200, '#506ab0'], [900, 900, '#60a060']]) { const k = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d'); const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#fff'); g.addColorStop(1, c); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = '#111'; x.beginPath(); x.arc(w / 2, h * .42, 150, 0, 7); x.fill(); o.push(k.toDataURL('image/jpeg', .9).split(',')[1]); } return o; }); }
try {
  svc = await startService({ port: 8873, vars: { VERIFIER: 'mock', STAGE: 'e2e-gal' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + PORT, '--root=' + path.join(SERVICE_DIR, '..'), '--keys=' + svc.url], { stdio: 'ignore' });
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] }); }

  section('the hostess makes the party');
  const h = await phone();
  await h.goto(P + DIR + 'personalize-k4mx.html?new=1'); await h.fill('#wb-order', '1000000944'); await h.click('#wb-gate button[type=submit]');
  await h.waitForSelector('.wedc-title', { timeout: 15000 });
  check('the form opens after the order number', /Make your invitation/.test(await text(h, '.wedc-title')));
  await h.click('.wedc-bar .wedc-primary'); check('without a name it asks for it', /write your name/.test(await text(h, '#gal-host-err')));
  await h.fill('#gal-host', 'Emma'); await h.fill('#gal-date', D1); await h.fill('#gal-time', '19:30'); await h.fill('#gal-place', 'Emma’s place'); await h.fill('#gal-addr', '48 Juniper Lane, Austin'); await h.fill('#gal-note', 'until we run out of songs');
  await h.evaluate(() => document.querySelectorAll('.wedc-step').forEach((d) => { d.open = true; }));
  await h.fill('#gal-w0', 'Bubbly <b>and</b> snacks'); await h.fill('#gal-wear', 'All black, please. No red!');
  const real = (process.env.PHOTOS || '').split(',').filter(Boolean);
  const files = real.length ? real : (await photos(h)).map((b, i) => ({ name: i + '.jpg', mimeType: 'image/jpeg', buffer: Buffer.from(b, 'base64') }));
  await h.setInputFiles('.booth input[type=file]', files.slice(0, 2)); await h.waitForSelector('.booth-need');
  check('two photos: it asks for the third', /One more photo/.test(await text(h, '.booth-need')));
  await h.click('.wedc-bar .wedc-primary'); check('an unfinished strip is not saved', /needs one more photo/.test(await text(h, '.wedc-saveerr')));
  { const [fc] = await Promise.all([h.waitForEvent('filechooser'), h.click('.booth .wedc-primary')]); await fc.setFiles(files[2]); } await h.waitForSelector('.booth-ok');
  await h.locator('.booth').scrollIntoViewIfNeeded(); await shot(h, 'forma-traka');
  await h.setInputFiles('.booth input[type=file]', { name: 'x.jpg', mimeType: 'image/jpeg', buffer: Buffer.from('not a picture') }).catch(() => {}); await sleep(400);
  check('a file that is no picture is refused, the strip stays', await has(h, '.booth-ok') && /can’t open/.test(await text(h, '.booth .wedc-err')));
  await h.click('.wedc-bar .wedc-primary'); await h.waitForSelector('.wedc-ok', { timeout: 15000 });
  check('saved: the words and one strip', h.api.filter((x) => /^PUT .*photo/.test(x)).length === 1 && h.api.includes('POST /api/site'), h.api);
  await h.fill('#gal-name', 'Olivia'); await h.press('#gal-name', 'Enter');
  const link = await h.getAttribute('.gal-names a', 'href'), edit = await h.inputValue('#gal-edit'), list = await h.getAttribute('#gal-guests', 'href');
  check('each guest has her own link', new RegExp('#w=' + ID + '&to=Olivia$').test(link), link);
  await h.locator('.wedc-links').scrollIntoViewIfNeeded(); await shot(h, 'linkovi');
  const site = new RegExp('#w=(' + ID + ')').exec(link)[1], raw = await call(svc.url, 'GET', '/api/site/' + site);
  check('the guests’ names are not in the service', !/Olivia/.test(raw.text) && raw.body.photo === true, raw.text);
  const pic = await fetch(svc.url + '/api/site/' + site + '/photo'), bytes = Buffer.from(await pic.arrayBuffer()); if (OUT) fs.writeFileSync(path.join(OUT, 'traka.jpg'), bytes);
  check('the strip is a JPEG under 300 KB', bytes[0] === 255 && bytes.length < 307200 && bytes.length > 20000, bytes.length);

  section('the guest');
  const g = await phone(); await g.goto(link.replace(/^https?:\/\/[^/]+/, P)); await g.waitForSelector('.scene', { timeout: 15000 }); await sleep(500);
  await g.click('.scene', { position: { x: 195, y: 400 } }); await g.waitForSelector('.next.in', { timeout: 15000 }); await sleep(900); await shot(g, 'gost-ogledalo');
  check('her name is in the title', /Olivia/.test(await g.title())); check('the strip on the mirror is the saved one', new RegExp('/api/site/' + site + '/photo').test(await g.getAttribute('.strip img', 'src')) && await g.evaluate(() => { const i = document.querySelector('.strip img'); return i.complete && i.naturalWidth === 640; }));
  check('words are shown as text', (await text(g, '.line')).includes('Bubbly <b>and</b> snacks')); check('the hour as she wrote it', /from 7:30 pm, until we run out of songs/.test(await text(g, '.plan')));
  check('what to wear: her own words stand alone, without our three colours', /All black, please\. No red!/.test(await text(g, '.wear')) && await g.locator('.sw').count() === 0 && !/Red lips|Blush|Leopard/.test(await text(g, '.plan')));
  await g.locator('.wear').scrollIntoViewIfNeeded(); await shot(g, 'gost-sta-obuci');
  check('her name waits in the reply form', await g.inputValue('.wbr-form input.wbr-input') === 'Olivia');
  await g.locator('.reply').scrollIntoViewIfNeeded(); await g.click('.wbr-yes'); await g.fill('.wbr-wish', 'red velvet cake'); await shot(g, 'gost-odgovor', { fullPage: false });
  await g.click('.wbr-send'); await g.waitForSelector('.thanks', { timeout: 10000 }); await sleep(300); await shot(g, 'gost-hvala');
  check('you’re in, with what she is bringing', /See you/.test(await text(g, '.thanks')) && /red velvet cake/.test(await text(g, '.thanks')));
  await g.click('.thanks .btn:has-text("Add to calendar")'); check('the calendar offers both kinds', await g.locator('.cal a.btn').count() === 2 && (await g.getAttribute('.cal a[href*=google]', 'href')).includes(D1.replace(/-/g, '') + 'T193000')); await g.click('.cal .plain');
  await g.click('.thanks .btn:has-text("Change my reply")'); check('she can change her reply', await g.isVisible('.wbr-form'));
  check('no sideways scroll', await g.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth));
  const l = await phone(); await l.goto(list.replace(/^https?:\/\/[^/]+/, P)); await l.waitForFunction(() => /Olivia/.test(document.body.innerText), null, { timeout: 10000 }).catch(() => {});
  check('the hostess sees the reply', /Olivia/.test(await text(l, 'body')) && /red velvet cake/.test(await text(l, 'body')));

  section('the hostess changes it with the edit link');
  const e = await phone(); await e.goto(edit.replace(/^https?:\/\/[^/]+/, P)); await e.waitForSelector('.booth-ok', { timeout: 15000 });
  check('the saved strip is back in the three frames', await e.locator('.booth-frame.full').count() === 3); await e.fill('#gal-place', 'The rooftop');
  await e.evaluate(() => document.querySelectorAll('.wedc-step').forEach((d) => { d.open = true; }));
  e.api.length = 0; await e.click('.wedc-bar .wedc-primary'); await e.waitForSelector('.wedc-ok', { timeout: 15000 });
  check('an unchanged strip is not sent again', !e.api.some((x) => /photo/.test(x) && !/^GET/.test(x)), e.api);
  await g.reload(); await g.waitForSelector('.plan'); check('the same guest link shows the change', /The rooftop/.test(await text(g, '.plan')));
  for (let i = 0; i < 3; i++) await e.click('.booth .wedc-link'); await e.click('.wedc-bar .wedc-primary'); await e.waitForFunction(() => /^Saved/.test(document.querySelector('.wedc-state').textContent), null, { timeout: 10000 });
  check('removed photos are deleted from the service', (await call(svc.url, 'GET', '/api/site/' + site)).body.photo === false);
  await g.goto('about:blank'); await g.goto(link.replace(/^https?:\/\/[^/]+/, P)); await g.waitForSelector('.scene'); await sleep(500); await g.click('.scene', { position: { x: 195, y: 400 } }); await g.waitForSelector('.next.in'); await sleep(900); await shot(g, 'gost-bez-trake');
  check('without photos there is no strip', !(await g.isVisible('.strip')));

  section('the public sample');
  const d = await phone(); await d.goto(P + DIR); await d.waitForSelector('.plan'); check('the sample keeps its three colours beside our own line', await d.locator('.sw canvas').count() === 3 && /anything leopard/.test(await text(d, '.wear')));
  await d.setInputFiles('.booth input[type=file]', files); await d.waitForSelector('.booth-ok'); await d.click('.btn.wide'); await sleep(2600); await shot(d, 'proba-svoje-slike');
  check('her own photos on the mirror, nothing sent', /^blob:/.test(await d.getAttribute('.strip img', 'src')) && d.api.length === 0, d.api);
  await d.fill('.wbr-form input.wbr-input', 'Ava'); await d.click('.wbr-yes'); await d.click('.wbr-send'); await d.waitForSelector('.thanks'); check('a sample reply is not sent', /nothing was sent/.test(await text(d, '.thanks')) && d.api.length === 0);
  const b = await phone(); await b.goto(P + DIR + '#w=short'); await b.waitForSelector('h1'); check('a cut link says so', /isn’t complete/.test(await text(b, 'body')));
  check('no script errors', errors.length === 0, errors);
} catch (e) { check('the test ran to its end', false, String(e && e.stack || e).slice(0, 900) + ' | ' + errors.join(' ; ')); }
finally { if (browser) await browser.close(); if (child) child.kill(); if (svc) await svc.stop(); }
process.exit(summary() ? 0 : 1);
