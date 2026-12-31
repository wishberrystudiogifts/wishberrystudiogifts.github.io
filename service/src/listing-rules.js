// Rules for changing OUR published Etsy listings. No network and no database in here: the Worker (listings.js) and
// tools/check-consistency.mjs use the same rules. Title, description and tags can be changed, and (from 30 Dec 2026, on
// Nikola's word) the price, as an entry of its own: { price: { from: 9.9, to: 6.9 } }, and a new FIRST PICTURE, also an entry
// of its own: { cover: { commit, path, sha256, alt, from: { images: N } } } - the old cover stays as the second picture.
// From 31 Dec 2026 ONE OTHER PICTURE can be replaced in its place (never the first): { image: { rank, commit, path, sha256, alt,
// from: { images: N, alt: 'the alt text there now' } } }, an entry of its own.
// State (publish / deactivate), adding or deleting pictures, video, files and ads are left out on purpose: such an edit is refused.

export const TAG_MAX = 20, TAGS_MAX = 13, TITLE_MAX = 140;
const TAG_BAD = /[^\p{L}\p{Nd}\p{Zs}\-'™©®]/u;
const TITLE_BAD = /[^\p{L}\p{Nd}\p{P}\p{Sm}\p{Zs}™©®]/u;
const FIELDS = ['title', 'description', 'tags'];
export const PRICE_MIN = 0.2, PRICE_MAX = 200;
export const COVER_MAX = 20; // pictures on one listing
const cents = (n) => Math.round(Number(n) * 100);
export const samePrice = (a, b) => Number.isFinite(Number(a)) && Number.isFinite(Number(b)) && cents(a) === cents(b);

/** Etsy can answer with HTML entities (&#39; &quot; &amp;) in a title or a tag; we compare and send plain text. */
export function plain(s) {
  return String(s == null ? '' : s)
    .replace(/&#0*39;|&#x0*27;|&apos;/gi, "'").replace(/&quot;|&#0*34;/gi, '"')
    .replace(/&lt;/gi, '<').replace(/&gt;/gi, '>').replace(/&amp;/gi, '&')
    .replace(/\r\n?/g, '\n');
}
export const tagKey = (t) => plain(t).trim().replace(/\s+/g, ' ').toLowerCase();
const count = (text, part) => text.split(part).length - 1;

/** Mistakes in one entry of listing-edits.json, found without asking Etsy. [] = fine. */
export function editMistakes(edit) {
  const out = [];
  if (!edit || typeof edit !== 'object') return ['not an object'];
  const known = ['listing', 'name', 'why', 'approved', 'change'];
  for (const k of Object.keys(edit)) if (k[0] !== '_' && !known.includes(k)) out.push('unknown setting "' + k + '"');
  if (!Number.isInteger(edit.listing) || edit.listing <= 0) out.push('listing must be the Etsy listing number');
  if (edit.approved != null && (typeof edit.approved !== 'string' || edit.approved.trim().length < 8)) out.push('approved must say who approved it and when, or be null');
  const c = edit.change;
  if (!c || typeof c !== 'object' || Array.isArray(c) || !Object.keys(c).length) return [...out, 'change is empty'];
  if (c.first !== undefined) {
    // a picture that is already on the listing (found by its alt text) becomes the first one: an entry of its own
    if (Object.keys(c).length !== 1) return [...out, 'moving a picture to the first place must be an entry of its own'];
    const v = c.first;
    if (!v || typeof v !== 'object' || typeof v.alt !== 'string' || !v.alt.trim()) return [...out, 'first needs the alt text of the picture'];
    if (!v.from || !Number.isInteger(v.from.images) || v.from.images < 2 || v.from.images > COVER_MAX) out.push('first: from.images = how many pictures the listing has now (2 to ' + COVER_MAX + ')');
    return out;
  }
  if (c.cover !== undefined) {
    // a new first picture: an entry of its own. The file is read from the repository at one commit and must have the sha256 written here.
    if (Object.keys(c).length !== 1) return [...out, 'a new cover must be an entry of its own'];
    const v = c.cover;
    if (!v || typeof v !== 'object') return [...out, 'cover needs commit, path, sha256, alt and from.images'];
    if (!/^[0-9a-f]{40}$/.test(v.commit || '')) out.push('cover: commit must be the full 40-character commit');
    if (typeof v.path !== 'string' || !/^[A-Za-z0-9_\-./]+\.(jpg|jpeg|png)$/.test(v.path) || v.path.includes('..') || v.path[0] === '/') out.push('cover: path must be a jpg or png inside the repository');
    if (!/^[0-9a-f]{64}$/.test(v.sha256 || '')) out.push('cover: sha256 of the file is missing');
    if (typeof v.alt !== 'string' || !v.alt.trim() || [...v.alt].length > 250) out.push('cover: alt text is needed (250 characters at most)');
    if (!v.from || !Number.isInteger(v.from.images) || v.from.images < 1 || v.from.images > COVER_MAX - 1) out.push('cover: from.images = how many pictures the listing has now (1 to ' + (COVER_MAX - 1) + ')');
    return out;
  }
  if (c.image !== undefined) {
    // one picture that is NOT the first is replaced in its place: an entry of its own, the file as for a cover
    if (Object.keys(c).length !== 1) return [...out, 'replacing a picture must be an entry of its own'];
    const v = c.image;
    if (!v || typeof v !== 'object') return [...out, 'image needs rank, commit, path, sha256, alt, from.images and from.alt'];
    if (v.rank === 1) out.push('image: the first picture is changed with "cover", not with "image"');
    else if (!Number.isInteger(v.rank) || v.rank < 2 || v.rank > COVER_MAX) out.push('image: rank = the place of the picture (2 to ' + COVER_MAX + ')');
    if (!/^[0-9a-f]{40}$/.test(v.commit || '')) out.push('image: commit must be the full 40-character commit');
    if (typeof v.path !== 'string' || !/^[A-Za-z0-9_\-./]+\.(jpg|jpeg|png)$/.test(v.path) || v.path.includes('..') || v.path[0] === '/') out.push('image: path must be a jpg or png inside the repository');
    if (!/^[0-9a-f]{64}$/.test(v.sha256 || '')) out.push('image: sha256 of the file is missing');
    if (typeof v.alt !== 'string' || !v.alt.trim() || [...v.alt].length > 250) out.push('image: alt text is needed (250 characters at most)');
    if (!v.from || !Number.isInteger(v.from.images) || v.from.images < 2 || v.from.images > COVER_MAX) out.push('image: from.images = how many pictures the listing has now (2 to ' + COVER_MAX + ')');
    else if (Number.isInteger(v.rank) && v.rank > v.from.images) out.push('image: there is no picture at place ' + v.rank + ' of ' + v.from.images);
    if (!v.from || typeof v.from.alt !== 'string' || !v.from.alt.trim()) out.push('image: from.alt = the alt text the picture at that place has now');
    return out;
  }
  if (c.price !== undefined) {
    // a price change stands alone: one entry, one number, nothing else rides along
    if (Object.keys(c).length !== 1) return [...out, 'a price change must be an entry of its own (no title, description or tags with it)'];
    const v = c.price;
    if (!v || typeof v !== 'object' || typeof v.from !== 'number' || typeof v.to !== 'number' || !Number.isFinite(v.from) || !Number.isFinite(v.to)) return [...out, 'price needs "from" and "to" as numbers'];
    if (samePrice(v.from, v.to)) out.push('price: "from" and "to" are the same');
    if (!(v.to >= PRICE_MIN && v.to <= PRICE_MAX) || !(v.from >= PRICE_MIN)) out.push('price must be between ' + PRICE_MIN + ' and ' + PRICE_MAX);
    if (Math.abs(v.to * 100 - Math.round(v.to * 100)) > 1e-6) out.push('price can have two decimals at most');
    return out;
  }
  for (const k of Object.keys(c)) if (!FIELDS.includes(k)) out.push('"' + k + '" cannot be changed here (only ' + FIELDS.join(', ') + ')');
  for (const k of ['title', 'description']) {
    if (c[k] === undefined) continue;
    const v = c[k] || {};
    if (typeof v.from !== 'string' || !v.from.trim() || typeof v.to !== 'string') out.push(k + ' needs "from" and "to"');
    else if (plain(v.from) === plain(v.to)) out.push(k + ': "from" and "to" are the same');
  }
  if (c.tags !== undefined) {
    if (!Array.isArray(c.tags) || !c.tags.length) out.push('tags must be a list of { from, to }');
    else for (const r of c.tags) {
      if (!r || typeof r.from !== 'string' || !r.from.trim() || typeof r.to !== 'string' || !r.to.trim()) { out.push('every tag change needs "from" and "to"'); continue; }
      if (tagKey(r.from) === tagKey(r.to)) out.push('tag "' + r.to + '": "from" and "to" are the same');
      if ([...r.to].length > TAG_MAX) out.push('tag "' + r.to + '" is longer than ' + TAG_MAX + ' characters');
      if (TAG_BAD.test(r.to)) out.push('tag "' + r.to + '" has a character Etsy does not take');
    }
  }
  return out;
}

/** Mistakes in one entry of listing-drafts.json. [] = fine. */
export function draftMistakes(d) {
  const out = [];
  if (!d || typeof d !== 'object') return ['not an object'];
  if (!Number.isInteger(d.like) || d.like <= 0) out.push('like must be the number of our listing whose category, section and settings are used');
  if (d.taxonomy_id !== undefined && (!Number.isInteger(d.taxonomy_id) || d.taxonomy_id <= 0)) out.push('taxonomy_id must be the number of an Etsy category (leave it out to use the category of "like")');
  const t = plain(d.title).trim();
  if (!t || [...t].length > TITLE_MAX || TITLE_BAD.test(t) || [...'%:&+'].some((c) => count(t, c) > 1)) out.push('the title breaks an Etsy rule (1-' + TITLE_MAX + ' characters, each of % : & + once)');
  if (!/\bAI\b/.test(d.description || '')) out.push('the description must say that AI tools were used (Etsy rule)');
  if (!(Number(d.price) >= 0.2)) out.push('price is missing');
  const tags = Array.isArray(d.tags) ? d.tags : [];
  if (tags.length !== TAGS_MAX || new Set(tags.map(tagKey)).size !== tags.length) out.push('13 different tags are needed');
  for (const x of tags) if (!String(x).trim() || [...String(x)].length > TAG_MAX || TAG_BAD.test(x)) out.push('tag "' + x + '" breaks an Etsy rule');
  if (!/^[0-9a-f]{40}$/.test(d.commit || '')) out.push('commit must be the full number of the commit that holds the files');
  for (const f of [...(d.images || []), ...(d.video ? [d.video] : []), ...(d.files || [])]) {
    if (!f || !/^[A-Za-z0-9._/-]+$/.test(f.path || '') || f.path.includes('..') || !/^[0-9a-f]{64}$/.test(f.sha256 || '')) out.push('file "' + (f && f.path) + '" needs a plain path and its sha256');
  }
  if (!(d.images || []).length || d.images.length > 20) out.push('1-20 images are needed');
  for (const f of d.images || []) if (!f.alt || [...f.alt].length > 250) out.push('image "' + f.path + '" needs an alt text (up to 250 characters)');
  if (!(d.files || []).length || d.files.length > 5) out.push('1-5 files for the buyer are needed');
  for (const f of d.files || []) if (!f.name || f.name.length > 70 || !/^[A-Za-z0-9._-]+$/.test(f.name) || !(f.bytes > 0 && f.bytes <= 20 * 1024 * 1024)) out.push('buyer file "' + (f.name || f.path) + '" breaks an Etsy rule (name up to 70 characters, up to 20 MB)');
  return out;
}

/** The three fields as plain text, from Etsy's answer to getListing. */
export function fieldsOf(listing) {
  return { title: plain(listing.title), description: plain(listing.description), tags: (Array.isArray(listing.tags) ? listing.tags : []).map(plain) };
}

/**
 * What would change, compared with the listing as it is NOW.
 *   { after, changed: ['tags'] }  ready  ·  { already: true }  the listing already says it  ·  { problem: '…' }  nothing may be written
 * "from" must be found exactly once: when somebody changed the listing meanwhile, the edit stops instead of overwriting it.
 */
export function planEdit(edit, now) {
  const after = { title: now.title, description: now.description, tags: [...now.tags] };
  const c = edit.change;
  let open = 0;
  for (const k of ['title', 'description']) {
    if (!c[k]) continue;
    const from = plain(c[k].from), to = plain(c[k].to);
    const n = count(now[k], from);
    // "to" may contain "from" (words were added): then finding "to" means it is done
    if (to && count(now[k], to) >= 1 && (n === 0 || to.includes(from))) continue;
    if (n !== 1) return { problem: k + ': the text to replace was found ' + n + ' times, it must be found once' };
    after[k] = now[k].split(from).join(to);
    open++;
  }
  for (const r of c.tags || []) {
    const keys = after.tags.map(tagKey);
    const i = keys.indexOf(tagKey(r.from)), j = keys.indexOf(tagKey(r.to));
    if (i < 0 && j >= 0) continue;
    if (i < 0) return { problem: 'tag "' + r.from + '" is not on the listing' };
    if (j >= 0) return { problem: 'tag "' + r.to + '" is already on the listing' };
    after.tags[i] = plain(r.to).trim();
    open++;
  }
  if (!open) return { already: true };
  if (after.tags.length > TAGS_MAX) return { problem: 'more than ' + TAGS_MAX + ' tags' };
  if (c.title) {
    if (!after.title.trim() || [...after.title].length > TITLE_MAX) return { problem: 'the title would have ' + [...after.title].length + ' characters (1-' + TITLE_MAX + ')' };
    if (TITLE_BAD.test(after.title)) return { problem: 'the title has a character Etsy does not take' };
    for (const ch of '%:&+') if (count(after.title, ch) > 1) return { problem: 'the title may have "' + ch + '" only once' };
  }
  if (c.description && !after.description.trim()) return { problem: 'the description would be empty' };
  return { after, changed: FIELDS.filter((k) => !sameField(k, now, after)) };
}

/** Same words? (Tags: whatever the order and the capitals; description: line ends and outer spaces do not count.) */
export function sameField(k, a, b) {
  if (k === 'tags') return a.tags.map(tagKey).sort().join('\n') === b.tags.map(tagKey).sort().join('\n');
  return a[k].trim() === b[k].trim();
}
export const differences = (a, b) => FIELDS.filter((k) => !sameField(k, a, b));

/**
 * A price change against the listing's inventory as Etsy gives it (getListingInventory).
 *   { body, now, after }  ready: body is what updateListingInventory gets  ·  { already: true, now }  ·  { problem: '…' }
 * Only the simplest listing is touched: one product, one offering, no variations, price in USD. Quantity, SKU and the
 * enabled flag go back exactly as they came.
 */
export function planPrice(edit, inv) {
  const { from, to } = edit.change.price;
  const live = (inv && Array.isArray(inv.products) ? inv.products : []).filter((p) => p && !p.is_deleted);
  if (live.length !== 1) return { problem: 'the listing has ' + live.length + ' products, it must have one' };
  const prod = live[0], offs = (Array.isArray(prod.offerings) ? prod.offerings : []).filter((o) => o && !o.is_deleted);
  if (offs.length !== 1) return { problem: 'the product has ' + offs.length + ' offerings, it must have one' };
  if ((prod.property_values || []).length || ['price_on_property', 'quantity_on_property', 'sku_on_property', 'readiness_state_on_property'].some((k) => (inv[k] || []).length)) return { problem: 'the listing has variations' };
  const o = offs[0], m = o.price;
  if (!m || typeof m !== 'object' || !(m.divisor > 0) || !Number.isFinite(m.amount)) return { problem: 'the price on Etsy cannot be read' };
  if (m.currency_code !== 'USD') return { problem: 'the price is in ' + m.currency_code + ', not USD' };
  if (!Number.isInteger(o.quantity) || o.quantity < 1 || typeof o.is_enabled !== 'boolean' || !o.is_enabled) return { problem: 'the offering is not on sale as expected' };
  const now = { price: m.amount / m.divisor, quantity: o.quantity };
  if (samePrice(now.price, to)) return { already: true, now };
  if (!samePrice(now.price, from)) return { problem: 'the price on Etsy is ' + now.price.toFixed(2) + ', the plan expects ' + Number(from).toFixed(2) };
  const offering = { price: cents(to) / 100, quantity: o.quantity, is_enabled: true };
  if (o.readiness_state_id != null) offering.readiness_state_id = o.readiness_state_id;
  const body = { products: [{ sku: String(prod.sku || ''), property_values: [], offerings: [offering] }], price_on_property: [], quantity_on_property: [], sku_on_property: [] };
  return { body, now, after: { price: cents(to) / 100, quantity: o.quantity } };
}
/** After the write: what is different from the plan? [] = exactly as planned. */
export function priceOff(after, inv) {
  const live = (inv && Array.isArray(inv.products) ? inv.products : []).filter((p) => p && !p.is_deleted);
  const offs = live.length === 1 ? (live[0].offerings || []).filter((o) => o && !o.is_deleted) : [];
  if (offs.length !== 1) return ['products'];
  const o = offs[0], out = [];
  if (!o.price || !samePrice(o.price.amount / o.price.divisor, after.price)) out.push('price');
  if (o.quantity !== after.quantity) out.push('quantity');
  if (o.is_enabled !== true) out.push('is_enabled');
  return out;
}

/**
 * A new first picture against the listing's pictures as Etsy gives them (getListingImages), in the order of their rank.
 *   { now, after }  ready  ·  { already: true, now }  the new picture is already first  ·  { problem: '…' }
 * Nothing is deleted: the new picture goes in at rank 1 and the old cover becomes the second picture.
 * before = what was noted before an earlier try (the ids), so that a try whose answer never came is recognised as done.
 */
export const imageIds = (rows) => [...rows].sort((a, b) => a.rank - b.rank).map((r) => Number(r.listing_image_id));
export function planCover(edit, ids, before) {
  const n = edit.change.cover.from.images, now = { images: ids.length, first: ids[0] };
  if (before && Array.isArray(before.ids) && !coverOff(before.ids, ids).length) return { already: true, now };
  if (ids.length !== n) return { problem: 'the listing has ' + ids.length + ' pictures, the plan expects ' + n };
  return { now, after: { images: n + 1 } };
}
/** After the upload: one picture more, the first one new, the old pictures behind it in their old order. [] = as planned. */
export function coverOff(beforeIds, ids) {
  const out = [];
  if (ids.length !== beforeIds.length + 1) out.push('images ' + ids.length + '/' + (beforeIds.length + 1));
  if (beforeIds.includes(ids[0])) out.push('the first picture is an old one');
  if (ids.slice(1).join() !== beforeIds.join()) out.push('the order of the old pictures');
  return out;
}

/**
 * One picture (not the first) is replaced in its place. rows = getListingImages' results; before = what an earlier try noted.
 *   { ids, old, now, after }  ready  ·  { already: true, now }  an earlier try did arrive  ·  { wait: '…' }  sent a moment ago, Etsy
 *   still shows the old picture: look again later, do not send twice  ·  { problem: '…' }  nothing may be sent
 * The picture at that place must have the alt text from the plan, so that a wrong picture is never overwritten.
 */
export const IMAGE_WAIT_MS = 10 * 60 * 1000;
const inOrder = (rows) => [...rows].sort((a, b) => a.rank - b.rank);
const altOf = (row) => plain(String((row && row.alt_text) || '')).trim();
export function planImage(edit, rows, before, at = Date.now()) {
  const v = edit.change.image, list = inOrder(rows), ids = imageIds(rows), row = list[v.rank - 1];
  const now = { images: ids.length, rank: v.rank, id: ids[v.rank - 1] };
  if (before && Array.isArray(before.ids)) {
    if (!imageOff(before.ids, v, rows).length) return { already: true, now };
    if (ids.join() !== before.ids.join()) return { problem: 'the pictures are not the ones an earlier try found: ' + ids.join(' ') };
    if (before.sentAt && at - before.sentAt < IMAGE_WAIT_MS) return { wait: 'the picture was sent, Etsy still shows the old one; look again in ' + Math.ceil((IMAGE_WAIT_MS - (at - before.sentAt)) / 60000) + ' min' };
  }
  if (ids.length !== v.from.images) return { problem: 'the listing has ' + ids.length + ' pictures, the plan expects ' + v.from.images };
  if (altOf(row) !== plain(v.from.alt).trim()) return { problem: 'the picture at place ' + v.rank + ' has another alt text: "' + altOf(row) + '"' };
  return { ids, now, old: { id: now.id, url: String(row.url_fullxfull || ''), alt: altOf(row) }, after: { images: ids.length, rank: v.rank } };
}
/** After the upload: as many pictures as before, a new one with the planned alt text at that place, all others the same and in order. [] = as planned. */
export function imageOff(beforeIds, v, rows) {
  const out = [], ids = imageIds(rows), i = v.rank - 1, rest = (a) => a.filter((_, k) => k !== i).join();
  if (ids.length !== beforeIds.length) out.push('images ' + ids.length + '/' + beforeIds.length);
  if (ids[i] === undefined || beforeIds.includes(ids[i])) out.push('the picture at place ' + v.rank + ' is an old one');
  else if (altOf(inOrder(rows)[i]) !== plain(v.alt).trim()) out.push('the alt text at place ' + v.rank);
  if (rest(ids) !== rest(beforeIds)) out.push('the other pictures');
  return out;
}

/**
 * A picture that is already on the listing becomes the first one. rows = getListingImages' results.
 *   { id, at, ids, after }  ready (the picture is at place `at`, 1-based)  ·  { already: true }  ·  { problem: '…' }
 */
export function planFirst(edit, rows) {
  const want = edit.change.first, list = [...rows].sort((a, b) => a.rank - b.rank), ids = list.map((r) => Number(r.listing_image_id));
  if (list.length !== want.from.images) return { problem: 'the listing has ' + list.length + ' pictures, the plan expects ' + want.from.images };
  const hit = list.filter((r) => plain(String(r.alt_text || '')).trim() === want.alt.trim());
  if (hit.length !== 1) return { problem: hit.length + ' pictures have that alt text, there must be one' };
  const id = Number(hit[0].listing_image_id), at = ids.indexOf(id) + 1;
  if (at === 1) return { already: true, now: { images: ids.length, first: id } };
  return { id, at, ids, now: { images: ids.length, place: at }, after: { images: ids.length, place: 1 } };
}
/** After the move: the same pictures, that one first, the others in their old order. [] = as planned. */
export function firstOff(beforeIds, id, ids) {
  const out = [];
  if (ids.length !== beforeIds.length) out.push('images ' + ids.length + '/' + beforeIds.length);
  if (ids[0] !== id) out.push('that picture is not first');
  if (ids.filter((x) => x !== id).join() !== beforeIds.filter((x) => x !== id).join()) out.push('the order of the other pictures');
  return out;
}
