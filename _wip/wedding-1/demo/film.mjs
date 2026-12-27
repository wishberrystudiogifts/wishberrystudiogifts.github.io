// Films what a guest sees, frame by frame. NODE_PATH not needed (node_modules link). Usage: node film.mjs OUTDIR FPS [t1,t2,...]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
import { startService, call, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const here = path.dirname(new URL(import.meta.url).pathname), REPO = path.join(SERVICE_DIR, '..'), DIR = '/product/wedding-tuscany-1-2026-12-26/', P = 'http://127.0.0.1:8862';
const OUT = process.argv[2], FPS = +process.argv[3], only = process.argv[4]?.split(',').map(Number), END = 32;
const real = fs.readFileSync(path.join(REPO, DIR, 'design.js'), 'utf8'), w = {}; new Function('window', real)(w);
fs.mkdirSync(OUT, { recursive: true }); let svc, child, b;
try {
  svc = await startService({ port: 8861, vars: { VERIFIER: 'mock', STAGE: 'film' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8862', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' });
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  const h = (await call(svc.url, 'POST', '/api/activate', { order: '1000000953', product: 'wedding-site-1' })).body.links[0].hash; await call(svc.url, 'POST', '/api/open/' + h, null);
  const s = w.WBDesign.sample(2), site = (await call(svc.url, 'POST', '/api/site', { hash: h, date: s.date, data: s.data })).body.site;
  const { chromium } = createRequire(path.join(here, 'x.js'))('playwright');
  b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), p = await c.newPage();
  p.on('pageerror', e => console.log('ERR', e.message));
  await c.addInitScript(u => { localStorage.setItem('wb.serviceUrl', u); }, svc.url);
  await p.route('**' + DIR + 'design.js*', async r => r.fulfill({ contentType: 'text/javascript', body: real + '\nwindow.__sample=window.WBDesign.sample;\n' + fs.readFileSync(path.join(here, '../living/living.js'), 'utf8') + fs.readFileSync(path.join(here, 'design.js'), 'utf8') }));
  await p.route('**' + DIR + 'design.css*', async r => r.fulfill({ contentType: 'text/css', body: fs.readFileSync(path.join(REPO, DIR, 'design.css'), 'utf8') + fs.readFileSync(path.join(here, 'extra.css'), 'utf8') }));
  await p.clock.install({ time: new Date('2026-12-27T17:00:00') }); await p.clock.pauseAt(new Date('2026-12-27T17:00:01'));
  await p.goto(P + DIR + '#w=' + site); for (let i = 0; i < 60; i++) { await p.clock.runFor(100); if (await p.evaluate(() => !!window.WBDemo && !!document.querySelector('.d3'))) break; await sleep(100); }
  await p.evaluate(() => WBDemo.ready); await p.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; window.__t0 = performance.now(); });
  const top = sel => p.evaluate(q => { const e = document.querySelector(q); return e ? e.getBoundingClientRect().top + scrollY - 40 : null; }, sel);
  let tapped = false, filled = false, st = null, cur = 0, k = 0; const ease = x => { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const N = Math.round(END * FPS), want = only ? new Set(only.map(t => Math.round(t * FPS))) : null;
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    if (!tapped && t >= 3.2) { tapped = true; await p.evaluate(() => document.querySelector('.wed-open').click()); }
    if (t >= 10.2 && !st) st = [0, await top('#wed-countdown'), await top('#wed-days'), await top('#wed-travel'), await top('#wed-rsvp'), 0];
    if (st) { const T = [[10.2, 13.6], [14.8, 16.0], [17.6, 18.9], [19.9, 21.5], [26.2, 28.6]]; if (t >= 26.1 && !st[5]) st[5] = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight); let y = 0; T.forEach(([a, z], i) => { if (st[i + 1]) y += (st[i + 1] - st[i]) * ease((t - a) / (z - a)); }); cur = y; }
    if (!filled && t >= 22.2) { filled = true; await p.evaluate(() => { const q = document.querySelector('#wed-rsvp'), i = q.querySelector('input'); i.value = 'Emma Wright'; i.dispatchEvent(new Event('input', { bubbles: true })); const y = [...q.querySelectorAll('button')].find(e => /accept/i.test(e.textContent)); y.click(); }); }
    if (filled === true && t >= 24) { filled = 2; await p.evaluate(() => [...document.querySelectorAll('#wed-rsvp button')].find(e => /send/i.test(e.textContent)).click()); for (let i = 0; i < 12; i++) { await sleep(80); await p.clock.runFor(1); } }
    const draw = !want || want.has(f);
    await p.evaluate(([y, dt, draw]) => { scrollTo(0, y); document.getAnimations().forEach(a => { try { if (a.playState !== 'paused') { a.pause(); a.__t = 0; } a.__t = (a.__t || 0) + dt; a.currentTime = a.__t; const e = a.effect.getComputedTiming().endTime; if (a.__t >= e) a.finish(); } catch (e) {} }); const q = (performance.now() - window.__t0) / 1000; if (draw) WBDemo.frame(q); return q; }, [cur, 1000 / FPS, draw]).then(q => { if (Math.abs(q - t) > .02 && !globalThis.w1) { globalThis.w1 = 1; console.log("SAT NE STOJI", t, q); } });
    if (draw) await p.screenshot({ path: `${OUT}/${String(k++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 93 });
    await p.clock.runFor(Math.round((f + 1) * 1000 / FPS) - Math.round(f * 1000 / FPS));
  }
  console.log(k, 'frames');
} finally { try { await b?.close(); } catch (e) {} child?.kill(); await svc?.stop?.(); }
process.exit(0);
