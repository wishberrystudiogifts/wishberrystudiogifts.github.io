// 80th (copy of the 70th tool, 9 Dec): "Make it a video" through the buyer's page (mode 'direct'), the MP4 saved for checks.  usage: NODE_PATH=/opt/npm-tools/node_modules node video_check_80.js OUT.mp4
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = 'http://127.0.0.1:8771/product/birthday-80-invitation-1-2026-12-09/';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(BASE + 'personalize-kz3w.html'); await p.waitForSelector('#t');
  const fill = { t: 'Eleanor', y: '1947', h: 'Anna, Peter & the grandchildren', d: '2027-05-15', tm: '15:00', p: 'The Garden Room, 12 Elm Street, Savannah', sc: '3:00 Afternoon tea · 4:00 Toasts & stories · 5:00 Cake', n: 'Please bring a favorite photograph', r: 'Anna', rd: '2027-05-01', c: '+1 555 014 2233' };
  for (const [k, v] of Object.entries(fill)) await p.fill('#' + k, v);
  const t0 = Date.now(); await p.click('#mkvid');
  await p.waitForFunction(() => !document.getElementById('vdone').hidden || !document.getElementById('verr').hidden, null, { timeout: 240000 });
  const r = await p.evaluate(async () => { const err = document.getElementById('verr'); if (!err.hidden) return { err: err.textContent };
    const v = document.getElementById('vid'); const bl = await fetch(v.src).then(r => r.blob()); const buf = new Uint8Array(await bl.arrayBuffer());
    let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return { b64: btoa(s) }; });
  if (r.b64) fs.writeFileSync(process.argv[2], Buffer.from(r.b64, 'base64'));
  console.log(JSON.stringify({ err: r.err || '', secs: ((Date.now() - t0) / 1000).toFixed(1), errs }));
  await b.close();
})();
