// SAVE THE DATE (product save-the-date-1): the buyer's whole path on a phone, all local, with screenshots for the listing pictures.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/walk_std.mjs OUT
// Made 30 Dec 2026 from walk_wed.mjs: the couple opens the page with an order number, fills the form, makes the page; eight guests reply; the couple's guest list.
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { createRequire } from 'node:module';
import { startService, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const REPO = path.join(SERVICE_DIR, '..'), DIR = '/product/wedding-tuscany-1-2026-12-26/', OUT = process.argv[2] || '/tmp/walk-std'; fs.mkdirSync(OUT, { recursive: true });
const W = {}; new Function('window', fs.readFileSync(path.join(REPO, DIR, 'design.js'), 'utf8'))(W); const s = W.WBDesign.sample(1); let svc, child, browser; const errs = [];
try {
  svc = await startService({ port: 8866, vars: { VERIFIER: 'mock', STAGE: 'walk-std' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8867', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' });
  const P = 'http://127.0.0.1:8867'; for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  browser = await createRequire(import.meta.url)('playwright').chromium.launch();
  const page = async (who) => { const c = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'no-preference' }); await c.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url); const p = await c.newPage(); p.on('pageerror', (e) => { errs.push(who + ': ' + e.message); console.log('PAGEERROR', who, e.message, (e.stack || '').split('\n').slice(0, 4).join(' | ')); }); p.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE', who, m.text().slice(0, 300)); }); return p; };
  const live = (p, on) => p.evaluate(([from, to]) => { document.querySelectorAll('input,textarea').forEach((e) => { if (e.value.includes(from)) e.value = e.value.split(from).join(to); }); const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) if (w.currentNode.data.includes(from)) w.currentNode.data = w.currentNode.data.split(from).join(to); }, on ? [P, 'https://wishberrystudiogifts.github.io'] : ['https://wishberrystudiogifts.github.io', P]);
  const shot = async (p, name, full) => { await sleep(400); await live(p, true); await p.screenshot({ path: path.join(OUT, name + '.png'), fullPage: !!full }); await live(p, false); };
  const top = (p, sel) => p.evaluate((q) => { const e = document.querySelector(q); if (e) window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 14); return !!e; }, sel);

  const c = await page('couple'); await c.goto(P + DIR + 'personalize-d6sv.html?new=1'); await sleep(900); await shot(c, 's0-order-number');
  await c.fill('#wb-order', '1000000951'); await c.click('#wb-gate button[type=submit]'); await c.waitForSelector('#wedc-n1'); await shot(c, 's1-form-empty');
  // typed and chosen the way a buyer does it
  await c.evaluate(() => document.querySelectorAll('.wedc-step').forEach((x) => { x.open = true; })); await c.fill('#wedc-date', s.date); await c.fill('#wedc-city', s.data.city); await c.fill('#wedc-venue', s.data.venue);
  await c.fill('#wedc-n1', s.data.n1); await c.fill('#wedc-n2', s.data.n2); await c.fill('#wedc-intro', s.data.intro); await sleep(1500); await c.evaluate(() => { scrollTo(0, 0); const l = [...document.querySelectorAll('span')].find((e) => /Your personal link works until/.test(e.textContent)); window.__bar = l && l.parentElement; if (window.__bar) window.__bar.style.display = 'none'; }); await shot(c, 's2a-form-names'); await c.evaluate(() => { if (window.__bar) window.__bar.style.display = ''; });   // the picture of the form goes without the bar about the setup page's 30 days (read as "my purchase expires"); the description says it
  await c.setInputFiles('#wedc-photo', path.join(REPO, '_wip/wedding-1/src/par-za-sajt.jpg')); await sleep(1800);
  await c.evaluate(() => scrollTo(0, 0)); await shot(c, 's2-form-top');
  await c.evaluate(() => document.querySelectorAll('.wedc-step').forEach((x) => { x.open = true; })); await top(c, '.wedc-step'); await shot(c, 's3-form-fields'); await shot(c, 's3-form-full', true);
  await c.click('.wedc-see'); await shot(c, 's4-preview'); await c.click('.wedc-back');
  await c.click('.wedc-bar .wedc-primary'); await c.waitForSelector('#wedc-guest'); await sleep(900); await shot(c, 's5-links'); await top(c, '.wedc-keep'); await shot(c, 's6-edit-link'); await shot(c, 's6-links-full', true);
  await c.evaluate(() => { const e = [...document.querySelectorAll('h2,h3,h4,p,strong')].find((x) => /whole wedding website/i.test(x.textContent)); if (e) scrollTo(0, e.getBoundingClientRect().top + scrollY - 44); }); await shot(c, 's6b-upgrade');
  const link = await c.inputValue('#wedc-guest'), host = await c.getAttribute('#wedc-guests', 'href');
  const edit = await c.evaluate(() => { const i = [...document.querySelectorAll('input')].find((e) => /edit\.html#/.test(e.value)); return i ? i.value : ''; }), site = (link.match(/#w=([\w-]+)/) || [])[1], key = (edit.match(/[&#]k=([\w-]+)/) || [])[1];
  console.log('texts on the links page:', JSON.stringify(await c.evaluate(() => [...document.querySelectorAll('h2,h3,.wedc-keep h3,button,a')].map((e) => e.textContent.trim()).filter((t) => t && t.length < 70))));

  const g = await page('guest'); await g.goto(link); await g.waitForSelector('.wed-tap'); await sleep(900); await g.click('.wed-open'); await g.waitForSelector('.wed-opened'); await sleep(1200);
  await top(g, '#wed-rsvp'); await g.fill('.wbr-form input', 'Emma Wright'); await g.click('.wbr-yes'); await g.click('.wbr-step >> nth=1'); await g.fill('.wbr-wish', 'We are already looking at flights!'); await top(g, '#wed-rsvp'); await shot(g, 's7-reply-form');
  await g.click('.wbr-send'); await g.waitForSelector('.wbr-done:visible'); await sleep(800); await g.waitForFunction(() => !document.querySelector('.t-aside')).catch(() => {}); await sleep(1500); await shot(g, 's8-reply-done');
  for (const [nm, yes, k, wish] of [['Olivia & James Carter', 1, 2, 'Wouldn’t miss it for the world'], ['Noah Bennett', 1, 1, ''], ['Ava Thompson', 0, 0, 'So sorry — it is my sister’s graduation that weekend'], ['Liam & Grace Sullivan', 1, 2, ''], ['Mia Rossi', 1, 3, 'Two adults and one little one'], ['Ethan Clarke', 1, 1, 'Tuscany in June. Yes!'], ['Charlotte Hughes', 0, 0, '']]) {
    const q = await page('guest+'); await q.goto(link); await q.waitForSelector('.wed-tap'); await q.click('.wed-open'); await q.waitForSelector('.wed-opened'); await top(q, '#wed-rsvp');
    await q.fill('.wbr-form input', nm); await q.click(yes ? '.wbr-yes' : '.wbr-no'); for (let i = 1; i < k; i++) await q.click('.wbr-step >> nth=1'); if (wish) await q.fill('.wbr-wish', wish); await q.click('.wbr-send'); await q.waitForSelector('.wbr-done:visible'); await q.context().close();
  }
  // the buyer comes back with the same order number: the page must show the same links again (the edit link is not lost while the setup page is open)
  const back = await page('couple again'); await back.goto(P + DIR + 'personalize-d6sv.html?new=1'); await back.fill('#wb-order', '1000000951'); await back.click('#wb-gate button[type=submit]'); await back.waitForSelector('#wedc-n1'); await sleep(2500);
  const again = await back.evaluate(() => { const i = [...document.querySelectorAll('input')].find((e) => /edit\.html#/.test(e.value)); return i ? i.value : ''; }); console.log('COMING BACK: edit link shown again =', !!again && again === edit, '| names kept =', await back.inputValue('#wedc-n1'));
  const h = await page('host'); await h.goto(host); await h.waitForSelector('.wbr-totals'); await shot(h, 's9-guest-list'); await shot(h, 's9-guest-list-full', true);
  console.log(errs.length ? 'PROBLEMS:\n' + errs.join('\n') : 'no page errors'); console.log(fs.readdirSync(OUT).join(' '));
} finally { if (browser) await browser.close(); if (child) child.kill(); if (svc) await svc.stop(); }
