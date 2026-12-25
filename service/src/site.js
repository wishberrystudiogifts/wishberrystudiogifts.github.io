// WEDDING WEBSITE — added 25 Dec 2026. A page the couple can keep changing after the link has been sent. Guide: service/README.md §18.
//
//   POST /api/site        { hash, date, data? }            -> { site, edit, event, key, v }   makes the couple's site, or gives the same one back
//   GET  /api/site/{id}                                     -> { product, data, date, v, event }  what a guest's page shows
//   POST /api/site/save   { site, edit, data, date, v? }    -> { v }   saves a change; the guests' link stays the same
//   POST /api/site/mine   { site, edit }                    -> { data, date, v, event, key }   opens the couple's editor
//
// How it differs from an invitation (src/links.js, "sign"):
// - An invitation carries its own text inside the link, so a changed text is a new link. A wedding site is sent out months
//   ahead and its plans change, so here the text is KEPT by the service and the guests' link never changes.
// - A site is MADE only through a product link that may still sign (opened, not run out, not withdrawn), and only for a
//   product with "site": true in config.json. After that the edit key is enough: the couple can edit until the site itself
//   closes, long after the 30 days of the product link.
// - The site id and the edit key are DERIVED (HMAC with HASH_KEY): one purchase has one site, and the edit key is never stored.
// - Everything is deleted "keepDaysAfterParty" days after the wedding, together with the guest list (same clock, same date).
import { tables, getHashKey, counterBump } from './db.js';
import { hmac, b64url, ipKey } from './crypto.js';
import { settings, productOf } from './settings.js';
import { visitorOf, HASH_RE } from './links.js';
import { ID_RE, rsvpSettings, eventIdFor, hostKeyFor, partyDate } from './rsvp.js';

const HOUR = 3600000;
const KEY_RE = /^[a-z][A-Za-z0-9]{0,29}$/;

export function siteSettings(cfg) {
  const s = cfg.sites || {};
  const num = (v, d, min = 0) => (v === undefined || v === null || !Number.isFinite(Number(v)) || Number(v) < min ? d : Number(v));
  return {
    maxBytes: Math.floor(num(s.maxBytes, 16384, 1024)),
    textMax: Math.floor(num(s.textMaxChars, 1200, 20)),
    listMax: Math.floor(num(s.listMaxItems, 24, 1)),
    savesPerVisitor: Math.floor(num(s.maxSavesPerVisitorHour, 120)),
    readsPerVisitor: Math.floor(num(s.maxReadsPerVisitorHour, 1200)),
  };
}

export function siteOn(cfg, product) {
  const p = productOf(cfg, product);
  return !!(p && p.site === true && p.rsvp === true);
}

async function siteIdFor(key, linkHash) { return b64url(await hmac(key, 'site:' + linkHash)).slice(0, 22); }
async function editKeyFor(key, siteId) { return b64url(await hmac(key, 'edit:' + siteId)).slice(0, 22); }

function sameText(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let x = 0;
  for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return x === 0;
}

/** Plain text that may have line breaks (at most two in a row). Control, bidi and zero-width characters are dropped. */
export function cleanLines(v, max) {
  let s = v.normalize('NFC').replace(/\r\n?/g, '\n').replace(/[\p{Zl}\p{Zp}]/gu, '\n')
    .replace(/\p{Cf}|(?!\n)\p{Cc}/gu, '').replace(/[^\S\n]+/gu, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
  const chars = Array.from(s);
  if (chars.length > max) s = chars.slice(0, max).join('').trim();
  return s;
}

/** Only an https address without a user name in it; anything else becomes ''. Fields for addresses end in "Url". */
export function cleanUrl(v) {
  if (typeof v !== 'string') return '';
  const raw = v.trim();
  if (!raw || raw.length > 600) return '';
  try {
    const u = new URL(/^[a-z][a-z0-9+.-]*:/i.test(raw) ? raw : 'https://' + raw);
    if (u.protocol !== 'https:' || u.username || u.password || !u.hostname.includes('.')) return '';
    return u.href;
  } catch (e) { return ''; }
}

/**
 * The couple's data: an object of texts, yes/no values, whole numbers, lists and small objects, at most 3 levels deep.
 * What does not fit is refused as a whole (null), so a page never shows half of a form. The pages show it as text only.
 */
export function cleanData(v, S, depth = 0) {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return null;
  const keys = Object.keys(v);
  if (keys.length > 60) return null;
  const out = {};
  for (const k of keys) {
    if (!KEY_RE.test(k)) return null;
    const r = cleanValue(v[k], k, S, depth);
    if (r === undefined) return null;
    if (r !== null) out[k] = r;
  }
  return out;
}
function cleanValue(x, key, S, depth) {
  if (x === null || x === undefined) return null;
  if (typeof x === 'string') return /Url$/.test(key) ? cleanUrl(x) : cleanLines(x, S.textMax);
  if (typeof x === 'boolean') return x;
  if (typeof x === 'number') return Number.isSafeInteger(x) ? x : undefined;
  if (depth >= 3) return undefined;
  if (Array.isArray(x)) {
    if (x.length > S.listMax) return undefined;
    const list = [];
    for (const i of x) {
      const r = cleanValue(i, key, S, depth + 1);
      if (r === undefined) return undefined;
      if (r !== null) list.push(r);
    }
    return list;
  }
  if (typeof x === 'object') { const o = cleanData(x, S, depth + 1); return o === null ? undefined : o; }
  return undefined;
}

async function brake(env, ip, kind, max) {
  if (!(max > 0)) return true;
  const who = await ipKey(await getHashKey(env), visitorOf(ip));
  return (await counterBump(env, who + ':' + kind, Math.floor(Date.now() / HOUR))) <= max;
}
const slowDown = { http: 429, body: { ok: false, error: 'slow_down' } };
const notFound = { http: 404, body: { ok: false, error: 'not_found' } };
const bad = (error, extra) => ({ http: 400, body: { ok: false, error, ...(extra || {}) } });
const isoDay = (ms) => new Date(ms).toISOString().slice(0, 10);

function prepare(data, S) {
  const clean = cleanData(data, S);
  if (!clean) return { error: bad('bad_data') };
  const text = JSON.stringify(clean);
  if (new TextEncoder().encode(text).length > S.maxBytes) return { error: bad('too_long', { max: S.maxBytes }) };
  return { text };
}

/** A living site, or null (never made, withdrawn, or past its keeping time — closed at once, even before the tidy-up). */
async function liveSite(env, cfg, id, now) {
  const t = tables(env);
  const row = await env.DB.prepare(`SELECT site_id, product, event_id, data, party_at, v, revoked FROM ${t.sites} WHERE site_id = ?1`).bind(id).first();
  if (!row || row.revoked || row.party_at + rsvpSettings(cfg).keepAfterMs <= now || !siteOn(cfg, row.product)) return null;
  return row;
}

// ---------------------------------------------------------------- POST /api/site

export async function makeSite(env, input) {
  const hash = typeof input.hash === 'string' ? input.hash : '';
  if (!HASH_RE.test(hash)) return notFound;
  const cfg = settings(env);
  const S = siteSettings(cfg);
  const t = tables(env);
  const now = Date.now();
  if (!(await brake(env, input.ip, 's', S.savesPerVisitor))) return slowDown;

  const key = await getHashKey(env);
  const siteId = await siteIdFor(key, hash);
  const link = await env.DB.prepare(
    `SELECT product FROM ${t.links} WHERE hash = ?1 AND revoked = 0 AND first_open IS NOT NULL AND expires IS NOT NULL AND expires > ?2`)
    .bind(hash, now).first();
  if (!link) {
    const any = await env.DB.prepare(`SELECT revoked FROM ${t.links} WHERE hash = ?1`).bind(hash).first();
    return any ? { http: 410, body: { ok: false, error: 'expired' } } : notFound;
  }
  if (!siteOn(cfg, link.product)) return { http: 409, body: { ok: false, error: 'site_off' } };

  const have = await env.DB.prepare(`SELECT site_id FROM ${t.sites} WHERE site_id = ?1`).bind(siteId).first();
  if (!have) {
    const date = partyDate(input.date, now);
    if (date === null) return bad('bad_date'); // a wedding site needs its date: it decides when everything is deleted
    const p = prepare(input.data === undefined ? {} : input.data, S);
    if (p.error) return p.error;
    const eventId = await eventIdFor(key, hash);
    await env.DB.batch([
      env.DB.prepare(
        `INSERT INTO ${t.events} (event_id, product, created, party_at, updated) VALUES (?1, ?2, ?3, ?4, ?3)
         ON CONFLICT(event_id) DO UPDATE SET party_at = excluded.party_at, updated = excluded.updated`).bind(eventId, link.product, now, date),
      env.DB.prepare(
        `INSERT OR IGNORE INTO ${t.sites} (site_id, product, event_id, data, party_at, v, created, updated, revoked) VALUES (?1, ?2, ?3, ?4, ?5, 1, ?6, ?6, 0)`)
        .bind(siteId, link.product, eventId, p.text, date, now),
    ]);
  }
  const row = await liveSite(env, cfg, siteId, now);
  if (!row) return { http: 410, body: { ok: false, error: 'closed' } };
  return { http: 200, body: { ok: true, made: !have, site: siteId, edit: await editKeyFor(key, siteId), ...(await inside(key, row)) } };
}

async function inside(key, row) {
  return { product: row.product, data: JSON.parse(row.data), date: isoDay(row.party_at), v: row.v, event: row.event_id, key: await hostKeyFor(key, row.event_id) };
}

// ---------------------------------------------------------------- GET /api/site/{id}

export async function readSite(env, id, ip) {
  if (!ID_RE.test(id)) return notFound;
  const cfg = settings(env);
  if (!(await brake(env, ip, 'sr', siteSettings(cfg).readsPerVisitor))) return slowDown;
  const row = await liveSite(env, cfg, id, Date.now());
  if (!row) return notFound;
  // never the edit key and never the host key: whoever has the guests' link sees the page and can reply, nothing else
  return { http: 200, body: { ok: true, product: row.product, data: JSON.parse(row.data), date: isoDay(row.party_at), v: row.v, event: row.event_id } };
}

// ---------------------------------------------------------------- POST /api/site/mine, POST /api/site/save

async function asOwner(env, cfg, input, now) {
  const id = typeof input.site === 'string' ? input.site : '';
  if (!ID_RE.test(id) || !ID_RE.test(typeof input.edit === 'string' ? input.edit : '')) return null;
  const key = await getHashKey(env);
  if (!sameText(await editKeyFor(key, id), input.edit)) return null;
  const row = await liveSite(env, cfg, id, now);
  return row ? { key, row } : null;
}

export async function mySite(env, input) {
  const cfg = settings(env);
  if (!(await brake(env, input.ip, 's', siteSettings(cfg).savesPerVisitor))) return slowDown;
  const me = await asOwner(env, cfg, input, Date.now());
  return me ? { http: 200, body: { ok: true, ...(await inside(me.key, me.row)) } } : notFound;
}

export async function saveSite(env, input) {
  const cfg = settings(env);
  const S = siteSettings(cfg);
  const t = tables(env);
  const now = Date.now();
  if (!(await brake(env, input.ip, 's', S.savesPerVisitor))) return slowDown;
  const me = await asOwner(env, cfg, input, now);
  if (!me) return notFound;
  const row = me.row;

  // the same day is always accepted (also after the wedding: photos, a thank-you); a new day must be a real one
  const date = input.date === undefined || input.date === isoDay(row.party_at) ? row.party_at : partyDate(input.date, now);
  if (date === null) return bad('bad_date');
  const p = prepare(input.data, S);
  if (p.error) return p.error;
  // "v" = the version the editor was opened with. If the other one of the couple saved meanwhile, nothing is overwritten.
  if (input.v !== undefined && !Number.isSafeInteger(input.v)) return bad('bad_version');
  const upd = await env.DB.prepare(
    `UPDATE ${t.sites} SET data = ?2, party_at = ?3, updated = ?4, v = v + 1 WHERE site_id = ?1 AND v = ?5 RETURNING v`)
    .bind(row.site_id, p.text, date, now, input.v === undefined ? row.v : input.v).first();
  if (!upd) return { http: 409, body: { ok: false, error: 'changed_meanwhile' } };
  await env.DB.prepare(`UPDATE ${t.events} SET party_at = ?2, updated = ?3 WHERE event_id = ?1`).bind(row.event_id, date, now).run();
  return { http: 200, body: { ok: true, v: upd.v, date: isoDay(date) } };
}

// ---------------------------------------------------------------- daily tidy-up

export function siteHousekeeping(env, cfg, now) {
  const t = tables(env);
  return [env.DB.prepare(`DELETE FROM ${t.sites} WHERE party_at + ?2 <= ?1`).bind(now, rsvpSettings(cfg).keepAfterMs)];
}
