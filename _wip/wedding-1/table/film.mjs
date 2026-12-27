// node film.mjs FPS SECONDS OUTDIR [t1,t2,...]  — films the evening: dusk, night falls, then the bulbs come on one by one (as after "Joyfully accept")
import { chromium } from 'playwright'; import fs from 'fs'; import http from 'http'; import path from 'path';
const fps = +process.argv[2], sec = +process.argv[3], out = process.argv[4], only = process.argv[5]?.split(',').map(Number), here = path.dirname(new URL(import.meta.url).pathname);
const srv = http.createServer((q, r) => { if (q.url === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><body style="margin:0"></body>'); } fs.readFile(path.join(here, '..', q.url), (e, d) => { r.setHeader('content-type', q.url.endsWith('.js') ? 'text/javascript' : 'image/webp'); r.end(d || ''); }); }).listen(8873);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage();
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log('LOG', m.text()));
await p.goto('http://127.0.0.1:8873/'); await p.addScriptTag({ url: '/table/evening.js' });
await p.evaluate(async spec => { const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; document.body.append(c); window.c = c; window.draw = await WBEvening.start(c, { photo: '/table/art/scena-u.webp', mask: '/table/art/scena-u-maska.webp', sheet: '/table/art/plamenovi.webp', keep: true, spec }); }, JSON.parse(fs.readFileSync(path.join(here, 'scena-u.json'))));
fs.mkdirSync(out, { recursive: true }); const T = only || Array.from({ length: fps * sec }, (_, i) => i / fps);
for (let i = 0; i < T.length; i++) {
  const d = await p.evaluate(([t, sec, at]) => { const e = x => x * x * (3 - 2 * x), cl = x => Math.max(0, Math.min(1, x)); draw(t, { n: e(cl((t - 2) / (sec * .55))), zoom: 1 + .06 * e(cl(t / sec)), flame: 1 + .15 * Math.max(0, 1 - Math.abs(t - at - 1.1) / .8), bulbs: Array.from({ length: 10 }, (_, i) => { const k = t - at - i * .09; return k < 0 ? .3 : k < .12 ? .3 + .9 * k / .12 : 1 + .2 * Math.exp(-(k - .12) * 5); }) }); return c.toDataURL('image/jpeg', .95); }, [T[i], sec, sec * .72]);
  fs.writeFileSync(`${out}/${String(i).padStart(4, '0')}.jpg`, Buffer.from(d.slice(23), 'base64'));
}
await b.close(); srv.close(); console.log(T.length, 'frames');
