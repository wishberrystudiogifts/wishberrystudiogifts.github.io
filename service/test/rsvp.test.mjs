// API tests of the GUEST LIST (src/rsvp.js, 2 Dec 2026). Everything local: `wrangler dev --local`, an empty database,
// test orders only. Nothing here touches Cloudflare or Etsy.
//   node service/test/rsvp.test.mjs
import { execFileSync } from 'node:child_process';
import { startService, call, check, section, summary, sleep, findSqlite } from './helpers.mjs';

const ID_RE = /^[A-Za-z0-9_-]{22}$/;
const ORIGIN = 'https://wishberrystudiogifts.github.io';
const PY = 'import sqlite3,sys,json\nc=sqlite3.connect(sys.argv[1]);c.row_factory=sqlite3.Row\nrows=[dict(r) for r in c.execute(sys.argv[2])]\nc.commit()\nprint(json.dumps(rows))';
const sql = (file, q) => JSON.parse(execFileSync('python3', ['-c', PY, file, q], { encoding: 'utf8' }));
const gid = (n) => ('guest' + String(n).padStart(4, '0') + 'xxxxxxxxxxxxxxxxxxxx').slice(0, 22);
const day = (offsetDays) => new Date(Date.now() + offsetDays * 86400000).toISOString().slice(0, 10);

const OVERRIDES = {
  products: {
    't-rsvp': { name: 't', rsvp: true },
    't-rsvp-short': { name: 't', rsvp: true, ttlHours: 0.0006 },
    't-norsvp': { name: 't' },
  },
  rsvp: { maxRepliesPerEvent: 5, maxRepliesPerVisitorHour: 0, maxEventCallsPerVisitorHour: 0, maxListReadsPerVisitorHour: 0 },
  mock: {
    orders: {
      3000000001: { status: 'paid', products: ['t-rsvp'] },
      3000000002: { status: 'paid', products: ['t-rsvp'] },
      3000000003: { status: 'paid', products: ['t-norsvp'] },
      3000000004: { status: 'paid', products: ['t-rsvp-short'] },
      3000000005: { status: 'paid', products: ['t-rsvp'] },
      3000000006: { status: 'paid', products: ['t-rsvp'] },
    },
  },
};

let svc;
try {
  svc = await startService({ port: 8801, vars: { VERIFIER: 'mock', STAGE: 'test', CONFIG_OVERRIDES: OVERRIDES } });
  const S = svc.url;
  let serial = 0;
  const ip = () => ({ 'X-Test-IP': 'r' + (++serial) });
  const linkFor = async (order, product) => {
    const a = await call(S, 'POST', '/api/activate', { order, product }, ip());
    const h = a.body.links[0].hash;
    return h;
  };
  const opened = async (order, product) => { const h = await linkFor(order, product); await call(S, 'POST', '/api/open/' + h, null, ip()); return h; };
  const event = (hash, date, headers) => call(S, 'POST', '/api/event', date === undefined ? { hash } : { hash, date }, headers || ip());
  const reply = (ev, body, headers) => call(S, 'POST', '/api/rsvp/' + ev, body, headers || ip());
  const list = (ev, key, extra, headers) => call(S, 'POST', '/api/guests', { event: ev, key, ...(extra || {}) }, headers || ip());

  section('making the guest list (POST /api/event)');
  const notOpened = await linkFor('3000000001', 't-rsvp');
  const e0 = await event(notOpened);
  check('a product link that was never opened cannot make a guest list (410)', e0.status === 410, e0.body);
  await call(S, 'POST', '/api/open/' + notOpened, null, ip());
  const h1 = notOpened;
  const e1 = await event(h1, day(30));
  check('an opened product link makes a guest list: event id + host key, 22 characters each', e1.status === 200 && ID_RE.test(e1.body.event) && ID_RE.test(e1.body.key) && e1.body.event !== e1.body.key, e1.body);
  check('the event id does not reveal the product link', e1.body.event !== h1 && !e1.body.event.includes(h1.slice(0, 8)));
  check('deleteAt = party date + 60 days', e1.body.deleteAt - e1.body.partyAt === 60 * 86400000, e1.body);
  const e1b = await event(h1);
  check('asking again gives the SAME list and key (one list per purchase)', e1b.body.event === e1.body.event && e1b.body.key === e1.body.key);
  check('asking again without a date keeps the date', e1b.body.partyAt === e1.body.partyAt, e1b.body);
  const e1c = await event(h1, day(40));
  check('a new date replaces the old one', e1c.status === 200 && e1c.body.partyAt - e1.body.partyAt === 10 * 86400000, e1c.body);
  const h2 = await opened('3000000002', 't-rsvp');
  const e2 = await event(h2);
  check('another purchase gets another list', e2.status === 200 && e2.body.event !== e1.body.event);
  check('no date: deleteAt = made + 120 days', e2.body.partyAt === null && Math.abs(e2.body.deleteAt - Date.now() - 120 * 86400000) < 60000, e2.body);
  check('a product without "rsvp": true gets no list (409 rsvp_off)', (await event(await opened('3000000003', 't-norsvp'))).body.error === 'rsvp_off');
  check('an unknown product link -> 404', (await event('A'.repeat(22))).status === 404);
  check('a malformed product link -> 404', (await event('short')).status === 404);
  check('a date that is not a real day -> 400 bad_date', (await event(h1, '2027-02-30')).body.error === 'bad_date');
  check('a date in a wrong format -> 400', (await event(h1, '14.03.2027')).status === 400);
  check('a date three years away -> 400', (await event(h1, day(1100))).status === 400);
  const hs = await opened('3000000004', 't-rsvp-short');
  await sleep(2600);
  check('an EXPIRED product link cannot make a list (410)', (await event(hs)).status === 410);

  section('a guest replies (POST /api/rsvp/{event})');
  const ev = e1.body.event, key = e1.body.key;
  const r1 = await reply(ev, { g: gid(1), name: 'Ana', yes: true, n: 2, wish: 'Happy 60th, Mom!' });
  check('a reply is saved', r1.status === 200 && r1.body.ok && r1.body.changed === false, r1.body);
  const r1b = await reply(ev, { g: gid(1), name: 'Ana P.', yes: true, n: 3, wish: 'Happy 60th!' });
  check('the same guest id changes its own reply (not a second row)', r1b.status === 200 && r1b.body.changed === true);
  check('a "no" is saved with 0 people', (await reply(ev, { g: gid(2), name: 'Marko', yes: false, n: 4 })).status === 200);
  check('"yes" without a number counts as 1', (await reply(ev, { g: gid(3), name: 'Jelena', yes: true })).status === 200);
  check('no name -> 400 no_name', (await reply(ev, { g: gid(9), name: '   ', yes: true })).body.error === 'no_name');
  check('a name of only invisible characters -> 400', (await reply(ev, { g: gid(9), name: '​‮\u0007', yes: true })).status === 400);
  check('yes must be true or false -> 400', (await reply(ev, { g: gid(9), name: 'X', yes: 'yes' })).body.error === 'bad_answer');
  check('11 people -> 400 bad_count', (await reply(ev, { g: gid(9), name: 'X', yes: true, n: 11 })).body.error === 'bad_count');
  check('0 people with "yes" -> 400', (await reply(ev, { g: gid(9), name: 'X', yes: true, n: 0 })).status === 400);
  check('2.5 people -> 400', (await reply(ev, { g: gid(9), name: 'X', yes: true, n: 2.5 })).status === 400);
  check('a bad guest id -> 400 bad_guest', (await reply(ev, { g: 'abc', name: 'X', yes: true })).body.error === 'bad_guest');
  check('an unknown list -> 404', (await reply('B'.repeat(22), { g: gid(9), name: 'X', yes: true })).status === 404);
  check('a malformed list id -> 404', (await reply('nope', { g: gid(9), name: 'X', yes: true })).status === 404);
  const long = await reply(ev, { g: gid(4), name: '<b>Petar</b>\n\t' + 'x'.repeat(200), yes: true, n: 1, wish: '🎂'.repeat(300) + '‮' });
  check('a long name and wish are cut, not refused', long.status === 200, long.body);
  check('a body larger than 4 KB -> 413', (await reply(ev, { g: gid(9), name: 'X', yes: true, wish: 'x'.repeat(5000) })).status === 413);
  check('a website that is not ours may not send replies (403)', (await reply(ev, { g: gid(9), name: 'X', yes: true }, { ...ip(), Origin: 'https://evil.example' })).status === 403);
  const okOrigin = await reply(ev, { g: gid(5), name: 'Iva', yes: true, n: 1 }, { ...ip(), Origin: ORIGIN });
  check('our site may (CORS header for our origin)', okOrigin.status === 200 && okOrigin.headers.get('access-control-allow-origin') === ORIGIN);

  section('the host reads the list (POST /api/guests)');
  const L = await list(ev, key);
  check('the host key opens the list', L.status === 200 && L.body.ok, L.body);
  check('totals: 4 coming (Ana 3, Jelena 1, Petar 1, Iva 1 -> 6 people), 1 not coming', L.body.totals.yes === 4 && L.body.totals.no === 1 && L.body.totals.people === 6 && L.body.totals.replies === 5, L.body.totals);
  const ana = L.body.replies.find((r) => r.name === 'Ana P.');
  check('a changed reply shows its newest version', ana && ana.n === 3 && ana.wish === 'Happy 60th!', ana);
  const petar = L.body.replies.find((r) => r.name.startsWith('<b>'));
  check('the name is plain text, cut to 60 characters, no line breaks or tabs', petar && Array.from(petar.name).length === 60 && !/[\n\t]/.test(petar.name), petar && petar.name);
  check('the wish is cut to 200 whole characters (no half emoji), the bidi override is gone', petar && Array.from(petar.wish).length === 200 && !petar.wish.includes('‮') && Array.from(petar.wish).every((c) => c === '🎂'));
  check('the guest ids are never shown to the host', !JSON.stringify(L.body).includes(gid(1)));
  check('a wrong host key -> 404', (await list(ev, 'C'.repeat(22))).status === 404);
  check('the key of ANOTHER list does not open this one', (await list(ev, e2.body.key)).status === 404);
  check('the event id alone is not a key', (await list(ev, ev)).status === 404);
  check('a malformed key -> 404', (await list(ev, 'x')).status === 404);
  check('the list is full at 5 (setting): a 6th guest -> 409 list_full', (await reply(ev, { g: gid(6), name: 'Six', yes: true })).body.error === 'list_full');
  check('...but a guest already on a full list can still change the reply', (await reply(ev, { g: gid(2), name: 'Marko', yes: true, n: 2 })).status === 200);
  const marko = (await list(ev, key)).body.replies.find((r) => r.name === 'Marko');
  const rm = await list(ev, key, { remove: marko.id });
  check('the host removes a reply', rm.status === 200 && rm.body.totals.replies === 4 && !rm.body.replies.some((r) => r.name === 'Marko'), rm.body.totals);
  check('after a removal there is room for a new guest', (await reply(ev, { g: gid(6), name: 'Six', yes: true })).status === 200);
  check('a reply id of ANOTHER list cannot be removed through this one', (await (async () => {
    await reply(e2.body.event, { g: gid(7), name: 'Other', yes: true });
    const other = (await list(e2.body.event, e2.body.key)).body.replies[0];
    await list(ev, key, { remove: other.id });
    return (await list(e2.body.event, e2.body.key)).body.replies.length === 1;
  })()));
  check('a bad remove id -> 400', (await list(ev, key, { remove: 'x' })).status === 400);

  section('the guest’s place among those coming ("no" in the answer, 20 Dec 2026, Surprise 40th "Agent #N")');
  {
    const e6 = (await event(await opened('3000000006', 't-rsvp'), day(20))).body;
    const a = await reply(e6.event, { g: gid(41), name: 'First', yes: true });
    const b = await reply(e6.event, { g: gid(42), name: 'Not coming', yes: false });
    const c = await reply(e6.event, { g: gid(43), name: 'Second', yes: true, n: 2 });
    const d = await reply(e6.event, { g: gid(44), name: 'Third', yes: true, wish: 'x' });
    check('three guests who come get 1, 2, 3 in the order of their replies', a.body.no === 1 && c.body.no === 2 && d.body.no === 3, [a.body, c.body, d.body]);
    check('a "no" gets 0', b.status === 200 && b.body.no === 0, b.body);
    const a2 = await reply(e6.event, { g: gid(41), name: 'First F.', yes: true, n: 3, wish: 'changed' });
    const c2 = await reply(e6.event, { g: gid(43), name: 'Second', yes: true, n: 1 });
    check('a changed reply keeps its number', a2.body.changed === true && a2.body.no === 1 && c2.body.no === 2, [a2.body, c2.body]);
    const d2 = await reply(e6.event, { g: gid(44), name: 'Third', yes: false });
    check('changing to "no" gives 0', d2.body.no === 0, d2.body);
    const d3 = await reply(e6.event, { g: gid(44), name: 'Third', yes: true });
    check('...and back to "yes" gives the same number again', d3.body.no === 3, d3.body);
    check('the answer says nothing about other guests: only ok, changed and no', JSON.stringify(Object.keys(d3.body).sort()) === '["changed","no","ok"]', d3.body);
    check('another list counts on its own (its 2nd guest who comes is 2)', (await reply(e2.body.event, { g: gid(45), name: 'Elsewhere', yes: true })).body.no === 2);
  }

  section('brakes per visitor');
  const svcB = await startService({ port: 8802, persist: svc.dir, vars: { VERIFIER: 'mock', STAGE: 'test', CONFIG_OVERRIDES: { ...OVERRIDES, rsvp: { maxRepliesPerEvent: 300, maxRepliesPerVisitorHour: 3, maxListReadsPerVisitorHour: 2 } } } });
  try {
    const same = { 'X-Test-IP': 'brake-1' };
    const codes = [];
    for (let i = 0; i < 4; i++) codes.push((await call(svcB.url, 'POST', '/api/rsvp/' + e2.body.event, { g: gid(20 + i), name: 'B' + i, yes: true }, same)).status);
    check('4th reply from one address in one hour -> 429 slow_down', codes.join(',') === '200,200,200,429', codes);
    const lc = [];
    for (let i = 0; i < 3; i++) lc.push((await call(svcB.url, 'POST', '/api/guests', { event: e2.body.event, key: e2.body.key }, same)).status);
    check('3rd list read from one address -> 429', lc.join(',') === '200,200,429', lc);
  } finally { await svcB.stop(); }

  section('privacy: what is stored, and the tidy-up');
  await svc.stop();
  const file = findSqlite(svc.dir).find((f) => sql(f, "SELECT name FROM sqlite_master WHERE name='rsvps'").length);
  const cols = sql(file, 'PRAGMA table_info(rsvps)').map((c) => c.name).join(',');
  check('the replies table keeps no IP address, no product link, no order', cols === 'event_id,guest_id,name,yes,n,wish,created,updated', cols);
  const evCols = sql(file, 'PRAGMA table_info(events)').map((c) => c.name).join(',');
  check('the events table keeps no product link and no host key', evCols === 'event_id,product,created,party_at,updated', evCols);
  // list 1: party 61 days ago -> must go; list 2: no date, made 121 days ago -> must go; list 3: party yesterday -> stays
  const h5 = await (async () => { svc = await startService({ port: 8801, persist: svc.dir, vars: { VERIFIER: 'mock', STAGE: 'test', CONFIG_OVERRIDES: OVERRIDES } }); return opened('3000000005', 't-rsvp'); })();
  const e5 = await event(h5, day(-1));
  await reply(e5.body.event, { g: gid(30), name: 'Stays', yes: true });
  await svc.stop();
  sql(file, `UPDATE events SET party_at = ${Date.now() - 61 * 86400000} WHERE event_id = '${ev}'`);
  sql(file, `UPDATE events SET created = ${Date.now() - 121 * 86400000} WHERE event_id = '${e2.body.event}'`);
  svc = await startService({ port: 8801, persist: svc.dir, vars: { VERIFIER: 'mock', STAGE: 'test', CONFIG_OVERRIDES: OVERRIDES } });
  check('a list past its keeping time is closed at once, even before the tidy-up (404)', (await list(ev, key)).status === 404 && (await reply(ev, { g: gid(1), name: 'Late', yes: true })).status === 404);
  const tidy = await fetch(svc.url + '/__scheduled?cron=17+3+*+*+*');
  await sleep(1500);
  await svc.stop();
  const left = sql(file, 'SELECT event_id, COUNT(*) AS n FROM rsvps GROUP BY event_id');
  const evLeft = sql(file, 'SELECT event_id FROM events').map((r) => r.event_id);
  check('the daily tidy-up ran', tidy.ok);
  check('the tidy-up deleted the guests of the list whose party was 61 days ago', !left.some((r) => r.event_id === ev) && !evLeft.includes(ev), left);
  check('...and of the list without a date made 121 days ago', !left.some((r) => r.event_id === e2.body.event) && !evLeft.includes(e2.body.event));
  check('...and kept the list whose party was yesterday', left.some((r) => r.event_id === e5.body.event && r.n === 1) && evLeft.includes(e5.body.event), left);
  svc = null;
} catch (e) {
  check('test run finished without an exception', false, e && (e.stack || e.message));
} finally {
  if (svc) await svc.stop();
}
process.exit(summary() ? 0 : 1);
