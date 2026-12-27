// GUEST LIST (RSVP) — added 2 Dec 2026 for the birthday invitation series (Osnova A). Guide: service/README.md §15.
//
//   POST /api/event          { hash, date? }                      -> { event, key }   the buyer's event (one per product link)
//   POST /api/rsvp/{event}   { g, name, yes, n, wish? }           -> a guest's reply (the same guest id may change it);
//                                                                    answers { ok, changed, no } - no = the guest's place among those coming (0 for "no")
//   POST /api/guests         { event, key, remove? }              -> the host's list: every reply and the totals (a wedding's list also says site: true)
//
// Who may do what:
// - An event is made only through a product link that may still sign (opened, not run out, not withdrawn) and only for a
//   product with "rsvp": true in config.json. The event id is DERIVED from the product link (HMAC with HASH_KEY), so one
//   purchase has exactly one guest list, the buyer can always get it back from their own page, and the event id says
//   nothing about the product link. The event id goes into the invitation's data, which is signed — a guest cannot point
//   an invitation at another list without breaking the signature.
// - The host key is derived from the event id the same way and is NEVER stored: whoever has it sees the list.
// - Guests' names and wishes are deleted by the daily tidy-up "keepDaysAfterParty" days after the party date
//   (no date given: "keepDaysWithoutDate" days after the event was made). No IP address is kept, only the hourly brake.
import { tables, getHashKey } from './db.js';
import { hmac, b64url, ipKey } from './crypto.js';
import { settings, productOf } from './settings.js';
import { counterBump } from './db.js';
import { visitorOf, HASH_RE } from './links.js';

const DAY = 86400000;
const HOUR = 3600000;
export const ID_RE = /^[A-Za-z0-9_-]{22}$/;

export function rsvpSettings(cfg) {
  const r = cfg.rsvp || {};
  const num = (v, d, min = 0) => (v === undefined || v === null || !Number.isFinite(Number(v)) || Number(v) < min ? d : Number(v));
  return {
    maxReplies: Math.floor(num(r.maxRepliesPerEvent, 300, 1)),
    maxPartySize: Math.floor(num(r.maxPartySize, 10, 1)),
    nameMax: Math.floor(num(r.nameMaxChars, 60, 10)),
    wishMax: Math.floor(num(r.wishMaxChars, 200, 0)),
    keepAfterMs: num(r.keepDaysAfterParty, 60) * DAY,
    keepNoDateMs: num(r.keepDaysWithoutDate, 120) * DAY,
    repliesPerVisitor: Math.floor(num(r.maxRepliesPerVisitorHour, 30)),
    eventsPerVisitor: Math.floor(num(r.maxEventCallsPerVisitorHour, 60)),
    listsPerVisitor: Math.floor(num(r.maxListReadsPerVisitorHour, 240)),
  };
}

export function rsvpOn(cfg, product) {
  const p = productOf(cfg, product);
  return !!(p && p.rsvp === true);
}

export async function eventIdFor(key, linkHash) {
  return b64url(await hmac(key, 'event:' + linkHash)).slice(0, 22);
}
export async function hostKeyFor(key, eventId) {
  return b64url(await hmac(key, 'host:' + eventId)).slice(0, 22);
}

/** Same length strings compared without an early exit. */
function sameText(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let x = 0;
  for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return x === 0;
}

/**
 * Plain text only: control and format characters (also bidi overrides and zero-width tricks) are dropped, every kind of
 * space or line break becomes one space, the ends are trimmed, and the text is cut to max characters (whole characters,
 * not halves of an emoji). The pages always show it as text (textContent), never as HTML.
 */
export function cleanText(v, max) {
  if (typeof v !== 'string') return '';
  let s = v.normalize('NFC').replace(/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]+/gu, ' ').replace(/\s+/gu, ' ').trim();
  const chars = Array.from(s);
  if (chars.length > max) s = chars.slice(0, max).join('').trim();
  return s;
}

/** How far ahead a date may be. A save the date goes out early, so a wedding ("site": true) may be about three years away. */
export const DAYS_AHEAD = 730, SITE_DAYS_AHEAD = 1100;
const daysAhead = (cfg, product) => ((productOf(cfg, product) || {}).site === true ? SITE_DAYS_AHEAD : DAYS_AHEAD);

/** "2027-03-14" -> that day at 12:00 UTC (ms); anything else, or a date too far away, -> null. */
export function partyDate(v, now, maxDays = DAYS_AHEAD) {
  if (typeof v !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(v)) return null;
  const t = Date.parse(v + 'T12:00:00Z');
  if (!Number.isFinite(t) || new Date(t).toISOString().slice(0, 10) !== v) return null;
  if (t < now - 7 * DAY || t > now + maxDays * DAY) return null;
  return t;
}

async function brake(env, ip, kind, max) {
  if (!(max > 0)) return true;
  const who = await ipKey(await getHashKey(env), visitorOf(ip));
  return (await counterBump(env, who + ':' + kind, Math.floor(Date.now() / HOUR))) <= max;
}
const slowDown = { http: 429, body: { ok: false, error: 'slow_down' } };
const notFound = { http: 404, body: { ok: false, error: 'not_found' } };

/** When this event's guest data is deleted. */
function deleteAt(S, partyAt, created) {
  return partyAt ? partyAt + S.keepAfterMs : created + S.keepNoDateMs;
}

// ---------------------------------------------------------------- POST /api/event

export async function makeEvent(env, input) {
  const hash = typeof input.hash === 'string' ? input.hash : '';
  if (!HASH_RE.test(hash)) return notFound;
  const cfg = settings(env);
  const S = rsvpSettings(cfg);
  const t = tables(env);
  const now = Date.now();
  if (!(await brake(env, input.ip, 'e', S.eventsPerVisitor))) return slowDown;

  // the same conditions as for signing an invitation: opened, not run out, not withdrawn
  const link = await env.DB.prepare(
    `SELECT product FROM ${t.links} WHERE hash = ?1 AND revoked = 0 AND first_open IS NOT NULL AND expires IS NOT NULL AND expires > ?2`)
    .bind(hash, now).first();
  if (!link) {
    const any = await env.DB.prepare(`SELECT revoked FROM ${t.links} WHERE hash = ?1`).bind(hash).first();
    return any ? { http: 410, body: { ok: false, error: 'expired' } } : notFound;
  }
  if (!rsvpOn(cfg, link.product)) return { http: 409, body: { ok: false, error: 'rsvp_off' } };

  const key = await getHashKey(env);
  const eventId = await eventIdFor(key, hash);
  const date = input.date === undefined || input.date === null || input.date === '' ? undefined : partyDate(input.date, now, daysAhead(cfg, link.product));
  if (date === null) return { http: 400, body: { ok: false, error: 'bad_date' } };

  // a date that is given replaces the old one; "no date" leaves the old one as it is
  await env.DB.prepare(
    `INSERT INTO ${t.events} (event_id, product, created, party_at, updated) VALUES (?1, ?2, ?3, ?4, ?3)
     ON CONFLICT(event_id) DO UPDATE SET party_at = COALESCE(excluded.party_at, party_at), updated = excluded.updated`)
    .bind(eventId, link.product, now, date === undefined ? null : date).run();
  const row = await env.DB.prepare(`SELECT party_at, created FROM ${t.events} WHERE event_id = ?1`).bind(eventId).first();
  return {
    http: 200,
    body: { ok: true, event: eventId, key: await hostKeyFor(key, eventId), partyAt: row.party_at, deleteAt: deleteAt(S, row.party_at, row.created) },
  };
}

// ---------------------------------------------------------------- POST /api/rsvp/{event}

export async function saveReply(env, eventId, input) {
  if (!ID_RE.test(eventId)) return notFound;
  const cfg = settings(env);
  const S = rsvpSettings(cfg);
  const t = tables(env);
  const now = Date.now();

  const g = typeof input.g === 'string' ? input.g : '';
  if (!ID_RE.test(g)) return { http: 400, body: { ok: false, error: 'bad_guest' } };
  const name = cleanText(input.name, S.nameMax);
  if (!name) return { http: 400, body: { ok: false, error: 'no_name' } };
  if (typeof input.yes !== 'boolean') return { http: 400, body: { ok: false, error: 'bad_answer' } };
  let n = 0;
  if (input.yes) {
    n = Number(input.n === undefined ? 1 : input.n);
    if (!Number.isInteger(n) || n < 1 || n > S.maxPartySize) return { http: 400, body: { ok: false, error: 'bad_count', max: S.maxPartySize } };
  }
  const wish = cleanText(input.wish, S.wishMax);

  if (!(await brake(env, input.ip, 'r', S.repliesPerVisitor))) return slowDown;

  const ev = await env.DB.prepare(`SELECT event_id, product, party_at, created FROM ${t.events} WHERE event_id = ?1`).bind(eventId).first();
  if (!ev || deleteAt(S, ev.party_at, ev.created) <= now) return notFound;
  if (!rsvpOn(cfg, ev.product)) return notFound;

  // A new guest is added only while the list has room; the check and the insert are ONE statement.
  const upd = await env.DB.prepare(
    `UPDATE ${t.rsvps} SET name = ?3, yes = ?4, n = ?5, wish = ?6, updated = ?7 WHERE event_id = ?1 AND guest_id = ?2 RETURNING rowid`)
    .bind(eventId, g, name, input.yes ? 1 : 0, n, wish || null, now).first();
  if (upd) return { http: 200, body: { ok: true, changed: true, no: await yesOrdinal(env, t, eventId, g, input.yes) } };
  const ins = await env.DB.prepare(
    `INSERT INTO ${t.rsvps} (event_id, guest_id, name, yes, n, wish, created, updated)
     SELECT ?1, ?2, ?3, ?4, ?5, ?6, ?7, ?7
      WHERE (SELECT COUNT(*) FROM ${t.rsvps} WHERE event_id = ?1) < ?8
     ON CONFLICT(event_id, guest_id) DO UPDATE SET name = excluded.name, yes = excluded.yes, n = excluded.n, wish = excluded.wish, updated = excluded.updated
     RETURNING rowid`)
    .bind(eventId, g, name, input.yes ? 1 : 0, n, wish || null, now, S.maxReplies).first();
  if (!ins) return { http: 409, body: { ok: false, error: 'list_full' } };
  return { http: 200, body: { ok: true, changed: false, no: await yesOrdinal(env, t, eventId, g, input.yes) } };
}

/**
 * 20 Dec 2026 (Surprise 40th "Agent #N"): this guest's place among the guests who are coming, counted by the time of each
 * guest's FIRST reply (the column "created", which a changed reply never touches; ties by rowid). 1 = the first to say
 * yes. A changed reply keeps its number; a "no" gets 0. Only a number goes back - nothing about the other guests.
 */
async function yesOrdinal(env, t, eventId, g, yes) {
  if (!yes) return 0;
  const r = await env.DB.prepare(
    `SELECT COUNT(*) AS cnt FROM ${t.rsvps} AS o, (SELECT created, rowid AS rid FROM ${t.rsvps} WHERE event_id = ?1 AND guest_id = ?2) AS me
      WHERE o.event_id = ?1 AND o.yes = 1 AND (o.created < me.created OR (o.created = me.created AND o.rowid <= me.rid))`)
    .bind(eventId, g).first();
  return r && Number.isInteger(r.cnt) ? r.cnt : 0;
}

// ---------------------------------------------------------------- POST /api/guests

export async function guestList(env, input) {
  const eventId = typeof input.event === 'string' ? input.event : '';
  const hostKey = typeof input.key === 'string' ? input.key : '';
  if (!ID_RE.test(eventId) || !ID_RE.test(hostKey)) return notFound;
  const cfg = settings(env);
  const S = rsvpSettings(cfg);
  const t = tables(env);
  const now = Date.now();
  if (!(await brake(env, input.ip, 'l', S.listsPerVisitor))) return slowDown;

  const key = await getHashKey(env);
  if (!sameText(await hostKeyFor(key, eventId), hostKey)) return notFound;
  const ev = await env.DB.prepare(`SELECT event_id, product, party_at, created FROM ${t.events} WHERE event_id = ?1`).bind(eventId).first();
  if (!ev || deleteAt(S, ev.party_at, ev.created) <= now) return notFound;

  if (input.remove !== undefined) {
    const id = Number(input.remove);
    if (!Number.isSafeInteger(id) || id <= 0) return { http: 400, body: { ok: false, error: 'bad_remove' } };
    await env.DB.prepare(`DELETE FROM ${t.rsvps} WHERE event_id = ?1 AND rowid = ?2`).bind(eventId, id).run();
  }

  const rows = (await env.DB.prepare(
    `SELECT rowid AS id, name, yes, n, wish, created, updated FROM ${t.rsvps} WHERE event_id = ?1 ORDER BY created ASC, rowid ASC`)
    .bind(eventId).all()).results || [];
  const totals = { yes: 0, no: 0, people: 0, replies: rows.length };
  const replies = rows.map((r) => {
    if (r.yes) { totals.yes++; totals.people += r.n; } else totals.no++;
    return { id: r.id, name: r.name, yes: !!r.yes, n: r.n, wish: r.wish || '', at: r.updated };
  });
  return {
    http: 200,
    body: { ok: true, partyAt: ev.party_at, deleteAt: deleteAt(S, ev.party_at, ev.created), max: S.maxReplies, totals, replies, now,
      ...((productOf(cfg, ev.product) || {}).site === true ? { site: true } : {}) }, // the page then speaks of a wedding, not of a party
  };
}

// ---------------------------------------------------------------- daily tidy-up

/** Statements for the daily tidy-up: guests' replies and their events go once their keeping time is over. */
export function rsvpHousekeeping(env, cfg, now) {
  const t = tables(env);
  const S = rsvpSettings(cfg);
  const over = `(CASE WHEN party_at IS NOT NULL THEN party_at + ?2 ELSE created + ?3 END) <= ?1`;
  return [
    env.DB.prepare(`DELETE FROM ${t.rsvps} WHERE event_id IN (SELECT event_id FROM ${t.events} WHERE ${over})`).bind(now, S.keepAfterMs, S.keepNoDateMs),
    env.DB.prepare(`DELETE FROM ${t.events} WHERE ${over}`).bind(now, S.keepAfterMs, S.keepNoDateMs),
  ];
}
