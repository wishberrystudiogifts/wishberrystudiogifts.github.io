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
