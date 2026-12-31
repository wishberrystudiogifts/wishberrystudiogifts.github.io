// Changes to OUR OWN published listings through the official Etsy API (getListing, updateListing; scopes listings_r, listings_w).
//
// Who decides: an edit is an entry in service/listing-edits.json, and it is written to Etsy only when "approved" there says who
// approved it and when (on main, on Nikola's word). There is no password: the page /etsy/edits/<id> is public, but all it can do
// is start an edit that is already approved, once. Nothing here runs on a schedule and nobody can send in a text of their own.
import { kvGet, kvAdd, kvSwap, counterBump, logEvent } from './db.js';
import { settings, isMockMode } from './settings.js';
import { shopRequest, etsyStatus, JsonBody } from './etsy.js';
import { editMistakes, fieldsOf, planEdit, differences, planPrice, priceOff, planCover, coverOff, imageIds, planFirst, firstOff, planImage, imageOff, plain } from './listing-rules.js';
import { sha256 } from './crypto.js';

const STUCK_MS = 2 * 60 * 1000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const limits = (env) => ({ perHour: 40, writesPerDay: 6, ...(settings(env).listingEditLimits || {}) });

export function editIds(env) {
  return Object.keys(settings(env).listingEdits || {}).filter((k) => /^[a-z0-9][a-z0-9-]{2,60}$/.test(k));
}
function editOf(env, id) {
  return editIds(env).includes(id) ? settings(env).listingEdits[id] : null;
}
function ourListings(env) {
  const cfg = settings(env);
  const ids = Object.values(cfg.products || {}).flatMap((p) => (p && p.listingIds) || []);
  return new Set([...ids, ...((cfg.etsy && cfg.etsy.otherListingIds) || [])].map(Number));
}
async function editState(env, id) {
  const raw = await kvGet(env, 'edit:' + id);
  if (!raw) return { raw: null, state: null };
  try { return { raw, ...JSON.parse(raw) }; } catch (e) { return { raw, state: 'failed' }; }
}

/** One listing of our shop as it is on Etsy now. { listing } or { error }. */
async function readListing(env, id) {
  if (isMockMode(env)) return { error: 'mock' };
  if (!ourListings(env).has(Number(id))) return { error: 'not_ours' };
  const r = await shopRequest(env, 'GET', () => '/listings/' + id);
  if (r.error) return r;
  if (r.status === 404) return { error: 'no_listing' };
  if (r.status !== 200 || !r.json || String(r.json.listing_id) !== String(id)) return { error: 'http_' + r.status };
  if (r.json.shop_id && String(r.json.shop_id) !== String(r.shopId)) return { error: 'not_ours' };
  return { listing: { ...fieldsOf(r.json), state: String(r.json.state || '') } };
}

const RAW = 'https://raw.githubusercontent.com/wishberrystudiogifts/wishberrystudiogifts.github.io/';
export const coverUrl = (env, c) => (env.DRAFT_FILES_URL || RAW) + c.commit + '/' + c.path;
/** The pictures of one listing of ours, as ids in the order of their rank. { ids } or { error }. */
async function readImages(env, id) {
  const r = await shopRequest(env, 'GET', () => '/listings/' + id + '/images');
  if (r.error) return r;
  if (r.status !== 200 || !r.json || !Array.isArray(r.json.results)) return { error: 'http_' + r.status };
  return { ids: imageIds(r.json.results), rows: r.json.results };
}

/** The inventory of one listing of ours (price, quantity). { inv } or { error }. */
async function readInventory(env, id) {
  const r = await shopRequest(env, 'GET', () => '/listings/' + id + '/inventory');
  if (r.error) return r;
  if (r.status !== 200 || !r.json || !Array.isArray(r.json.products)) return { error: 'http_' + r.status };
  return { inv: r.json };
}

/** The pages are public, so asking Etsy from them has a small hourly allowance of its own; the order check is not touched by it. */
async function allowed(env) {
  return (await counterBump(env, 'g:listings', Math.floor(Date.now() / 3600000))) <= limits(env).perHour;
}

/** GET /api/listing/{id}: title, description and tags of a PUBLISHED listing of ours. Anything else answers only its state. */
export async function showListing(env, id) {
  if (!ourListings(env).has(Number(id))) return { http: 404, body: { ok: false, error: 'not_ours' } };
  if (!(await allowed(env))) return { http: 429, body: { ok: false, error: 'slow_down' } };
  const r = await readListing(env, id);
  if (r.error) return { http: 503, body: { ok: false, error: r.error } };
  const { state, title, description, tags } = r.listing;
  if (state !== 'active') return { http: 200, body: { ok: true, listing: Number(id), state } };
  const g = await readImages(env, id);   // the pictures in their order: place, Etsy's id and alt text (all of it is on the public listing)
  const images = g.rows ? [...g.rows].sort((a, b) => a.rank - b.rank).map((x) => ({ rank: x.rank, id: x.listing_image_id, alt: plain(String(x.alt_text || '')) })) : undefined;
  return { http: 200, body: { ok: true, listing: Number(id), state, title, tags, description, images } };
}

/** For the list page: no request to Etsy. */
export async function listEdits(env) {
  const out = [];
  for (const id of editIds(env)) {
    const e = editOf(env, id), s = await editState(env, id);
    out.push({ id, name: e.name || String(e.listing), approved: !!e.approved, state: s.state });
  }
  return out;
}

/** What the edit would do to the listing as it is now. Writes nothing. */
export async function previewEdit(env, id) {
  const edit = editOf(env, id);
  if (!edit) return { error: 'no_edit' };
  const s = await editState(env, id);
  const base = { id, edit, state: s.state, at: s.at, before: s.before, written: s.after, note: s.note };
  if (s.state === 'done') return base;
  const bad = editMistakes(edit);
  if (bad.length) return { ...base, error: 'bad_edit', detail: bad.join('; ') };
  if (!(await allowed(env))) return { ...base, error: 'slow_down' };
  const r = await readListing(env, edit.listing);
  if (r.error) return { ...base, error: r.error };
  if (r.listing.state !== 'active') return { ...base, error: 'not_active', detail: r.listing.state };
  if (edit.change.first) {
    const g = await readImages(env, edit.listing);
    if (g.error) return { ...base, error: g.error };
    const pf = planFirst(edit, g.rows);
    return { ...base, now: { ...r.listing, images: g.ids.length, place: pf.at }, plan: pf.problem || pf.already ? pf : { after: { ...r.listing, images: g.ids.length, place: 1 }, changed: ['first'] } };
  }
  if (edit.change.cover) {
    const g = await readImages(env, edit.listing);
    if (g.error) return { ...base, error: g.error };
    const st = await editState(env, id), pc = planCover(edit, g.ids, st.before);
    return { ...base, now: { ...r.listing, images: g.ids.length }, plan: pc.problem || pc.already ? pc : { after: { ...r.listing, images: pc.after.images, cover: coverUrl(env, edit.change.cover) }, changed: ['cover'] } };
  }
  if (edit.change.image) {
    const g = await readImages(env, edit.listing);
    if (g.error) return { ...base, error: g.error };
    const pi = planImage(edit, g.rows, s.before);
    if (pi.wait) return { ...base, error: 'not_confirmed', detail: pi.wait };
    return { ...base, now: { ...r.listing, images: g.ids.length }, plan: pi.problem || pi.already ? pi : { after: { ...r.listing, ...pi.after, picture: coverUrl(env, edit.change.image), oldPicture: pi.old }, changed: ['image'] } };
  }
  if (edit.change.price) {
    const v = await readInventory(env, edit.listing);
    if (v.error) return { ...base, error: v.error };
    const pp = planPrice(edit, v.inv);
    return { ...base, now: { ...r.listing, ...(pp.now || {}) }, plan: pp.problem || pp.already ? pp : { after: { ...r.listing, ...pp.after }, changed: ['price'] } };
  }
  return { ...base, now: r.listing, plan: planEdit(edit, r.listing) };
}

/** Writes an approved edit to Etsy, once: read -> compare -> note the old text -> write only the changed fields -> read again and compare. */
export async function applyEdit(env, id) {
  const edit = editOf(env, id);
  if (!edit) return { error: 'no_edit' };
  if (!edit.approved) return { id, edit, error: 'not_approved' };
  const bad = editMistakes(edit);
  if (bad.length) return { id, edit, error: 'bad_edit', detail: bad.join('; ') };
  if (isMockMode(env)) return { id, edit, error: 'mock' };
  if (!(await etsyStatus(env)).scopes.includes('listings_w')) return { id, edit, error: 'no_permission' };

  // One at a time: two taps at the same moment must not write twice.
  const prev = await editState(env, id);
  if (prev.state === 'done') return { id, edit, state: 'done', at: prev.at, before: prev.before, written: prev.after, note: prev.note, repeated: true };
  if (prev.state === 'running' && Date.now() - prev.at < STUCK_MS) return { id, edit, error: 'running' };
  if (prev.hold && edit.change.cover && prev.before && Array.isArray(prev.before.ids)) {
    // 30 Dec 2026, live: right after the upload Etsy still listed the pictures in the old order, a minute later the new one was first.
    // A held cover edit is therefore looked at again: if the listing is now exactly as planned, it is done; otherwise it stays held.
    const g = await readImages(env, edit.listing);
    if (g.ids && !coverOff(prev.before.ids, g.ids).length) {
      const after = { images: g.ids.length, first: g.ids[0] };
      await kvSwap(env, 'edit:' + id, prev.raw, JSON.stringify({ at: Date.now(), state: 'done', before: prev.before, after, note: 'confirmed later' }));
      await logEvent(env, 'listing_edit_done', id + ' cover ' + g.ids[0] + ' (confirmed later)');
      return { id, edit, state: 'done', before: prev.before, written: after };
    }
  }
  if (prev.hold && edit.change.image && prev.before && Array.isArray(prev.before.ids)) {
    // the same late answer is possible for a replaced picture: looked at again, never sent again
    const g = await readImages(env, edit.listing);
    if (g.ids && !imageOff(prev.before.ids, edit.change.image, g.rows).length) {
      const after = { images: g.ids.length, rank: edit.change.image.rank, id: g.ids[edit.change.image.rank - 1] };
      await kvSwap(env, 'edit:' + id, prev.raw, JSON.stringify({ at: Date.now(), state: 'done', before: prev.before, after, note: 'confirmed later' }));
      await logEvent(env, 'listing_edit_done', id + ' image ' + after.rank + ' ' + after.id + ' (confirmed later)');
      return { id, edit, state: 'done', before: prev.before, written: after };
    }
  }
  if (prev.hold) return { id, edit, error: 'not_as_planned', detail: prev.note }; // somebody has to look at the listing first
  if (!(await allowed(env))) return { id, edit, error: 'slow_down' };
  let mine = JSON.stringify({ state: 'running', at: Date.now(), before: prev.before });
  const got = prev.raw === null ? await kvAdd(env, 'edit:' + id, mine) : await kvSwap(env, 'edit:' + id, prev.raw, mine);
  if (!got) return { id, edit, error: 'running' };
  const save = async (o) => { const v = JSON.stringify({ at: Date.now(), ...o }); if (await kvSwap(env, 'edit:' + id, mine, v)) mine = v; };
  const stop = async (error, detail, before) => {
    await save({ state: 'failed', note: error + (detail ? ': ' + detail : ''), before, hold: error === 'not_as_planned' || undefined });
    await logEvent(env, 'listing_edit_failed', id + ' ' + error + ' ' + (detail || ''));
    return { id, edit, state: 'failed', error, detail };
  };

  const r = await readListing(env, edit.listing);
  if (r.error) return stop(r.error, null, prev.before);
  if (r.listing.state !== 'active') return stop('not_active', r.listing.state, prev.before);
  if (edit.change.first) return applyFirst(env, id, edit, prev, save, stop);
  if (edit.change.cover) return applyCover(env, id, edit, prev, save, stop);
  if (edit.change.image) return applyImage(env, id, edit, prev, save, stop);
  if (edit.change.price) return applyPrice(env, id, edit, prev, save, stop);
  const now = { title: r.listing.title, description: r.listing.description, tags: r.listing.tags };
  const plan = planEdit(edit, now);
  if (plan.problem) return stop('changed_meanwhile', plan.problem, prev.before);
  if (plan.already) {
    await save({ state: 'done', before: prev.before, after: now, note: 'already' });
    return { id, edit, state: 'done', before: prev.before, written: now, note: 'already' };
  }
  if ((await counterBump(env, 'g:listwrite', Math.floor(Date.now() / 86400000))) > limits(env).writesPerDay) return stop('day_limit', null, prev.before);
  await save({ state: 'running', before: now }); // the old text is kept before anything is written

  const form = {};
  for (const k of plan.changed) form[k] = k === 'tags' ? plan.after.tags.join(',') : plan.after[k];
  const w = await shopRequest(env, 'PATCH', (shop) => '/shops/' + shop + '/listings/' + edit.listing, form);
  // Etsy said a clear "no": nothing was written.
  if (!w.error && w.status >= 400 && w.status < 500) return stop('etsy_refused', 'http ' + w.status + ' ' + String((w.json && (w.json.error_description || w.json.error)) || '').slice(0, 160), now);
  if (w.error && w.error !== 'etsy_down') return stop(w.error, null, now);

  // Written, or no clear answer: only the listing itself can tell.
  let check = null;
  for (let i = 0; i < 3; i++) {
    if (i) await sleep(1500);
    check = await readListing(env, edit.listing);
    if (check.listing && !differences(plan.after, check.listing).length) break;
  }
  if (check.error) return stop('not_confirmed', check.error, now);
  const off = differences(plan.after, check.listing);
  if (off.length || check.listing.state !== 'active') return stop('not_as_planned', off.join(', ') + ' (state ' + check.listing.state + ')', now);
  const written = { title: check.listing.title, description: check.listing.description, tags: check.listing.tags };
  await save({ state: 'done', before: now, after: written });
  await logEvent(env, 'listing_edit_done', id + ' ' + plan.changed.join(' '));
  return { id, edit, state: 'done', before: now, written };
}

/**
 * The price of one listing (updateListingInventory), once: read the inventory -> compare with "from" -> note the old price ->
 * send the same inventory back with the new price only -> read again and compare price, quantity and state.
 */
async function applyPrice(env, id, edit, prev, save, stop) {
  const v = await readInventory(env, edit.listing);
  if (v.error) return stop(v.error, null, prev.before);
  const plan = planPrice(edit, v.inv);
  if (plan.problem) return stop('changed_meanwhile', plan.problem, prev.before);
  if (plan.already) {
    await save({ state: 'done', before: prev.before, after: plan.now, note: 'already' });
    return { id, edit, state: 'done', before: prev.before, written: plan.now, note: 'already' };
  }
  if ((await counterBump(env, 'g:listwrite', Math.floor(Date.now() / 86400000))) > limits(env).writesPerDay) return stop('day_limit', null, prev.before);
  await save({ state: 'running', before: plan.now }); // the old price is kept before anything is written

  const w = await shopRequest(env, 'PUT', () => '/listings/' + edit.listing + '/inventory', new JsonBody(plan.body));
  if (!w.error && w.status >= 400 && w.status < 500) return stop('etsy_refused', 'http ' + w.status + ' ' + String((w.json && (w.json.error_description || w.json.error)) || '').slice(0, 160), plan.now);
  if (w.error && w.error !== 'etsy_down') return stop(w.error, null, plan.now);

  let check = null, state = null;
  for (let i = 0; i < 3; i++) {
    if (i) await sleep(1500);
    check = await readInventory(env, edit.listing);
    if (check.inv && !priceOff(plan.after, check.inv).length) break;
  }
  if (check.error) return stop('not_confirmed', check.error, plan.now);
  const l = await readListing(env, edit.listing);
  const off = priceOff(plan.after, check.inv);
  // the price is written but the listing cannot be read now: not confirmed (a later tap reads again), not a lock
  if (!l.listing && !off.length) return stop('not_confirmed', l.error, plan.now);
  state = l.listing ? l.listing.state : 'unknown';
  if (off.length || state !== 'active') return stop('not_as_planned', off.join(', ') + ' (state ' + state + ')', plan.now);
  await save({ state: 'done', before: plan.now, after: plan.after });
  await logEvent(env, 'listing_edit_done', id + ' price ' + plan.now.price.toFixed(2) + ' -> ' + plan.after.price.toFixed(2));
  return { id, edit, state: 'done', before: plan.now, written: plan.after };
}

/**
 * A new first picture (uploadListingImage at rank 1), once: read the pictures -> compare their number with the plan -> note
 * their ids -> take the file from the repository and compare its sha256 -> send it at rank 1 -> read the pictures again:
 * one more, the new one first, the old ones behind it in their old order. Nothing is deleted.
 */
async function applyCover(env, id, edit, prev, save, stop) {
  const c = edit.change.cover, g = await readImages(env, edit.listing);
  if (g.error) return stop(g.error, null, prev.before);
  const plan = planCover(edit, g.ids, prev.before);
  if (plan.problem) return stop('changed_meanwhile', plan.problem, prev.before);
  if (plan.already) {
    await save({ state: 'done', before: prev.before, after: plan.now, note: prev.before ? undefined : 'already' });
    return { id, edit, state: 'done', before: prev.before && { images: prev.before.ids.length }, written: plan.now, note: prev.before ? undefined : 'already' };
  }
  const res = await fetch(coverUrl(env, c)).catch(() => null);
  if (!res || !res.ok) return stop('bad_file', c.path + ' http ' + (res ? res.status : 'none'), prev.before);
  const bytes = new Uint8Array(await res.arrayBuffer());
  if ([...await sha256(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('') !== c.sha256) return stop('bad_file', c.path + ' is not the prepared file', prev.before);
  if ((await counterBump(env, 'g:listwrite', Math.floor(Date.now() / 86400000))) > limits(env).writesPerDay) return stop('day_limit', null, prev.before);
  const before = { ids: g.ids, images: g.ids.length };
  await save({ state: 'running', before }); // the old order is kept before anything is sent

  const name = c.path.split('/').pop(), form = new FormData();
  form.set('image', new File([bytes], name, { type: /\.png$/i.test(name) ? 'image/png' : 'image/jpeg' }));
  form.set('rank', '1'); form.set('overwrite', 'false'); form.set('alt_text', c.alt);
  const w = await shopRequest(env, 'POST', (shop) => '/shops/' + shop + '/listings/' + edit.listing + '/images', form);
  if (!w.error && w.status >= 400 && w.status < 500) return stop('etsy_refused', 'http ' + w.status + ' ' + String((w.json && (w.json.error_description || w.json.error)) || '').slice(0, 160), before);
  if (w.error && w.error !== 'etsy_down') return stop(w.error, null, before);

  let check = null;
  for (let i = 0; i < 6; i++) {
    if (i) await sleep(2500);
    check = await readImages(env, edit.listing);
    if (check.ids && !coverOff(g.ids, check.ids).length) break;
  }
  if (check.error) return stop('not_confirmed', check.error, before);
  const l = await readListing(env, edit.listing), off = coverOff(g.ids, check.ids);
  if (!off.length && !l.listing) return stop('not_confirmed', l.error, before);
  if (!off.length && l.listing.state === 'active') {
    const after = { images: check.ids.length, first: check.ids[0] };
    await save({ state: 'done', before, after });
    await logEvent(env, 'listing_edit_done', id + ' cover ' + check.ids[0]);
    return { id, edit, state: 'done', before, written: after };
  }
  // nothing arrived (the same pictures as before): not a lock, the next tap tries again; anything else has to be looked at
  if (check.ids.join() === g.ids.join()) return stop('not_confirmed', 'the picture is not on the listing', before);
  return stop('not_as_planned', off.join(', ') + ' (state ' + (l.listing ? l.listing.state : 'unknown') + ')', before);
}

/**
 * One picture that is not the first is replaced in its place (uploadListingImage with its rank and overwrite), once: read the
 * pictures -> their number and the alt text at that place must be the ones in the plan -> take the file from the repository and
 * compare its sha256 -> note the order, the old picture's id and address -> send -> read again: as many pictures as before, the
 * new one at that place, all others the same and in order. This code never deletes a picture. "overwrite" is taken from Etsy's
 * documentation and was not tried live: if Etsy keeps the old picture as well (one picture more), it is "not as planned".
 */
async function applyImage(env, id, edit, prev, save, stop) {
  const c = edit.change.image, g = await readImages(env, edit.listing);
  if (g.error) return stop(g.error, null, prev.before);
  const plan = planImage(edit, g.rows, prev.before);
  if (plan.problem) return stop('changed_meanwhile', plan.problem, prev.before);
  if (plan.wait) return stop('not_confirmed', plan.wait, prev.before);
  if (plan.already) {
    await save({ state: 'done', before: prev.before, after: plan.now });
    await logEvent(env, 'listing_edit_done', id + ' image ' + c.rank + ' ' + plan.now.id);
    return { id, edit, state: 'done', before: prev.before, written: plan.now };
  }
  const res = await fetch(coverUrl(env, c)).catch(() => null);
  if (!res || !res.ok) return stop('bad_file', c.path + ' http ' + (res ? res.status : 'none'), prev.before);
  const bytes = new Uint8Array(await res.arrayBuffer());
  if ([...await sha256(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('') !== c.sha256) return stop('bad_file', c.path + ' is not the prepared file', prev.before);
  if ((await counterBump(env, 'g:listwrite', Math.floor(Date.now() / 86400000))) > limits(env).writesPerDay) return stop('day_limit', null, prev.before);
  const old = { ids: g.ids, images: g.ids.length, rank: c.rank, ...plan.old }, before = { ...old, sentAt: Date.now() };
  await save({ state: 'running', before }); // the old order and the old picture are kept before anything is sent

  const name = c.path.split('/').pop(), form = new FormData();
  form.set('image', new File([bytes], name, { type: /\.png$/i.test(name) ? 'image/png' : 'image/jpeg' }));
  form.set('rank', String(c.rank)); form.set('overwrite', 'true'); form.set('alt_text', c.alt);
  const w = await shopRequest(env, 'POST', (shop) => '/shops/' + shop + '/listings/' + edit.listing + '/images', form);
  // a clear "no": nothing was sent, so the next tap may try at once (no sentAt)
  if (!w.error && w.status >= 400 && w.status < 500) return stop('etsy_refused', 'http ' + w.status + ' ' + String((w.json && (w.json.error_description || w.json.error)) || '').slice(0, 160), old);
  if (w.error && w.error !== 'etsy_down') return stop(w.error, null, old);

  let check = null;
  for (let i = 0; i < 6; i++) {
    if (i) await sleep(2500);
    check = await readImages(env, edit.listing);
    if (check.ids && !imageOff(g.ids, c, check.rows).length) break;
  }
  if (check.error) return stop('not_confirmed', check.error, before);
  const l = await readListing(env, edit.listing), off = imageOff(g.ids, c, check.rows);
  if (!off.length && !l.listing) return stop('not_confirmed', l.error, before);
  if (!off.length && l.listing.state === 'active') {
    const after = { images: check.ids.length, rank: c.rank, id: check.ids[c.rank - 1] };
    await save({ state: 'done', before, after });
    await logEvent(env, 'listing_edit_done', id + ' image ' + c.rank + ' ' + after.id);
    return { id, edit, state: 'done', before, written: after };
  }
  // still the same pictures: not a lock, but it is not sent again for a while (planImage: wait); anything else has to be looked at
  if (check.ids.join() === g.ids.join()) return stop('not_confirmed', 'the new picture is not on the listing yet', before);
  return stop('not_as_planned', off.join(', ') + ' (state ' + (l.listing ? l.listing.state : 'unknown') + '); now ' + check.ids.join(' '), before);
}

/**
 * A picture already on the listing becomes the first one (uploadListingImage with listing_image_id and rank 1, no file), once:
 * read the pictures -> find the one with the given alt text -> note the order -> send its id with rank 1 -> read again:
 * the same pictures, that one first, the others in their old order. Nothing is uploaded and nothing is deleted.
 */
async function applyFirst(env, id, edit, prev, save, stop) {
  const g = await readImages(env, edit.listing);
  if (g.error) return stop(g.error, null, prev.before);
  const plan = planFirst(edit, g.rows);
  if (plan.problem) return stop('changed_meanwhile', plan.problem, prev.before);
  if (plan.already) {
    await save({ state: 'done', before: prev.before, after: plan.now, note: prev.before ? undefined : 'already' });
    return { id, edit, state: 'done', before: prev.before, written: plan.now, note: prev.before ? undefined : 'already' };
  }
  if ((await counterBump(env, 'g:listwrite', Math.floor(Date.now() / 86400000))) > limits(env).writesPerDay) return stop('day_limit', null, prev.before);
  const before = { ids: plan.ids, images: plan.ids.length, place: plan.at };
  await save({ state: 'running', before });
  const form = new FormData(); form.set('listing_image_id', String(plan.id)); form.set('rank', '1');
  const w = await shopRequest(env, 'POST', (shop) => '/shops/' + shop + '/listings/' + edit.listing + '/images', form);
  if (!w.error && w.status >= 400 && w.status < 500) return stop('etsy_refused', 'http ' + w.status + ' ' + String((w.json && (w.json.error_description || w.json.error)) || '').slice(0, 160), before);
  if (w.error && w.error !== 'etsy_down') return stop(w.error, null, before);
  let check = null;
  for (let i = 0; i < 6; i++) {
    if (i) await sleep(2500);
    check = await readImages(env, edit.listing);
    if (check.ids && !firstOff(plan.ids, plan.id, check.ids).length) break;
  }
  if (check.error) return stop('not_confirmed', check.error, before);
  const l = await readListing(env, edit.listing), off = firstOff(plan.ids, plan.id, check.ids);
  if (!off.length && !l.listing) return stop('not_confirmed', l.error, before);
  if (!off.length && l.listing.state === 'active') {
    const after = { images: check.ids.length, place: 1, first: plan.id };
    await save({ state: 'done', before, after });
    await logEvent(env, 'listing_edit_done', id + ' first ' + plan.id);
    return { id, edit, state: 'done', before, written: after };
  }
  if (check.ids.join() === plan.ids.join()) return stop('not_confirmed', 'the order of the pictures did not change', before);   // not a lock
  return stop('not_as_planned', off.join(', ') + ' (state ' + (l.listing ? l.listing.state : 'unknown') + '); now ' + check.ids.join(' '), before);
}
