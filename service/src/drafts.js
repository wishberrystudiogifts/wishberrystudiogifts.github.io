// Builds a prepared new listing on Etsy as a DRAFT: text, price, tags, category, section, attributes, pictures with alt texts,
// video and the buyer's files. It NEVER publishes: the Etsy API has no field for "How it's made / With an AI generator"
// (github.com/etsy/open-api/discussions/1630), so the owner answers that and taps Publish on Etsy.
//
// One request to /etsy/drafts/{id} = one small step; the page asks for the next one by itself. Before each upload the draft is
// read, so a step that got no answer is never done twice. Files come from our own repository, from one fixed commit, and are sent
// on only when their sha256 is the one that was prepared.
import { sha256 } from './crypto.js';
import { kvGet, kvAdd, kvSwap, counterBump, logEvent } from './db.js';
import { settings, isMockMode } from './settings.js';
import { shopRequest, etsyStatus } from './etsy.js';
import { draftMistakes, fieldsOf, differences, plain } from './listing-rules.js';

const RAW = 'https://raw.githubusercontent.com/wishberrystudiogifts/wishberrystudiogifts.github.io/';
const STEP_MS = 90 * 1000; // after this a step that never finished may be tried again
const DRAFTS_PER_DAY = 6;

const all = (env) => settings(env).listingDrafts || {};
const get = (env, id) => (id[0] !== '_' && Object.prototype.hasOwnProperty.call(all(env), id) ? all(env)[id] : null);
const etsy = (env, method, path, form) => shopRequest(env, method, path, form, 'draft');
const hex = (bytes) => [...bytes].map((b) => b.toString(16).padStart(2, '0')).join('');

async function load(env, id) {
  const raw = await kvGet(env, 'draft:' + id);
  try { return { raw, ...(JSON.parse(raw || '{}')) }; } catch (e) { return { raw }; }
}
function steps(d) {
  return ['create', ...d.images.map((f, i) => 'image ' + (i + 1)), ...(d.video ? ['video'] : []), ...d.files.map((f, i) => 'file ' + (i + 1)), 'attributes', 'check'];
}
const NAMES = { create: 'nacrt sa tekstom', image: 'slika', video: 'video', file: 'fajl za kupca', attributes: 'atributi', check: 'provera' };
function view(id, d, s, more) {
  const list = steps(d), next = list[s.step || 0] || '';
  const [kind, n] = next.split(' ');
  return { id, draft: d, listing: s.listing, done: !!s.done, note: s.note, category: s.category, at: s.step || 0, of: list.length, next: next ? NAMES[kind] + (n ? ' ' + n : '') : '', ...more };
}

export async function draftList(env) {
  const out = [];
  for (const id of Object.keys(all(env)).filter((k) => k[0] !== '_')) { const s = await load(env, id); out.push({ id, name: all(env)[id].name || id, listing: s.listing, done: s.done }); }
  return out;
}
export async function draftView(env, id) {
  const d = get(env, id);
  if (!d) return { error: 'no_edit' };
  const bad = draftMistakes(d);
  if (bad.length) return { id, draft: { tags: [], ...d }, error: 'bad_draft', detail: bad.join('; '), at: 0, of: 0 };
  return view(id, d, await load(env, id));
}

export async function draftStep(env, id) {
  const first = await draftView(env, id);
  if (first.error || first.done) return first;
  const d = first.draft, s = await load(env, id);
  if (isMockMode(env)) return view(id, d, s, { error: 'mock' });
  if (!(await etsyStatus(env)).scopes.includes('listings_w')) return view(id, d, s, { error: 'no_permission' });
  if (s.busy && Date.now() - s.busy < STEP_MS) return view(id, d, s, { error: 'running' });

  const clean = { step: s.step || 0, listing: s.listing, tried: s.tried, note: s.note };
  let mine = JSON.stringify({ ...clean, busy: Date.now() });
  if (!(s.raw === null ? await kvAdd(env, 'draft:' + id, mine) : await kvSwap(env, 'draft:' + id, s.raw, mine))) return view(id, d, s, { error: 'running' });
  const save = async (o) => { const v = JSON.stringify(o); await kvSwap(env, 'draft:' + id, mine, v); mine = v; };

  const step = steps(d)[clean.step], [kind, num] = step.split(' ');
  let r;
  try {
    // Published (or deleted) meanwhile? Then nothing more may be written to it.
    const gone = kind === 'create' ? null : await notDraft(env, clean.listing);
    r = gone || (kind === 'create' ? await create(env, d, clean, save) : await RUN[kind](env, d, clean, Number(num)));
  } catch (e) { r = { error: 'etsy_down', detail: 'step ' + step }; }
  if (r.error) {
    if (r.error !== 'busy') await logEvent(env, 'draft_step_failed', id + ' ' + step + ' ' + r.error + ' ' + (r.detail || ''));
    await save({ ...clean, ...(r.keep || {}) });
    return view(id, d, { ...clean, ...(r.keep || {}) }, { error: r.error, detail: r.detail });
  }
  const next = { ...clean, ...(r.keep || {}), step: clean.step + 1 };
  if (next.step >= steps(d).length) { next.done = Date.now(); await logEvent(env, 'draft_ready', id + ' listing ' + next.listing + ' category ' + next.category + (next.note ? ' note ' + next.note : '')); }
  await save(next);
  return view(id, d, next, { moved: true });
}

/** Turns an answer of Etsy that is not a success into { error, detail }; null = success. */
function refused(r) {
  if (r.error) return { error: r.error };
  if (r.status >= 200 && r.status < 300) return null;
  if (r.status >= 500) return { error: 'etsy_down' };
  if (r.status === 429) return { error: 'busy' };
  return { error: 'http_' + r.status, detail: String((r.json && (r.json.error_description || r.json.error)) || '').slice(0, 200) };
}
const rows = (r) => (r.json && Array.isArray(r.json.results) ? r.json.results : []);

async function notDraft(env, listing) {
  const r = await etsy(env, 'GET', () => '/listings/' + listing);
  return refused(r) || (r.json && r.json.state === 'draft' ? null : { error: 'not_draft', detail: String(r.json && r.json.state) });
}

async function draftsWithTitle(env, title) {
  const r = await etsy(env, 'GET', (shop) => '/shops/' + shop + '/listings?state=draft&limit=100');
  const no = refused(r);
  return no ? no : { ids: rows(r).filter((l) => plain(l.title).trim() === plain(title).trim()).map((l) => l.listing_id) };
}

async function create(env, d, s, save) {
  const same = await draftsWithTitle(env, d.title);
  if (same.error) return same;
  // Our own earlier try got no answer, but the draft is there: go on with it. Any other draft of that name is not ours to touch.
  if (same.ids.length) return s.tried && same.ids.length === 1 ? { keep: { listing: same.ids[0] } } : { error: 'same_title' };
  const like = await etsy(env, 'GET', () => '/listings/' + d.like);
  const no = refused(like);
  if (no) return no;
  const l = like.json;
  if (l.shop_id && String(l.shop_id) !== String(like.shopId)) return { error: 'not_ours' };
  if ((await counterBump(env, 'g:draftnew', Math.floor(Date.now() / 86400000))) > DRAFTS_PER_DAY) return { error: 'day_limit' };
  await save({ ...s, tried: true, busy: Date.now() });
  const form = {
    quantity: 999, title: plain(d.title).trim(), description: plain(d.description), price: Number(d.price).toFixed(2), type: 'download',
    who_made: l.who_made, when_made: l.when_made, is_supply: String(!!l.is_supply), taxonomy_id: d.taxonomy_id || l.taxonomy_id, tags: d.tags.join(','),
    should_auto_renew: String(!!l.should_auto_renew),
  };
  if (l.shop_section_id) form.shop_section_id = l.shop_section_id;
  const r = await etsy(env, 'POST', (shop) => '/shops/' + shop + '/listings', form);
  const bad = refused(r);
  if (bad) return { ...bad, keep: { tried: bad.error === 'etsy_down' } };
  if (!r.json || !r.json.listing_id) return { error: 'etsy_down', keep: { tried: true } };
  return { keep: { listing: r.json.listing_id, tried: true } };
}

async function bytesOf(env, d, f) {
  const res = await fetch((env.DRAFT_FILES_URL || RAW) + d.commit + '/' + f.path);
  if (!res.ok) return { error: 'bad_file', detail: f.path + ' http ' + res.status };
  const bytes = new Uint8Array(await res.arrayBuffer());
  return hex(await sha256(bytes)) === f.sha256 ? { bytes } : { error: 'bad_file', detail: f.path };
}
const TYPES = { jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', mp4: 'video/mp4', pdf: 'application/pdf', zip: 'application/zip' };

/** Sends one file. The caller has looked that it is not on the draft yet. */
async function upload(env, d, s, f, field, where, extra) {
  const b = await bytesOf(env, d, f);
  if (b.error) return b;
  const name = f.name || f.path.split('/').pop();
  const form = new FormData();
  form.set(field, new File([b.bytes], name, { type: TYPES[name.split('.').pop().toLowerCase()] || 'application/octet-stream' }));
  for (const k of Object.keys(extra)) form.set(k, String(extra[k]));
  return refused(await etsy(env, 'POST', (shop) => '/shops/' + shop + '/listings/' + s.listing + '/' + where, form)) || {};
}

const RUN = {
  async image(env, d, s, n) {
    const have = await etsy(env, 'GET', () => '/listings/' + s.listing + '/images');
    const no = refused(have);
    if (no && no.error !== 'http_404') return no;
    if (rows(have).length >= n) return {};
    return upload(env, d, s, d.images[n - 1], 'image', 'images', { rank: n, alt_text: d.images[n - 1].alt });
  },
  async video(env, d, s) {
    const have = await etsy(env, 'GET', () => '/listings/' + s.listing + '/videos');
    const no = refused(have);
    if (no && no.error !== 'http_404') return no;
    if (rows(have).length) return {};
    return upload(env, d, s, d.video, 'video', 'videos', { name: d.video.path.split('/').pop() });
  },
  async file(env, d, s, n) {
    const f = d.files[n - 1];
    const have = await etsy(env, 'GET', (shop) => '/shops/' + shop + '/listings/' + s.listing + '/files');
    const no = refused(have);
    if (no && no.error !== 'http_404') return no;
    if (rows(have).some((x) => x.filename === f.name)) return {};
    return upload(env, d, s, f, 'file', 'files', { name: f.name, rank: n });
  },
  /** Occasion, orientation, colours... as on the listing "like"; attributes = { "Holiday": "Valentine's Day", "Occasion": null } changes or drops some.
   *  A draft in ANOTHER category than "like" (taxonomy_id in the spec) copies nothing: the attributes belong to a category. */
  async attributes(env, d, s) {
    let copy = true;
    if (d.taxonomy_id) {
      const like = await etsy(env, 'GET', () => '/listings/' + d.like);
      const no = refused(like);
      if (no) return no;
      copy = Number(like.json.taxonomy_id) === d.taxonomy_id;
    }
    const from = copy ? await etsy(env, 'GET', (shop) => '/shops/' + shop + '/listings/' + d.like + '/properties') : null;
    const no = copy && refused(from);
    if (no) return no;
    const change = d.attributes || {}, todo = [], missed = [];
    if (copy) for (const p of rows(from)) if (!(p.property_name in change)) todo.push({ id: p.property_id, name: p.property_name, value_ids: p.value_ids || [], values: p.values || [], scale_id: p.scale_id });
    const wanted = Object.keys(change).filter((k) => change[k] !== null);
    if (wanted.length) {
      const me = await etsy(env, 'GET', () => '/listings/' + s.listing);
      const bad = refused(me);
      if (bad) return bad;
      const known = await etsy(env, 'GET', () => '/seller-taxonomy/nodes/' + me.json.taxonomy_id + '/properties');
      const bad2 = refused(known);
      if (bad2) return bad2;
      for (const k of wanted) {
        const p = rows(known).find((x) => [x.name, x.display_name].some((v) => plain(v).toLowerCase() === k.toLowerCase()));
        const v = p && (p.possible_values || []).find((x) => plain(x.name).toLowerCase() === String(change[k]).toLowerCase());
        if (v) todo.push({ id: p.property_id, name: k, value_ids: [v.value_id], values: [v.name] }); else missed.push(k + ' = ' + change[k]);
      }
    }
    for (const p of todo) {
      const form = { value_ids: p.value_ids.join(','), values: p.values.map(plain).join(',') };
      if (p.scale_id) form.scale_id = p.scale_id;
      const bad = refused(await etsy(env, 'PUT', (shop) => '/shops/' + shop + '/listings/' + s.listing + '/properties/' + p.id, form));
      if (bad && ['busy', 'etsy_down'].includes(bad.error)) return bad;
      if (bad) missed.push(p.name + ' = ' + p.values.join(', '));
    }
    return missed.length ? { keep: { note: 'atributi nisu upisani: ' + missed.join('; ') } } : {};
  },
  async check(env, d, s) {
    const r = await etsy(env, 'GET', () => '/listings/' + s.listing);
    const no = refused(r);
    if (no) return no;
    if (r.json.state !== 'draft') return { error: 'not_draft', detail: r.json.state };
    const off = differences({ title: plain(d.title), description: plain(d.description), tags: d.tags }, fieldsOf(r.json));
    const pics = rows(await etsy(env, 'GET', () => '/listings/' + s.listing + '/images')).length;
    const files = rows(await etsy(env, 'GET', (shop) => '/shops/' + shop + '/listings/' + s.listing + '/files')).length;
    if (pics !== d.images.length) off.push('images ' + pics + '/' + d.images.length);
    if (files !== d.files.length) off.push('files ' + files + '/' + d.files.length);
    const p = r.json.price;
    if (p && p.divisor && Math.abs(p.amount / p.divisor - Number(d.price)) > 0.001) off.push('price');
    if (off.length) return { error: 'not_as_planned', detail: off.join(', ') };
    // the category as Etsy has it; a different one is the owner's to change on Etsy (the text and the files are fine)
    const category = r.json.taxonomy_id || null;
    const other = d.taxonomy_id && Number(category) !== d.taxonomy_id ? 'kategorija na Etsy-ju je ' + (category || 'nepoznata') + ', a u planu je ' + d.taxonomy_id : '';
    return { keep: { category, ...(other ? { note: [s.note, other].filter(Boolean).join('; ') } : {}) } };
  },
};
