// New orders noticed by the service itself (src/orders.js) against the local stand-in for the Etsy API.
//   node service/test/orders.test.mjs
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { startService, startFakeEtsy, connectShop, call, check, section, summary, sleep, findSqlite, SERVICE_DIR } from './helpers.mjs';

const CRON = '7,22,37,52 * * * *';
const PY = 'import sqlite3,sys,json\nc=sqlite3.connect(sys.argv[1]);c.row_factory=sqlite3.Row\nrows=[dict(r) for r in c.execute(sys.argv[2])]\nc.commit()\nprint(json.dumps(rows))';
const sql = (file, q) => JSON.parse(execFileSync('python3', ['-c', PY, file, q], { encoding: 'utf8' }));
const run = async (base, cron) => { const r = await fetch(base + '/__scheduled?cron=' + encodeURIComponent(cron)); await sleep(700); return r.status; };
const orders = async (base) => (await call(base, 'GET', '/api/status')).body.orders;
/** Every file of the local database, as bytes. */
function stored(dir, needle) {
  return fs.readdirSync(dir + '/v3/d1', { recursive: true }).map((f) => dir + '/v3/d1/' + f).filter((f) => fs.statSync(f).isFile()).some((f) => fs.readFileSync(f).includes(needle));
}

section('settings');
check('wrangler.jsonc holds the 15-minute cron the code looks for, next to the daily one', fs.readFileSync(SERVICE_DIR + '/wrangler.jsonc', 'utf8').includes('"crons": ["17 3 * * *", "' + CRON + '"]') && fs.readFileSync(SERVICE_DIR + '/src/orders.js', 'utf8').includes("ORDER_CRON = '" + CRON + "'"));

const fake = await startFakeEtsy({ port: 8820 });
const F = fake.state, asked = () => F.counts.receipts_list || 0;
const nowS = Math.floor(Date.now() / 1000);
F.buyer = { name: 'Buyername Secret', buyer_email: 'buyer.secret@example.com', first_line: '1 Secretstreet', message_from_buyer: 'secret words', buyer_user_id: 987654321 };
const N1 = '3111111111', N2 = '3222222222', UNPAID = '3333333333', CANCELED = '3444444444';
const over = { products: { 'card-a': { name: 'Card A', listingIds: [100001] } }, activation: { maxAttemptsPerHour: 500 } };
const vars = { ...fake.vars, VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over };
let svc = await startService({ port: 8821, vars });
const S = svc.url;
let log = '';
try {
  section('against the stand-in for Etsy');
  await run(S, CRON);
  let o = await orders(S);
  check('shop not connected: Etsy is not asked', Object.keys(F.counts).length === 0 && o.count === 0 && o.checkedAt === null, [F.counts, o]);

  await connectShop(S);
  await run(S, CRON);
  o = await orders(S);
  check('no orders: one request, the time of the check is noted', asked() === 1 && o.enabled === true && o.count === 0 && o.lastAt === null && o.lastListingIds.length === 0 && Date.now() - o.checkedAt < 60000 && o.problem === null, o);

  F.receipts[N1] = { listings: [100001, 100002, 100001], created: nowS - 600 };
  F.receipts[UNPAID] = { listings: [100003], created: nowS - 100, status: 'payment processing', is_paid: false };
  F.receipts[CANCELED] = { listings: [100003], created: nowS - 90, status: 'Canceled' };
  await run(S, CRON);
  o = await orders(S);
  check('a new paid order is noted; an unpaid and a canceled one are not', o.count === 1 && o.lastAt === (nowS - 600) * 1000 && o.lastListingIds.join() === '100001,100002', o);
  await run(S, CRON); await run(S, CRON);
  check('the same order is not counted twice, and each pass is one request', (await orders(S)).count === 1 && asked() === 4, [await orders(S), asked()]);
  const back = nowS - Number(F.lastListQuery.min_created);
  check('only the last three days are asked for, 50 at most', back > 3 * 86400 - 60 && back < 3 * 86400 + 60 && F.lastListQuery.limit === '50', F.lastListQuery);

  F.receipts[UNPAID].is_paid = true; F.receipts[UNPAID].status = 'Paid';
  F.receipts[N2] = { listings: [100009], created: nowS - 5 };
  await Promise.all([run(S, CRON), run(S, CRON)]);
  o = await orders(S);
  check('an order paid later is noted, also when two passes run at once', o.count === 3 && o.lastListingIds.join() === '100009', o);

  section('Etsy cannot answer');
  const db = findSqlite(svc.dir).find((f) => { try { return sql(f, "SELECT name FROM sqlite_master WHERE name = 'sales'").length === 1; } catch (e) { return false; } });
  const ours = () => sql(db, "SELECT SUM(n) AS n FROM attempts WHERE ip_key = 'g:etsy:day'")[0].n; // requests our code made
  const before = await orders(S);
  F.receipts['3555555555'] = { listings: [100001] };
  // (when a connection is cut, the local runtime itself sends a GET again; our code asks once - that is what is counted)
  for (const [what, set] of [['http 500', { list: 500 }], ['http 429', { list: 429 }], ['no answer', { listNoAnswer: true }]]) {
    Object.assign(F.fail, set);
    const a = asked(), b = ours();
    const code = await run(S, CRON);
    const x = await orders(S);
    check(what + ': nothing is written, nothing breaks, no repeat', code === 200 && ours() === b + 1 && (asked() === a + 1 || set.listNoAnswer) && x.count === before.count && x.checkedAt === before.checkedAt && !!x.problem, [code, ours() - b, asked() - a, x]);
    F.fail = {};
  }
  F.fail.list = 500;
  await run(S, CRON); await run(S, CRON);
  F.fail = {};
  check('buyers can still open their link after a failed pass', (await call(S, 'POST', '/api/activate', { order: N1, product: 'card-a' })).body.verified === true);
  F.fail.unauthorized = 1;
  const a0 = asked();
  await run(S, CRON);
  o = await orders(S);
  check('a refused token is refreshed once and the pass goes on; the missed order is caught up', o.count === 4 && o.problem === null && asked() === a0 + 1, o);
  const c0 = asked();
  await run(S, '17 3 * * *');
  check('the daily tidy-up does not ask Etsy', asked() === c0);

  section('nothing that opens a link, nothing about the buyer');
  const text = (await call(S, 'GET', '/api/status')).text;
  const rows = sql(db, 'SELECT * FROM sales');
  const secrets = [N1, N2, UNPAID, CANCELED, '3555555555', ...Object.values(F.buyer).map(String)];
  check('/api/status: no order number, no code of one, nothing about a buyer', secrets.concat(rows.map((r) => r.order_key)).every((x) => !text.includes(x)));
  check('/api/status -> orders holds exactly these fields', Object.keys(o).join() === 'enabled,checkedAt,count,lastAt,lastListingIds,problem', o);
  check('the database: no order number, nothing about a buyer', secrets.every((x) => !stored(svc.dir, x)), secrets.filter((x) => stored(svc.dir, x)));
  check('one row = code, time, listings, time seen', rows.length === 4 && rows.every((r) => Object.keys(r).join() === 'order_key,ordered_at,listing_ids,seen_at' && /^[A-Za-z0-9_-]{43}$/.test(r.order_key)), rows);
  const notes = JSON.stringify(sql(db, 'SELECT kind, detail FROM log'));
  check('the notes of the service: a problem is noted once per kind, without numbers', secrets.every((x) => !notes.includes(x)) && (notes.match(/order_watch/g) || []).length === 4, notes);
  log = svc.log();
  check('the log of the Worker: no order number, nothing about a buyer', secrets.every((x) => !log.includes(x)));

  section('tidy-up, brake, off switch');
  await svc.stop();
  sql(db, `UPDATE sales SET ordered_at = ordered_at - ${40 * 86400000}, seen_at = seen_at - ${40 * 86400000} WHERE listing_ids = '[100009]'`);
  svc = await startService({ port: 8821, persist: svc.dir, vars: { ...vars, CONFIG_OVERRIDES: { ...over, activation: { maxEtsyPerDay: 1 } } } });
  delete F.receipts[N2];
  await run(S, '17 3 * * *');
  check('after 30 days the code is gone, the count stays', sql(db, "SELECT * FROM sales WHERE order_key LIKE 'gone:%'").length === 1 && (await orders(S)).count === 4);
  const c1 = asked();
  await run(S, CRON);
  check('our own daily cap on requests holds here too', asked() === c1 && (await orders(S)).problem === 'busy', await orders(S));
  await svc.stop();
  svc = await startService({ port: 8821, persist: svc.dir, vars: { ...vars, CONFIG_OVERRIDES: { ...over, orderWatch: { enabled: false } } } });
  await run(S, CRON);
  check('switched off: Etsy is not asked', asked() === c1 && (await orders(S)).enabled === false);
  await svc.stop();
  svc = await startService({ port: 8821, persist: svc.dir, vars: { ...vars, VERIFIER: 'mock' } });
  await run(S, CRON);
  check('preview (mock): Etsy is not asked', asked() === c1 && (await orders(S)).enabled === false);
} finally { await svc.stop(); await fake.stop(); }
process.exit(summary() ? 0 : 1);
