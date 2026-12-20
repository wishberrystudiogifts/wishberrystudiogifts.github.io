// Surprise 40th (20 Dec 2026, from the 40th's video_check_40.js): "Make it a video" through the buyer's page (mode 'direct'),
// the MP4 saved for checks. Needs serve_s40.sh running (PORT=8772 DIR=/tmp/site-v for the videos).
// usage: [PORT=8772] [NAME=Christopher] NODE_PATH=/opt/npm-tools/node_modules node video_check_s40.js OUT.mp4
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = 'http://127.0.0.1:' + (process.env.PORT || 8771) + '/product/surprise-40-invitation-1-2026-12-20/';
const NAME = process.env.NAME || 'Sarah';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.route('**/favicon.ico', r => r.fulfill({ status: 204, body: '' }));
  await p.goto(BASE + 'personalize-s4hq.html'); await p.waitForSelector('#t');
  // the sample details of the listing (file 05); only the name (and the note that names her) changes for the long-name check
  const fill = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: NAME, d: '2027-02-13', tm: '18:30', tw: '19:00', p: 'The Blue Room, 12 King St, Austin',
    sc: '', dc: '', n: 'Don\u2019t tell ' + NAME + '!', h: 'Emma', r: 'Emma', rd: '2027-02-05', c: '' };
  // some fields sit in a closed "more" section: set them like typing does (value + input/change events)
  await p.evaluate(F => { for (const [k, v] of Object.entries(F)) { const e = document.getElementById(k); e.value = v;
    e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); } }, fill);
  const t0 = Date.now(); await p.click('#mkvid');
  await p.waitForFunction(() => !document.getElementById('vdone').hidden || !document.getElementById('verr').hidden, null, { timeout: 240000 });
  const r = await p.evaluate(async () => { const err = document.getElementById('verr'); if (!err.hidden) return { err: err.textContent };
    const v = document.getElementById('vid'); const bl = await fetch(v.src).then(r => r.blob()); const buf = new Uint8Array(await bl.arrayBuffer());
    let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return { b64: btoa(s) }; });
  if (r.b64) fs.writeFileSync(process.argv[2], Buffer.from(r.b64, 'base64'));
  console.log(JSON.stringify({ err: r.err || '', secs: ((Date.now() - t0) / 1000).toFixed(1), errs }));
  await b.close();
})();
