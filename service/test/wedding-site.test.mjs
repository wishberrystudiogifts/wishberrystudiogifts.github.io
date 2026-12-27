// API tests of the WEDDING WEBSITE (src/site.js, 25 Dec 2026). Everything local: an empty database, test orders only.
//   node service/test/wedding-site.test.mjs
import { execFileSync } from 'node:child_process';
import { startService, call, check, section, summary, sleep, findSqlite } from './helpers.mjs';

const ID_RE = /^[A-Za-z0-9_-]{22}$/;
const PY = 'import sqlite3,sys,json\nc=sqlite3.connect(sys.argv[1]);c.row_factory=sqlite3.Row\nrows=[dict(r) for r in c.execute(sys.argv[2])]\nc.commit()\nprint(json.dumps(rows))';
const sql = (file, q) => JSON.parse(execFileSync('python3', ['-c', PY, file, q], { encoding: 'utf8' }));
const day = (n) => new Date(Date.now() + n * 86400000).toISOString().slice(0, 10);
const gid = (n) => ('guest' + String(n).padStart(4, '0') + 'xxxxxxxxxxxxxxxxxxxx').slice(0, 22);
const order = (product) => ({ status: 'paid', products: [product] });
const OVERRIDES = {
  products: { 't-wed': { name: 't', rsvp: true, site: true }, 't-wed-short': { name: 't', rsvp: true, site: true, ttlHours: 0.0012 }, 't-full': { name: 't', rsvp: true, site: true, siteLevel: 2 }, 't-card': { name: 't', rsvp: true } },
  rsvp: { maxRepliesPerVisitorHour: 0, maxEventCallsPerVisitorHour: 0, maxListReadsPerVisitorHour: 0 },
  sites: { maxSavesPerVisitorHour: 0, maxReadsPerVisitorHour: 0 },
  mock: { orders: { 3100000001: order('t-wed'), 3100000002: order('t-wed'), 3100000003: order('t-card'), 3100000004: order('t-wed-short'), 3100000005: order('t-wed'), 3100000006: order('t-wed'), 3100000007: order('t-full'), 3100000008: order('t-full'), 3100000009: order('t-wed'), 3100000010: order('t-full'), 3100000011: order('t-wed') } },
};
const DATA = {
  names: 'Elena & Marco', story: 'We met in line for coffee.\n\nHe paid.', showStory: true,
  schedule: [{ day: 'Friday', time: '6:00 PM', what: 'Welcome aperitivo', where: 'Piazza' }, { day: 'Saturday', time: '4:30 PM', what: 'Ceremony', where: 'Villa garden' }],
  registryUrl: 'https://www.example.com/registry?id=7', meals: ['Fish', 'Pasta'],
};

let svc;
const start = (dir, extra) => startService({ port: 8811, persist: dir, vars: { VERIFIER: 'mock', STAGE: 'test', CONFIG_OVERRIDES: { ...OVERRIDES, ...(extra || {}) } } });
try {
  svc = await start();
  let serial = 0;
  const ip = () => ({ 'X-Test-IP': 'w' + (++serial) });
  const post = (p, body, h) => call(svc.url, 'POST', p, body, h || ip());
  const get = (p, h) => call(svc.url, 'GET', p, null, h || ip());
  const linkFor = async (o, product) => (await post('/api/activate', { order: o, product })).body.links[0].hash;
  const opened = async (o, product) => { const h = await linkFor(o, product); await post('/api/open/' + h, null); return h; };

  section('making the site');
  const h1 = await linkFor('3100000001', 't-wed');
  check('a product link that was never opened cannot make a site (410)', (await post('/api/site', { hash: h1, date: day(200), data: DATA })).status === 410);
  await post('/api/open/' + h1, null);
  check('no date -> 400 bad_date', (await post('/api/site', { hash: h1, data: DATA })).body.error === 'bad_date');
  const m = await post('/api/site', { hash: h1, date: day(200), data: DATA });
  const A = m.body;
  check('an opened link makes a site: four different ids of 22 characters', m.status === 200 && A.made === true && [A.site, A.edit, A.event, A.key].every((x) => ID_RE.test(x)) && new Set([A.site, A.edit, A.event, A.key, h1]).size === 5, A);
  const again = (await post('/api/site', { hash: h1, date: day(10), data: { names: 'Somebody else' } })).body;
  check('asking again gives the SAME site and never overwrites it', again.made === false && again.site === A.site && again.edit === A.edit && again.data.names === DATA.names && again.date === day(200), again);
  check('the guest list is the one of the same purchase (/api/event)', (await post('/api/event', { hash: h1 })).body.event === A.event);
  const h2 = await opened('3100000002', 't-wed');
  const B = (await post('/api/site', { hash: h2, date: day(100), data: {} })).body;
  check('another purchase gets another site', B.site !== A.site && B.edit !== A.edit);
  check('a product without "site": true -> 409 site_off', (await post('/api/site', { hash: await opened('3100000003', 't-card'), date: day(50) })).body.error === 'site_off');
  check('an unknown product link -> 404', (await post('/api/site', { hash: 'A'.repeat(22), date: day(50) })).status === 404);

  const far = await opened('3100000011', 't-wed'), farDate = async (n) => (await post('/api/site', { hash: far, date: day(n), data: {} })).body;
  check('a wedding more than 1100 days ahead -> 400 bad_date', (await farDate(1102)).error === 'bad_date' && (await post('/api/event', { hash: far, date: day(1102) })).body.error === 'bad_date');
  const FAR = await farDate(1095);
  check('a wedding three years ahead can have its save the date', FAR.made === true && FAR.date === day(1095), FAR);
  check('...its guest list takes the same date', (await post('/api/event', { hash: far, date: day(1095) })).status === 200);
  const move = async (n) => (await post('/api/site/save', { site: FAR.site, edit: FAR.edit, date: day(n), data: {} })).body;
  check('...and it can be moved, within the same limit', (await move(800)).date === day(800) && (await move(1099)).date === day(1099) && (await move(1102)).error === 'bad_date');
  const hc = await opened('3100000003', 't-card'), party = async (n) => (await post('/api/event', { hash: hc, date: day(n) }));
  check('every other product keeps its two years', (await party(729)).status === 200 && (await party(732)).body.error === 'bad_date');

  section('what a guest gets');
  const g = await get('/api/site/' + A.site);
  check('the guest reads the texts and the date', g.status === 200 && g.body.data.schedule[1].what === 'Ceremony' && g.body.data.story === DATA.story && g.body.date === day(200), g.body);
  check('...but neither the edit key nor the host key nor the product link', !g.text.includes(A.edit) && !g.text.includes(A.key) && !g.text.includes(h1));
  check('an unknown or malformed site -> 404', (await get('/api/site/' + 'B'.repeat(22))).status === 404 && (await get('/api/site/x')).status === 404);
  check('a guest can reply through the site\'s guest list', (await post('/api/rsvp/' + g.body.event, { g: gid(1), name: 'Ana', yes: true, n: 2, wish: 'Dinner: Fish' })).status === 200);

  section('changing it: the guests\' link stays the same');
  const s1 = await post('/api/site/save', { site: A.site, edit: A.edit, v: 1, date: day(207), data: { ...DATA, dress: 'Garden formal' } });
  check('a change is saved as version 2', s1.status === 200 && s1.body.v === 2, s1.body);
  const g2 = (await get('/api/site/' + A.site)).body;
  check('the same guest address shows the new text and the new date', g2.v === 2 && g2.data.dress === 'Garden formal' && g2.date === day(207), g2);
  const lst = (await post('/api/guests', { event: A.event, key: A.key })).body;
  check('the guest list kept its reply and moved to the new date', lst.totals.people === 2 && new Date(lst.partyAt).toISOString().slice(0, 10) === day(207), lst);
  const pe = (await post('/api/event', { hash: hc })).body, plist = (await post('/api/guests', { event: pe.event, key: pe.key })).body;
  check('the list says that it is a wedding\'s; the list of another product says nothing new', lst.site === true && plist.ok === true && !('site' in plist), plist);
  check('an old version is not saved over a newer one (409)', (await post('/api/site/save', { site: A.site, edit: A.edit, v: 1, data: { names: 'old' } })).body.error === 'changed_meanwhile');
  check('...and nothing was overwritten', (await get('/api/site/' + A.site)).body.data.names === DATA.names);
  const race = await Promise.all([1, 2, 3].map((i) => post('/api/site/save', { site: B.site, edit: B.edit, v: 1, data: { names: 'n' + i } })));
  check('three saves of the same version at once: exactly one wins', race.map((r) => r.status).sort().join() === '200,409,409', race.map((r) => r.status));
  check('a wrong edit key -> 404', (await post('/api/site/save', { site: A.site, edit: B.edit, data: {} })).status === 404 && (await post('/api/site/mine', { site: A.site, edit: A.key })).status === 404);
  const mine = (await post('/api/site/mine', { site: A.site, edit: A.edit })).body;
  check('the couple opens the editor with the edit key alone', mine.v === 2 && mine.key === A.key && mine.data.dress === 'Garden formal', mine);

  section('what may be stored');
  const save = (data) => post('/api/site/save', { site: A.site, edit: A.edit, data });
  const read = async () => (await get('/api/site/' + A.site)).body.data;
  await save({ aUrl: 'javascript:alert(1)', bUrl: 'http://example.com', cUrl: 'example.com/list', dUrl: 'https://u:p@example.com', t: 'a\u202Eb\u200Bc\u0007\r\n\n\n\n<b>x</b>' });
  const u = await read();
  check('only https addresses survive; one without "https://" is completed', u.aUrl === '' && u.bUrl === '' && u.cUrl === 'https://example.com/list' && u.dUrl === '', u);
  check('invisible characters go, line breaks stay (two at most), markup is just text', u.t === 'abc\n\n<b>x</b>', u.t);
  check('a field name out of the ordinary -> 400', (await save({ __proto: 'x' })).body.error === 'bad_data' && (await post('/api/site/save', { site: A.site, edit: A.edit })).body.error === 'bad_data');
  check('25 items in a list -> 400', (await save({ l: Array(25).fill('x') })).status === 400);
  check('too deep -> 400', (await save({ a: { b: { c: { d: { e: 'x' } } } } })).status === 400);
  const long = {}; for (let i = 0; i < 20; i++) long['f' + i] = 'x'.repeat(1200);
  check('more than 16 KB -> 400 too_long', (await save(long)).body.error === 'too_long');
  check('more than 40 KB -> 413', (await save({ t: 'x'.repeat(50000) })).status === 413);
  check('other addresses still take 4 KB only', (await post('/api/rsvp/' + A.event, { g: gid(2), name: 'x'.repeat(5000), yes: true })).status === 413);
  check('...and the last good text is still there', (await read()).t === 'abc\n\n<b>x</b>');

  section('the photo of the couple');
  const jpg = (n, seed) => Buffer.concat([Buffer.from([0xff, 0xd8, 0xff, 0xe0]), Buffer.alloc(n - 4, seed)]);
  const webp = Buffer.concat([Buffer.from('RIFF\0\0\0\0WEBPVP8 ', 'latin1'), Buffer.alloc(400, 7)]);
  const pic = async (site, k, body, type = 'image/jpeg', h) => { const r = await fetch(svc.url + '/api/site/' + site + '/photo' + (k ? '?k=' + k : ''), { method: body ? 'PUT' : 'DELETE', headers: { 'Content-Type': type, ...(h || ip()) }, body: body || undefined }); return { status: r.status, body: await r.json() }; };
  const show = async (site, h) => { const r = await fetch(svc.url + '/api/site/' + site + '/photo', { headers: { ...ip(), ...h } }); return { status: r.status, h: r.headers, bytes: Buffer.from(await r.arrayBuffer()) }; };
  const P1 = jpg(200000, 1), P2 = jpg(350 * 1024, 2);
  check('no photo yet: photo false, 404', (await get('/api/site/' + A.site)).body.photo === false && (await show(A.site)).status === 404);
  const wrong = [await pic(A.site, B.edit, P1), await pic(A.site, '', P1), await pic(A.site, A.key, P1), await pic('B'.repeat(22), A.edit, P1)];
  check('without the right edit key nothing is taken (404)', wrong.every((r) => r.status === 404) && (await show(A.site)).status === 404, wrong);
  const png = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), Buffer.alloc(300)]);
  const others = { png, gif: Buffer.from('GIF89a' + 'x'.repeat(300)), svg: Buffer.from('<svg xmlns="http://www.w3.org/2000/svg">' + ' '.repeat(300) + '</svg>'), html: Buffer.from('<!doctype html><script>1</script>' + ' '.repeat(300)), wav: Buffer.from('RIFF0000WAVE' + 'x'.repeat(300)), 'three bytes': Buffer.from([0xff, 0xd8, 0xff]) };
  for (const k of Object.keys(others)) { const r = await pic(A.site, A.edit, others[k]); check(k + ' bytes called image/jpeg -> 415 not_a_photo', r.status === 415 && r.body.error === 'not_a_photo', r); }
  const big = await pic(A.site, A.edit, jpg(350 * 1024 + 1, 1));
  check('more than 350 KB -> 413 too_large, and nothing was kept', big.status === 413 && big.body.error === 'too_large' && big.body.max === 358400 && (await show(A.site)).status === 404, big);
  const v0 = (await get('/api/site/' + A.site)).body.v;
  const put1 = await pic(A.site, A.edit, P1, 'text/html'); // the type comes from the bytes, not from the header
  const s1p = await show(A.site, { Origin: 'http://localhost:1' }), g1 = (await get('/api/site/' + A.site)).body;
  check('a good JPEG is kept and served byte for byte', put1.status === 200 && s1p.status === 200 && s1p.bytes.equals(P1), put1);
  check('...as image/jpeg, nosniff, for five minutes, readable by our pages', s1p.h.get('content-type') === 'image/jpeg' && s1p.h.get('x-content-type-options') === 'nosniff' && s1p.h.get('cache-control') === 'public, max-age=300' && s1p.h.get('access-control-allow-origin') === 'http://localhost:1', [...s1p.h]);
  check('the site says so, with a stamp; its own version did not move', g1.photo === true && g1.photoV === put1.body.photoV && g1.photoV.length === 12 && g1.v === v0, g1);
  const put2 = await pic(A.site, A.edit, P2);
  check('the largest one allowed replaces it, with another stamp', put2.status === 200 && (await show(A.site)).bytes.equals(P2) && put2.body.photoV !== put1.body.photoV, put2);
  check('WebP is served as WebP', (await pic(A.site, A.edit, webp)).status === 200 && (await show(A.site)).h.get('content-type') === 'image/webp');
  check('a photo of one site is not on another', (await show(FAR.site)).status === 404);
  check('removing needs the key too', (await pic(A.site, B.edit)).status === 404 && (await show(A.site)).status === 200);
  check('removed: 404, photo false; removing twice is harmless', (await pic(A.site, A.edit)).body.photo === false && (await show(A.site)).status === 404 && (await get('/api/site/' + A.site)).body.photo === false && (await pic(A.site, A.edit)).status === 200);
  const pre = await fetch(svc.url + '/api/site/' + A.site + '/photo', { method: 'OPTIONS', headers: { Origin: 'http://localhost:1', 'Access-Control-Request-Method': 'PUT' } });
  check('the browser may send PUT and DELETE from our pages, not from another website', /PUT, DELETE/.test(pre.headers.get('access-control-allow-methods')) && (await pic(A.site, A.edit, P1, 'image/jpeg', { ...ip(), Origin: 'https://evil.example' })).status === 403);
  await pic(A.site, A.edit, P1); // stays until the site is deleted, below

  section('the product link runs out, the site does not');
  const hs = await opened('3100000004', 't-wed-short');
  const C = (await post('/api/site', { hash: hs, date: day(300), data: DATA })).body;
  await sleep(5200);
  check('the product link is over (410)', (await post('/api/site', { hash: hs, date: day(300) })).status === 410);
  check('the couple still edits and guests still read', (await post('/api/site/save', { site: C.site, edit: C.edit, v: 1, data: { names: 'Later' } })).status === 200 && (await get('/api/site/' + C.site)).body.data.names === 'Later');

  section('save the date -> wedding website: a second purchase, the same link');
  const E = (await post('/api/site', { hash: await opened('3100000006', 't-wed'), date: day(250), data: DATA })).body;
  await post('/api/rsvp/' + E.event, { g: gid(7), name: 'Iva', yes: true, n: 3 });
  await pic(E.site, E.edit, P1);
  const full = await linkFor('3100000007', 't-full');
  const up = (h, s) => post('/api/site/upgrade', { hash: h, site: s.site, edit: s.edit });
  check('a second purchase that was never opened cannot upgrade (410)', (await up(full, E)).status === 410);
  await post('/api/open/' + full, null);
  check('without the couple\'s edit key there is no upgrade (404)', (await up(full, { site: E.site, edit: B.edit })).status === 404);
  const U = await up(full, E);
  check('the upgrade keeps the link, the edit key, the texts and the guest list', U.status === 200 && U.body.site === E.site && U.body.edit === E.edit && U.body.event === E.event && U.body.data.names === DATA.names && U.body.product === 't-full', U.body);
  const gu = (await get('/api/site/' + E.site)).body;
  check('the guests\' old address now shows the whole website', gu.product === 't-full' && gu.v === 2, gu);
  check('the photo stayed, for guests and for the couple', gu.photo === true && U.body.photoV === gu.photoV && (await show(E.site)).bytes.equals(P1), gu);
  check('the replies given to the save the date are still there', (await post('/api/guests', { event: E.event, key: E.key })).body.totals.people === 3);
  check('...and guests can go on replying', (await post('/api/rsvp/' + E.event, { g: gid(8), name: 'Leo', yes: true })).status === 200);
  check('asking twice changes nothing', (await up(full, E)).body.v === 2);
  const viaNew = (await post('/api/site', { hash: full, date: day(9), data: {} })).body;
  check('the page of the second purchase opens the same site, not a new one', viaNew.made === false && viaNew.site === E.site && viaNew.data.names === DATA.names, viaNew);
  const F = (await post('/api/site', { hash: await opened('3100000009', 't-wed'), date: day(120), data: {} })).body;
  check('one purchase cannot upgrade two sites (409)', (await up(full, F)).body.error === 'already_used');
  const own = await opened('3100000008', 't-full');
  const O = (await post('/api/site', { hash: own, date: day(130), data: {} })).body;
  check('a purchase that already has its own site cannot upgrade another (409)', (await up(own, F)).body.error === 'already_used');
  check('a save the date is not an upgrade of a website (409)', (await up(await opened('3100000005', 't-wed'), O)).body.error === 'not_an_upgrade');
  const two = await opened('3100000010', 't-full');
  const both = await Promise.all([up(two, F), post('/api/site', { hash: two, date: day(140), data: {} })]);
  const after = (await post('/api/site', { hash: two, date: day(140), data: {} })).body;
  check('upgrade and "make my own" at the same moment: the purchase ends up with exactly one site', (both[0].status === 200) === (after.site === F.site) && [200, 409].includes(both[0].status), [both[0].body, after.site === F.site]);

  section('keeping time, withdrawing, privacy');
  await svc.stop();
  const file = findSqlite(svc.dir).find((f) => sql(f, "SELECT name FROM sqlite_master WHERE name='sites'").length);
  const stored = JSON.stringify(sql(file, 'SELECT * FROM sites'));
  check('neither the edit key, the host key nor the product link is stored with the site', ![A.edit, A.key, h1, B.edit, C.edit, hs, E.edit, full].some((x) => stored.includes(x)));
  sql(file, `UPDATE sites SET party_at = ${Date.now() - 61 * 86400000} WHERE site_id = '${A.site}'`);
  sql(file, `UPDATE events SET party_at = ${Date.now() - 61 * 86400000} WHERE event_id = '${A.event}'`);
  sql(file, `UPDATE sites SET party_at = ${Date.now() - 20 * 86400000} WHERE site_id = '${C.site}'`);
  sql(file, `UPDATE sites SET revoked = 1 WHERE site_id = '${B.site}'`);
  svc = await start(svc.dir);
  check('61 days after the wedding the site is closed at once (404), also for the couple', (await get('/api/site/' + A.site)).status === 404 && (await post('/api/site/mine', { site: A.site, edit: A.edit })).status === 404);
  check('...and so is its photo, also for changes', (await show(A.site)).status === 404 && (await pic(A.site, A.edit, P1)).status === 404);
  check('...and the same purchase cannot reopen it (410 closed)', (await post('/api/site', { hash: h1, date: day(100) })).body.error === 'closed');
  check('a withdrawn site is closed (404)', (await get('/api/site/' + B.site)).status === 404);
  check('20 days after the wedding the couple can still save (same date)', (await post('/api/site/save', { site: C.site, edit: C.edit, date: day(-20), data: { names: 'Thank you' } })).status === 200);
  await fetch(svc.url + '/__scheduled?cron=17+3+*+*+*');
  await sleep(1500);
  await svc.stop();
  const left = sql(file, 'SELECT site_id FROM sites').map((r) => r.site_id);
  check('the daily tidy-up deleted the site of 61 days ago with its replies, and kept the others', !left.includes(A.site) && left.includes(C.site) && sql(file, `SELECT COUNT(*) AS n FROM rsvps WHERE event_id = '${A.event}'`)[0].n === 0, left);

  const pics = sql(file, 'SELECT site_id FROM photos').map((r) => r.site_id);
  check('...and its photo; the photo of a living site stayed', pics.join() === E.site, pics);

  section('brakes');
  svc = await start(undefined, { sites: { maxSavesPerVisitorHour: 3, maxReadsPerVisitorHour: 2 } });
  const same = { 'X-Test-IP': 'one-address' };
  const h5 = await opened('3100000005', 't-wed');
  const D = (await post('/api/site', { hash: h5, date: day(90), data: {} }, same)).body;
  const codes = [];
  for (let i = 0; i < 3; i++) codes.push((await post('/api/site/save', { site: D.site, edit: D.edit, data: { n: i } }, same)).status);
  check('the 4th write from one address in an hour -> 429', codes.join() === '200,200,429', codes);
  check('...a photo counts as a write', (await pic(D.site, D.edit, P1, 'image/jpeg', same)).status === 429);
  const reads = [];
  for (let i = 0; i < 3; i++) reads.push((await get('/api/site/' + D.site, same)).status);
  check('the 3rd read over the limit -> 429', reads.join() === '200,200,429', reads);
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
