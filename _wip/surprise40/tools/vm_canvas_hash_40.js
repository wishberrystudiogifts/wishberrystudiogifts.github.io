// 20 Dec (Surprise 40th videos): the 40th video check + a hash of the canvas of 57 frames before encoding (encoder output is not deterministic, the canvas is) - run once with the new and once with the old video/videomaker.js in the served copy; identical lines = the 40th unchanged. Port 8772.
// 40th (copy of the 80th tool, 11 Dec): "Make it a video" through the buyer's page (mode 'direct'), the MP4 saved for checks.  usage: NODE_PATH=/opt/npm-tools/node_modules node video_check_40.js OUT.mp4
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = 'http://127.0.0.1:8772/product/birthday-40-invitation-1-2026-12-11/';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => { const VF = window.VideoFrame; let n = 0; window.__h = [];
    window.VideoFrame = function (src, o) { if (src instanceof HTMLCanvasElement) { if (n % 15 === 0 || n > 225 && n < 260) { const d = src.getContext('2d').getImageData(0, 0, src.width, src.height).data; let h = 0; for (let i = 0; i < d.length; i += 7) h = (h * 31 + d[i]) | 0; window.__h.push(n + ':' + h); } n++; } return new VF(src, o); };
    window.VideoFrame.prototype = VF.prototype; });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(BASE + 'personalize-x4rv.html'); await p.waitForSelector('#t');
  const fill = { t: 'Michael', y: '1987', h: 'Sarah & friends', d: '2027-05-22', tm: '20:00', p: 'The Skyline Lounge, Chicago', sc: '8:00 Cocktails · 9:00 Dinner · 10:00 Dancing', n: 'Bring your dancing shoes', r: 'Sarah', rd: '2027-05-08', c: '+1 555 014 2233' };
  for (const [k, v] of Object.entries(fill)) await p.fill('#' + k, v);
  const t0 = Date.now(); await p.click('#mkvid');
  await p.waitForFunction(() => !document.getElementById('vdone').hidden || !document.getElementById('verr').hidden, null, { timeout: 240000 });
  const r = await p.evaluate(async () => { const err = document.getElementById('verr'); if (!err.hidden) return { err: err.textContent };
    const v = document.getElementById('vid'); const bl = await fetch(v.src).then(r => r.blob()); const buf = new Uint8Array(await bl.arrayBuffer());
    let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return { b64: btoa(s) }; });
  if (r.b64) fs.writeFileSync(process.argv[2], Buffer.from(r.b64, 'base64'));
  console.log('H ' + (await p.evaluate(() => window.__h.join(' ')))); console.log(JSON.stringify({ err: r.err || '', secs: ((Date.now() - t0) / 1000).toFixed(1), errs }));
  await b.close();
})();
