// "A Letter from Tuscany": the whole path on a phone (390 x 844), all local, with screenshots and a contact sheet.
//   NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/walk_wed.mjs [OUT]      (H=664 W=390 for another screen)
//   …walk_wed.mjs --serve    only starts the service (8861) and the pages (8862), makes a sample site of each product and prints
//                            the addresses to open; stays up until Ctrl+C / kill <pid>
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, call, sleep, SERVICE_DIR } from '../../../service/test/helpers.mjs';
const REPO = path.join(SERVICE_DIR, '..'), DIR = '/product/wedding-tuscany-1-2026-12-26/';
const SERVE = process.argv.includes('--serve');
const OUT = process.argv.slice(2).find((a) => a[0] !== '-') || path.join(REPO, '_wip/wedding-1/out/shots');
const errs = [];
let svc, child, browser, n = 0;
const names = [];

const windowStub = {}; new Function('window', fs.readFileSync(path.join(REPO, DIR, 'design.js'), 'utf8'))(windowStub);
const sample = windowStub.WBDesign.sample;
async function made(order, product, level) {
  const h = (await call(svc.url, 'POST', '/api/activate', { order, product })).body.links[0].hash;
  await call(svc.url, 'POST', '/api/open/' + h, null);
  const s = sample(level);
  return { hash: h, ...(await call(svc.url, 'POST', '/api/site', { hash: h, date: s.date, data: s.data })).body };
}
try {
  svc = await startService({ port: 8861, vars: { VERIFIER: 'mock', STAGE: 'walk-wed' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=8862', '--root=' + REPO, '--keys=' + svc.url], { stdio: 'ignore' });
  const P = 'http://127.0.0.1:8862';
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  if (SERVE) {
    const a = await made('1000000951', 'save-the-date-1', 1), b = await made('1000000953', 'wedding-site-1', 2), Q = P + DIR;
    console.log(`pid ${process.pid} — the pages look for the service on 8787; first run this once in the browser console on ${P} :
    localStorage.setItem('wb.serviceUrl', '${svc.url}')
demo, website         ${Q}
demo, save the date   ${Q}?level=1
buyer, save the date  ${Q}personalize-d6sv.html?new=1    order 1000000951 (has a sample page) or 1000000952 (new)
buyer, website        ${Q}personalize-w9tk.html?new=1    order 1000000953 (has a sample page) or 1000000954, 1000000955 (new)
guest, website        ${Q}#w=${b.site}
guest, save the date  ${Q}#w=${a.site}
edit, website         ${Q}edit.html#s=${b.site}&k=${b.edit}
edit, save the date   ${Q}edit.html#s=${a.site}&k=${a.edit}`);
    await new Promise((ok) => { process.on('SIGINT', ok); process.on('SIGTERM', ok); });
  } else {
    fs.mkdirSync(OUT, { recursive: true });
    for (const f of fs.readdirSync(OUT)) if (/\.(png|jpg)$/.test(f)) fs.unlinkSync(path.join(OUT, f));
    const pw = createRequire(import.meta.url)('playwright');
    browser = await pw.chromium.launch();
    const W = Number(process.env.W) || 390, phone = W < 700;
    const page = async (who) => {
      const c = await browser.newContext({ viewport: { width: W, height: Number(process.env.H) || 844 }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone, reducedMotion: 'no-preference' });
      await c.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
      const p = await c.newPage(); p.on('response', (r) => { const u = r.url().split('?')[0].split('#')[0]; /* by design: the personal address /<hash> is served by 404.html; POST /api/site answers 400 bad_date while there is no site yet */ if (r.status() >= 400 && !/:\d+\/[\w-]{22}$/.test(u) && !(r.status() === 400 && /\/api\/site$/.test(u))) errs.push(who + ': ' + r.status() + ' ' + r.request().method() + ' ' + r.url().split('?')[0].split('#')[0]); }); p.on('pageerror', (e) => errs.push(who + ': ' + e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/status of (404|400)/.test(m.text())) errs.push(who + ': ' + m.text()); });
      return p;
    };
    // In a picture the links read as they will on the live site (the local address means nothing to a buyer); put back right after, the walk goes on using them.
    const live = (p, on) => p.evaluate(([from, to]) => {
      document.querySelectorAll('input,textarea').forEach((e) => { if (e.value.includes(from)) e.value = e.value.split(from).join(to); });
      const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) if (w.currentNode.data.includes(from)) w.currentNode.data = w.currentNode.data.split(from).join(to);
    }, on ? [P, 'https://wishberrystudiogifts.github.io'] : ['https://wishberrystudiogifts.github.io', P]);
    const shot = async (p, name, full) => {
      await sleep(350);
      const wide = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      if (wide > 0) errs.push(name + ': ' + wide + ' px wider than the screen');
      const small = await p.evaluate(() => [...document.querySelectorAll('button,a,input')].filter((e) => { const r = e.getBoundingClientRect(), t = e.type === 'checkbox' || (e.tagName === 'A' && getComputedStyle(e).display === 'inline'); return r.width && !t && r.height < 43.5; }).map((e) => (e.textContent || e.id).slice(0, 30)));
      if (small.length) errs.push(name + ': lower than 44 px: ' + small.join(' | '));
      const tiny = await p.evaluate(() => { const o = [], w = document.createTreeWalker(document.body, 4); while (w.nextNode()) { const e = w.currentNode.parentElement; if (!w.currentNode.data.trim() || e.closest('.wed-stage,script,style,.wed-sr') || !e.getClientRects().length) continue; const s = parseFloat(getComputedStyle(e).fontSize); if (s < 16) o.push(s + ' ' + w.currentNode.data.trim().slice(0, 30)); } return o; });
      if (tiny.length) errs.push(name + ': smaller than 16 px: ' + tiny.join(' | '));
      const f = String(++n).padStart(2, '0') + '-' + name + '.png'; names.push(f);
      await live(p, true); await p.screenshot({ path: path.join(OUT, f), fullPage: !!full }); await live(p, false);
    };
    const top = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 14); }, sel);
    const enter = async (p, entry, order) => { await p.goto(P + DIR + entry + '?new=1'); await p.fill('#wb-order', order); await p.click('#wb-gate button[type=submit]'); };

    // the couple makes the website
    const c = await page('couple');
    await enter(c, 'personalize-w9tk.html', '1000000954');
    await c.waitForSelector('.wedc-ask'); await shot(c, 'couple-first-question');
    await c.click('text=No — start our website'); await c.waitForSelector('#wedc-n1');
    const s = sample(2), d = s.data;
    // the sample wedding goes in the way the page itself keeps a draft; the typing is tested in service/test/wedding-pages.test.mjs
    await c.evaluate(({ s }) => { const x = JSON.parse(JSON.stringify(s.data)); x.days = x.days.map((y, i) => ({ ...y, rows: x.plan.filter((r) => r.d === i) })); delete x.plan; x.off = {}; localStorage.setItem('wedDraft-wedding-site-1', JSON.stringify({ v: null, date: s.date, d: x })); }, { s });
    await c.reload(); await c.waitForSelector('.wedc-ask'); await c.click('text=No — start our website'); await c.waitForSelector('#wedc-n1'); await sleep(1800);
    await shot(c, 'couple-top');
    await c.evaluate(() => document.querySelectorAll('.wedc-step').forEach((x) => { x.open = true; }));
    await top(c, '.wedc-step:nth-of-type(3)'); await shot(c, 'couple-weekend');
    await top(c, '.wedc-step:nth-of-type(5)'); await shot(c, 'couple-good-to-know');
    if (phone) { await c.click('.wedc-see'); await shot(c, 'couple-preview'); await c.click('.wedc-back'); }
    await c.click('.wedc-bar .wedc-primary'); await c.waitForSelector('#wedc-guest'); await sleep(900);
    await shot(c, 'couple-links');
    await top(c, '.wedc-keep'); await shot(c, 'couple-links-2');
    const link = await c.inputValue('#wedc-guest'), host = await c.getAttribute('#wedc-guests', 'href');

    // a guest
    const g = await page('guest');
    await g.goto(link); await g.waitForSelector('.wed-tap'); await sleep(900); await shot(g, 'guest-sealed');
    await g.click('.wed-open'); await g.waitForSelector('.wed-opened'); await sleep(900); await shot(g, 'guest-card-buttons');
    await g.click('text=The details'); await sleep(900); await shot(g, 'guest-sections-top');
    for (const k of ['days', 'venue', 'travel', 'faq', 'gifts']) { await top(g, '#wed-' + k); await shot(g, 'guest-' + k); }
    await top(g, '#wed-rsvp'); await g.fill('.wbr-form input', 'Emma Wright'); await g.click('.wbr-yes'); await g.click('.wbr-step >> nth=1'); await g.fill('.wbr-wish', 'One vegetarian, and two seats on the shuttle please!');
    await top(g, '#wed-rsvp'); await shot(g, 'guest-rsvp-form');
    await g.click('.wbr-send'); await g.waitForSelector('.wbr-done:visible'); await sleep(800); await shot(g, 'guest-reply-done');
    await shot(g, 'guest-whole-page', true);
    // more guests answer, so the picture of the guest list shows a list (28 Dec 2026: with one reply it proved little) — each in a browser of their own
    for (const [nm, yes, k, wish] of [['Olivia & James Carter', 1, 2, 'No shellfish for James, please'], ['Noah Bennett', 1, 1, ''], ['Ava Thompson', 0, 0, 'So sorry to miss it — we’ll be at my sister’s graduation'], ['Liam & Grace Sullivan', 1, 2, ''], ['Mia Rossi', 1, 3, 'Two adults and one little one (high chair?)'], ['Ethan Clarke', 1, 1, 'Gluten-free'], ['Charlotte Hughes', 0, 0, '']]) {
      const q = await page('guest+'); await q.goto(link); await q.waitForSelector('.wed-tap'); await q.click('.wed-open'); await q.waitForSelector('.wed-opened'); await top(q, '#wed-rsvp');
      await q.fill('.wbr-form input', nm); await q.click(yes ? '.wbr-yes' : '.wbr-no'); for (let i = 1; i < k; i++) await q.click('.wbr-step >> nth=1'); if (wish) await q.fill('.wbr-wish', wish);
      await q.click('.wbr-send'); await q.waitForSelector('.wbr-done:visible'); await q.context().close();
    }
    const h = await page('host'); await h.goto(host); await h.waitForSelector('.wbr-totals'); n++; await live(h, true); await h.screenshot({ path: path.join(OUT, String(n) + '-guest-list.png') }); names.push(n + '-guest-list.png');

    // the save the date
    const std = await made('1000000952', 'save-the-date-1', 1);
    const e = await page('couple 1'); await e.goto(P + DIR + 'edit.html#s=' + std.site + '&k=' + std.edit); await e.waitForSelector('#wedc-n1'); await sleep(1500); await shot(e, 'std-couple', true);
    const t = await page('guest 1'); await t.goto(P + DIR + '#w=' + std.site); await t.waitForSelector('.wed-tap'); await sleep(700);
    await t.click('.wed-open'); await t.waitForSelector('.wed-opened'); await sleep(900); await shot(t, 'std-card');
    await top(t, '.wed-rest'); await shot(t, 'std-below');
    // the demo
    const q = await page('demo'); await q.goto(P + DIR); await q.waitForSelector('.wed-tap'); await sleep(700); await shot(q, 'demo-sealed');
    await q.click('.wed-open'); await q.waitForSelector('.wed-opened'); await sleep(900); await shot(q, 'demo-open');
    const bytes = await q.evaluate(() => performance.getEntriesByType('resource').reduce((a, r) => a + r.encodedBodySize, 0));
    execFileSync('montage', ['-label', '%t', ...names.filter((x) => !/whole-page|std-couple/.test(x)).map((x) => path.join(OUT, x)), '-tile', '6x', '-geometry', '360x+14+14', '-pointsize', '20', '-background', '#ffffff', '-quality', '82', path.join(OUT, 'contact-sheet.jpg')]);
    console.log(JSON.stringify({ errs, link, host, firstLoadKB: Math.round(bytes / 1024), shots: names.length, out: OUT }, null, 1));
  }
} finally {
  if (browser) await browser.close();
  if (child) child.kill('SIGTERM');
  if (svc) await svc.stop();
}
