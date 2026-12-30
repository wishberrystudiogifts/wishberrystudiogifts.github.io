// Wishberry product link service — Cloudflare Worker + D1.
//
//   POST /api/activate      { order, product? }  -> the buyer's personal product link(s) for that order
//   POST /api/open/{hash}                          -> counts one opening, checks the deadline and the limit
//   POST /api/sign          { hash, d }           -> signature for an invitation link; d = SHA-256 of its data (only while the product link is valid)
//   GET  /api/pubkey                               -> public key(s) the site uses to check signatures
//   GET  /api/status                               -> is the service up, is the shop connected (no secrets, no buyer data)
//   POST /api/event         { hash, date? }        -> the buyer's guest list: event id + host key (src/rsvp.js)
//   POST /api/rsvp/{event}  { g, name, yes, n, wish? } -> a guest's reply
//   POST /api/guests        { event, key, remove? } -> the host's list with the totals
//   POST /api/site, /api/site/mine, /api/site/save, /api/site/upgrade; GET /api/site/{id} -> an editable wedding website (src/site.js)
//   GET, PUT, DELETE /api/site/{id}/photo          -> the couple's one photo (writing needs ?k=<edit key>)
//   GET  /etsy/connect, /etsy/callback             -> the shop owner connects the shop once (OAuth 2.0 + PKCE)
//   GET  /api/listing/{id}                         -> title, tags and description of one of our published listings
//   GET  /etsy/edits, /etsy/edits/{id}             -> prepared changes of our listings: old -> new (src/listings.js)
//   POST /etsy/edits/{id}                          -> writes that change to Etsy, only if approved in listing-edits.json, once
//   GET, POST /etsy/drafts/{id}                    -> builds a prepared NEW listing on Etsy as a DRAFT, step by step (src/drafts.js)
//   once a day (cron)                              -> tidy-up of our own tables; it never calls Etsy
//   every 15 minutes (cron)                        -> one question to Etsy: are there new orders in our shop (src/orders.js)
//
// Guide for people: service/README.md.
import { ensureSchema, getSigningKey, tables, housekeeping, kvGet, kvPut } from './db.js';
import { settings, isAllowedOrigin, isMockMode, productKeys, productOf, limitsFor } from './settings.js';
import { activate, openLink, signLink, recheckOrder } from './links.js';
import { startConnect, finishConnect, etsyStatus } from './etsy.js';
import { homePage, connectError, connectDone, editsPage, editPage, draftsPage, draftPage, ETSY_NOTICE } from './pages.js';
import { draftList, draftView, draftStep } from './drafts.js';
import { showListing, listEdits, previewEdit, applyEdit } from './listings.js';
import { makeEvent, saveReply, guestList, rsvpHousekeeping } from './rsvp.js';
import { ORDER_CRON, watchOrders, ordersSummary, ordersHousekeeping } from './orders.js';
import { makeSite, readSite, mySite, saveSite, upgradeSite, siteHousekeeping, readPhoto, putPhoto, dropPhoto } from './site.js';

const MAX_BODY = 4 * 1024; // the largest honest request is about 100 characters
const MAX_SITE_BODY = 40 * 1024; // only for a wedding website's own texts (src/site.js then allows 16 KB of clean data)

function corsHeaders(cfg, request) {
  const origin = request.headers.get('Origin');
  const h = { Vary: 'Origin' };
  if (origin && isAllowedOrigin(cfg, origin)) {
    h['Access-Control-Allow-Origin'] = origin;
    h['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS';
    h['Access-Control-Allow-Headers'] = 'Content-Type';
    h['Access-Control-Max-Age'] = '86400';
  }
  return h;
}

function json(cfg, request, status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'no-referrer',
      ...corsHeaders(cfg, request),
    },
  });
}

/**
 * The page sends JSON as text/plain (no CORS preflight needed); we accept JSON whatever the content type says.
 * The size is checked BEFORE and WHILE reading — a large upload is dropped, never held in memory.
 * Answers an object, or null (not JSON / not an object), or 'too_large'.
 */
async function readBody(request, max = MAX_BODY) {
  const all = await readBytes(request, max);
  if (all === 'too_large') return all;
  if (!all.byteLength) return {};
  try {
    const o = JSON.parse(new TextDecoder().decode(all));
    return o && typeof o === 'object' && !Array.isArray(o) ? o : null;
  } catch (e) {
    return null;
  }
}

/** The bytes of the request, or 'too_large'. */
async function readBytes(request, max) {
  const declared = Number(request.headers.get('Content-Length') || 0);
  if (declared > max) return 'too_large';
  if (!request.body) return new Uint8Array(0);
  const reader = request.body.getReader();
  const chunks = [];
  let size = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > max) {
      try { await reader.cancel(); } catch (e) {}
      return 'too_large';
    }
    chunks.push(value);
  }
  const all = new Uint8Array(size);
  let at = 0;
  for (const c of chunks) { all.set(c, at); at += c.byteLength; }
  return all;
}

function clientIp(request, env) {
  if (isMockMode(env)) {
    const t = request.headers.get('X-Test-IP'); // tests only; ignored on the live service
    if (t) return t.slice(0, 60);
  }
  return request.headers.get('CF-Connecting-IP') || 'unknown';
}

// Tidy-up also runs from ordinary traffic, at most once a day, in case the daily cron is ever not set up.
let tidyLooked = 0;
async function maybeTidy(env) {
  const now = Date.now();
  if (now - tidyLooked < 3600000) return;
  tidyLooked = now;
  const last = Number(await kvGet(env, 'tidy_at')) || 0;
  if (now - last < 86400000) return;
  await kvPut(env, 'tidy_at', String(now));
  await tidyAll(env);
}

/** Our own tables only: the product link tidy-up (src/db.js) and the guest lists that are past their keeping time. */
async function tidyAll(env) {
  await housekeeping(env);
  const now = Date.now();
  await env.DB.batch([...rsvpHousekeeping(env, settings(env), now), ...siteHousekeeping(env, settings(env), now), ...(await ordersHousekeeping(env))]);
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, '') || '/';
    const method = request.method.toUpperCase();
    let cfg = {};

    try {
      cfg = settings(env);
      if (method === 'OPTIONS') return new Response(null, { status: 204, headers: corsHeaders(cfg, request) });

      if (path.startsWith('/api/')) {
        // A browser on another website may not use the API. (Requests without an Origin header — tests, monitoring — are allowed.)
        const origin = request.headers.get('Origin');
        if (origin && !isAllowedOrigin(cfg, origin)) return json(cfg, request, 403, { ok: false, error: 'origin' });
        if (!env.DB) return json(cfg, request, 500, { ok: false, error: 'no_database' });
        await ensureSchema(env);
        ctx.waitUntil(maybeTidy(env).catch((e) => console.log('tidy failed', e && e.message)));

        if (path === '/api/status' && method === 'GET') {
          const st = await etsyStatus(env);
          const sk = await getSigningKey(env);
          const mock = isMockMode(env);
          const lim = limitsFor(cfg, '');
          const attention = [];
          for (const k of productKeys(cfg)) {
            const p = productOf(cfg, k);
            if (!p.lab && !(p.listingIds || []).length) attention.push(k + ': no Etsy listing ID in config.json yet — any paid order of the shop unlocks it');
          }
          if (!mock && !st.apiKey) attention.push('the Etsy API key is not set — every order number is let in unchecked');
          else if (!mock && !st.connected) attention.push(st.reconnectNeeded ? 'the shop has to be connected to Etsy again (open /etsy/connect) — until then every order number is let in unchecked' : 'the shop is not connected to Etsy yet (open /etsy/connect) — until then every order number is let in unchecked');
          if (!mock && st.missingScopes.length) attention.push('the permission from Etsy does not include ' + st.missingScopes.join(', ') + ' — order numbers are still checked as before; the shop owner opens /etsy/connect and taps Allow once');
          if (!mock && st.connected && !st.proven) attention.push('no real order has been read from Etsy yet — until the first one, a "no" from Etsy is not trusted');
          return json(cfg, request, 200, {
            ok: true,
            service: 'product-link',
            stage: env.STAGE || 'production',
            tables: tables(env).prefix || '',
            verifier: mock ? 'mock' : 'etsy',
            etsy: { apiKey: st.apiKey, connected: st.connected, reconnectNeeded: st.reconnectNeeded, scopes: st.scopes, missingScopes: st.missingScopes, proven: st.proven },
            orders: await ordersSummary(env),
            signKey: sk.kid,
            limits: { ttlHours: lim.ttlMs / 3600000, maxOpens: lim.maxOpens, maxSigns: lim.maxSigns },
            attention,
            notice: ETSY_NOTICE,
            now: Date.now(),
          });
        }

        if (path === '/api/pubkey' && method === 'GET') {
          const sk = await getSigningKey(env);
          return json(cfg, request, 200, { ok: true, alg: 'ES256', format: 'P-256 public key, raw uncompressed point, base64url', keys: [{ kid: sk.kid, key: sk.pub }] });
        }

        if (path === '/api/activate' && method === 'POST') {
          const body = await readBody(request);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await activate(env, { order: body.order, product: body.product, ip: clientIp(request, env) });
          return json(cfg, request, r.http, r.body);
        }

        const open = /^\/api\/open\/([^/]+)$/.exec(path);
        if (open && method === 'POST') {
          const r = await openLink(env, open[1], clientIp(request, env));
          if (r.recheck) ctx.waitUntil(recheckOrder(env, r.recheck).catch((e) => console.log('recheck failed', e && e.message)));
          return json(cfg, request, r.http, r.body);
        }

        if (path === '/api/sign' && method === 'POST') {
          const body = await readBody(request);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await signLink(env, { hash: body.hash, d: body.d, ip: clientIp(request, env) });
          if (r.recheck) ctx.waitUntil(recheckOrder(env, r.recheck).catch((e) => console.log('recheck failed', e && e.message)));
          return json(cfg, request, r.http, r.body);
        }

        if (path === '/api/event' && method === 'POST') {
          const body = await readBody(request);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await makeEvent(env, { hash: body.hash, date: body.date, ip: clientIp(request, env) });
          return json(cfg, request, r.http, r.body);
        }

        const rsvp = /^\/api\/rsvp\/([^/]+)$/.exec(path);
        if (rsvp && method === 'POST') {
          const body = await readBody(request);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await saveReply(env, rsvp[1], { ...body, ip: clientIp(request, env) });
          return json(cfg, request, r.http, r.body);
        }

        if (path === '/api/guests' && method === 'POST') {
          const body = await readBody(request);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await guestList(env, { event: body.event, key: body.key, remove: body.remove, ip: clientIp(request, env) });
          return json(cfg, request, r.http, r.body);
        }

        const siteDo = { '/api/site': makeSite, '/api/site/mine': mySite, '/api/site/save': saveSite, '/api/site/upgrade': upgradeSite }[path];
        if (siteDo && method === 'POST') {
          const body = await readBody(request, MAX_SITE_BODY);
          if (body === 'too_large') return json(cfg, request, 413, { ok: false, error: 'too_large' });
          if (!body) return json(cfg, request, 400, { ok: false, error: 'bad_request' });
          const r = await siteDo(env, { ...body, ip: clientIp(request, env) });
          return json(cfg, request, r.http, r.body);
        }
        const site = /^\/api\/site\/([^/]+)$/.exec(path);
        if (site && method === 'GET') {
          const r = await readSite(env, site[1], clientIp(request, env));
          return json(cfg, request, r.http, r.body);
        }

        const photo = /^\/api\/site\/([^/]+)\/photo$/.exec(path);
        if (photo && method === 'GET') {
          const r = await readPhoto(env, photo[1], clientIp(request, env));
          if (!r.bytes) return json(cfg, request, r.http, r.body);
          return new Response(r.bytes, { headers: { 'Content-Type': r.type, 'Cache-Control': 'public, max-age=300', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', ...corsHeaders(cfg, request) } });
        }
        if (photo && (method === 'PUT' || method === 'DELETE')) {
          const who = { site: photo[1], edit: url.searchParams.get('k'), ip: clientIp(request, env) };
          const r = method === 'PUT' ? await putPhoto(env, who, (max) => readBytes(request, max)) : await dropPhoto(env, who);
          return json(cfg, request, r.http, r.body);
        }

        const listing = /^\/api\/listing\/(\d{6,15})$/.exec(path);
        if (listing && method === 'GET') {
          const r = await showListing(env, listing[1]);
          return json(cfg, request, r.http, r.body);
        }

        return json(cfg, request, 404, { ok: false, error: 'no_such_endpoint' });
      }

      if (path === '/etsy/connect' && method === 'GET') {
        if (!env.DB) return connectError('no_api_key');
        await ensureSchema(env);
        const r = await startConnect(request, env);
        if (r.error) return connectError(r.error, r.shop);
        return new Response(null, { status: 302, headers: { Location: r.redirect, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
      }

      if (path === '/etsy/callback' && method === 'GET') {
        await ensureSchema(env);
        const r = await finishConnect(request, env);
        if (r.error) return connectError(r.error, r.detail);
        return connectDone(r.shop, r.missing);
      }

      const edits = /^\/etsy\/edits(?:\/([a-z0-9-]{3,61}))?$/.exec(path);
      if (edits && env.DB) {
        await ensureSchema(env);
        if (!edits[1] && method === 'GET') return editsPage(await listEdits(env));
        if (edits[1] && method === 'GET') return editPage(await previewEdit(env, edits[1]));
        if (edits[1] && method === 'POST') return editPage(await applyEdit(env, edits[1]), true);
      }

      const drafts = /^\/etsy\/drafts(?:\/([a-z0-9-]{3,61}))?$/.exec(path);
      if (drafts && env.DB) {
        await ensureSchema(env);
        if (!drafts[1] && method === 'GET') return draftsPage(await draftList(env));
        if (drafts[1] && method === 'GET') return draftPage(await draftView(env, drafts[1]));
        if (drafts[1] && method === 'POST') return draftPage(await draftStep(env, drafts[1]));
      }

      if (path === '/' && method === 'GET') return homePage(env);

      return json(cfg, request, 404, { ok: false, error: 'not_found' });
    } catch (e) {
      console.log('error', path.replace(/[A-Za-z0-9_-]{22}/g, ':hash'), e && (e.stack || e.message)); // never print a buyer's hash
      return json(cfg, request, 500, { ok: false, error: 'server_error' });
    }
  },

  /** wrangler.jsonc → triggers.crons: every 15 minutes the look for new orders; once a day the tidy-up, which works only on our own tables and never calls Etsy. */
  async scheduled(controller, env, ctx) {
    ctx.waitUntil((async () => {
      try {
        await ensureSchema(env);
        if (controller.cron === ORDER_CRON) { await watchOrders(env); return; }
        await kvPut(env, 'tidy_at', String(Date.now()));
        await tidyAll(env);
      } catch (e) {
        console.log(controller.cron === ORDER_CRON ? 'order watch failed' : 'tidy failed', e && e.message);
      }
    })());
  },
};
