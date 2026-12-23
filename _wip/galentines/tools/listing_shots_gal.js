// Galentine's "Love Is in the Air" (23 Dec 2026, from listing_shots_s40.js): phone screenshots for the listing pictures, 390 x 844 css x3.
// Two sources, both local (nothing leaves this machine):
//  (a) the guest page in mode 'direct' (serve_gal.sh, PORT 8783): the balloon bringing the envelope, the balloon pulling the flap
//      open (Web Animations paused at exact times), the end with the buttons (mb '0');
//  (b) the REAL flow (as walk_gal.mjs): local service 8841 with the mock verifier + pages 8842; buyer's order number, form and
//      link; six guests reply; the host's list. Reply times are written into the LOCAL D1 file (Austin time); the host's phone runs
//      in America/Chicago and only there the "now" of /api/guests is set to the last reply.
// usage: PORT=8783 NODE_PATH=/opt/npm-tools/node_modules node listing_shots_gal.js OUTDIR [a|b|ab]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const { spawn, execFileSync } = require('child_process');
const REPO = path.resolve(__dirname, '../../..');
const OUT = path.resolve(process.argv[2]), PART = process.argv[3] || 'ab';
const FOLDER = '/product/galentines-invitation-1-2026-12-21/';
const DIRECT = 'http://127.0.0.1:' + (process.env.PORT || 8783) + FOLDER, ENTRY = FOLDER + 'personalize-g7lv.html';
const DATA = { t: 'Brunch', s: 'bubbly, bites & my favorite girls', d: '2027-02-13', tm: '11:00', p: 'Emma\u2019s Place, 24 Maple Street, Austin',
  dc: 'Wear something pink', n: 'bring your favorite bottle', r: 'Emma', rd: '2027-02-06', h: 'Emma & Chloe', q: 'b' };
const GUEST = Object.assign({ mb: '0', ev: 'AAAAAAAAAAAAAAAAAAAAAA' }, DATA);
const GUESTS = [['Olivia', 1, 1, 'A tray of lemon bars', '2027-01-21T19:12'], ['Maya & Jess', 1, 2, 'Prosecco and OJ for mimosas', '2027-01-22T09:41'],
  ['Priya', 1, 1, 'My famous cinnamon rolls', '2027-01-24T20:03'], ['Hannah', 0, 1, 'Out of town that weekend. Save me a mimosa!', '2027-01-26T12:26'],
  ['Zoe', 1, 1, 'Fruit salad and fresh flowers', '2027-01-29T18:58'], ['Lauren', 1, 1, 'Heart-shaped waffles', '2027-02-01T22:14']];
// the buyer's and host's pages take Fraunces from Google Fonts (not reachable here): the same font from the repo, as render_gal.js does
const LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD';
const FCSS = ['normal', 'italic'].map((st) => `@font-face{font-family:'Fraunces';font-style:${st};font-weight:100 900;font-display:block;src:url(data:font/woff2;base64,${fs.readFileSync(path.join(REPO, 'video/fonts/fraunces-latin-full-' + st + '.woff2')).toString('base64')}) format('woff2');unicode-range:${LAT}}`).join('\n');
const fraunces = async (ctx) => { await ctx.route(/fonts\.googleapis\.com/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: FCSS })); await ctx.route(/fonts\.gstatic\.com|accounts\.google/, (r) => r.abort()); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const VP = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  if (PART.includes('a')) {
    const ctx = await b.newContext(VP); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
    const p = await ctx.newPage();
    await p.goto(DIRECT + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
    const m = await p.evaluate((d) => InviteCodec.encode(d), GUEST);
    await p.goto('about:blank'); await p.goto(DIRECT + 'index.html#m=' + m);
    await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
    const at = async (t) => { await p.evaluate((t) => document.getAnimations().forEach((a) => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }), t); await p.waitForTimeout(200); };
    for (const t of (process.env.TA || '1.3').split(',')) { await at(+t); await p.screenshot({ path: OUT + '/guest-a-' + t + '.png' }); }
    await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} a._old = true; }));
    await p.waitForFunction(() => document.getElementById('stage').classList.contains('landed'), null, { timeout: 9000 });
    await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
    for (const t of (process.env.TO || '0.8').split(',')) { await at(+t); await p.screenshot({ path: OUT + '/guest-o-' + t + '.png' }); }
    await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} }));
    await p.waitForSelector('#controls.show', { timeout: 15000 }); await sleep(1500);
    await ctx.close();
  }
  if (!PART.includes('b')) { await b.close(); return; }
  const H = await import(path.join(REPO, 'service/test/helpers.mjs'));
  const svc = await H.startService({ port: 8841, vars: { VERIFIER: 'mock', STAGE: 'listing-gal' } });
  const child = spawn('node', [path.join(REPO, 'service/tools/pages-server.mjs'), '--port=8842', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' });
  const PAGES = 'http://127.0.0.1:8842';
  for (let i = 0; i < 40; i++) { try { await fetch(PAGES + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  const phone = async (tz) => {
    const ctx = await b.newContext(Object.assign(tz ? { timezoneId: tz } : {}, VP));
    await fraunces(ctx);
    await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
    return ctx;
  };
  const errs = []; let FR = null;
  try {
    const bp = await (await phone()).newPage(); bp.on('pageerror', (e) => errs.push('buyer: ' + e.message));
    const top = async (sel, pad) => { await bp.evaluate(([s, d]) => { const e = document.querySelector(s); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - d); }, [sel, pad]); await sleep(400); };
    await bp.goto(PAGES + ENTRY + '?new=1');
    await bp.waitForSelector('#wb-order', { state: 'visible' });
    await bp.evaluate(() => document.fonts.ready); await bp.fill('#wb-order', '1000000943'); await bp.evaluate(() => document.activeElement.blur()); await sleep(300);
    await bp.screenshot({ path: OUT + '/buyer-gate.png' });
    await bp.click('#wb-gate button[type=submit]');
    await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
    for (const [k, v] of Object.entries(DATA)) if (k !== 'q') await bp.fill('#' + k, v);
    await bp.selectOption('#q', DATA.q);
    await bp.setChecked('#mb', false);          // no shop note on the guests' screens of the pictures
    await bp.evaluate(() => document.activeElement.blur()); await sleep(1200);
    await bp.evaluate(() => document.getElementById('t').closest('.step').id = 'shot1'); await top('#shot1', 14);
    await bp.screenshot({ path: OUT + '/buyer-form.png' });
    await bp.evaluate(() => document.getElementById('d').closest('.step').id = 'shot2'); await top('#shot2', 10);
    await bp.screenshot({ path: OUT + '/buyer-form2.png' });
    await bp.click('#send');
    await bp.waitForFunction(() => !document.getElementById('sendbox').hidden || !document.getElementById('linkerr').hidden, null, { timeout: 15000 });
    const link = await bp.inputValue('#link'), hostUrl = await bp.getAttribute('#guestlink', 'href');
    // the link box shows the local test address: shown as the live site would (same path and data, only the origin differs)
    await bp.evaluate(() => { const l = document.getElementById('link'); l.value = l.value.replace(/^https?:\/\/[^/]+/, 'https://wishberrystudiogifts.github.io'); });
    await top('#sendbox', 13); await bp.screenshot({ path: OUT + '/buyer-send.png' });
    for (const [name, yes, n, wish] of GUESTS) {
      const shots = name === 'Maya & Jess';
      const ctx = await phone(); const gp = await ctx.newPage(); gp.on('pageerror', (e) => errs.push(name + ': ' + e.message));
      await gp.goto(link.replace(/^https?:\/\/[^/]+/, PAGES) + '&autoplay=1');
      await gp.waitForSelector('#controls.show', { timeout: 30000 }); if (shots) await sleep(1500);
      await gp.click(yes ? '.cbtn.yes' : '.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
      await gp.waitForSelector('.wbr-form', { state: 'visible' });
      await gp.fill('.wbr-form input.wbr-input', name);
      for (let i = 1; i < n; i++) await gp.click('.wbr-step[aria-label="One more"]');
      await gp.fill('.wbr-wish', wish);
      if (shots) {
        await gp.evaluate(() => document.activeElement && document.activeElement.blur()); await sleep(500);
        // the whole send button visible, "Your name" uncut at the top of the scrolling box (rule of the Surprise 40th)
        console.log(JSON.stringify({ form: await gp.evaluate(() => {
          const btn = document.querySelector('.wbr-send'); let sc = btn.parentElement;
          while (sc && !(sc.scrollHeight > sc.clientHeight + 1 && /(auto|scroll)/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
          const r0 = btn.getBoundingClientRect(); if (!sc) return { scroller: null, btnBottom: r0.bottom };
          const inp = document.querySelector('.wbr-form input.wbr-input'); const lab = (inp.labels && inp.labels[0]) || inp.previousElementSibling || inp;
          const b0 = sc.getBoundingClientRect(); sc.scrollTop = 0;
          if (btn.getBoundingClientRect().bottom > b0.bottom - 6) sc.scrollTop = Math.max(0, lab.getBoundingClientRect().top - b0.top - 14);
          const r = btn.getBoundingClientRect(); return { top: sc.scrollTop, max: sc.scrollHeight - sc.clientHeight, btnInside: r.top >= b0.top && r.bottom <= b0.bottom + .5 };
        }) }));
        await sleep(400); await gp.screenshot({ path: OUT + '/guest-form.png' });
      }
      await gp.click('.wbr-send'); await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
      if (shots) { await sleep(900); await gp.screenshot({ path: OUT + '/guest-done.png' }); }
      await ctx.close();
    }
    const PY = 'import sqlite3,sys,json\nc=sqlite3.connect(sys.argv[1]);c.row_factory=sqlite3.Row\nrows=[dict(r) for r in c.execute(sys.argv[2])]\nc.commit()\nprint(json.dumps(rows))';
    const sql = (f, q) => JSON.parse(execFileSync('python3', ['-c', PY, f, q], { encoding: 'utf8' }));
    const db = H.findSqlite(svc.dir).find((f) => sql(f, "SELECT name FROM sqlite_master WHERE type='table' AND name='rsvps'").length);
    let LAST = 0;
    for (const g of GUESTS) { const t = LAST = Date.parse(g[4] + ':00-06:00'); sql(db, `UPDATE rsvps SET created = ${t}, updated = ${t} WHERE name = '${g[0]}'`); }
    console.log(JSON.stringify(sql(db, 'SELECT name, yes, created FROM rsvps ORDER BY created')));
    const hctx = await phone('America/Chicago'); const hp = await hctx.newPage(); hp.on('pageerror', (e) => errs.push('host: ' + e.message));
    await hctx.route(/\/api\/guests/, async (route) => { const res = await route.fetch(); const j = await res.json(); if (j && j.ok) j.now = LAST; await route.fulfill({ response: res, body: JSON.stringify(j) }); });
    await hp.goto(hostUrl.replace(/^https?:\/\/[^/]+/, PAGES));
    await hp.waitForSelector('.wbr-totals', { timeout: 10000 }); await sleep(600);
    FR = await hp.evaluate(() => document.fonts.check("600 20px 'Fraunces'") && [...document.fonts].some((f) => /Fraunces/.test(f.family) && f.status === 'loaded'));
    await hp.screenshot({ path: OUT + '/host-top.png' });
    await hp.screenshot({ path: OUT + '/host-full.png', fullPage: true });
    await hp.evaluate(() => { const s = document.querySelector('.wbr-totals'); window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - 12); });
    await sleep(400); await hp.screenshot({ path: OUT + '/host-list.png' });
  } finally { console.log(JSON.stringify({ errs, frauncesLoaded: FR })); await b.close(); child.kill('SIGTERM'); await svc.stop(); }
})().catch((e) => { console.error(e); process.exit(1); });
