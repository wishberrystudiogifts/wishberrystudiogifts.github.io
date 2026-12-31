// Helpers for the tests: start the service locally (wrangler dev --local, its own empty database), a stand-in for the Etsy API, small asserts.
import { spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

export const SERVICE_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let passed = 0;
const failed = [];
export function check(name, cond, detail) {
  if (cond) { passed++; console.log('  ok   ' + name); }
  else { failed.push(name); console.log('  FAIL ' + name + (detail !== undefined ? '  -> ' + JSON.stringify(detail) : '')); }
}
export function section(title) { console.log('\n== ' + title); }
export function summary() {
  console.log('\n' + passed + ' passed, ' + failed.length + ' failed' + (failed.length ? ':\n  - ' + failed.join('\n  - ') : ''));
  return failed.length === 0;
}

/** Starts `wrangler dev --local` with its own empty database folder. vars become Worker variables. */
export async function startService({ port, vars = {}, persist, anyAnswer = false }) {
  const dir = persist || fs.mkdtempSync(path.join(os.tmpdir(), 'pl-state-'));
  const args = ['wrangler', 'dev', '--local', '--port', String(port), '--ip', '127.0.0.1', '--persist-to', dir, '--test-scheduled'];
  for (const [k, v] of Object.entries(vars)) args.push('--var', k + ':' + (typeof v === 'string' ? v : JSON.stringify(v)));
  const child = spawn('npx', args, { cwd: SERVICE_DIR, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' }, stdio: ['ignore', 'pipe', 'pipe'], detached: true });
  let log = '';
  child.stdout.on('data', (d) => { log += d; });
  child.stderr.on('data', (d) => { log += d; });
  const url = 'http://127.0.0.1:' + port;
  for (let i = 0; i < 80; i++) {
    try { const r = await fetch(url + '/api/status'); if (r.ok || (anyAnswer && r.status >= 400)) break; } catch (e) {}
    if (i === 79) throw new Error('service did not start:\n' + log.slice(-2000));
    await sleep(500);
  }
  return {
    url, dir,
    log: () => log,
    async stop() {
      try { process.kill(-child.pid, 'SIGTERM'); } catch (e) {}
      await sleep(700);
      try { process.kill(-child.pid, 'SIGKILL'); } catch (e) {}
    },
  };
}

export async function call(base, method, pathname, body, headers = {}) {
  const res = await fetch(base + pathname, { method, headers: body ? { 'Content-Type': 'text/plain', ...headers } : headers, body: body ? JSON.stringify(body) : undefined, redirect: 'manual' });
  let json = null;
  const text = await res.text();
  try { json = JSON.parse(text); } catch (e) {}
  return { status: res.status, body: json, text, headers: res.headers };
}

/** Finds the local D1 file of a service started above (to look at what is really stored). */
export function findSqlite(dir) {
  const out = [];
  (function walk(d) {
    for (const f of fs.readdirSync(d, { withFileTypes: true })) {
      const p = path.join(d, f.name);
      if (f.isDirectory()) walk(p); else if (f.name.endsWith('.sqlite') && !f.name.includes('metadata')) out.push(p);
    }
  })(dir);
  return out;
}

/**
 * A stand-in for the Etsy Open API v3, shaped after developer.etsy.com/documentation:
 * /oauth/connect (answers "Allow" at once), POST /v3/public/oauth/token, /v3/application/users/me, /shops/{id}, /shops/{id}/receipts/{id}.
 * It checks what a real client must send (x-api-key = keystring:secret, Bearer token, PKCE S256) and counts every request.
 */
export async function startFakeEtsy({ port, keystring = 'testkeystring', secret = 'testsecret', shopName = 'WishberrystudioGifts', userId = 12345, shopId = 777 }) {
  const state = {
    counts: {}, challenges: new Map(), codes: new Map(), access: null, refresh: null, serial: 0,
    expiresIn: 3600, receipts: {}, fail: {}, shopName, deny: false, refreshInvalid: false, log: [],
  };
  const bump = (k) => { state.counts[k] = (state.counts[k] || 0) + 1; };
  const json = (res, status, obj) => { res.writeHead(status, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); };
  const issue = () => { state.serial++; state.access = userId + '.access' + state.serial; state.refresh = userId + '.refresh' + state.serial; return { access_token: state.access, token_type: 'Bearer', expires_in: state.expiresIn, refresh_token: state.refresh, ...(state.noScopeField ? {} : { scope: state.granted || '' }) }; };

  const server = http.createServer(async (req, res) => {
    const u = new URL(req.url, 'http://x');
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const raw = Buffer.concat(chunks), body = raw.toString();
    const upload = async () => Object.fromEntries((await new Response(raw, { headers: { 'Content-Type': req.headers['content-type'] || '' } }).formData()).entries());
    if (u.pathname.startsWith('/files/')) { bump('repo'); const f = (state.repo || {})[u.pathname.slice(7)]; res.writeHead(f ? 200 : 404); res.end(f || ''); return; }
    const key = req.headers['x-api-key'];
    state.log.push(req.method + ' ' + u.pathname);

    if (u.pathname === '/oauth/connect') {
      bump('authorize');
      const q = u.searchParams;
      const bad = q.get('response_type') !== 'code' || q.get('client_id') !== keystring || q.get('code_challenge_method') !== 'S256' || !q.get('code_challenge') || !q.get('state') || !/^https?:\/\//.test(q.get('redirect_uri') || '');
      if (bad) { res.writeHead(400); res.end('bad authorize request'); return; }
      state.lastScope = q.get('scope'); state.lastRedirect = q.get('redirect_uri');
      const back = new URL(q.get('redirect_uri'));
      if (state.deny) { back.searchParams.set('error', 'access_denied'); back.searchParams.set('state', q.get('state')); }
      else {
        const code = 'code' + (++state.serial);
        state.codes.set(code, { scope: state.grantOnly || q.get('scope') || '', challenge: q.get('code_challenge'), redirect: q.get('redirect_uri') });
        back.searchParams.set('code', code); back.searchParams.set('state', q.get('state'));
      }
      res.writeHead(302, { Location: back.toString() }); res.end(); return;
    }

    if (u.pathname === '/v3/public/oauth/token' && req.method === 'POST') {
      bump('token');
      if (key !== keystring + ':' + secret) return json(res, 403, { error: 'invalid api key' });
      const f = new URLSearchParams(body);
      if (f.get('client_id') !== keystring) return json(res, 400, { error: 'invalid_client' });
      if (f.get('grant_type') === 'authorization_code') {
        bump('token_code');
        const c = state.codes.get(f.get('code')); state.codes.delete(f.get('code'));
        const expect = c ? createHash('sha256').update(f.get('code_verifier') || '').digest('base64url') : null;
        if (!c || expect !== c.challenge || (f.get('redirect_uri') && f.get('redirect_uri') !== c.redirect)) return json(res, 400, { error: 'invalid_grant' });
        state.granted = c.scope;
        return json(res, 200, issue());
      }
      if (f.get('grant_type') === 'refresh_token') {
        bump('token_refresh');
        if (state.refreshInvalid || f.get('refresh_token') !== state.refresh) return json(res, 400, { error: 'invalid_grant' });
        if (state.refreshDelay) await new Promise((r) => setTimeout(r, state.refreshDelay));
        return json(res, 200, issue());
      }
      return json(res, 400, { error: 'unsupported_grant_type' });
    }

    if (u.pathname.startsWith('/v3/application/')) {
      if (key !== keystring + ':' + secret) { bump('bad_key'); return json(res, 403, { error: 'invalid api key' }); }
      const p = u.pathname.slice('/v3/application'.length);
      const auth = req.headers.authorization || '';
      const shopMatch = /^\/shops\/(\d+)$/.exec(p);
      if (shopMatch) {
        bump('shop');
        // live Etsy, 2 Dec 2026: /shops/<user id> -> 404 when the user id is not the shop id
        if (state.meNoShop && Number(shopMatch[1]) !== shopId) return json(res, 404, { error: 'Resource not found' });
        return json(res, 200, { shop_id: Number(shopMatch[1]), shop_name: state.shopName });
      }
      const ownMatch = /^\/users\/(\d+)\/shops$/.exec(p);
      if (ownMatch) { bump('owner'); return Number(ownMatch[1]) === userId ? json(res, 200, { shop_id: shopId, shop_name: state.shopName }) : json(res, 404, { error: 'Resource not found' }); }
      if (auth !== 'Bearer ' + state.access || state.fail.unauthorized) { bump('unauthorized'); if (state.fail.unauthorized > 0) state.fail.unauthorized--; return json(res, 401, { error: 'invalid_token' }); }
      if (p === '/users/me') { bump('me'); return json(res, 200, state.meNoShop ? { user_id: userId } : { user_id: userId, shop_id: shopId }); }
      // new listings: createDraftListing, uploads, attributes
      if (state.drafts) {
        const L = state.listings, find = (id) => L[id];
        if (p === '/shops/' + shopId + '/listings' && req.method === 'GET') return json(res, 200, { results: Object.entries(L).filter(([, l]) => l.state === u.searchParams.get('state')).map(([id, l]) => ({ listing_id: Number(id), title: l.title })) });
        if (p === '/shops/' + shopId + '/listings' && req.method === 'POST') {
          bump('create');
          const f = Object.fromEntries(new URLSearchParams(body));
          state.lastCreate = f;
          if (state.fail.create) return json(res, 400, { error: 'title is not valid' });
          const id = 900000 + (++state.serial);
          L[id] = { state: 'draft', title: f.title, description: f.description, tags: f.tags.split(','), price: { amount: Math.round(f.price * 100), divisor: 100 }, taxonomy_id: state.putInCategory || Number(f.taxonomy_id), images: [], videos: [], files: [], props: {} };
          if (state.fail.createNoAnswer) { req.socket.destroy(); return; }
          return json(res, 201, { listing_id: id });
        }
        const node = /^\/seller-taxonomy\/nodes\/(\d+)\/properties$/.exec(p);
        if (node) return json(res, 200, { results: (state.taxonomy || {})[node[1]] || [{ property_id: 46, name: 'Holiday', display_name: 'Celebration', possible_values: [{ value_id: 1, name: "Valentine&#39;s Day" }, { value_id: 2, name: 'Christmas' }] }] });
        const up = /^(?:\/shops\/\d+)?\/listings\/(\d+)\/(images|videos|files|properties)(?:\/(\d+))?$/.exec(p);
        if (up) {
          const l = find(up[1]);
          if (!l) return json(res, 404, { error: 'Resource not found' });
          if (up[2] === 'properties' && req.method === 'GET') return json(res, 200, { results: Object.entries(l.props || {}).map(([id, x]) => ({ property_id: Number(id), ...x })) });
          if (up[2] === 'properties') { const f = Object.fromEntries(new URLSearchParams(body)); l.props[up[3]] = { value_ids: f.value_ids.split(',').map(Number), values: f.values.split(',') }; return json(res, 200, {}); }
          if (req.method === 'GET') return json(res, 200, { results: (up[2] === 'images' && l.lateReads > 0 && l.lateReads-- ? l.lateImages : l[up[2]]).map((x, i) => ({ listing_image_id: x.id, rank: up[2] === 'images' ? i + 1 : Number(x.rank), alt_text: x.alt_text, filename: x.name, url_fullxfull: 'https://i.etsystatic.com/test/' + x.id + '.jpg' })) });
          bump('upload');
          const f = await upload(), field = { images: 'image', videos: 'video', files: 'file' }[up[2]];
          if (up[2] === 'images' && f.listing_image_id && !f.image) {                                   // an existing picture gets a new rank
            bump('rerank'); const i = l.images.findIndex((x) => String(x.id) === String(f.listing_image_id));
            if (i < 0) return json(res, 404, { error: 'no such image' });
            if (state.fail.rerankRefused) return json(res, 400, { error: 'rank is taken' });
            if (!state.rerankIgnored) { const [it] = l.images.splice(i, 1); l.images.splice(Math.max(0, Number(f.rank) - 1), 0, it); }
            return json(res, 201, {});
          }
          if (!f[field]) return json(res, 400, { error: field + ' is missing' });
          if (state.fail.upload > 0) { state.fail.upload--; return json(res, 400, { error: 'file is too large' }); }
          const item = { ...f, id: (state.nextImage = (state.nextImage || 880000) + 1), bytes: Buffer.from(await f[field].arrayBuffer()), fileName: f[field].name, type: f[field].type };
          if (state.fail.uploadLost > 0) state.fail.uploadLost--;                                     // answered 201, but nothing kept
          else if (up[2] === 'images' && f.overwrite === 'true' && !state.overwriteIgnored && l.images[Number(f.rank) - 1]) {   // Etsy's documentation: replaces the picture at that rank
            if (state.lateReads) { l.lateImages = [...l.images]; l.lateReads = state.lateReads; }                             // the old list is shown for a while
            l.images.splice(Number(f.rank) - 1, 1, item);
          } else if (up[2] === 'images' && Number(f.rank) >= 1 && Number(f.rank) <= l.images.length) l.images.splice(state.coverSpoils ? l.images.length : Number(f.rank) - 1, 0, item);   // like Etsy: the others move down
          else l[up[2]].push(item);
          if (state.fail.uploadNoAnswer > 0) { state.fail.uploadNoAnswer--; req.socket.destroy(); return; }
          return json(res, 201, {});
        }
      }
      // our listings: getListing and updateListing (form body, tags as one comma-separated text)
      const lg = /^\/listings\/(\d+)$/.exec(p);
      if (lg && req.method === 'GET') {
        bump('listing_get');
        const l = (state.listings || {})[lg[1]];
        if (state.fail.listingDown) return json(res, 503, { error: 'down' });
        const e = (s) => s.replace(/&/g, '&amp;').replace(/'/g, '&#39;').replace(/"/g, '&quot;');
        return l ? json(res, 200, { listing_id: Number(lg[1]), shop_id: l.shop_id || shopId, state: l.state, title: e(l.title), description: e(l.description), tags: l.tags.map(e), price: l.price, taxonomy_id: l.taxonomy_id, who_made: l.who_made, when_made: l.when_made, is_supply: l.is_supply, shop_section_id: l.shop_section_id, should_auto_renew: l.should_auto_renew }) : json(res, 404, { error: 'Resource not found' });
      }
      const lp = /^\/shops\/(\d+)\/listings\/(\d+)$/.exec(p);
      if (lp && req.method === 'PATCH') {
        bump('listing_patch');
        const l = (state.listings || {})[lp[2]];
        if (!l || Number(lp[1]) !== shopId) return json(res, 404, { error: 'Resource not found' });
        if (!/^application\/x-www-form-urlencoded/.test(req.headers['content-type'] || '')) return json(res, 400, { error: 'Cannot load body of that type' });
        const f = Object.fromEntries(new URLSearchParams(body));
        state.lastPatch = f;
        if (state.patchDelay) await new Promise((r) => setTimeout(r, state.patchDelay));
        if (state.fail.patchRefused) return json(res, 400, { error: 'Invalid tags' });
        if (f.tags !== undefined) { const t = f.tags.split(','); if (t.length > 13 || t.some((x) => [...x].length > 20)) return json(res, 400, { error: 'Invalid tags' }); l.tags = t; }
        if (f.title !== undefined) l.title = f.title;
        if (f.description !== undefined) l.description = f.description;
        if (state.patchSpoils) l.title = 'Something else';
        if (state.fail.patchNoAnswer) { req.socket.destroy(); return; }
        return json(res, 200, { listing_id: Number(lp[2]) });
      }
      // price and quantity: getListingInventory and updateListingInventory (JSON body, the whole inventory comes back)
      const li = /^\/listings\/(\d+)\/inventory$/.exec(p);
      if (li) {
        const l = (state.listings || {})[li[1]];
        if (!l) return json(res, 404, { error: 'Resource not found' });
        const inv = () => ({ products: (l.products || [{ product_id: 7001, sku: l.sku || '', is_deleted: false, property_values: l.property_values || [], offerings: [{ offering_id: 9001, quantity: l.quantity === undefined ? 999 : l.quantity, is_enabled: l.is_enabled === undefined ? true : l.is_enabled, is_deleted: false, price: { amount: Math.round(l.price * 100), divisor: 100, currency_code: l.currency || 'USD' } }] }]), price_on_property: [], quantity_on_property: [], sku_on_property: [] });
        if (req.method === 'GET') { bump('inventory_get'); return state.fail.inventoryDown ? json(res, 503, { error: 'down' }) : json(res, 200, inv()); }
        if (req.method === 'PUT') {
          bump('inventory_put');
          if (!/^application\/json/.test(req.headers['content-type'] || '')) return json(res, 400, { error: 'Cannot load body of that type' });
          let b; try { b = JSON.parse(body); } catch (e) { return json(res, 400, { error: 'Invalid JSON' }); }
          state.lastInventory = b;
          if (state.fail.inventoryRefused) return json(res, 400, { error: 'Invalid price' });
          const pr = b.products, o = pr && pr.length === 1 && pr[0].offerings && pr[0].offerings.length === 1 ? pr[0].offerings[0] : null;
          // like Etsy: ids and money objects from the answer of GET are not accepted back
          if (!o || 'product_id' in pr[0] || 'is_deleted' in pr[0] || 'offering_id' in o || 'is_deleted' in o || typeof o.price !== 'number' || !Number.isInteger(o.quantity) || typeof o.is_enabled !== 'boolean') return json(res, 400, { error: 'Invalid products' });
          l.price = o.price; l.quantity = state.inventorySpoils ? 1 : o.quantity; l.is_enabled = o.is_enabled; l.sku = pr[0].sku;
          if (state.fail.inventoryNoAnswer) { req.socket.destroy(); return; }
          return json(res, 200, inv());
        }
      }
      const rm = /^\/shops\/(\d+)\/receipts\/(\d+)$/.exec(p);
      if (rm) {
        bump('receipt'); bump('receipt:' + rm[2]);
        if (Number(rm[1]) !== shopId) return json(res, 404, { error: 'Resource not found' });
        if (state.fail.server > 0) { state.fail.server--; return json(res, 500, { error: 'boom' }); }
        if (state.fail.rate > 0) { state.fail.rate--; return json(res, 429, { error: 'rate limit exceeded' }); }
        if (state.fail.forbidden > 0) { state.fail.forbidden--; return json(res, 403, { error: 'forbidden' }); }
        const r = state.receipts[rm[2]];
        if (!r) return json(res, 404, { error: 'Resource not found' });
        return json(res, 200, { receipt_id: Number(rm[2]), status: r.status || 'paid', is_paid: r.is_paid !== undefined ? r.is_paid : true, transactions: (r.listings || []).map((id, i) => ({ transaction_id: 1000 + i, listing_id: id, is_digital: true })) });
      }
    }
    res.writeHead(404); res.end('not found');
  });
  await new Promise((r) => server.listen(port, '127.0.0.1', r));
  const base = 'http://127.0.0.1:' + port;
  return { state, base, vars: { ETSY_KEYSTRING: keystring, ETSY_SHARED_SECRET: secret, ETSY_AUTH_URL: base + '/oauth/connect', ETSY_TOKEN_URL: base + '/v3/public/oauth/token', ETSY_API_URL: base + '/v3/application' }, stop: () => new Promise((r) => server.close(r)) };
}

/** Follows the redirects of the connect flow the way the owner's browser would: service -> Etsy "Allow" -> service callback. */
export async function connectShop(serviceUrl) {
  const a = await fetch(serviceUrl + '/etsy/connect', { redirect: 'manual' });
  if (a.status !== 302) return { status: a.status, text: await a.text(), step: 'connect' };
  const b = await fetch(a.headers.get('location'), { redirect: 'manual' });
  if (b.status !== 302) return { status: b.status, text: await b.text(), step: 'authorize' };
  const c = await fetch(b.headers.get('location'), { redirect: 'manual' });
  return { status: c.status, text: await c.text(), step: 'callback', authorizeUrl: a.headers.get('location'), callbackUrl: b.headers.get('location') };
}
