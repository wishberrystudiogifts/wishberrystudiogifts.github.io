// Galentine's (23 Dec 2026, from video_check_s40.js): "Make it a video" through the buyer's page (mode 'direct') on a phone 390 x 844,
// the MP4 saved for checks; prints the invitation data m (for render_gal.js STILLS of the same words). Needs serve_gal.sh running.
// usage: [PORT=8783] [FILL_IN='{"t":"..."}'] NODE_PATH=/opt/npm-tools/node_modules node video_check_gal.js OUT.mp4
const { chromium } = require('playwright'); const fs = require('fs');
const BASE = 'http://127.0.0.1:' + (process.env.PORT || 8783) + '/product/galentines-invitation-1-2026-12-21/';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.route('**/favicon.ico', r => r.fulfill({ status: 204, body: '' }));
  await p.goto(BASE + 'personalize-g7lv.html'); await p.waitForSelector('#t');
  const fill = Object.assign({ t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
    sc: '', dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', c: '', h: 'Emma & Chloe', q: 'b' }, JSON.parse(process.env.FILL_IN || '{}'));
  // some fields sit in a closed "more" section: set them like typing does (value + input/change events)
  await p.evaluate(F => { for (const [k, v] of Object.entries(F)) { const e = document.getElementById(k); e.value = v;
    e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); } }, fill);
  const m = await p.evaluate((F) => { const d = {}; for (const [k, v] of Object.entries(F)) if (v) d[k] = v; return window.InviteCodec ? InviteCodec.encode(d) : ''; }, fill);
  const t0 = Date.now(); await p.click('#mkvid');
  await p.waitForFunction(() => !document.getElementById('vdone').hidden || !document.getElementById('verr').hidden, null, { timeout: 240000 });
  const r = await p.evaluate(async () => { const err = document.getElementById('verr'); if (!err.hidden) return { err: err.textContent };
    const v = document.getElementById('vid'); const bl = await fetch(v.src).then(r => r.blob()); const buf = new Uint8Array(await bl.arrayBuffer());
    let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return { b64: btoa(s) }; });
  if (r.b64) fs.writeFileSync(process.argv[2], Buffer.from(r.b64, 'base64'));
  console.log(JSON.stringify({ m, err: r.err || '', secs: ((Date.now() - t0) / 1000).toFixed(1), errs }));
  await b.close();
})();
