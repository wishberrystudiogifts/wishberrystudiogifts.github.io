// Rules for changing OUR published Etsy listings. No network and no database in here: the Worker (listings.js) and
// tools/check-consistency.mjs use the same rules. Only title, description and tags can be changed. Price, state
// (publish / deactivate), pictures, files and ads are left out on purpose: such an edit is refused, not ignored.

export const TAG_MAX = 20, TAGS_MAX = 13, TITLE_MAX = 140;
const TAG_BAD = /[^\p{L}\p{Nd}\p{Zs}\-'™©®]/u;
const TITLE_BAD = /[^\p{L}\p{Nd}\p{P}\p{Sm}\p{Zs}™©®]/u;
const FIELDS = ['title', 'description', 'tags'];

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
