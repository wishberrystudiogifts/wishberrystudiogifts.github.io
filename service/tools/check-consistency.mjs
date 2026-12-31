// Checks that the SITE settings (shared/config.js) and the SERVICE settings (service/config.json) say the same thing,
// and that every product listed for the new standard really has its files. Run before every push:
//   node service/tools/check-consistency.mjs
//   node service/tools/check-consistency.mjs --release    (before a product in mode 'hash' goes on sale: an empty
//                                                           shared/keys.js or an empty listingIds is then an ERROR)
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import { editMistakes, draftMistakes } from '../src/listing-rules.js';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const RELEASE = process.argv.includes('--release');
const errors = [];
const warnings = [];
const err = (m) => errors.push(m);
const warn = (m) => warnings.push(m);

function loadWindowFile(rel, name) {
  const sandbox = { window: {} };
  vm.runInNewContext(fs.readFileSync(path.join(REPO, rel), 'utf8'), sandbox, { filename: rel });
  return sandbox.window[name];
}

const site = loadWindowFile('shared/config.js', 'WB_CONFIG');
const keys = loadWindowFile('shared/keys.js', 'WB_KEYS');
const svc = JSON.parse(fs.readFileSync(path.join(REPO, 'service', 'config.json'), 'utf8'));
const wranglerText = fs.readFileSync(path.join(REPO, 'service', 'wrangler.jsonc'), 'utf8');

if (!site || !site.products) err('shared/config.js: window.WB_CONFIG.products is missing');
if (!/^https:\/\/[a-z0-9.-]+$/.test(site.serviceUrl || '')) err('shared/config.js: serviceUrl must be an https address without a trailing slash');
if (!/"name":\s*"product-link"/.test(wranglerText)) err('service/wrangler.jsonc: name must be "product-link" (Workers Builds fails otherwise)');
if (!(svc.allowedOrigins || []).includes(svc.site)) err('service/config.json: allowedOrigins must contain the site address');

const d = svc.defaults || {};
const sl = site.limits || {};
if (Number(sl.ttlHours) !== Number(d.ttlHours)) err(`limits differ: shared/config.js says ttlHours ${sl.ttlHours}, service/config.json says ${d.ttlHours} — the pages would tell buyers a wrong deadline`);
if (Number(sl.maxOpens) !== Number(d.maxOpens)) err(`limits differ: shared/config.js says maxOpens ${sl.maxOpens}, service/config.json says ${d.maxOpens}`);
if (Number(sl.maxLinks || 0) !== Number(d.maxSigns || 0)) err(`limits differ: shared/config.js says maxLinks ${sl.maxLinks}, service/config.json says maxSigns ${d.maxSigns} — the terms page would tell buyers a wrong number`);
if (d.ttlStartsAt !== 'firstOpen') warn(`service/config.json: ttlStartsAt is "${d.ttlStartsAt}" — the pages say "from the first time you open it"`);

// Prepared changes of our Etsy listings: the same rules the service uses (src/listing-rules.js)
{
  const ed = JSON.parse(fs.readFileSync(path.join(REPO, 'service', 'listing-edits.json'), 'utf8'));
  const ours = new Set([...Object.values(svc.products || {}).flatMap((p) => (p && p.listingIds) || []), ...((svc.etsy || {}).otherListingIds || [])]);
  for (const [id, e] of Object.entries(ed.edits || {})) {
    if (!/^[a-z0-9][a-z0-9-]{2,60}$/.test(id)) err(`listing-edits.json: "${id}" - the name must be lower-case letters, digits and dashes`);
    for (const m of editMistakes(e)) err(`listing-edits.json: "${id}": ${m}`);
    if (e && !ours.has(e.listing)) err(`listing-edits.json: "${id}": listing ${e.listing} is not one of ours in config.json`);
  }
}

// Prepared new listings (drafts)
for (const [id, dr] of Object.entries(JSON.parse(fs.readFileSync(path.join(REPO, 'service', 'listing-drafts.json'), 'utf8')).drafts || {})) {
  if (!/^[a-z0-9][a-z0-9-]{2,60}$/.test(id)) err(`listing-drafts.json: "${id}" - the name must be lower-case letters, digits and dashes`);
  for (const m of draftMistakes(dr)) err(`listing-drafts.json: "${id}": ${m}`);
}

let hashProducts = 0;
for (const [key, p] of Object.entries(site.products || {})) {
  const where = `product "${key}"`;
  if (!/^[a-z0-9][a-z0-9-]{1,40}$/.test(key)) err(`${where}: the key must be lower-case letters, digits and dashes`);
  if (p.mode !== 'hash' && p.mode !== 'direct') err(`${where}: mode must be 'hash' or 'direct'`);
  if (!/^product\/[a-z0-9]+(-[a-z0-9]+)*-\d{4}-\d{2}-\d{2}$/.test(p.folder || '')) err(`${where}: folder must look like product/<occasion>-<kind>-<number>-<yyyy-mm-dd> (lower case), got "${p.folder}"`);
  if (!/^personalize-[a-z0-9]{4}\.html$/.test(p.entry || '')) err(`${where}: entry must look like personalize-<4 characters>.html, got "${p.entry}"`);
  const dir = path.join(REPO, p.folder || '');
  const entryFile = path.join(dir, p.entry || '');
  const guestFile = path.join(dir, 'index.html');
  if (!fs.existsSync(entryFile)) { err(`${where}: missing file ${p.folder}/${p.entry}`); continue; }
  if (!fs.existsSync(guestFile)) { err(`${where}: missing file ${p.folder}/index.html`); continue; }
  const entry = fs.readFileSync(entryFile, 'utf8');
  const guest = fs.readFileSync(guestFile, 'utf8');
  const q = key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  if (!new RegExp(`ProductLink\\.entry\\(\\s*\\{\\s*product:\\s*'${q}'`).test(entry)) err(`${where}: ${p.entry} must call ProductLink.entry({ product: '${key}' }) in <head>`);
  if (!/ProductLink\.ready\(/.test(entry)) err(`${where}: ${p.entry} must run its maker code inside ProductLink.ready(function (session) { … })`);
  // wedding websites (26 Dec 2026): the page is kept by the service, so its guest link holds only the site's id and nothing is signed
  const isSite = !!(svc.products && svc.products[key] && svc.products[key].site === true);
  if (isSite) {
    // ownPages (31 Dec 2026, second Galentine's): a site with its own form and guest page, not the shared wedding ones
    if (!p.ownPages && (!/WBWedding\.couplePage\(/.test(entry) || !entry.includes('/shared/wedding.js'))) err(`${where}: ${p.entry} must start WBWedding.couplePage(session) from /shared/wedding.js`);
    if (!fs.existsSync(path.join(dir, 'edit.html'))) err(`${where}: missing ${p.folder}/edit.html (the couple's edit link)`);
    if (Number(p.siteLevel) !== Number(svc.products[key].siteLevel)) err(`${where}: siteLevel differs — site says ${p.siteLevel}, service says ${svc.products[key].siteLevel}`);
    if (p.mode !== 'hash' || p.allowBare !== true) err(`${where}: a wedding website needs mode 'hash' and allowBare: true`);
  } else if (!/ProductLink\.invitationLink\(/.test(entry)) err(`${where}: ${p.entry} must build the link to send with ProductLink.invitationLink(…)`);
  if (!new RegExp(`ProductLink\\.recipientPage\\(\\s*\\{\\s*product:\\s*'${q}'`).test(guest)) err(`${where}: index.html must call ProductLink.recipientPage({ product: '${key}' }) in <head>`);
  for (const [file, text] of [[p.entry, entry], ['index.html', guest]]) {
    for (const need of ['/shared/config.js', '/shared/keys.js', '/shared/product-link.js', '/shared/product-link.css']) {
      if (!text.includes(need)) err(`${where}: ${file} must load ${need} (absolute path)`);
    }
    if (/src=["']\.\.\//.test(text) || /href=["']\.\.\//.test(text)) err(`${where}: ${file} uses a "../" path — under /<hash> it points to the wrong place; use an absolute path such as /video/videomaker.js`);
    if (/<script[^>]+src=["']https?:\/\//i.test(text)) err(`${where}: ${file} loads a script from another website — not allowed on a page that the router writes`);
  }
  if (/new URL\(\s*['"]\.\/['"]\s*,\s*location\.href\s*\)/.test(entry)) err(`${where}: ${p.entry} builds a link from location.href — under /<hash> that is the wrong folder; use ProductLink.invitationLink`);
  const engine = fs.readdirSync(dir).filter((f) => /\.js$/.test(f)).map((f) => fs.readFileSync(path.join(dir, f), 'utf8')).join('\n');
  if (!/ProductLink\.guard\(/.test(engine + guest)) err(`${where}: the recipient page must start through ProductLink.guard(boot) (see the end of invite.js in the LAB product)`);
  if (/window\.ProductLink\s*\?\s*window\.ProductLink\.guard\(\s*boot\s*\)\s*:\s*boot\b/.test(engine + guest)) err(`${where}: the recipient page falls back to boot() when the shared code is missing — it must stay closed instead (see the end of invite.js in the LAB product)`);
  // link preview picture (3 Dec 2026: the 60th went live without one - WhatsApp / iMessage showed an empty preview):
  // every guest page names assets/preview.jpg as og:image, and the picture must exist as a JPEG of 1200 x 630
  const og = /<meta property="og:image" content="([^"]+)"/.exec(guest);
  if (!og) err(`${where}: index.html has no og:image (the picture shown when the link is sent in a chat)`);
  else if (!og[1].endsWith('/' + p.folder + '/assets/preview.jpg')) err(`${where}: og:image must be https://…/${p.folder}/assets/preview.jpg, got "${og[1]}"`);
  const pv = path.join(dir, 'assets', 'preview.jpg');
  if (!fs.existsSync(pv)) err(`${where}: missing ${p.folder}/assets/preview.jpg — the link preview in WhatsApp / iMessage would be empty`);
  else {
    const b = fs.readFileSync(pv);
    let w = 0, h = 0;
    for (let i = 2; i + 9 < b.length;) {            // JPEG: find the SOF marker and read width x height
      if (b[i] !== 0xff) break;
      const m = b[i + 1], len = b.readUInt16BE(i + 2);
      if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) { h = b.readUInt16BE(i + 5); w = b.readUInt16BE(i + 7); break; }
      i += 2 + len;
    }
    if (b[0] !== 0xff || b[1] !== 0xd8 || w !== 1200 || h !== 630) err(`${where}: assets/preview.jpg must be a JPEG of 1200 x 630 (got ${w} x ${h})`);
  }
  if (p.mode === 'hash' && /\bfunction\s+inviteUrl\b|\bfunction\s+cardUrl\b/.test(entry)) warn(`${where}: ${p.entry} still has its own link-building function — make sure every link the buyer gets comes from ProductLink.invitationLink`);

  const sp = svc.products && svc.products[key];
  if (p.mode === 'hash') {
    hashProducts++;
    if (!sp) err(`${where}: mode 'hash' but the product is not in service/config.json → products`);
  }
  if (sp) {
    const pl = p.limits || {};
    for (const f of ['ttlHours', 'maxOpens']) {
      const a = pl[f] !== undefined ? pl[f] : sl[f];
      const b = sp[f] !== undefined ? sp[f] : d[f];
      if (Number(a) !== Number(b)) err(`${where}: ${f} differs — site says ${a}, service says ${b}`);
    }
    if (!sp.lab && !(sp.listingIds || []).length) (RELEASE ? err : warn)(`${where}: listingIds is empty in service/config.json — until the Etsy listing ID is filled in, ANY paid order of the shop unlocks this product`);
    if (sp.lab && p.mode === 'hash' && !/TEST COPY/.test(guest)) warn(`${where}: a lab product should mark its pages as a TEST COPY`);
  }
}
// Wedding websites: the form stops the couple before the service would refuse the page
{
  const m = /var LIST_MAX = (\d+), BYTES_MAX = (\d+);/.exec(fs.readFileSync(path.join(REPO, 'shared', 'wedding.js'), 'utf8')), s = svc.sites || {};
  if (!m) err('shared/wedding.js: the line "var LIST_MAX = …, BYTES_MAX = …;" is missing');
  else if (+m[1] > Number(s.listMaxItems) || +m[2] > Number(s.maxBytes)) err(`shared/wedding.js allows ${m[1]} items / ${m[2]} bytes, service/config.json → sites allows ${s.listMaxItems} / ${s.maxBytes}`);
}
{
  const m = /PHOTO_MAX = (\d+)/.exec(fs.readFileSync(path.join(REPO, 'shared', 'wedding.js'), 'utf8')), max = Number((svc.sites || {}).photoMaxBytes);
  if (!m || !(+m[1] <= max)) err(`shared/wedding.js sends a photo of up to ${m && m[1]} bytes, service/config.json → sites.photoMaxBytes is ${max}`);
}
// Guest list (2 Dec 2026): the pages promise how long guests' replies are kept — it must be what the service does.
{
  const rsvpJs = fs.readFileSync(path.join(REPO, 'shared', 'rsvp.js'), 'utf8');
  const m = /var KEEP_DAYS = (\d+);/.exec(rsvpJs);
  const keep = svc.rsvp && svc.rsvp.keepDaysAfterParty !== undefined ? Number(svc.rsvp.keepDaysAfterParty) : 60;
  if (!m) err('shared/rsvp.js: the line "var KEEP_DAYS = <days>;" is missing');
  else if (Number(m[1]) !== keep) err(`guest list keeping time differs: shared/rsvp.js says ${m[1]} days, service/config.json says ${keep} — the pages would promise guests a wrong deletion date`);
  for (const [key, sp] of Object.entries(svc.products || {})) {
    if (key[0] === '_' || !sp || sp.rsvp !== true || !site.products[key]) continue;
    const p = site.products[key], dir = path.join(REPO, p.folder || '');
    if (!fs.existsSync(dir)) continue;
    const all = fs.readdirSync(dir).filter((f) => /\.(js|html)$/.test(f)).map((f) => fs.readFileSync(path.join(dir, f), 'utf8')).join('\n');
    if (!all.includes('/shared/rsvp.js')) warn(`product "${key}": "rsvp": true in service/config.json, but its pages do not load /shared/rsvp.js yet`);
  }
}

// Guest list words (6 Dec 2026, 70th "The Long Lunch"): a product whose guests share a favorite MEMORY instead of a wish
// labels the field so on the guest page AND asks for the host link with words 'memory' on the buyer page - otherwise the
// host page would call the memories "wishes". Both pages must load shared/rsvp.js of 2026-12-06 or later (the version that
// knows these options), or a cached older file would silently ignore them.
for (const [key, p] of Object.entries(site.products || {})) {
  const dir = path.join(REPO, p.folder || '');
  if (!fs.existsSync(dir)) continue;
  const files = fs.readdirSync(dir).filter((f) => /\.(js|html)$/.test(f));
  const all = files.map((f) => fs.readFileSync(path.join(dir, f), 'utf8')).join('\n');
  // 40th (11 Dec 2026): the same pairing for SONG requests (words 'song', rsvp.js 2026-12-11a)
  const songGuest = /wishLabel:\s*'[^']*song/i.test(all);
  const songBuyer = /WBRsvp\.event\(\{[^}]*words:\s*'song'/.test(all);
  if (songGuest !== songBuyer) err(`product "${key}": the guest page ${songGuest ? 'asks for a song' : 'does not ask for a song'} but the buyer page ${songBuyer ? 'asks for the song host link' : 'does not ask for the song host link (words: \'song\')'} — the host list would name the replies wrongly`);
  if (songGuest || songBuyer) for (const f of files) {
    const m = /\/shared\/rsvp\.js\?v=(\d{8})/.exec(fs.readFileSync(path.join(dir, f), 'utf8'));
    if (m && m[1] < '20261211') err(`product "${key}": ${f} loads /shared/rsvp.js?v=${m[1]} — the song words need ?v=20261211a or later`);
  }
  const memGuest = /wishLabel:\s*'[^']*memory/i.test(all);
  const memBuyer = /WBRsvp\.event\(\{[^}]*words:\s*'memory'/.test(all);
  if (memGuest !== memBuyer) err(`product "${key}": the guest page ${memGuest ? 'asks for a memory' : 'asks for a wish'} but the buyer page ${memBuyer ? 'asks for the memory host link' : 'does not ask for the memory host link (words: \'memory\')'} — the host list would name the replies wrongly`);
  if (memGuest || memBuyer) {
    for (const f of files.filter((x) => x.endsWith('.html'))) {
      const m = /\/shared\/rsvp\.js\?v=(\d{8})/.exec(fs.readFileSync(path.join(dir, f), 'utf8'));
      if (m && m[1] < '20261206') err(`product "${key}": ${f} loads /shared/rsvp.js?v=${m[1]} — the memory words need ?v=20261206a or later`);
    }
  }
  // Guest list words 'secret' (20 Dec 2026, Surprise 40th "Top Secret"): the oath ("I swear") on the guest page only together
  // with the host link &w=secret on the buyer page (and the other way round) - otherwise the host page would show the oath
  // token raw, or count nobody. Both pages must load shared/rsvp.js of 2026-12-20 or later.
  const secGuest = /WBRsvp\.form\([^;]*words:\s*'secret'/.test(all);
  const secBuyer = /WBRsvp\.event\(\{[^}]*words:\s*'secret'/.test(all);
  if (secGuest !== secBuyer) err(`product "${key}": the guest page ${secGuest ? 'offers the oath' : 'does not offer the oath'} but the buyer page ${secBuyer ? 'asks for the secret host link' : 'does not ask for the secret host link (words: \'secret\')'} — the host list would show the oath wrongly`);
  if (secGuest || secBuyer) {
    for (const f of files.filter((x) => x.endsWith('.html'))) {
      const t = fs.readFileSync(path.join(dir, f), 'utf8'), m = /\/shared\/rsvp\.js\?v=(\d{8})/.exec(t);
      if (!m) err(`product "${key}": ${f} does not load /shared/rsvp.js?v=… — the secret words need ?v=20261220a or later`);
      else if (m[1] < '20261220') err(`product "${key}": ${f} loads /shared/rsvp.js?v=${m[1]} — the secret words need ?v=20261220a or later`);
    }
  }
  // Guest list words 'bring' / 'drink' (21 Dec 2026, Galentine's "Love Is in the Air"): the host picks the question on the buyer
  // page (codec key q), so the guest form's words and the host link's words both follow q - the buyer page must ask for the
  // matching host link, and both pages must load shared/rsvp.js of 2026-12-21 or later (the version that knows these words).
  const bdGuest = /words\s*[=:]\s*'(bring|drink)'/.test(all);
  const bdBuyerFiles = files.filter((f) => /WBRsvp\.event\(\{/.test(fs.readFileSync(path.join(dir, f), 'utf8')));
  const bdBuyer = bdBuyerFiles.some((f) => { const t = fs.readFileSync(path.join(dir, f), 'utf8'); return /'bring'/.test(t) && /'drink'/.test(t); });
  if (bdGuest !== bdBuyer) err(`product "${key}": the guest page ${bdGuest ? 'asks what guests bring / drink' : 'does not ask what guests bring / drink'} but the buyer page ${bdBuyer ? 'asks for the bring / drink host link' : 'does not ask for the bring / drink host link (words: \'bring\' / \'drink\')'} — the host list would name the replies wrongly`);
  if (bdGuest || bdBuyer) {
    for (const f of files.filter((x) => x.endsWith('.html'))) {
      const t = fs.readFileSync(path.join(dir, f), 'utf8'), m = /\/shared\/rsvp\.js\?v=(\d{8})/.exec(t);
      if (!m) err(`product "${key}": ${f} does not load /shared/rsvp.js?v=… — the bring / drink words need ?v=20261221a or later`);
      else if (m[1] < '20261221') err(`product "${key}": ${f} loads /shared/rsvp.js?v=${m[1]} — the bring / drink words need ?v=20261221a or later`);
    }
  }
  // Guest list words 'decade' (9 Dec 2026, 80th "The Family Album"): the guest form asks "How long have you known …?" only
  // when the buyer page asks for the host link with words 'decade' (and the other way round) - otherwise the host page would
  // show the "[1970s]" prefixes raw, or group nothing. Both pages must load shared/rsvp.js of 2026-12-09 or later.
  const decGuest = /WBRsvp\.form\([^;]*words:\s*'decade'/.test(all);
  const decBuyer = /WBRsvp\.event\(\{[^}]*words:\s*'decade'/.test(all);
  if (decGuest !== decBuyer) err(`product "${key}": the guest page ${decGuest ? 'asks for a decade' : 'does not ask for a decade'} but the buyer page ${decBuyer ? 'asks for the decade host link' : 'does not ask for the decade host link (words: \'decade\')'} — the host list would not group the guests right`);
  if (decGuest || decBuyer) {
    for (const f of files.filter((x) => x.endsWith('.html'))) {
      const t = fs.readFileSync(path.join(dir, f), 'utf8'), m = /\/shared\/rsvp\.js\?v=(\d{8})/.exec(t);
      if (!m) err(`product "${key}": ${f} does not load /shared/rsvp.js?v=… — the decade words need ?v=20261209a or later`);
      else if (m[1] < '20261209') err(`product "${key}": ${f} loads /shared/rsvp.js?v=${m[1]} — the decade words need ?v=20261209a or later`);
    }
  }
  // the 70th's finale: the full branch picture takes over exactly when the last brush stroke ends (invite.js STROKES and
  // FINALE vs the times in invite.css) - the base video is recorded from the page, so this one place must agree with itself
  const js = path.join(dir, 'invite.js'), css = path.join(dir, 'invite.css');
  if (fs.existsSync(js) && fs.existsSync(css) && /var STROKES = \{/.test(fs.readFileSync(js, 'utf8'))) {
    const J = fs.readFileSync(js, 'utf8'), C = fs.readFileSync(css, 'utf8');
    const st = /var STROKES = \{ n: (\d+), step: ([\d.]+), dur: ([\d.]+)/.exec(J), fi = /var FINALE = \{ branches: ([\d.]+), lemonOutline: ([\d.]+), lemon: ([\d.]+), glint: ([\d.]+) \}/.exec(J);
    const end = st && fi ? Math.round((+fi[1] + (st[1] - 1) * st[2] + +st[3]) * 100) / 100 : NaN;
    const take = /\.open \.brfull\{animation:fadein [\d.]+s linear ([\d.]+)s/.exec(C), lem = /\.open \.lemon\.fill\{animation:lemonfill [\d.]+s [^ ]+ ([\d.]+)s/.exec(C);
    const ol = /\.open \.lemon\.ol\{animation:lemonol [\d.]+s linear ([\d.]+)s/.exec(C), sun = /\.open \.tile \.sun\{animation:sunglint [\d.]+s [^ ]+ ([\d.]+)s/.exec(C);
    if (!st || !fi || !take || !lem || !ol || !sun) err(`product "${key}": the finale numbers (STROKES / FINALE in invite.js, .brfull / .lemon / .tile .sun in invite.css) could not be read`);
    else {
      if (+take[1] !== end) err(`product "${key}": the last brush stroke ends at ${end} s but invite.css shows the full branches at ${take[1]} s`);
      if (+lem[1] !== +fi[3] || +ol[1] !== +fi[2] || +sun[1] !== +fi[4]) err(`product "${key}": FINALE in invite.js (lemon ${fi[3]}, outline ${fi[2]}, glint ${fi[4]}) differs from invite.css (${lem[1]}, ${ol[1]}, ${sun[1]})`);
      if (+fi[4] + 0.5 > 4.5 || end > 4.5) err(`product "${key}": the finale must be over before the words appear at 4.5 s`);
    }
  }
}

// the 80th's finale "pages of the album" (9 Dec 2026): PAGES in invite.js is the only definition of the turning pages - one
// time per decade and one for the gold page; the last page must land exactly when the sweep of light starts (invite.css
// .sweep i), the sweep must be over before the words appear at 4.5 s, and the turns may only get slower toward the end.
for (const [key, p] of Object.entries(site.products || {})) {
  const dir = path.join(REPO, p.folder || ''), js = path.join(dir, 'invite.js'), css = path.join(dir, 'invite.css');
  if (!fs.existsSync(js) || !fs.existsSync(css) || !/var PAGES = \{/.test(fs.readFileSync(js, 'utf8'))) continue;
  const J = fs.readFileSync(js, 'utf8'), C = fs.readFileSync(css, 'utf8');
  const pg = /var PAGES = \{ at: ([\d.]+), glint: ([\d.]+), d: \[([\d., ]+)\] \}/.exec(J);
  const age = /var AGE = String\(CFG\.age \|\| '(\d+)'\)/.exec(J);
  const sw = /\.open \.sweep i\{animation:goldsweep ([\d.]+)s [^ ]+ ([\d.]+)s/.exec(C);
  const words = /\.open \.itxt\{animation:fadein [\d.]+s [^ ]+ ([\d.]+)s/.exec(C);
  if (!pg || !age || !sw || !words) { err(`product "${key}": the finale numbers (PAGES / AGE in invite.js, .sweep i / .itxt in invite.css) could not be read`); continue; }
  const d = pg[3].split(',').map(Number), land = Math.round((+pg[1] + d.reduce((a, b) => a + b, 0)) * 1000) / 1000;
  if (d.length !== Math.ceil(+age[1] / 10)) err(`product "${key}": PAGES has ${d.length} page times but the age ${age[1]} needs ${Math.ceil(+age[1] / 10)} (one per decade below it and one for the gold page)`);
  if (d.some((x, i) => i && x < d[i - 1])) err(`product "${key}": the page turns must get slower toward the end (PAGES.d ascending)`);
  if (land !== +pg[2]) err(`product "${key}": the last page lands at ${land} s but PAGES.glint is ${pg[2]} s`);
  if (+sw[2] !== +pg[2]) err(`product "${key}": the sweep of light starts at ${sw[2]} s in invite.css but PAGES.glint is ${pg[2]} s in invite.js`);
  if (+sw[2] + +sw[1] > +words[1] || land > +words[1]) err(`product "${key}": the finale must be over before the words appear at ${words[1]} s (sweep ends ${(+sw[2] + +sw[1]).toFixed(2)} s)`);
}

for (const key of Object.keys(svc.products || {})) {
  if (key[0] === '_') continue;
  if (!site.products[key]) warn(`service/config.json has product "${key}" that shared/config.js does not list`);
}
if (hashProducts && !(Array.isArray(keys) && keys.length)) {
  (RELEASE ? err : warn)("shared/keys.js is empty: fine before the first release; after the service first runs in production run  node service/tools/embed-pubkey.mjs  and commit the file (until then guests' pages have to ask the service for the key)");
}
for (const k of (Array.isArray(keys) ? keys : [])) {
  if (typeof k !== 'string' || !/^[A-Za-z0-9_-]{80,100}$/.test(k)) err('shared/keys.js: an entry is not a public key (87 base64url characters expected)');
}

for (const w of warnings) console.log('note:  ' + w);
for (const e of errors) console.log('ERROR: ' + e);
console.log(errors.length ? `\n${errors.length} problem(s) — fix before pushing.` : '\nSettings are consistent.');
process.exit(errors.length ? 1 : 0);
