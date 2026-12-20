// Surprise 40th "Top Secret" (20 Dec 2026, from listing_shots_40.js): phone screenshots for the listing pictures, 390 x 844 css x3.
// Two sources, both local:
//  (a) the guest page in mode 'direct' (serve_s40_l.sh, port 8773): sealed envelope, the file with the black bars, the details;
//  (b) the REAL flow with a local service (harness of service/test/rsvp-secret.test.mjs: wrangler dev --local on 8841 with the mock
//      verifier, pages-server.mjs on 8842, hash mode): the buyer's gate with the order number, the form, the link with the caution
//      line; real guests replying (Agent #N, I swear, SWORN TO SECRECY) and the host's list with sworn badges. Nothing leaves this machine.
// usage: NODE_PATH=/opt/npm-tools/node_modules node listing_shots_s40.js OUTDIR
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const { spawn } = require('child_process');
const REPO = path.resolve(__dirname, '../../..');
const OUT = path.resolve(process.argv[2]);
const DIRECT = 'http://127.0.0.1:' + (process.env.PORT || 8773) + '/product/surprise-40-invitation-1-2026-12-20/';
const ENTRY = '/product/surprise-40-invitation-1-2026-12-20/personalize-s4hq.html';
const DATA = { k: 'You are cleared to attend', s: 'Shhh\u2026 it\u2019s a surprise!', t: 'Sarah', d: '2027-02-13', tm: '18:30', tw: '19:00',
  p: 'The Blue Room, 12 King St, Austin', n: 'Don\u2019t tell Sarah!', h: 'Emma', r: 'Emma', rd: '2027-02-05' };
const EV = 'Smpl40sBcDeFgHiJkLmNo1';   // a sample guest-list id for the direct-mode page: the reply buttons show as on a real link (nothing is sent)
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const VP = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true };
const TZ = 'America/Chicago';   // 20 Dec ~15:20: the phones are in Austin (the party's city): only the host list (it shows the reply times) runs in Austin time
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const H = await import(path.join(REPO, 'service/test/helpers.mjs'));
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  // ---------- (a) the guest page, direct mode, animations paused at exact times
  {
    const ctx = await b.newContext(VP);
    await ctx.route(/fonts\.(googleapis|gstatic)\.com|accounts\.google/, (r) => r.abort());
    const p = await ctx.newPage();
    await p.goto(DIRECT + 'index.html'); await p.waitForFunction(() => window.InviteCodec);
    const m = await p.evaluate((d) => InviteCodec.encode(d), Object.assign({ ev: EV }, DATA));
    await p.goto('about:blank'); await p.goto(DIRECT + 'index.html#m=' + m);
    await p.waitForFunction(() => document.getElementById('stage').classList.contains('arrive'));
    const at = async (t) => { await p.evaluate((t) => document.getAnimations().forEach((a) => { if (a._old) return; a.pause(); a.currentTime = t * 1000; }), t); await p.waitForTimeout(200); };
    await at(3.0); await p.screenshot({ path: OUT + '/guest-sealed.png' });           // landed, wax sealed, TOP SECRET mark thumped (2.62 s)
    await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} a._old = true; }));
    await p.waitForTimeout(3300); await p.click('#stage'); await p.waitForFunction(() => document.getElementById('stage').classList.contains('open'));
    await at(Number(process.env.TBARS || 4.92)); await p.screenshot({ path: OUT + '/guest-bars.png' });   // the words with the black bars, before the wipe (5.0 s)
    await p.evaluate(() => document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} }));
    await p.waitForTimeout(5800); await p.screenshot({ path: OUT + '/guest-done.png' });
    await ctx.close();
  }
  // ---------- (b) the real flow
  const svc = await H.startService({ port: 8841, vars: { VERIFIER: 'mock', STAGE: 'listing-s40' } });
  const child = spawn('node', [path.join(REPO, 'service/tools/pages-server.mjs'), '--port=8842', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' });
  const PAGES = 'http://127.0.0.1:8842';
  for (let i = 0; i < 40; i++) { try { await fetch(PAGES + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  const phone = async (tz) => {
    const ctx = await b.newContext(Object.assign(tz ? { timezoneId: tz } : {}, VP));
    await ctx.route(/fonts\.(googleapis|gstatic)\.com|accounts\.google/, (r) => r.abort());
    await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
    return ctx;
  };
  const errs = [];
  try {
    const bctx = await phone(); const bp = await bctx.newPage(); bp.on('pageerror', (e) => errs.push('buyer: ' + e.message));
    await bp.goto(PAGES + ENTRY + '?new=1');
    await bp.waitForSelector('#wb-order', { state: 'visible' });
    await bp.fill('#wb-order', '1000000942'); await bp.waitForTimeout(300);
    await bp.screenshot({ path: OUT + '/buyer-gate.png' });
    await bp.click('#wb-gate button[type=submit]');
    await bp.waitForSelector('#send', { state: 'visible', timeout: 15000 });
    await bp.evaluate((D) => { for (const [k, v] of Object.entries(D)) { const e = document.getElementById(k); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); } }, DATA);
    // 20 Dec (regeneration): the buyer's "made by" note OFF (codec mb '0') - the reply popups of picture 4 have no shop paragraph
    await bp.evaluate(() => { const e = document.getElementById('mb'); e.checked = false; e.dispatchEvent(new Event('change', { bubbles: true })); });
    await bp.waitForTimeout(1200);
    await bp.evaluate(() => { const s = document.getElementById('d').closest('.step'); window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - 8); });
    await bp.waitForTimeout(400); await bp.screenshot({ path: OUT + '/buyer-form.png' });
    await bp.click('#send');
    await bp.waitForFunction(() => !document.getElementById('sendbox').hidden, null, { timeout: 15000 });
    const link = await bp.inputValue('#link'); const hostUrl = await bp.getAttribute('#guestlink', 'href');
    // the link box shows the local test address: show it as the live site would (same path and data, only the origin differs)
    await bp.evaluate(() => { const l = document.getElementById('link'); l.value = l.value.replace(/^https?:\/\/[^/]+/, 'https://wishberrystudiogifts.github.io'); });
    await bp.evaluate(() => { const s = document.getElementById('sendbox'); window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - 8); });
    await bp.waitForTimeout(400); await bp.screenshot({ path: OUT + '/buyer-send.png' });
    console.log(JSON.stringify({ careful: await bp.textContent('#careful') }));
    // guests
    const guest = async (name, yes, opts = {}) => {
      const ctx = await phone(); const gp = await ctx.newPage(); gp.on('pageerror', (e) => errs.push(name + ': ' + e.message));
      await gp.goto(link + '&autoplay=1');
      await gp.waitForSelector('.cbtn.yes', { state: 'visible', timeout: 25000 });
      await gp.click(yes ? '.cbtn.yes' : '.cbtn:not(.yes):not(.again):not(.shop):not(.ghost)');
      await gp.waitForSelector('.wbr-form', { state: 'visible' });
      await gp.fill('.wbr-form input.wbr-input', name);
      for (let i = 1; i < (opts.n || 1); i++) await gp.click('.wbr-step[aria-label="One more"]');
      if (opts.wish) await gp.fill('.wbr-wish', opts.wish);
      const shot = async (f) => { await gp.evaluate(() => { const f = document.querySelector('.rsvpform'); if (f) f.scrollTop = 0; }); await gp.waitForTimeout(500); await gp.screenshot({ path: OUT + '/' + f }); };
      if (opts.shotForm) {   // the reply box being filled in (picture 4, screen 1): scrolled inside the box just so far that the send button shows whole
        await gp.evaluate(() => { document.activeElement && document.activeElement.blur(); document.querySelector('.wbr-send').scrollIntoView({ block: 'end' }); });
        // 20 Dec ~15:20 (fresh eye 2/2): no cut line of the box heading above "Your name" - scroll on (the send button moves UP, stays whole)
        // until "Your name" sits GAP css px under the top of the scrolling box; if the box cannot scroll that far, take the whole heading instead
        console.log(JSON.stringify({ formScroll: await gp.evaluate(() => {
          const btn = document.querySelector('.wbr-send'); let sc = btn.parentElement;
          while (sc && !(sc.scrollHeight > sc.clientHeight + 1 && /(auto|scroll)/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
          if (!sc) return { scroller: null };
          const inp = document.querySelector('.wbr-form input.wbr-input'); const lab = (inp.labels && inp.labels[0]) || inp.previousElementSibling || inp;
          const top = (e) => e.getBoundingClientRect().top - sc.getBoundingClientRect().top;
          const GAP = 14, before = sc.scrollTop, max = sc.scrollHeight - sc.clientHeight, want = before + top(lab) - GAP;
          if (want <= max) sc.scrollTop = Math.max(before, want); else sc.scrollTop = 0;
          const r = btn.getBoundingClientRect(), b = sc.getBoundingClientRect();
          return { cls: sc.className, before, max, want, after: sc.scrollTop, labTop: top(lab), btnInside: r.top >= b.top && r.bottom <= b.bottom + 0.5 };
        }) }));
        await gp.waitForTimeout(500); await gp.screenshot({ path: OUT + '/' + opts.shotForm });
      }
      await gp.click('.wbr-send');
      await gp.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
      if (opts.shotAgent) await shot(opts.shotAgent);
      if (opts.swear) { await gp.click('.wbr-swear'); await gp.waitForSelector('.wbr-sworn', { timeout: 10000 }); await gp.waitForTimeout(900); if (opts.shotSworn) await shot(opts.shotSworn); }
      await ctx.close();
    };
    await guest('Laura', true, { wish: 'Happy 40th, you legend!', swear: true });
    await guest('Peter & Kim', true, { n: 2, wish: 'We wouldn\u2019t miss it!', swear: true, shotForm: 'guest-form.png', shotAgent: 'guest-agent.png', shotSworn: 'guest-sworn.png' });
    await guest('Clara', false, { wish: 'So sorry to miss it \u2014 not a word from me!' });
    await guest('Tom', true, { swear: true });
    await guest('Nina Lopez', true, { wish: 'Counting the days!' });
    await guest('Dave & Lisa', true, { n: 2, wish: 'Shhh\u2026 see you there!', swear: true });
    // 20 Dec ~15:20 (fresh eye 2/2): realistic reply times. The six replies above were sent seconds apart (all "Dec 20, 12:47 PM").
    // The times of the stored replies are set in the LOCAL D1 file (as service/test/rsvp.test.mjs ages its rows): created = updated
    // = the times below, Austin time (CST, UTC-6), in the same order as they were sent - so the list order and the agent numbers
    // (by "created": Laura #1, Peter & Kim #2) stay as the service gave them. The host page shows "updated" = the service's "now":
    // only in the host's browser that one field of the /api/guests answer is set to the last reply (the service code is untouched).
    const TIMES = [['Laura', '2027-01-06T19:12'], ['Peter & Kim', '2027-01-07T09:41'], ['Clara', '2027-01-09T20:03'], ['Tom', '2027-01-12T12:26'],
      ['Nina Lopez', '2027-01-15T18:58'], ['Dave & Lisa', '2027-01-22T22:14']].map(([n, t]) => [n, Date.parse(t + ':00-06:00')]);
    const LAST = TIMES[TIMES.length - 1][1];
    {
      const { execFileSync } = require('child_process');
      const PY = 'import sqlite3,sys,json\nc=sqlite3.connect(sys.argv[1]);c.row_factory=sqlite3.Row\nrows=[dict(r) for r in c.execute(sys.argv[2])]\nc.commit()\nprint(json.dumps(rows))';
      const sql = (f, q) => JSON.parse(execFileSync('python3', ['-c', PY, f, q], { encoding: 'utf8' }));
      const db = H.findSqlite(svc.dir).find((f) => sql(f, "SELECT name FROM sqlite_master WHERE type='table' AND name='rsvps'").length);
      for (const [n, t] of TIMES) sql(db, `UPDATE rsvps SET created = ${t}, updated = ${t} WHERE name = '${n.replace(/'/g, "''")}'`);
      console.log(JSON.stringify({ times: sql(db, 'SELECT rowid, name, yes, created, updated FROM rsvps ORDER BY created ASC, rowid ASC') }));
    }
    // the host's list
    const hctx = await phone(TZ); const hp = await hctx.newPage(); hp.on('pageerror', (e) => errs.push('host: ' + e.message));
    await hctx.route(/\/api\/guests/, async (route) => {
      const res = await route.fetch(); const j = await res.json(); if (j && j.ok) j.now = LAST;
      await route.fulfill({ response: res, body: JSON.stringify(j) });
    });
    await hp.goto(hostUrl.replace(/^https?:\/\/[^/]+/, PAGES));
    await hp.waitForSelector('.wbr-totals', { timeout: 10000 }); await hp.waitForTimeout(500);
    await hp.screenshot({ path: OUT + '/host-top.png' });
    await hp.evaluate(() => { const s = document.querySelector('.wbr-totals'); window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - 12); });
    await hp.waitForTimeout(400); await hp.screenshot({ path: OUT + '/host-list.png' });
    console.log(JSON.stringify({ sworn: await hp.textContent('.wbr-swornsum') }));
  } finally {
    console.log(JSON.stringify({ errs }));
    await b.close(); child.kill('SIGTERM'); await svc.stop();
  }
})().catch((e) => { console.error(e); process.exit(1); });
