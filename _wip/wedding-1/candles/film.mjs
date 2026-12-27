// Films the candles in a phone-shaped page. Usage: node film.mjs SECONDS FPS OUTDIR [scale]
import { chromium } from 'playwright'; import fs from 'fs'; import http from 'http'; import path from 'path';
const [sec, fps, out] = [+process.argv[2], +process.argv[3], process.argv[4]], here = path.dirname(new URL(import.meta.url).pathname);
const srv = http.createServer((q, r) => { const p = path.join(here, '..', decodeURIComponent(q.url.split('?')[0])); if (q.url === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><body style="margin:0;background:#000"></body>'); } fs.readFile(p, (e, d) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', p.endsWith('.js') ? 'text/javascript' : p.endsWith('.webp') ? 'image/webp' : 'application/octet-stream'); r.end(d); }); }).listen(8871);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3 }); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://127.0.0.1:8871/'); const spec = JSON.parse(fs.readFileSync(path.join(here, 'scene-u-261223.json')));
await p.addScriptTag({ url: '/candles/candles.js' });
await p.evaluate(async ([spec, T, still]) => { document.body.innerHTML = '<div style="position:relative;width:360px;height:640px"><img id="i" src="/src/T-terrace-u-261223.webp" style="display:block;width:100%;height:100%"></div>'; const i = document.getElementById('i'); await i.decode(); await WBCandles.start(i, '/candles/out/flames.webp', { ...spec, loop: T, manual: true, still }); }, [spec, sec, !!process.env.STILL]);
fs.mkdirSync(out, { recursive: true }); const n = Math.round(sec * fps);
for (let k = 0; k < n; k++) { await p.evaluate(t => WBCandles.draw(t), k / fps); await p.screenshot({ path: `${out}/${String(k).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 95 }); }
await b.close(); srv.close(); console.log(n, 'frames');
