// New orders of OUR shop, noticed by the service itself (30 Dec 2026; README section 19).
//
// Every 15 minutes (wrangler.jsonc -> triggers.crons) one question to Etsy: "which receipts were created lately?" (getShopReceipts,
// scope transactions_r). For each paid one we keep the time of the order, the listing IDs, the time we saw it, and the same keyed
// code the order check already keeps instead of the number (crypto.js -> orderKey), only so that nothing is counted twice.
//
// An order number opens the buyer's personal link. It must never reach the log, /api/status or the database in readable form.
// Nothing about the buyer is read from Etsy's answer either. Off switch: config.json -> orderWatch.enabled = false.
import { orderKey } from './crypto.js';
import { kvGet, getHashKey, logEvent, tables } from './db.js';
import { settings, isMockMode } from './settings.js';
import { shopRequest, etsyStatus } from './etsy.js';

/** The same text as in wrangler.jsonc -> triggers.crons (test/orders.test.mjs compares them). */
export const ORDER_CRON = '7,22,37,52 * * * *';

const DAY = 86400000;
const STATE = 'order_watch'; // kv: { okAt, problem, problemAt }
const LOOK_BACK = 3 * DAY; // a payment can go through some time after the order was made, so the last days are always read again
const FIRST_LOOK_BACK = 30 * DAY; // the very first pass
const KEEP_CODES = 30 * DAY;
const PAGE = 50;

const watchOn = (env) => !!(settings(env).orderWatch || {}).enabled;

async function readState(env) {
  try { return JSON.parse((await kvGet(env, STATE)) || '{}') || {}; } catch (e) { return {}; }
}

function stateStatement(env, state, now) {
  return env.DB.prepare(
    `INSERT INTO ${tables(env).kv} (k, v, updated) VALUES (?1, ?2, ?3)
     ON CONFLICT(k) DO UPDATE SET v = excluded.v, updated = excluded.updated`).bind(STATE, JSON.stringify(state), now);
}

/** Only what we need from one receipt, or null (not paid, canceled, refunded, not readable). */
function pick(r, now) {
  if (!r || !/^\d+$/.test(String(r.receipt_id))) return null;
  const status = String(r.status || '').toLowerCase();
  if (status === 'canceled' || status === 'fully refunded') return null;
  if (r.is_paid !== true && status !== 'paid' && status !== 'completed') return null;
  const sec = Number(r.created_timestamp || r.create_timestamp);
  const listings = (Array.isArray(r.transactions) ? r.transactions : []).map((t) => Number(t && t.listing_id)).filter((n) => Number.isSafeInteger(n) && n > 0);
  return { number: String(r.receipt_id), at: sec > 0 ? sec * 1000 : now, listings: [...new Set(listings)] };
}

/** One pass. At most one question to Etsy (one more only if the access token was refused). Never throws because of Etsy; the next pass is the retry. */
export async function watchOrders(env) {
  if (!watchOn(env) || isMockMode(env)) return { skipped: 'off' };
  const st = await etsyStatus(env);
  if (!st.apiKey || !st.connected || !st.scopes.includes('transactions_r')) return { skipped: 'not_connected' };

  const now = Date.now();
  const state = await readState(env);
  const from = Math.floor((state.okAt ? state.okAt - LOOK_BACK : now - FIRST_LOOK_BACK) / 1000);
  const r = await shopRequest(env, 'GET', (shop) => '/shops/' + shop + '/receipts?min_created=' + from + '&sort_on=created&sort_order=desc&limit=' + PAGE);
  const problem = r.error || (r.status !== 200 ? 'http_' + r.status : !r.json || !Array.isArray(r.json.results) ? 'bad_answer' : null);
  if (problem) {
    if (state.problem !== problem) { // a long outage is one note, not one every 15 minutes
      await stateStatement(env, { ...state, problem, problemAt: now }, now).run();
      await logEvent(env, 'order_watch', 'Etsy did not answer the question about new orders: ' + problem);
    }
    return { problem };
  }

  const key = await getHashKey(env);
  const t = tables(env);
  const save = [];
  for (const o of r.json.results.map((x) => pick(x, now)).filter(Boolean)) {
    save.push(env.DB.prepare(`INSERT OR IGNORE INTO ${t.sales} (order_key, ordered_at, listing_ids, seen_at) VALUES (?1, ?2, ?3, ?4)`)
      .bind(await orderKey(key, o.number), o.at, JSON.stringify(o.listings), now));
  }
  // together: the time of the pass moves on only if its orders are really saved
  await env.DB.batch([...save, stateStatement(env, { okAt: now }, now)]);
  if (r.json.results.length >= PAGE) await logEvent(env, 'order_watch', 'a full page of ' + PAGE + ' orders - older ones may be missing from the count');
  return { ok: true };
}

/** For GET /api/status, which is public: a total, times and listing IDs. No order number and no code made from one. */
export async function ordersSummary(env) {
  const t = tables(env);
  const state = await readState(env);
  const n = await env.DB.prepare(`SELECT COUNT(*) AS n FROM ${t.sales}`).first();
  const last = await env.DB.prepare(`SELECT ordered_at, listing_ids FROM ${t.sales} ORDER BY ordered_at DESC, seen_at DESC LIMIT 1`).first();
  return {
    enabled: watchOn(env) && !isMockMode(env),
    checkedAt: state.okAt || null,
    count: n ? n.n : 0,
    lastAt: last ? last.ordered_at : null,
    lastListingIds: last ? JSON.parse(last.listing_ids) : [],
    problem: state.problem || null,
  };
}

/** Daily tidy-up: the code is needed only while Etsy may still list the order to us again. The time and the listing stay, for the count. */
export async function ordersHousekeeping(env) {
  const state = await readState(env);
  if (!state.okAt) return [];
  return [env.DB.prepare(`UPDATE ${tables(env).sales} SET order_key = 'gone:' || rowid WHERE ordered_at < ?1 AND seen_at < ?1 AND order_key NOT LIKE 'gone:%'`).bind(state.okAt - KEEP_CODES)];
}
