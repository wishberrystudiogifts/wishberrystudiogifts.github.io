// Browser test of the WEDDING WEBSITE pages (26 Dec 2026, shared/wedding.js + "A Letter from Tuscany"), phone 390 px, all local.
//   node service/test/wedding-pages.test.mjs
// The couple makes a site by typing -> a guest opens it and replies -> the couple changes it with the edit link -> the guest sees the
// change under the same link -> nobody overwrites the other one -> a save the date becomes the whole website with its link and replies
// -> the demo sends nothing. Texts are shown as text, never as HTML.
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { startService, call, check, section, summary, sleep, SERVICE_DIR } from './helpers.mjs';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch (e) { console.log('Playwright is not installed here.'); process.exit(2); }
const DIR = '/product/wedding-tuscany-1-2026-12-26/', ID = '[A-Za-z0-9_-]{22}';
const PORT = 8872, P = 'http://127.0.0.1:' + PORT;
const day = (n) => new Date(Date.now() + n * 86400000).toISOString().slice(0, 10);
const long = (iso) => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
const D1 = day(200), D2 = day(207), EVE = day(199);

let browser, svc, child;
const errors = [];
async function phone(opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: opts.h || 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, reducedMotion: opts.reduce ? 'reduce' : 'no-preference', acceptDownloads: true });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.addInitScript((u) => { try { localStorage.setItem('wb.serviceUrl', u); } catch (e) {} }, svc.url);
  if (opts.listing !== undefined) await ctx.route(/\/shared\/config\.js/, async (r) => { const x = await r.fetch(); await r.fulfill({ response: x, body: (await x.text()) + "\nWB_CONFIG.products['wedding-site-1'].listingUrl = '" + opts.listing + "';" }); });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  p.api = []; p.on('request', (r) => { if (r.url().startsWith(svc.url)) p.api.push(r.method() + ' ' + r.url().slice(svc.url.length)); });
  return p;
}
async function enter(p, entry, order) {
  await p.goto(P + DIR + entry + '?new=1');
  await p.fill('#wb-order', order);
  await p.click('#wb-gate button[type=submit]');
}
async function openEnvelope(p, link) {
  await p.goto(link);
  await p.waitForSelector('.wed-tap', { timeout: 15000 });
  await p.click('.wed-open');
  await p.waitForSelector('.wed-opened', { timeout: 15000 });
}
async function reply(p, name, note) {
  await p.fill('.wbr-form input.wbr-input', name); await p.click('.wbr-yes');
  if (note) await p.fill('.wbr-wish', note);
  await p.click('.wbr-send'); await p.waitForSelector('.wbr-done', { state: 'visible', timeout: 10000 });
}
const saveIt = async (p) => { await p.click('.wedc-bar .wedc-primary'); await p.waitForSelector('.wedc-ok', { timeout: 10000 }); await p.waitForFunction(() => /^Saved/.test(document.querySelector('.wedc-state').textContent)); };
const openAll = (p) => p.evaluate(() => document.querySelectorAll('.wedc-step').forEach((d) => { d.open = true; }));
const text = (p, s) => p.textContent(s);
const has = async (p, s) => (await p.locator(s).count()) > 0;
const noSideways = (p) => p.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);

try {
  svc = await startService({ port: 8871, vars: { VERIFIER: 'mock', STAGE: 'e2e-wed' } });
  child = spawn('node', [path.join(SERVICE_DIR, 'tools', 'pages-server.mjs'), '--port=' + PORT, '--root=' + path.join(SERVICE_DIR, '..'), '--keys=' + svc.url], { stdio: 'ignore' });
  for (let i = 0; i < 40; i++) { try { await fetch(P + '/shared/config.js'); break; } catch (e) { await sleep(250); } }
  try { browser = await pw.chromium.launch(); } catch (e) { browser = await pw.chromium.launch({ executablePath: '/usr/bin/google-chrome' }); }

  section('the couple makes the website by filling in the form');
  const c = await phone();
  await enter(c, 'personalize-w9tk.html', '1000000953');
  await c.waitForSelector('#wedc-n1', { timeout: 15000 });
  check('after the order number comes the form itself, no question in between', !(await has(c, '.wedc-ask')) && /buy a save the date from us before/.test(await text(c, '.wedc-old')));
  await c.fill('#wedc-n1', 'Typed'); await c.click('text=Keep its link'); await c.waitForSelector('.wedc-ask');
  check('the quiet link asks for the earlier edit link', /Already sent a save the date with us\?/.test(await text(c, '.wedc-ask')));
  await c.click('.wedc-wide'); await c.waitForSelector('#wedc-n1');
  check('...and the way back keeps what was typed', (await c.inputValue('#wedc-n1')) === 'Typed');
  await c.fill('#wedc-n1', '');
  await c.click('.wedc-bar .wedc-primary');
  check('without names nothing is made, the form says what is missing', /write a name/.test(await text(c, '#wedc-n1-err')) && !(await has(c, '#wedc-guest')));
  await c.fill('#wedc-n1', 'Sofia'); await c.fill('#wedc-n2', '<b>Luca</b>');
  await c.click('.wedc-bar .wedc-primary');
  check('the date is required', /choose the date/.test(await text(c, '#wedc-date-err')));
  await openAll(c);
  await c.fill('#wedc-date', D1); await c.fill('#wedc-time', '17:00');
  await c.fill('#wedc-city', 'Castellina in Chianti, Tuscany'); await c.fill('#wedc-venue', 'Villa Le Fontanelle'); await c.fill('#wedc-addr', 'Castellina in Chianti, Siena, Italy');
  await c.fill('#wedc-welcome', 'Hello <img src=x onerror="window.__bad=1">\n\nSecond paragraph');
  // two days with their lines
  const d0 = c.locator('.wedc-card').first();
  await d0.locator('input[type=date]').fill(EVE); await d0.locator('.wedc-field .wedc-input').nth(1).fill('Welcome evening');
  await d0.locator('input[type=time]').fill('18:30'); await d0.locator('.wedc-prow .wedc-input').nth(1).fill('Aperitivo'); await d0.locator('.wedc-prow .wedc-input').nth(2).fill('The piazza');
  await c.click('text=+ Add a day');
  const d1 = c.locator('.wedc-card').nth(1);
  check('a new day starts on the next date', (await d1.locator('input[type=date]').inputValue()) === D1);
  await d1.locator('.wedc-chip', { hasText: 'Ceremony' }).click();
  await c.locator('.wedc-card').nth(1).locator('input[type=time]').fill('17:00');
  await c.click('text=+ Add a card');
  await c.locator('[id^="wedc-h-"].wedc-input').fill('Where to stay'); await c.locator('[id^="wedc-text-"].wedc-input').fill('Borgo Le Vigne'); await c.locator('[id^="wedc-linkUrl-"].wedc-input').fill('http://insecure.example.com');
  await c.fill('#wedc-dress', 'Summer formal');
  await c.click('text=Is there parking at the venue?');
  await c.locator('[id^="wedc-a-"].wedc-input').fill('Yes, by the gate.');
  await c.click('text=What will the weather be like?');   // a question left without an answer
  await c.fill('#wedc-gifts', 'Your presence is our present.'); await c.fill('#wedc-giftsUrl', 'example.com/fund');
  await c.fill('#wedc-rsvpBy', day(120));
  await c.click('.wedc-bar .wedc-primary');
  check('an address that is not https is refused in place', /starting with https/.test(await text(c, '[id^="wedc-linkUrl-"][id$="-err"]')) && !(await has(c, '#wedc-guest')));
  await c.locator('[id^="wedc-linkUrl-"].wedc-input').fill('https://inn.example.com/rooms');
  await sleep(700);
  const pv = c.frames().find((f) => /preview=1/.test(f.url()));
  check('the preview shows what is being typed', /Welcome evening/.test(await pv.textContent('#wed-days')) && /SOFIA|Sofia/.test(await pv.textContent('.wed-stage')));
  check('...and its reply form sends nothing', /preview — nothing is sent/.test(await pv.textContent('.wbr-privacy')));
  await saveIt(c);
  const guestLink = await c.inputValue('#wedc-guest'), editLink = await c.inputValue('#wedc-edit'), listLink = await c.getAttribute('#wedc-guests', 'href');
  check('the guest link: …/#w=<site>', new RegExp('^' + P + DIR + '#w=' + ID + '$').test(guestLink), guestLink);
  check('the edit link: …/edit.html#s=…&k=…', new RegExp('^' + P + DIR + 'edit\\.html#s=' + ID + '&k=' + ID + '$').test(editLink), editLink);
  check('the guest list link', new RegExp('/shared/guests\\.html#e=' + ID + '&k=' + ID + '&w=wedding$').test(listLink), listLink);
  const mail = await c.getAttribute('.wedc-keep a', 'href');
  check('"Email it to myself" carries the edit link', mail.startsWith('mailto:?') && decodeURIComponent(mail).includes(editLink));
  check('a hint says what to do when no mail app opens', /no mail app/.test(await c.textContent('.wedc-nomail')));
  check('on a phone the web-mail buttons stay away (there "Email" opens the mail app)', await c.locator('.wedc-webmail').count() === 0);
  check('the guest link holds neither the edit key nor the host key', !guestLink.includes(/k=(.+)$/.exec(editLink)[1]) && !guestLink.includes(/k=([^&]+)/.exec(listLink)[1]));
  check('the form fits the phone', await noSideways(c));
  const stored = (await call(svc.url, 'GET', '/api/site/' + /w=(.+)$/.exec(guestLink)[1])).body;
  check('the schedule is stored as days + plan', stored.data.days.length === 2 && stored.data.plan.length === 2 && stored.data.plan[1].d === 1, stored.data);

  section('the photo of the two');
  // a large noisy picture with a place hidden in it, as a phone makes it
  const raw = Buffer.from(await c.evaluate(async () => {
    const k = document.createElement('canvas'); k.width = 3000; k.height = 2000; const x = k.getContext('2d'), d = x.createImageData(3000, 2000);
    for (let i = 0; i < d.data.length; i += 4) { d.data[i] = 90 + Math.random() * 120; d.data[i + 1] = 80 + Math.random() * 110; d.data[i + 2] = i % 200; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0);
    const b = await new Promise((r) => k.toBlob(r, 'image/jpeg', .9)), u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s);
  }), 'base64');
  const exif = Buffer.from('Exif\0\0MM\0*\0\0\0\b\0\0GPS 43.4710 N 11.2860 E', 'latin1'), app1 = Buffer.concat([Buffer.from([0xff, 0xe1, 0, exif.length + 2]), exif]);
  const phonePic = { name: 'IMG_1.jpg', mimeType: 'image/jpeg', buffer: Buffer.concat([raw.subarray(0, 2), app1, raw.subarray(2)]) };
  const photoAt = (l) => svc.url + '/api/site/' + /w=(.+)$/.exec(l)[1] + '/photo';
  await c.setInputFiles('#wedc-photo', { name: 'x.jpg', mimeType: 'image/jpeg', buffer: Buffer.from('not a picture') });
  await c.waitForSelector('.wedc-photo .wedc-err:not([hidden])');
  check('a file that is no picture is refused in place', /choose a JPG or PNG/.test(await text(c, '.wedc-photo .wedc-err')) && !(await c.isVisible('.wedc-photoimg')));
  c.api.length = 0;
  await c.setInputFiles('#wedc-photo', phonePic); await c.waitForSelector('.wedc-photoimg:not([hidden])', { timeout: 60000 }); await sleep(500);
  check('the chosen photo is shown in the form and in the preview, nothing is sent yet', (await pv.locator('#wed-welcome > .wed-photo img').count()) === 1 && c.api.length === 0, c.api);
  check('the note about the location', /We resize it in your browser; location data is removed\./.test(await text(c, '.wedc-photo')));
  await saveIt(c);
  const kept = Buffer.from(await (await fetch(photoAt(guestLink))).arrayBuffer());
  check('what was sent: a JPEG of at most 300 KB, without the place', phonePic.buffer.length > 400000 && kept[0] === 0xff && kept[1] === 0xd8 && kept.length <= 307200 && !kept.includes('GPS') && !kept.includes('Exif'), [phonePic.buffer.length, kept.length]);

  section('a guest opens it');
  const g = await phone();
  await openEnvelope(g, guestLink);
  check('the sheet under the card: day, hour, place', (await text(g, '.wed-w1')) === long(D1) + ' · 5:00 PM' && /Villa Le Fontanelle, Castellina in Chianti/.test(await text(g, '.wed-w2')), await text(g, '.wed-when'));
  const btns = await g.locator('.wed-btns .wed-btn').allTextContents();
  check('buttons RSVP / Add to calendar / Directions', btns.join() === 'RSVP,Add to calendar,Directions', btns);
  check('names with markup are shown as text', (await text(g, '.wed-stage')).includes('<b>Luca</b>') && !(await has(g, '.wed b')));
  check('the welcome note is text too, with its line breaks', (await text(g, '#wed-welcome .wed-text')).includes('<img src=x') && !(await has(g, '#wed-welcome .wed-text img')) && !(await g.evaluate(() => window.__bad)));
  const order = await g.locator('.wed-panel').evaluateAll((a) => a.map((x) => x.id.slice(4)));
  check('sections in the agreed order; empty ones (story) are not there', order.join() === 'welcome,countdown,days,venue,travel,dress,faq,gifts,rsvp', order);
  check('the countdown', /^(199|200)$/.test(await text(g, '.wed-big')), await text(g, '.wed-big'));
  const sched = await text(g, '#wed-days');
  check('the schedule by day', /Welcome evening/.test(sched) && /6:30 PM\s*Aperitivo\s*The piazza/.test(sched) && /5:00 PM\s*Ceremony/.test(sched), sched);
  const qa = await text(g, '#wed-faq');
  check('a question without an answer is not shown', /parking/.test(qa) && !/weather/.test(qa), qa);
  const hrefs = await g.locator('.wed-rest a').evaluateAll((a) => a.map((x) => x.href));
  check('links only to https', hrefs.length >= 3 && hrefs.every((h) => h.startsWith('https://')) && hrefs.includes('https://example.com/fund') && hrefs.includes('https://inn.example.com/rooms'), hrefs);
  await g.locator('.wed-photo').scrollIntoViewIfNeeded();
  await g.waitForFunction(() => { const i = document.querySelector('.wed-photo img'); return i && i.complete && i.naturalWidth > 0; });
  const ph = await g.evaluate(() => { const f = document.querySelector('.wed-photo'), i = f.firstChild, r = i.getBoundingClientRect(); return { first: f.parentNode.id === 'wed-welcome' && f.parentNode.firstChild === f, alt: i.alt, w: i.naturalWidth, h: i.naturalHeight, ratio: r.width / r.height, tall: r.height / innerHeight, lazy: i.loading }; });
  check('the photo stands at the top of the welcome, whole and at most 1600 px', ph.first && ph.alt === 'Sofia & <b>Luca</b>' && Math.max(ph.w, ph.h) <= 1600 && Math.abs(ph.ratio - ph.w / ph.h) < .02 && ph.tall <= .625 && ph.lazy === 'lazy', ph);
  if (process.env.SHOTS) await g.screenshot({ path: process.env.SHOTS + '/photo2.png' });
  check('the page fits the phone', await noSideways(g));
  await g.click('text=Add to calendar');
  const [dl] = await Promise.all([g.waitForEvent('download'), g.click('text=Apple or Outlook calendar')]);
  const ics = (await import('node:fs')).readFileSync(await dl.path(), 'utf8');
  check('the calendar entry is a whole day (no wrong hour in another time zone)', ics.includes('DTSTART;VALUE=DATE:' + D1.replace(/-/g, '')) && /SUMMARY:.*5:00 PM/.test(ics) && ics.split('\r\n').every((l) => Buffer.byteLength(l) <= 75), ics);
  await g.click('.wed-dialog .wed-again');

  section('the guest replies');
  await g.click('.wed-btns >> text=RSVP'); await sleep(700);
  check('the field: "Meal choice, allergies or a note", 200 characters', (await text(g, 'label[for^="wbr-wish-"]')) === 'Meal choice, allergies or a note' && (await g.getAttribute('.wbr-wish', 'maxlength')) === '200');
  check('the privacy line speaks of the couple and the wedding', /Only Sofia & <b>Luca<\/b> see your reply\. It is deleted 60 days after the wedding\./.test(await text(g, '.wbr-privacy')), await text(g, '.wbr-privacy'));
  await reply(g, 'Emma', 'Fish, no nuts'); await sleep(900);
  const done = await g.evaluate(() => { const t = document.querySelector('.wbr-done .wbr-title').getBoundingClientRect(), m = document.querySelector('.wbr-madeby').getBoundingClientRect(); return { top: t.top, m: m.top, t: document.querySelector('.wbr-done').textContent }; });
  check('their own answer first and in sight, then the quiet line', /^See you there, Emma!/.test(done.t) && done.top > 0 && done.top < 844 && done.m > done.top && /Made by Wishberry Studio/.test(done.t) && !/Etsy/.test(done.t), done);
  const l1 = (await call(svc.url, 'POST', '/api/guests', { event: /e=([^&]+)/.exec(listLink)[1], key: /k=([^&]+)/.exec(listLink)[1] })).body;
  check('the reply is on the guest list', l1.totals.people === 1 && l1.replies[0].wish === 'Fish, no nuts', l1);
  const h = await phone(); await h.goto(listLink); await h.waitForSelector('.wbr-totals');
  check('the couple sees it on their guest list page', /Emma/.test(await text(h, '#wbr-host')));
  const say = (n, name, yes, wish) => call(svc.url, 'POST', '/api/rsvp/' + /e=([^&]+)/.exec(listLink)[1], { g: ('note' + n + 'x'.repeat(22)).slice(0, 22), name, yes, n: 1, wish });
  await say(1, 'Olivia', true, ''); await say(2, 'Henry', false, 'So sorry, we are away');
  await h.click('text=Refresh'); await h.waitForFunction(() => document.querySelectorAll('.wbr-row').length === 3);
  const tot = await h.locator('.wbr-total').allTextContents(), words = await text(h, '#wbr-host');
  check('at the top: coming, can\'t come, with a note', tot.join('|') === '2people coming|1can’t come|2with a note', tot);
  check('it speaks of notes and the wedding, not of wishes and a party', /names and notes are deleted on .*60 days after the wedding/.test(words) && !/wish|party/i.test(words), words);
  await h.check('.wbr-only input');
  const shown = () => h.locator('.wbr-row:visible .wbr-name').allTextContents();
  check('"Show only replies with a note"', (await shown()).join() === 'Henry,Emma', await shown());
  await h.click('text=Refresh'); await sleep(700);
  check('...stays on when the list refreshes', (await h.isChecked('.wbr-only input')) && (await shown()).length === 2);
  await h.uncheck('.wbr-only input');
  check('...and off again: everybody', (await shown()).length === 3);
  check('the guest list page fits the phone', await noSideways(h));
  if (process.env.SHOTS) await h.screenshot({ path: process.env.SHOTS + '/guests.png', fullPage: true });
  const bare = await phone(); await bare.goto(listLink.replace('&w=wedding', '')); await bare.waitForSelector('.wbr-totals');
  check('the same words when the link lost its ending', /with a note/.test(await text(bare, '#wbr-host')) && !/wish|party/i.test(await text(bare, '#wbr-host')));
  await bare.goto('about:blank'); await bare.goto(P + '/shared/guests.html#e=' + 'B'.repeat(22) + '&k=' + 'C'.repeat(22) + '&w=wedding'); await bare.waitForSelector('text=isn’t available');
  check('a list that is gone: "days after the wedding"', /60 days after the wedding/.test(await text(bare, '#wbr-host')));
  await g.reload(); await g.waitForSelector('.wed-opened');
  check('coming back: straight to the card and the sections, with the answer given', !(await g.isVisible('.wed-tap')) && /Your answer so far: coming/.test(await text(g, '.wed-mine')));
  await g.click('text=Watch the opening again'); await g.waitForSelector('.wed-opening'); await g.waitForSelector('.wed-opened');
  check('"Watch the opening again" works', await g.isVisible('.wed-sheet'));

  section('the couple changes it with the edit link alone');
  const e = await phone(), e2 = await phone();   // two phones, one couple
  await e.goto(editLink); await e.waitForSelector('#wedc-n1'); await e2.goto(editLink); await e2.waitForSelector('#wedc-n1');
  check('the form holds what was saved', (await e.inputValue('#wedc-n2')) === '<b>Luca</b>' && (await e.inputValue('#wedc-date')) === D1 && (await e.locator('.wedc-prow').count()) === 2);
  await openAll(e);
  await e.fill('#wedc-n2', 'Luca'); await e.fill('#wedc-date', D2); await e.fill('#wedc-story', 'We met in line for coffee.');
  await e.locator('.wedc-prow').first().locator('.wedc-input').nth(1).fill('Pizza night');
  check('the photo is in the form of the edit link', /photo\?v=/.test(await e.getAttribute('.wedc-photoimg', 'src')));
  await e.uncheck('[data-off=welcome]');
  await e.uncheck('[data-off=gifts]'); await e.uncheck('[data-off=madeBy]');
  await saveIt(e);
  check('the links are the same as before', (await e.inputValue('#wedc-guest')) === guestLink && (await e.inputValue('#wedc-edit')) === editLink);
  await g.goto('about:blank'); await g.goto(guestLink); await g.waitForSelector('.wed-opened');
  check('the guest sees the change under the same link', (await text(g, '.wed-w1')).startsWith(long(D2)) && /Pizza night/.test(await text(g, '#wed-days')) && /in line for coffee/.test(await text(g, '#wed-story')));
  check('a section that was switched off is gone', !(await has(g, '#wed-gifts')));
  check('without the welcome the photo opens the first section that is shown', (await g.evaluate(() => { const f = document.querySelector('.wed-photo'); return f.parentNode.id + (f.parentNode === document.querySelector('.wed-panel')); })) === 'wed-countdowntrue');
  check('the reply is still there', /coming/.test(await text(g, '.wed-mine')));
  await g.click('.wbr-yes'); await g.click('.wbr-send'); await g.waitForSelector('.wbr-done', { state: 'visible' });
  check('the "made by" line can be switched off', !(await has(g, '.wbr-madeby')));
  await openAll(e2);
  await e2.fill('#wedc-dress', 'Black tie'); await e2.click('.wedc-bar .wedc-primary');
  await e2.waitForSelector('.wedc-conflict:not([hidden])');
  const now = (await call(svc.url, 'GET', '/api/site/' + /w=(.+)$/.exec(guestLink)[1])).body;
  check('the other phone cannot save over it', now.data.dress === 'Summer formal' && now.data.n2 === 'Luca' && now.v === 3, now);
  await e2.click('.wedc-conflict button'); await e2.waitForFunction(() => document.getElementById('wedc-n2') && document.getElementById('wedc-n2').value === 'Luca');
  await openAll(e2); await e2.fill('#wedc-dress', 'Black tie'); await saveIt(e2);
  check('after loading the latest version it can', (await call(svc.url, 'GET', '/api/site/' + /w=(.+)$/.exec(guestLink)[1])).body.data.dress === 'Black tie');
  await e2.click('text=Remove photo');
  check('"Remove photo" waits for the save too', !(await e2.isVisible('.wedc-photoimg')) && (await fetch(photoAt(guestLink))).status === 200);
  await saveIt(e2);
  check('...then the photo is gone', (await fetch(photoAt(guestLink))).status === 404);
  await g.goto('about:blank'); await g.goto(guestLink); await g.waitForSelector('.wed-opened');
  check('...and the page has no empty frame', !(await has(g, '.wed-photo')));
  await e2.fill('#wedc-dress', 'Typed but not saved'); await e2.evaluate(() => { window.onbeforeunload = null; });
  e2.on('dialog', (x) => x.accept()); await e2.reload(); await e2.waitForSelector('#wedc-n1');
  check('words typed but not saved wait on the device', (await e2.inputValue('#wedc-dress')) === 'Typed but not saved' && /kept the changes/.test(await text(e2, '.wedc-note')));

  section('save the date → the whole website, same link');
  const s = await phone({ listing: 'https://example.com/listing/1' });
  await enter(s, 'personalize-d6sv.html', '1000000951'); await s.waitForSelector('#wedc-n1', { timeout: 15000 });
  const labels = await s.locator('.wedc-h').allTextContents();
  check('the save the date form is short: names, day, replies', labels.join() === 'The two of you,The day,Replies', labels);
  await s.fill('#wedc-n1', 'Mia'); await s.fill('#wedc-n2', 'Jonah'); await s.fill('#wedc-date', D1); await s.fill('#wedc-city', 'Tuscany');
  await s.setInputFiles('#wedc-photo', phonePic); await s.waitForSelector('.wedc-photoimg:not([hidden])', { timeout: 60000 });
  await s.route('**/photo?k=*', (r) => r.abort());
  await s.click('.wedc-bar .wedc-primary'); await s.waitForSelector('.wedc-saveerr:not([hidden])');
  check('the photo did not get through: the page is made, its links are there, the form says what to do', /words are saved, but the photo isn’t there yet/.test(await text(s, '.wedc-saveerr')) && (await has(s, '#wedc-edit')) && /Not saved/.test(await text(s, '.wedc-state')));
  await s.unroute('**/photo?k=*');
  await saveIt(s);
  check('...the next save sends it, on the very first page too', (await fetch(photoAt(await s.inputValue('#wedc-guest')))).status === 200);
  const sLink = await s.inputValue('#wedc-guest'), sEdit = await s.inputValue('#wedc-edit'), sList = await s.getAttribute('#wedc-guests', 'href');
  check('the quiet box with the way to the website listing', (await s.getAttribute('.wedc-up a', 'href')) === 'https://example.com/listing/1');
  const plain = await phone(); await plain.goto(sEdit); await plain.waitForSelector('#wedc-guest');
  // 29 Dec 2026: the website listing is published now, so a plain page follows shared/config.js; "not published" is its own case below
  const realUp = await plain.evaluate(() => (WB_CONFIG.products['wedding-site-1'] || {}).listingUrl || '');
  check('...on a plain page the box leads to the address in shared/config.js (no box while that address is empty)', realUp ? (await plain.getAttribute('.wedc-up a', 'href')) === realUp : !(await has(plain, '.wedc-up')), realUp);
  const unpub = await phone({ listing: '' }); await unpub.goto(sEdit); await unpub.waitForSelector('#wedc-guest');
  check('...not there while that listing is not published', !(await has(unpub, '.wedc-up')));
  const sg = await phone(); await openEnvelope(sg, sLink);
  check('the card says SAVE THE DATE; below only the days, the soft reply and "Formal invitation to follow"', /save the date/i.test(await text(sg, '.wed-stage')) && (await sg.locator('.wed-panel').evaluateAll((a) => a.map((x) => x.id).join())) === 'wed-countdown,wed-rsvp' && /Formal invitation to follow/.test(await text(sg, '.wed-rest')));
  check('the photo stands under the countdown', await sg.evaluate(() => document.querySelector('#wed-countdown').nextSibling === document.querySelector('.wed-photo')));
  if (process.env.SHOTS) { await sg.locator('.wed-photo').scrollIntoViewIfNeeded(); await sleep(600); await sg.screenshot({ path: process.env.SHOTS + '/photo1.png' }); await s.locator('.wedc-photo').scrollIntoViewIfNeeded(); await s.screenshot({ path: process.env.SHOTS + '/form.png' }); }
  check('its buttons', (await sg.locator('.wed-btns .wed-btn').allTextContents()).join() === 'Will you be there?,Add to calendar');
  await reply(sg, 'Noah');

  const u = await phone();
  await enter(u, 'personalize-w9tk.html', '1000000955'); await u.waitForSelector('#wedc-n1', { timeout: 15000 }); await u.click('text=Keep its link'); await u.waitForSelector('.wedc-ask');
  await u.fill('#wedc-paste', sLink); await u.click('text=Use the same link');
  check('the guest link is not taken for the edit link', /link for your guests/.test(await text(u, '.wedc-ask .wedc-err')));
  await u.fill('#wedc-paste', editLink); await u.click('text=Use the same link'); await u.waitForFunction(() => /already a whole/.test(document.querySelector('.wedc-ask .wedc-err').textContent));
  check('a page that already is a website is not "upgraded"', true);
  await u.fill('#wedc-paste', '  ' + sEdit + ' '); await u.click('text=Use the same link'); await u.waitForSelector('#wedc-n1');
  check('the form opens with the texts of the save the date, now with all groups', (await u.inputValue('#wedc-n1')) === 'Mia' && (await u.locator('.wedc-step').count()) === 7);
  check('the links stayed', (await u.inputValue('#wedc-guest')) === sLink && (await u.inputValue('#wedc-edit')) === sEdit && (await u.getAttribute('#wedc-guests', 'href')) === sList);
  await openAll(u); await u.fill('#wedc-welcome', 'See you in June'); await saveIt(u);
  await sg.goto('about:blank'); await sg.goto(sLink); await sg.waitForSelector('.wed-tap');
  check('a guest who saw the save the date gets the new opening', await sg.isVisible('.wed-tap') && !(await has(sg, '.wed-opened')));
  await sg.click('.wed-open'); await sg.waitForSelector('.wed-opened');
  check('...and the whole website, with the earlier answer', /See you in June/.test(await text(sg, '#wed-welcome')) && (await has(sg, '#wed-welcome > .wed-photo')) && /coming/.test(await text(sg, '.wed-mine')) && (await sg.inputValue('.wbr-form input.wbr-input')) === 'Noah');
  const l2 = (await call(svc.url, 'POST', '/api/guests', { event: /e=([^&]+)/.exec(sList)[1], key: /k=([^&]+)/.exec(sList)[1] })).body;
  check('the reply to the save the date is still on the list', l2.replies.length === 1 && l2.replies[0].name === 'Noah', l2);
  const back = await phone(); await enter(back, 'personalize-w9tk.html', '1000000955'); await back.waitForSelector('#wedc-n1', { timeout: 15000 });
  check('the page of the second purchase opens that site at once', (await back.inputValue('#wedc-guest')) === sLink);

  section('the demo (bare address)');
  const q = await phone({ h: 664, reduce: true });
  await openEnvelope(q, P + DIR);
  check('the whole sample wedding with the mark LIVE DEMO', /LIVE DEMO/.test(await text(q, '.wed-demo')) && /Sofia/.test(await text(q, '.wed-stage')) && (await q.locator('.wed-panel').count()) === 9, await q.locator('.wed-panel').count());
  check('no photo in the demo of a design without a sample one', (await q.evaluate(() => !WBDesign.samplePhoto)) === !(await has(q, '.wed-photo')));
  await reply(q, 'Chloe');
  check('its form says nothing was sent', /This is a demo — nothing was sent/.test(await text(q, '.wbr-done')));
  await q.goto(P + DIR + '?level=1'); await q.waitForSelector('.wed-tap'); await q.click('.wed-open'); await q.waitForSelector('.wed-opened');
  check('?level=1: the save the date', /save the date/i.test(await text(q, '.wed-stage')) && (await q.locator('.wed-panel').count()) === 2);
  check('the demo never called the service and left nothing on the device', q.api.length === 0 && (await q.evaluate(() => Object.keys(localStorage).join())) === 'wb.serviceUrl', q.api);
  const q2 = await phone({ reduce: true });
  await q2.route(/\/design\.js/, async (r) => { const x = await r.fetch(); await r.fulfill({ response: x, body: (await x.text()) + "\nWBDesign.samplePhoto = 'assets/preview.jpg';" }); });
  await openEnvelope(q2, P + DIR);
  check('a design that gives a sample photo shows it in the demo, still without the service', (await q2.getAttribute('#wed-welcome > .wed-photo img', 'src')) === 'assets/preview.jpg' && q2.api.length === 0);
  check('fits a 390 x 664 phone', await noSideways(q));

  section('links that cannot be opened');
  const x = await phone();
  const says = async (url, re) => { await x.goto('about:blank'); await x.goto(P + DIR + url); await x.waitForSelector('.wb-card h1'); return re.test(await text(x, '.wb-card')); };
  check('half a guest link is not taken for the demo', await says('#w=abc', /This link isn’t complete/));
  check('an unknown site', await says('#w=' + 'B'.repeat(22), /This page isn’t available/));
  check('half an edit link', await says('edit.html#s=abc', /This link isn’t complete/));
  check('a wrong edit key', await says('edit.html#' + /s=[^&]+/.exec(editLink)[0] + '&k=' + 'C'.repeat(22), /We can’t open this page/));
  const w = /w=(.+)$/.exec(guestLink)[1];
  await x.goto('about:blank'); await x.goto(P + DIR + '#w=' + w + '&fbclid=1'); await x.waitForSelector('.wed-tap');
  check('something a chat app adds to the link does no harm', true);
  check('no script errors on any page', errors.length === 0, errors);
} catch (e) {
  check('the test ran to the end', false, String(e && e.stack || e)); console.log(errors);
} finally {
  if (browser) await browser.close();
  if (child) child.kill('SIGTERM');
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
