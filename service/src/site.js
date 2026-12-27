// WEDDING WEBSITE — added 25 Dec 2026. A page the couple can keep changing after the link has been sent. Guide: service/README.md §18.
//
//   POST /api/site        { hash, date, data? }            -> { site, edit, event, key, v }   makes the couple's site, or gives the same one back
//   GET  /api/site/{id}                                     -> { product, data, date, v, event }  what a guest's page shows
//   POST /api/site/save   { site, edit, data, date, v? }    -> { v }   saves a change; the guests' link stays the same
//   POST /api/site/mine   { site, edit }                    -> { data, date, v, event, key }   opens the couple's editor
//   POST /api/site/upgrade { hash, site, edit }             -> the same site, now shown as the product of the second purchase
//   PUT, DELETE /api/site/{id}/photo?k={edit key}           -> { photo, photoV }   the one photo of the couple (the body = its bytes)
//   GET  /api/site/{id}/photo                               -> the picture itself, or 404
//
// How it differs from an invitation (src/links.js, "sign"):
// - An invitation carries its own text inside the link, so a changed text is a new link. A wedding site is sent out months
//   ahead and its plans change, so here the text is KEPT by the service and the guests' link never changes.
// - A site is MADE only through a product link that may still sign (opened, not run out, not withdrawn), and only for a
//   product with "site": true in config.json. After that the edit key is enough: the couple can edit until the site itself
//   closes, long after the 30 days of the product link.
// - The site id and the edit key are DERIVED (HMAC with HASH_KEY): one purchase has one site, and the edit key is never stored.
// - UPGRADE (save the date -> wedding website): the couple's second purchase does not make a second site, it lifts the first
//   one ("siteLevel" 1 -> 2 in config.json). The guests' link, the texts and the replies stay. One purchase is used once:
//   either for its own site or for one upgrade ("joined" = the site id that purchase would have had, never its link).
// - Everything is deleted "keepDaysAfterParty" days after the wedding, together with the guest list (same clock, same date).
import { tables, getHashKey, counterBump } from './db.js';
import { hmac, sha256, b64url, ipKey } from './crypto.js';
import { settings, productOf } from './settings.js';
import { visitorOf, HASH_RE } from './links.js';
import { ID_RE, rsvpSettings, eventIdFor, hostKeyFor, partyDate, SITE_DAYS_AHEAD } from './rsvp.js';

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
    photoMax: Math.floor(num(s.photoMaxBytes, 358400, 1024)),
    readsPerVisitor: Math.floor(num(s.maxReadsPerVisitorHour, 1200)),
  };
}

export function siteOn(cfg, product) {
  const p = productOf(cfg, product);
  return !!(p && p.site === true && p.rsvp === true);
}

/** 1 = save the date, 2 = the whole wedding website. */
export function siteLevel(cfg, product) {
  const n = Number((productOf(cfg, product) || {}).siteLevel);
  return Number.isInteger(n) && n > 0 ? n : 1;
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

  // "joined": this purchase was used to upgrade an earlier site, so its page opens that one
  const known = () => env.DB.prepare(`SELECT site_id FROM ${t.sites} WHERE site_id = ?1 OR joined = ?1`).bind(siteId).first();
  const have = await known();
  if (!have) {
    const date = partyDate(input.date, now, SITE_DAYS_AHEAD);
    if (date === null) return bad('bad_date'); // a wedding site needs its date: it decides when everything is deleted
    const p = prepare(input.data === undefined ? {} : input.data, S);
    if (p.error) return p.error;
    const eventId = await eventIdFor(key, hash);
    await env.DB.batch([
      env.DB.prepare(
        `INSERT INTO ${t.events} (event_id, product, created, party_at, updated) VALUES (?1, ?2, ?3, ?4, ?3)
         ON CONFLICT(event_id) DO UPDATE SET party_at = excluded.party_at, updated = excluded.updated`).bind(eventId, link.product, now, date),
      env.DB.prepare(
        `INSERT OR IGNORE INTO ${t.sites} (site_id, product, event_id, data, party_at, v, created, updated, revoked)
         SELECT ?1, ?2, ?3, ?4, ?5, 1, ?6, ?6, 0 WHERE NOT EXISTS (SELECT 1 FROM ${t.sites} WHERE joined = ?1)`)
        .bind(siteId, link.product, eventId, p.text, date, now),
    ]);
  }
  const id = have ? have.site_id : (await known()).site_id;
  const row = await liveSite(env, cfg, id, now);
  if (!row) return { http: 410, body: { ok: false, error: 'closed' } };
  return { http: 200, body: { ok: true, made: !have, site: id, edit: await editKeyFor(key, id), ...(await inside(env, key, row)) } };
}

async function inside(env, key, row) {
  return { ...(await photoOf(env, row.site_id)), product: row.product, data: JSON.parse(row.data), date: isoDay(row.party_at), v: row.v, event: row.event_id, key: await hostKeyFor(key, row.event_id) };
}

// ---------------------------------------------------------------- GET /api/site/{id}

export async function readSite(env, id, ip) {
  if (!ID_RE.test(id)) return notFound;
  const cfg = settings(env);
  if (!(await brake(env, ip, 'sr', siteSettings(cfg).readsPerVisitor))) return slowDown;
  const row = await liveSite(env, cfg, id, Date.now());
  if (!row) return notFound;
  // never the edit key and never the host key: whoever has the guests' link sees the page and can reply, nothing else
  return { http: 200, body: { ok: true, product: row.product, data: JSON.parse(row.data), date: isoDay(row.party_at), v: row.v, event: row.event_id, ...(await photoOf(env, id)) } };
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
  return me ? { http: 200, body: { ok: true, ...(await inside(env, me.key, me.row)) } } : notFound;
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
  const date = input.date === undefined || input.date === isoDay(row.party_at) ? row.party_at : partyDate(input.date, now, SITE_DAYS_AHEAD);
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

// ---------------------------------------------------------------- POST /api/site/upgrade

export async function upgradeSite(env, input) {
  const hash = typeof input.hash === 'string' ? input.hash : '';
  if (!HASH_RE.test(hash)) return notFound;
  const cfg = settings(env);
  const t = tables(env);
  const now = Date.now();
  if (!(await brake(env, input.ip, 's', siteSettings(cfg).savesPerVisitor))) return slowDown;
  const me = await asOwner(env, cfg, input, now); // both are needed: the second purchase AND the couple's own edit link
  if (!me) return notFound;

  const link = await env.DB.prepare(`SELECT product, revoked, first_open, expires FROM ${t.links} WHERE hash = ?1`).bind(hash).first();
  if (!link) return notFound;
  if (link.revoked || link.first_open === null || link.expires === null || link.expires <= now) return { http: 410, body: { ok: false, error: 'expired' } };
  if (!siteOn(cfg, link.product)) return { http: 409, body: { ok: false, error: 'site_off' } };

  const from = me.row.product;
  const own = await siteIdFor(me.key, hash);
  const done = await env.DB.prepare(`SELECT site_id FROM ${t.sites} WHERE joined = ?1`).bind(own).first();
  if (!(done && done.site_id === me.row.site_id)) { // asking twice is harmless
    if (done || own === me.row.site_id) return { http: 409, body: { ok: false, error: 'already_used' } };
    if (siteLevel(cfg, link.product) <= siteLevel(cfg, from)) return { http: 409, body: { ok: false, error: 'not_an_upgrade' } };
    // one statement: the purchase has not been used for a site or another upgrade, and nobody upgraded this site meanwhile
    const up = await env.DB.prepare(
      `UPDATE ${t.sites} SET product = ?2, joined = ?3, updated = ?4, v = v + 1
        WHERE site_id = ?1 AND product = ?5 AND NOT EXISTS (SELECT 1 FROM ${t.sites} WHERE site_id = ?3 OR joined = ?3) RETURNING v`)
      .bind(me.row.site_id, link.product, own, now, from).first();
    if (!up) return { http: 409, body: { ok: false, error: 'already_used' } };
    await env.DB.prepare(`UPDATE ${t.events} SET product = ?2, updated = ?3 WHERE event_id = ?1`).bind(me.row.event_id, link.product, now).run();
  }
  const row = await liveSite(env, cfg, me.row.site_id, now);
  if (!row) return notFound;
  return { http: 200, body: { ok: true, site: row.site_id, edit: input.edit, ...(await inside(env, me.key, row)) } };
}

// ---------------------------------------------------------------- the photo: GET, PUT, DELETE /api/site/{id}/photo
//
// One per site, in our own D1 (a value there may be up to 2 MB, also on the free plan; ours is at most 350 KB of picture = 467 KB of
// base64 text). Text and not a BLOB, because D1 hands a BLOB over as a list of numbers, which costs far more computing time.
// The pages send a picture that the browser has made small and drawn anew, so nothing else of the original file comes here.

/** What the page needs to show the photo; photoV changes with the picture, so an old one is never taken from the browser's memory. */
async function photoOf(env, id) {
  const p = await env.DB.prepare(`SELECT stamp FROM ${tables(env).photos} WHERE site_id = ?1`).bind(id).first();
  return { photo: !!p, photoV: p ? p.stamp : '' };
}

/** The type by the first bytes, never by what the sender says: JPEG or WebP, or '' for everything else. */
export function photoType(b) {
  const has = (at, ...x) => x.every((v, i) => b[at + i] === v);
  if (b.length > 100 && has(0, 0xff, 0xd8, 0xff)) return 'image/jpeg';
  if (b.length > 30 && has(0, 0x52, 0x49, 0x46, 0x46) && has(8, 0x57, 0x45, 0x42, 0x50)) return 'image/webp';
  return '';
}

// base64: the engine's own functions where it has them (much faster), else by hand
function toText(b) {
  if (b.toBase64) return b.toBase64();
  let s = '';
  for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode.apply(null, b.subarray(i, i + 8192));
  return btoa(s);
}
function toBytes(t) { return Uint8Array.fromBase64 ? Uint8Array.fromBase64(t) : Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); }

export async function readPhoto(env, id, ip) {
  if (!ID_RE.test(id)) return notFound;
  const cfg = settings(env);
  if (!(await brake(env, ip, 'sp', siteSettings(cfg).readsPerVisitor))) return slowDown;
  if (!(await liveSite(env, cfg, id, Date.now()))) return notFound;
  const p = await env.DB.prepare(`SELECT type, data FROM ${tables(env).photos} WHERE site_id = ?1`).bind(id).first();
  return p ? { type: p.type, bytes: toBytes(p.data) } : notFound;
}

/** read(max) gives the bytes, or 'too_large'. It is asked only after the edit key has been checked. */
export async function putPhoto(env, input, read) {
  const cfg = settings(env);
  const S = siteSettings(cfg);
  if (!(await brake(env, input.ip, 's', S.savesPerVisitor))) return slowDown;
  const me = await asOwner(env, cfg, input, Date.now());
  if (!me) return notFound;
  const bytes = await read(S.photoMax);
  if (bytes === 'too_large') return { http: 413, body: { ok: false, error: 'too_large', max: S.photoMax } };
  const type = photoType(bytes);
  if (!type) return { http: 415, body: { ok: false, error: 'not_a_photo', types: ['image/jpeg', 'image/webp'] } };
  const stamp = b64url(await sha256(bytes)).slice(0, 12);
  await env.DB.prepare(
    `INSERT INTO ${tables(env).photos} (site_id, stamp, type, updated, data) VALUES (?1, ?2, ?3, ?4, ?5)
     ON CONFLICT(site_id) DO UPDATE SET stamp = excluded.stamp, type = excluded.type, updated = excluded.updated, data = excluded.data`)
    .bind(me.row.site_id, stamp, type, Date.now(), toText(bytes)).run();
  return { http: 200, body: { ok: true, photo: true, photoV: stamp } };
}

export async function dropPhoto(env, input) {
  const cfg = settings(env);
  if (!(await brake(env, input.ip, 's', siteSettings(cfg).savesPerVisitor))) return slowDown;
  const me = await asOwner(env, cfg, input, Date.now());
  if (!me) return notFound;
  await env.DB.prepare(`DELETE FROM ${tables(env).photos} WHERE site_id = ?1`).bind(me.row.site_id).run();
  return { http: 200, body: { ok: true, photo: false, photoV: '' } };
}

// ---------------------------------------------------------------- daily tidy-up

export function siteHousekeeping(env, cfg, now) {
  const t = tables(env);
  return [env.DB.prepare(`DELETE FROM ${t.sites} WHERE party_at + ?2 <= ?1`).bind(now, rsvpSettings(cfg).keepAfterMs),
    // a photo never outlives its site, however the site went
    env.DB.prepare(`DELETE FROM ${t.photos} WHERE site_id NOT IN (SELECT site_id FROM ${t.sites})`)];
}
