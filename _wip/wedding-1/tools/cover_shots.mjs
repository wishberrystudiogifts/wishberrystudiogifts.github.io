// Screens for the new cover of the wedding website: the REAL guest page of the sample couple, phone and laptop.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/cover_shots.mjs OUT _wip/wedding-1/src/par-za-sajt.jpg   (from the repository root; service/ needs npm ci)
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import fs from 'node:fs';
import { serve } from './serve.mjs';
import { startService, call } from '../../../service/test/helpers.mjs';
const OUT = process.argv[2], PHOTO = process.argv[3], PORT = 8930, sleep = ms => new Promise(r => setTimeout(r, ms)); fs.mkdirSync(OUT, { recursive: true });
const srv = await serve(PORT), svc = await startService({ port: 8864, vars: { VERIFIER: 'mock', STAGE: 'film-wed' } });
const w = {}; new Function('window', fs.readFileSync('product/wedding-tuscany-1-2026-12-26/design.js', 'utf8'))(w); const sm = w.WBDesign.sample(2);
const h = (await call(svc.url, 'POST', '/api/activate', { order: '1000000953', product: 'wedding-site-1' })).body.links[0].hash; await call(svc.url, 'POST', '/api/open/' + h, null);
const made = (await call(svc.url, 'POST', '/api/site', { hash: h, date: sm.date, data: sm.data })).body, site = made.site; if (!site) throw new Error('no site ' + JSON.stringify(made));
const up = await fetch(svc.url + '/api/site/' + site + '/photo?k=' + made.edit, { method: 'PUT', headers: { 'content-type': 'image/jpeg' }, body: fs.readFileSync(PHOTO) }); console.log('site', site, 'photo', up.status);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
try {
  for (const [name, W, H, dsf, mob] of [['phone', 390, 796, 3, true], ['laptop', 1100, 800, 2, false]]) {
    const c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: dsf, isMobile: mob, hasTouch: mob }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', name, e.message));
    await c.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
    await p.clock.install({ time: new Date('2026-12-30T17:00:00') });     // the countdown reads the same on every shot
    let n = 0; const shot = async t => { await p.screenshot({ path: `${OUT}/${name}-${String(n++).padStart(2, '0')}-${t}.png` }); console.log(name, t); };
    await p.goto(`http://127.0.0.1:${PORT}/product/wedding-tuscany-1-2026-12-26/#w=${site}`); await p.waitForSelector('.wed-tap', { timeout: 30000 }); await p.evaluate(() => document.fonts.ready);
    for (const ms of [500, 700, 700, 800, 900, 1200]) { await sleep(ms); await shot('arrive'); }
    await sleep(1500); await shot('sealed');
    await p.click('.wed-open', { position: { x: W / 2, y: H * .8 } }).catch(() => p.evaluate(() => document.querySelector('.wed-open').click()));
    for (const ms of [900, 800, 900, 1000, 1200]) { await sleep(ms); await shot('opening'); }
    await p.waitForSelector('.wed-opened', { timeout: 25000 }); await sleep(2500); await shot('letter');
    const ids = await p.evaluate(() => [...document.querySelectorAll('[id^=wed-]')].map(e => e.id)); console.log(name, 'sections', ids.join(' '));
    const go = async (sel, t, block = 'start') => { const ok = await p.evaluate(([s, bl]) => { const e = document.querySelector(s); if (!e) return false; e.scrollIntoView({ block: bl, behavior: 'instant' }); return true; }, [sel, block]); if (!ok) return; await sleep(2600); await shot(t); };
    for (const id of ids.filter(i => /welcome|photo|countdown|days|rsvp/.test(i))) { await go('#' + id, id.replace('wed-', ''), 'start'); await go('#' + id, id.replace('wed-', '') + '-c', 'center'); }
    await p.evaluate(() => { const q = document.querySelector('#wed-rsvp'); q.scrollIntoView({ block: 'center', behavior: 'instant' }); [...q.querySelectorAll('button, label')].find(e => /Joyfully accept/.test(e.textContent)).click(); const i = q.querySelector('input'); i.value = 'Emma Wright'; i.dispatchEvent(new Event('input', { bubbles: true })); }); await sleep(700); await shot('answer');
    await p.evaluate(() => { const s = [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)); s.click(); });
    for (const ms of [1500, 900, 1500, 3000]) { await sleep(ms); await shot('lights'); }
    await c.close();
  }
} finally { await b.close(); srv.kill(); await svc.stop(); }
