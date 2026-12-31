// Etsy Open API v3 — a Seller App for OUR shop only: OAuth 2.0 (authorization code + PKCE), tokens kept in D1,
// and one read of one receipt per activation (since 21 Dec 2026 also our own listings: shopRequest, used by listings.js and drafts.js). NOT TESTED AGAINST THE LIVE API (24 Nov 2026) — written from
// developer.etsy.com/documentation (authentication, requests) and the published OpenAPI types; tested against a local stand-in.
//
// Rules this file follows (project rule "Etsy — yellow", 23 Nov 2026): the fewest possible requests —
// one receipt request per activation, the answer is kept, the token is refreshed only when it has run out,
// nothing asks Etsy on a schedule (the daily tidy-up only cleans our own tables), after an error there is at most one
// retry, and there is an overall cap per minute and per day.
import { b64url, randomToken, sha256 } from './crypto.js';
import { kvGet, kvPut, kvTake, counterBump, logEvent, tables } from './db.js';
import { settings } from './settings.js';

const DEFAULTS = {
  auth: 'https://www.etsy.com/oauth/connect',
  token: 'https://api.etsy.com/v3/public/oauth/token',
  api: 'https://api.etsy.com/v3/application',
};
const TIMEOUT_MS = 8000;
const STATE_MAX_AGE_MS = 15 * 60 * 1000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Addresses of the Etsy API. The three ETSY_*_URL variables exist only so tests can point at a local stand-in. */
function urls(env) {
  return {
    auth: env.ETSY_AUTH_URL || DEFAULTS.auth,
    token: env.ETSY_TOKEN_URL || DEFAULTS.token,
    api: (env.ETSY_API_URL || DEFAULTS.api).replace(/\/+$/, ''),
  };
}

export function hasApiKey(env) {
  return !!(env.ETSY_KEYSTRING && env.ETSY_SHARED_SECRET);
}

/** x-api-key = keystring:shared_secret (required since 9 Feb 2026). */
function apiKey(env) {
  return env.ETSY_KEYSTRING + ':' + env.ETSY_SHARED_SECRET;
}

async function timedFetch(url, init, ms = TIMEOUT_MS) {
  const ac = new AbortController();
  const timer = setTimeout(() => ac.abort(), ms);
  try {
    return await fetch(url, { ...init, signal: ac.signal });
  } finally {
    clearTimeout(timer);
  }
}

async function readJson(res) {
  try { return await res.json(); } catch (e) { return null; }
}

// ---------------------------------------------------------------- stored connection

export async function getConnection(env) {
  const v = await kvGet(env, 'etsy_token');
  if (!v) return null;
  try { return JSON.parse(v); } catch (e) { return null; }
}

async function saveConnection(env, conn) {
  await kvPut(env, 'etsy_token', JSON.stringify(conn));
}

async function getHealth(env) {
  try { return JSON.parse((await kvGet(env, 'etsy_health')) || '{}') || {}; } catch (e) { return {}; }
}

/** Writes only when something really changes (a timestamp alone is refreshed at most once an hour). */
async function setHealth(env, patch) {
  const cur = await getHealth(env);
  const next = { ...cur, ...patch };
  const same = Object.keys(patch).every((k) => k === 'lastOk' ? cur.lastOk && patch.lastOk - cur.lastOk < 3600000 : JSON.stringify(cur[k]) === JSON.stringify(patch[k]));
  if (!same) await kvPut(env, 'etsy_health', JSON.stringify(next));
}

// ---------------------------------------------------------------- permissions (OAuth scopes)

/** "a b" -> ['a', 'b'] (sorted, no doubles). Anything that is not a scope name is dropped. */
function scopeList(v) {
  const parts = Array.isArray(v) ? v : String(v == null ? '' : v).split(/[\s,+]+/);
  return [...new Set(parts.filter((x) => typeof x === 'string' && /^[a-z]+_[a-z]$/.test(x)))].sort();
}

/** The permissions the service wants (config.json -> etsy.scopes). */
function wantedScopes(env) {
  const cfg = settings(env);
  const w = scopeList(cfg.etsy && cfg.etsy.scopes);
  return w.length ? w : ['transactions_r'];
}

/** The permissions the stored connection has. Connections made before 21 Dec 2026 did not note them: they were asked for transactions_r only. */
function grantedScopes(conn) {
  if (!conn || !conn.refresh_token) return [];
  const g = scopeList(conn.scopes);
  return g.length ? g : ['transactions_r'];
}

const missingFrom = (wanted, have) => wanted.filter((s) => !have.includes(s));

/**
 * connected       = the shop is connected and orders can be checked
 * reconnectNeeded = the owner has to tap "Allow" again: either the connection is dead (then connected is false),
 *                   or it works but lacks a permission we now want (then connected stays true, missingScopes says which)
 */
export async function etsyStatus(env) {
  const conn = await getConnection(env);
  const health = await getHealth(env);
  const connected = !!(conn && conn.refresh_token) && !health.reconnect;
  const scopes = grantedScopes(conn);
  const missingScopes = connected ? missingFrom(wantedScopes(env), scopes) : [];
  return {
    apiKey: hasApiKey(env),
    connected,
    reconnectNeeded: !!health.reconnect || missingScopes.length > 0,
    scopes,
    missingScopes,
    proven: !!health.proven,
    shop: conn ? conn.shop_name || null : null,
  };
}

// ---------------------------------------------------------------- OAuth: connect and callback

function callbackUrl(request) {
  return new URL(request.url).origin + '/etsy/callback';
}

/**
 * GET /etsy/connect — the shop owner opens this and taps "Allow" on Etsy. Closed while the connection has every permission
 * we want; open again when one is missing (config.json -> etsy.scopes grew). The old connection keeps working until the new
 * one is saved, and only OUR shop can finish it (finishConnect).
 */
export async function startConnect(request, env) {
  if (!hasApiKey(env)) return { error: 'no_api_key' };
  const st = await etsyStatus(env);
  if (st.connected && !st.missingScopes.length) return { error: 'already_connected', shop: st.shop };

  const t = tables(env);
  // forget states that were never used
  await env.DB.prepare(`DELETE FROM ${t.kv} WHERE k LIKE 'oauth_state:%' AND updated < ?1`).bind(Date.now() - STATE_MAX_AGE_MS).run();

  const state = randomToken(24);
  const verifier = randomToken(32); // 43 characters from [A-Za-z0-9_-]
  const challenge = b64url(await sha256(verifier));
  const scopes = wantedScopes(env);
  await kvPut(env, 'oauth_state:' + state, JSON.stringify({ verifier, scopes, created: Date.now() }));

  const u = new URL(urls(env).auth);
  u.searchParams.set('response_type', 'code');
  u.searchParams.set('client_id', env.ETSY_KEYSTRING);
  u.searchParams.set('redirect_uri', callbackUrl(request));
  u.searchParams.set('scope', scopes.join(' '));
  u.searchParams.set('state', state);
  u.searchParams.set('code_challenge', challenge);
  u.searchParams.set('code_challenge_method', 'S256');
  return { redirect: u.toString() };
}

async function tokenRequest(env, form) {
  const res = await timedFetch(urls(env).token, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'x-api-key': apiKey(env), Accept: 'application/json' },
    body: new URLSearchParams(form).toString(),
  });
  return { status: res.status, json: await readJson(res) };
}

async function apiGet(env, path, accessToken) {
  const headers = { 'x-api-key': apiKey(env), Accept: 'application/json' };
  if (accessToken) headers.Authorization = 'Bearer ' + accessToken;
  const res = await timedFetch(urls(env).api + path, { method: 'GET', headers });
  return { status: res.status, json: await readJson(res) };
}

/** GET /etsy/callback — Etsy sends the owner back here with ?code&state. */
export async function finishConnect(request, env) {
  const q = new URL(request.url).searchParams;
  if (q.get('error')) return { error: 'denied', detail: q.get('error') };
  const state = q.get('state') || '';
  const code = q.get('code') || '';
  if (!/^[A-Za-z0-9_-]{16,128}$/.test(state) || !code) return { error: 'bad_request' };

  const raw = await kvTake(env, 'oauth_state:' + state); // read and removed in one statement: one use only
  if (!raw) return { error: 'state' };
  let saved;
  try { saved = JSON.parse(raw); } catch (e) { return { error: 'state' }; }
  if (!saved.verifier || Date.now() - saved.created > STATE_MAX_AGE_MS) return { error: 'state' };

  let tok;
  try {
    tok = await tokenRequest(env, {
      grant_type: 'authorization_code',
      client_id: env.ETSY_KEYSTRING,
      redirect_uri: callbackUrl(request),
      code,
      code_verifier: saved.verifier,
    });
  } catch (e) {
    return { error: 'token_network' };
  }
  if (tok.status !== 200 || !tok.json || !tok.json.access_token || !tok.json.refresh_token) {
    await logEvent(env, 'etsy_connect_failed', 'token http ' + tok.status + ' ' + ((tok.json && (tok.json.error || tok.json.error_description)) || ''));
    return { error: 'token', detail: tok.status };
  }

  // Which shop is this? It must be OUR shop, otherwise the connection is thrown away.
  const cfg = settings(env);
  const access = tok.json.access_token;
  const userId = /^\d+\./.test(access) ? access.split('.')[0] : null;
  let shopId = null;
  let shopName0 = null;
  const tried = [];
  try {
    const me = await apiGet(env, '/users/me', access);
    tried.push('me ' + me.status);
    if (me.status === 200 && me.json && me.json.shop_id) shopId = String(me.json.shop_id);
  } catch (e) { tried.push('me net'); }
  // 2 Dec 2026, first live connect: /shops/<user id> answered 404 - the user id is NOT the shop id for our shop.
  // So ask Etsy for the shop OWNED by this user (getShopByOwnerUserId) before falling back to the user id.
  if (!shopId && userId) {
    try {
      const own = await apiGet(env, '/users/' + userId + '/shops', access);
      tried.push('owner ' + own.status);
      const j = own.json && Array.isArray(own.json.results) ? own.json.results[0] : own.json;
      if (own.status === 200 && j && j.shop_id) { shopId = String(j.shop_id); if (j.shop_name) shopName0 = String(j.shop_name); }
    } catch (e) { tried.push('owner net'); }
  }
  if (!shopId) shopId = userId; // last resort (old Etsy note: the token's user id may also be the shop id)
  if (!shopId) { await logEvent(env, 'etsy_connect_failed', 'shop unknown: ' + tried.join(', ')); return { error: 'shop_unknown' }; }

  let shopName = null;
  const wantId = cfg.etsy && cfg.etsy.shopId ? String(cfg.etsy.shopId) : null;
  if (wantId) {
    if (wantId !== shopId) {
      await logEvent(env, 'etsy_connect_refused', 'another shop tried to connect');
      return { error: 'wrong_shop' };
    }
  } else {
    if (shopName0) {
      shopName = shopName0;
    } else {
      let shop;
      try { shop = await apiGet(env, '/shops/' + shopId, access); } catch (e) { return { error: 'shop_network' }; }
      if (shop.status !== 200 || !shop.json || !shop.json.shop_name) {
        await logEvent(env, 'etsy_connect_failed', 'shop lookup http ' + shop.status + ' (' + tried.join(', ') + ')');
        return { error: 'shop_lookup', detail: shop.status };
      }
      shopName = String(shop.json.shop_name);
    }
    const want = String((cfg.etsy && cfg.etsy.shopName) || '');
    if (!want || shopName.toLowerCase() !== want.toLowerCase()) {
      await logEvent(env, 'etsy_connect_refused', 'another shop tried to connect');
      return { error: 'wrong_shop' };
    }
  }

  // What did the owner really allow? Etsy says it in "scope" (it can be less than we asked for). No "scope" in the
  // answer means "exactly what was asked for" (OAuth 2.0, RFC 6749 section 5.1).
  const said = scopeList(tok.json.scope);
  const scopes = said.length ? said : scopeList(saved.scopes);
  const st = await etsyStatus(env);
  if (st.connected) {
    // Never swap a working connection for one that can do less - the order check must not stop.
    const lost = missingFrom(wantedScopes(env).filter((s) => st.scopes.includes(s)), scopes);
    if (lost.length) {
      await logEvent(env, 'etsy_connect_refused', 'the new permission lacks ' + lost.join(' ') + ' - the old connection stays');
      return { error: 'scopes_lost', detail: lost.join(' ') };
    }
  }

  const now = Date.now();
  await saveConnection(env, {
    access_token: access,
    refresh_token: tok.json.refresh_token,
    expires_at: now + Math.max(60, Number(tok.json.expires_in) || 3600) * 1000,
    user_id: userId,
    shop_id: shopId,
    shop_name: shopName,
    scopes,
    connected_at: now,
    refreshed_at: now,
  });
  await setHealth(env, { reconnect: false, lastError: null });
  await logEvent(env, 'etsy_connected', 'shop ' + (shopName || shopId) + ', scopes ' + scopes.join(' '));
  return { ok: true, shop: shopName || shopId, scopes, missing: missingFrom(wantedScopes(env), scopes) };
}

// ---------------------------------------------------------------- access token (refreshed only when it has run out)

async function refresh(env, conn) {
  let tok;
  try {
    tok = await tokenRequest(env, { grant_type: 'refresh_token', client_id: env.ETSY_KEYSTRING, refresh_token: conn.refresh_token });
  } catch (e) {
    return { error: 'network' };
  }
  if (tok.status === 200 && tok.json && tok.json.access_token) {
    // The owner may have connected again while this refresh was on its way: the newer connection wins.
    const cur = await getConnection(env);
    if (cur && cur.connected_at !== conn.connected_at) return { conn: cur };
    const said = scopeList(tok.json.scope);
    const now = Date.now();
    const next = {
      ...conn,
      access_token: tok.json.access_token,
      refresh_token: tok.json.refresh_token || conn.refresh_token,
      expires_at: now + Math.max(60, Number(tok.json.expires_in) || 3600) * 1000,
      refreshed_at: now,
    };
    if (said.length) next.scopes = said;
    await saveConnection(env, next);
    await setHealth(env, { reconnect: false });
    return { conn: next };
  }
  // Another request may be refreshing at this very moment (the refresh token can change on every refresh):
  // look a few times for the token it saves before concluding anything.
  for (let i = 0; i < 4; i++) {
    const again = await getConnection(env);
    if (again && again.refresh_token !== conn.refresh_token && again.expires_at - 60000 > Date.now()) return { conn: again };
    await sleep(350);
  }
  if (tok.status === 400 || tok.status === 401) {
    const now2 = await getConnection(env);
    if (now2 && now2.refresh_token === conn.refresh_token) {
      // the refresh token is no longer valid (90 days unused, or access was removed on Etsy): the owner has to connect again
      await setHealth(env, { reconnect: true, reconnectAt: Date.now(), lastError: { at: Date.now(), what: 'refresh http ' + tok.status } });
      await logEvent(env, 'etsy_reconnect_needed', 'refresh http ' + tok.status);
      return { error: 'reconnect' };
    }
    return { error: 'refresh_race' };
  }
  return { error: tok.status === 429 ? 'rate' : 'http_' + tok.status };
}

async function currentConnection(env, { force = false } = {}) {
  const conn = await getConnection(env);
  if (!conn || !conn.refresh_token) return { error: 'not_connected' };
  if (!force && conn.access_token && conn.expires_at - 60000 > Date.now()) return { conn };
  return refresh(env, conn);
}

// ---------------------------------------------------------------- the one question we ask Etsy

/** Our own overall brake on requests to Etsy (far below the app's limits of 10 per second and 10,000 per day). */
async function withinEtsyBudget(env, lane) {
  const cfg = settings(env);
  const a = cfg.activation || {};
  const perMin = Number(a.maxEtsyPerMinute) > 0 ? Number(a.maxEtsyPerMinute) : 20;
  const perDay = Number(a.maxEtsyPerDay) > 0 ? Number(a.maxEtsyPerDay) : 2000;
  const now = Date.now();
  // building a draft (lane 'draft') has its own allowance per minute, so it can never make a buyer's order check wait
  const m = await counterBump(env, lane === 'draft' ? 'g:etsy:draft' : 'g:etsy:min', Math.floor(now / 60000));
  if (m > (lane === 'draft' ? 60 : perMin)) return false;
  const d = await counterBump(env, 'g:etsy:day', Math.floor(now / 86400000));
  return d <= perDay;
}

/**
 * Reads one receipt of our shop. Answers:
 *   { result: 'ok', listingIds }   a paid order of our shop
 *   { result: 'not_found' }        Etsy says plainly there is no such order in our shop (or it is canceled / refunded)
 *   { result: 'not_paid' }         the order exists, the payment has not gone through yet
 *   { result: 'busy' }             too many requests right now — nobody is let in, the buyer tries again in a minute
 *   { result: 'error', reason }    OUR side or Etsy could not answer — the caller lets the buyer in and checks again later
 *
 * Until the service has read at least ONE receipt successfully ("proven"), a "no" from Etsy is not trusted:
 * this code has never run against the live API, and a mistake of ours must not turn away a paying buyer.
 */
export async function verifyReceipt(env, order) {
  if (!hasApiKey(env)) return { result: 'error', reason: 'no_api_key' };
  const health = await getHealth(env);
  // The owner has to connect again: do not knock on Etsy's door for every buyer meanwhile — one new try per hour is enough.
  if (health.reconnect && Date.now() - (health.reconnectAt || 0) < 3600000) return { result: 'error', reason: 'reconnect' };
  let c = await currentConnection(env);
  if (c.error === 'rate') return { result: 'busy' };
  if (c.error) return { result: 'error', reason: c.error === 'network' ? 'etsy_down' : c.error };
  if (!(await withinEtsyBudget(env))) {
    await logEvent(env, 'etsy_budget', 'our own cap on requests to Etsy was reached — activations wait');
    return { result: 'busy' };
  }

  const ask = (conn) => apiGet(env, '/shops/' + conn.shop_id + '/receipts/' + order, conn.access_token);
  let res;
  let retried = false;
  try {
    res = await ask(c.conn);
  } catch (e) {
    retried = true;
    try { res = await ask(c.conn); } catch (e2) { res = null; }
  }
  if (res && res.status === 401 && !retried) {
    // the token was refused: refresh once, ask once more
    retried = true;
    c = await currentConnection(env, { force: true });
    if (c.error === 'rate') return { result: 'busy' };
    if (c.error) return { result: 'error', reason: c.error === 'network' ? 'etsy_down' : c.error };
    try { res = await ask(c.conn); } catch (e) { res = null; }
  } else if (res && res.status >= 500 && !retried) {
    retried = true;
    try { res = await ask(c.conn); } catch (e) { res = null; }
  }

  if (!res) {
    await setHealth(env, { lastError: { at: Date.now(), what: 'network' } });
    return { result: 'error', reason: 'etsy_down' };
  }
  if (res.status === 200 && res.json && res.json.receipt_id) {
    const r = res.json;
    await setHealth(env, { lastOk: Date.now(), lastError: null, proven: true, reconnect: false });
    if (String(r.receipt_id) !== String(order)) return { result: 'not_found' };
    const status = String(r.status || '').toLowerCase();
    const listingIds = Array.isArray(r.transactions)
      ? r.transactions.map((t) => Number(t && t.listing_id)).filter((n) => Number.isFinite(n) && n > 0)
      : [];
    if (status === 'canceled' || status === 'fully refunded') return { result: 'not_found' };
    if (r.is_paid === true || status === 'paid' || status === 'completed') return listingIds.length ? { result: 'ok', listingIds } : { result: 'not_found' };
    return { result: 'not_paid' };
  }
  if (res.status === 429) return { result: 'busy' };
  if (res.status === 404 || res.status === 400) {
    // "No such order in your shop". Trusted only after the first receipt was ever read successfully.
    // (403 is NOT treated as "no": Etsy answers 403 when the API key or the permission is the problem — that is our side.)
    if (health.proven) return { result: 'not_found' };
    await logEvent(env, 'etsy_unproven', 'Etsy answered http ' + res.status + ' before any receipt was ever read successfully — buyer let in, check the connection');
    return { result: 'error', reason: 'unproven' };
  }
  await setHealth(env, { lastError: { at: Date.now(), what: 'http ' + res.status } });
  await logEvent(env, 'etsy_error', 'receipt http ' + res.status);
  return { result: 'error', reason: res.status >= 500 ? 'etsy_down' : 'http_' + res.status };
}

/**
 * One request about our own shop's listings (listings.js, drafts.js). form = plain object, FormData for an upload, or JsonBody. path(shopId) -> the address after /v3/application.
 * Answers { status, json, shopId } or { error }. Refreshes the token once when Etsy refuses it; never repeats a write by itself.
 */
/** A request body that must go as JSON (updateListingInventory), not as a form. */
export class JsonBody { constructor(value) { this.value = value; } }

export async function shopRequest(env, method, path, form, lane) {
  if (!hasApiKey(env)) return { error: 'no_api_key' };
  let c = await currentConnection(env);
  if (c.error) return { error: c.error === 'network' ? 'etsy_down' : c.error };
  for (let i = 0; ; i++) {
    if (!(await withinEtsyBudget(env, lane))) return { error: 'busy' };
    const headers = { 'x-api-key': apiKey(env), Accept: 'application/json', Authorization: 'Bearer ' + c.conn.access_token };
    const init = { method, headers };
    const upload = form instanceof FormData;
    if (upload) init.body = form;
    else if (form instanceof JsonBody) { headers['Content-Type'] = 'application/json'; init.body = JSON.stringify(form.value); }
    else if (form) { headers['Content-Type'] = 'application/x-www-form-urlencoded'; init.body = new URLSearchParams(form).toString(); }
    let res;
    try { res = await timedFetch(urls(env).api + path(c.conn.shop_id), init, upload ? 60000 : TIMEOUT_MS); } catch (e) { return { error: 'etsy_down' }; }
    if (res.status === 401 && i === 0) {
      c = await currentConnection(env, { force: true });
      if (c.error) return { error: c.error === 'network' ? 'etsy_down' : c.error };
      continue;
    }
    return { status: res.status, json: await readJson(res), shopId: c.conn.shop_id };
  }
}
