// Changes of our Etsy listings (src/listings.js, src/listing-rules.js) against the local stand-in for the Etsy API.
//   node service/test/listings.test.mjs
import { startService, startFakeEtsy, connectShop, call, check, section, summary } from './helpers.mjs';
import { editMistakes, planEdit, plain, planPrice, priceOff, planCover, coverOff, planFirst, firstOff, planImage, imageOff, IMAGE_WAIT_MS } from '../src/listing-rules.js';
import { createHash } from 'node:crypto';

const TAGS = ['nye invitation', 'invitation template', "new year's party", 'a4', 'a5', 'a6', 'a7', 'a8', 'a9', 'a10', 'a11', 'a12', 'a13'];
const DESC = 'Ring in the new year & more.\nSecond line, 5" x 7".\n\nThird line.';
const fresh = (more) => ({ state: 'active', title: "New Year's Eve Invitation, Ring In 2027", description: DESC, tags: [...TAGS], price: 9.9, ...more });
const tagEdit = (from, to) => ({ tags: [{ from, to }] });
const OK = 'Nikola, 21 Dec 2026: da';

section('rules (no network)');
const e = (change, more) => ({ listing: 1234567, approved: OK, change, ...more });
check('a good edit has no mistakes', editMistakes(e(tagEdit('a4', 'new years eve invite'))).length === 0);
for (const k of ['state', 'image_ids', 'quantity', 'shop_section_id']) check('"' + k + '" can never be changed', editMistakes(e({ [k]: 'x', ...tagEdit('a4', 'b') })).some((m) => m.includes('cannot be changed')));
check('a tag of 21 characters, a comma in a tag, an empty tag: refused', ['x'.repeat(21), 'one,two', ' '].every((t) => editMistakes(e(tagEdit('a4', t))).length > 0));
check('approved must be a real note, not true or "da"', editMistakes(e(tagEdit('a4', 'b'), { approved: true })).length === 1 && editMistakes(e(tagEdit('a4', 'b'), { approved: 'da' })).length === 1);
const now = { title: 'One & two', description: DESC, tags: TAGS };
check('the place of the tag stays, the others are untouched', planEdit(e(tagEdit('Invitation  Template', 'x')), now).after.tags.join() === TAGS.join().replace('invitation template', 'x'));
check('a tag that is not there, a new tag that is there already: stop', !!planEdit(e(tagEdit('zzz', 'x')), now).problem && !!planEdit(e(tagEdit('a4', 'a5')), now).problem);
check('words found twice or never: stop', !!planEdit(e({ description: { from: 'line', to: 'row' } }), now).problem && !!planEdit(e({ title: { from: 'three', to: 'x' } }), now).problem);
check('a second "&" in a title, a title over 140: stop', !!planEdit(e({ title: { from: 'two', to: 'two & x' } }), now).problem && !!planEdit(e({ title: { from: 'two', to: 'x'.repeat(140) } }), now).problem);
check('words added: the second time it is "already"', planEdit(e({ title: { from: 'two', to: 'two and three' } }), { ...now, title: 'One & two and three' }).already === true);
check('HTML entities become plain text, once', plain('Year&#39;s &quot;x&quot; &amp;amp; y') === 'Year\'s "x" &amp; y');

const pe = (from, to, more) => e({ price: { from, to }, ...more });
check('a price change on its own is a good edit', editMistakes(pe(9.9, 6.9)).length === 0);
check('a price as text, the same price, three decimals, 0.10, 500, or with a tag change: refused', [e({ price: '6.90' }), e({ price: { from: '9.90', to: 6.9 } }), pe(9.9, 9.9), pe(9.9, 6.999), pe(9.9, 0.1), pe(9.9, 500), pe(9.9, 6.9, tagEdit('a4', 'b'))].every((x) => editMistakes(x).length > 0));
const invOf = (price, more) => ({ products: [{ product_id: 1, sku: '', is_deleted: false, property_values: [], offerings: [{ offering_id: 2, quantity: 999, is_enabled: true, is_deleted: false, price: { amount: Math.round(price * 100), divisor: 100, currency_code: 'USD' }, ...more }] }], price_on_property: [], quantity_on_property: [], sku_on_property: [] });
const pp = planPrice(pe(9.9, 6.9), invOf(9.9));
check('the plan sends the new price and the same quantity, without Etsy ids', pp.body.products[0].offerings[0].price === 6.9 && pp.body.products[0].offerings[0].quantity === 999 && pp.body.products[0].offerings[0].is_enabled === true && Object.keys(pp.body.products[0].offerings[0]).join() === 'price,quantity,is_enabled' && Object.keys(pp.body.products[0]).join() === 'sku,property_values,offerings', pp.body);
check('already at the new price: nothing to write', planPrice(pe(9.9, 6.9), invOf(6.9)).already === true);
check('another price on Etsy, two products, variations, another currency, a disabled offering: stop', [invOf(8.9), { ...invOf(9.9), products: [...invOf(9.9).products, ...invOf(9.9).products] }, { ...invOf(9.9), price_on_property: [200] }, invOf(9.9, { price: { amount: 990, divisor: 100, currency_code: 'EUR' } }), invOf(9.9, { is_enabled: false })].every((v) => !!planPrice(pe(9.9, 6.9), v).problem));
check('after the write: a wrong price or a changed quantity is seen', priceOff(pp.after, invOf(6.9)).length === 0 && priceOff(pp.after, invOf(9.9)).join() === 'price' && priceOff(pp.after, invOf(6.9, { quantity: 1 })).join() === 'quantity');

const CM = 'c'.repeat(40), PIC = Buffer.from('a new cover picture, 2700 x 2025'), SHA = createHash('sha256').update(PIC).digest('hex');
const ce = (n, more) => e({ cover: { commit: CM, path: '_wip/x/01-naslovna.jpg', sha256: SHA, alt: 'A hand holds a phone', from: { images: n }, ...more } });
check('a new cover on its own is a good edit', editMistakes(ce(10)).length === 0, editMistakes(ce(10)));
check('a short commit, a path outside the repository, no sha256, no alt, 0 or 20 pictures, or with a tag change: refused', [ce(10, { commit: 'abc' }), ce(10, { path: '../x.jpg' }), ce(10, { path: 'x.gif' }), ce(10, { sha256: '' }), ce(10, { alt: '' }), ce(0), ce(20), e({ ...ce(10).change, ...tagEdit('a4', 'b') })].every((x) => editMistakes(x).length > 0));
check('the plan: 10 pictures as expected -> 11', planCover(ce(10), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]).after.images === 11 && !!planCover(ce(10), [1, 2, 3]).problem);
check('after the upload: new first, old ones behind in order; anything else is seen', coverOff([1, 2, 3], [9, 1, 2, 3]).length === 0 && coverOff([1, 2, 3], [1, 2, 3]).length > 0 && coverOff([1, 2, 3], [1, 2, 3, 9]).length > 0 && coverOff([1, 2, 3], [9, 2, 1, 3]).length > 0);
check('a try whose answer never came is recognised as done', planCover(ce(3), [9, 1, 2, 3], { ids: [1, 2, 3] }).already === true);

const fe = (alt, n) => e({ first: { alt, from: { images: n } } });
const rows3 = [{ listing_image_id: 1, rank: 1, alt_text: 'old' }, { listing_image_id: 2, rank: 2, alt_text: 'other' }, { listing_image_id: 9, rank: 3, alt_text: 'A woman&#39;s hand' }];
check('moving a picture to the first place: a good edit; without alt, with 1 picture or with a tag change: refused', editMistakes(fe('x', 3)).length === 0 && [fe('', 3), fe('x', 1), e({ ...fe('x', 3).change, ...tagEdit('a4', 'b') })].every((x) => editMistakes(x).length > 0));
check('the plan finds the picture by its alt text (Etsy writes the apostrophe as an entity)', planFirst(fe("A woman's hand", 3), rows3).id === 9 && planFirst(fe("A woman's hand", 3), rows3).at === 3);
check('already first, no such picture, two such pictures, another count: nothing to do or stop', planFirst(fe('old', 3), rows3).already === true && !!planFirst(fe('none', 3), rows3).problem && !!planFirst(fe('old', 3), [...rows3, { listing_image_id: 5, rank: 4, alt_text: 'old' }].slice(0, 4).map((r, i) => i === 1 ? { ...r, alt_text: 'old' } : r).slice(0, 3)).problem && !!planFirst(fe('old', 4), rows3).problem);
check('after the move: that one first, the others in their old order', firstOff([1, 2, 9], 9, [9, 1, 2]).length === 0 && firstOff([1, 2, 9], 9, [1, 2, 9]).length > 0 && firstOff([1, 2, 9], 9, [9, 2, 1]).length > 0 && firstOff([1, 2, 9], 9, [9, 1]).length > 0);

const ie = (more, change) => e({ image: { rank: 2, commit: CM, path: '_wip/x/06.jpg', sha256: SHA, alt: 'New words', from: { images: 3, alt: "A woman's hand" }, ...more }, ...change });
const rowsI = [{ listing_image_id: 1, rank: 1, alt_text: 'old' }, { listing_image_id: 2, rank: 2, alt_text: 'A woman&#39;s hand', url_fullxfull: 'https://x/2.jpg' }, { listing_image_id: 3, rank: 3, alt_text: 'other' }];
const swapped = rowsI.map((r) => r.rank === 2 ? { listing_image_id: 9, rank: 2, alt_text: 'New words' } : r);
check('replacing the second picture: a good edit', editMistakes(ie()).length === 0, editMistakes(ie()));
check('the first place is refused and points to "cover"', editMistakes(ie({ rank: 1 })).some((m) => /"cover"/.test(m)));
check('no rank, place 4 of 3, a short commit, a path outside, no sha256, no alt, no from.alt, or with a tag change: refused', [ie({ rank: undefined }), ie({ rank: 4 }), ie({ commit: 'abc' }), ie({ path: '../x.jpg' }), ie({ sha256: '' }), ie({ alt: '' }), ie({ from: { images: 3 } }), ie({ from: { alt: 'x' } }), ie({}, tagEdit('a4', 'b'))].every((x) => editMistakes(x).length > 0));
check('the plan keeps the id, the address and the words of the old picture', JSON.stringify(planImage(ie(), rowsI).old) === JSON.stringify({ id: 2, url: 'https://x/2.jpg', alt: "A woman's hand" }));
check('another number of pictures, another alt text at that place: stop', /2 pictures/.test(planImage(ie(), rowsI.slice(0, 2)).problem) && /another alt/.test(planImage(ie({ rank: 3 }), rowsI).problem));
check('after the upload: a new one in its place, the rest the same; anything else is seen', imageOff([1, 2, 3], ie().change.image, swapped).length === 0 && [rowsI, swapped.slice(0, 2), [...swapped, { listing_image_id: 2, rank: 4 }], swapped.map((r) => r.rank === 2 ? { ...r, alt_text: 'x' } : r), swapped.map((r) => r.rank === 3 ? { ...r, listing_image_id: 8 } : r)].every((x) => imageOff([1, 2, 3], ie().change.image, x).length > 0));
const sentB = { ids: [1, 2, 3], sentAt: 1000 };
check('an earlier try that arrived is done; one sent a moment ago waits; later it may be sent again; other pictures than then: stop', planImage(ie(), swapped, sentB).already === true && !!planImage(ie(), rowsI, sentB, 2000).wait && !!planImage(ie(), rowsI, sentB, 1000 + IMAGE_WAIT_MS).ids && !!planImage(ie(), rowsI.map((r) => r.rank === 3 ? { ...r, listing_image_id: 8 } : r), sentB).problem);

const pids = { pr: 100021, prMoved: 100022, prRefused: 100023, prSpoil: 100024, prWait: 100025, prSilent: 100026 };
const ids = { tag: 100001, title: 100002, desc: 100003, moved: 100004, wait: 100005, refused: 100006, silent: 100007, spoil: 100008, draft: 100009, twice: 100010, foreign: 100011, down: 100012, many: 100013 };
const listingEdits = {
  'e-tag': { listing: ids.tag, name: 'One tag', approved: OK, change: tagEdit('invitation template', 'new years eve invite') },
  'e-title': { listing: ids.title, approved: OK, change: { title: { from: 'Ring In 2027', to: 'Editable "2027" Party' }, ...tagEdit('a4', "new year's eve") } },
  'e-desc': { listing: ids.desc, approved: OK, change: { description: { from: 'Second line, 5" x 7".', to: 'Second line, 5" x 7" + A4 (100% yours).' } } },
  'e-moved': { listing: ids.moved, approved: OK, change: tagEdit('not there', 'x') },
  'e-wait': { listing: ids.wait, approved: null, change: tagEdit('a4', 'x') },
  'e-refused': { listing: ids.refused, approved: OK, change: tagEdit('a4', 'x') },
  'e-silent': { listing: ids.silent, approved: OK, change: tagEdit('a4', 'x') },
  'e-spoil': { listing: ids.spoil, approved: OK, change: tagEdit('a4', 'x') },
  'e-draft': { listing: ids.draft, approved: OK, change: tagEdit('a4', 'x') },
  'e-twice': { listing: ids.twice, approved: OK, change: tagEdit('a4', 'x') },
  'e-foreign': { listing: ids.foreign, approved: OK, change: tagEdit('a4', 'x') },
  'e-unknown': { listing: 999999, approved: OK, change: tagEdit('a4', 'x') },
  'e-price': { listing: ids.wait, approved: OK, change: { price: '1.00' } },
  'e-down': { listing: ids.down, approved: OK, change: tagEdit('a4', 'x') },
  'e-many': { listing: ids.many, approved: OK, change: tagEdit('a4', 'x') },
};
const over = { products: { 'card-a': { name: 'Card A', listingIds: Object.values(ids) } }, activation: { maxAttemptsPerHour: 500, maxEtsyPerMinute: 1000 }, listingEdits, listingEditLimits: { perHour: 1000, writesPerDay: 8 } };

const fake = await startFakeEtsy({ port: 8810 });
const F = fake.state;
F.listings = Object.fromEntries(Object.values(ids).map((id) => [id, fresh()]));
F.listings[ids.draft].state = 'draft'; F.listings[ids.foreign].shop_id = 5;
const svc = await startService({ port: 8811, vars: { ...fake.vars, VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over } });
const S = svc.url, n = (k) => F.counts[k] || 0;
const see = (id) => call(S, 'GET', '/etsy/edits/' + id), go = (id) => call(S, 'POST', '/etsy/edits/' + id);
try {
  section('against the stand-in for Etsy');
  check('shop not connected: nothing is written', (await go('e-tag')).status === 409 && n('listing_patch') === 0);
  await connectShop(S);

  const v = await see('e-tag');
  check('the page shows old -> new and the button, and writes nothing', v.status === 200 && /<del>invitation template</.test(v.text) && /<ins>new years eve invite</.test(v.text) && /Upiši na Etsy/.test(v.text) && n('listing_patch') === 0, v.text.slice(-900));
  const a = await go('e-tag');
  const L = F.listings[ids.tag];
  check('written and confirmed: one tag changed in its place, 13 tags', a.status === 200 && /Upisano na Etsy i provereno/.test(a.text) && L.tags.join() === TAGS.join().replace('invitation template', 'new years eve invite'), [a.status, L.tags]);
  check('only the tags were sent, nothing else', Object.keys(F.lastPatch).join() === 'tags' && L.title === fresh().title && L.description === DESC && L.price === 9.9, F.lastPatch);
  const w = n('listing_patch');
  check('a second tap writes nothing', (await go('e-tag')).status === 200 && n('listing_patch') === w);
  const r0 = n('listing_get');
  check('a finished edit is shown without asking Etsy', /provereno/.test((await see('e-tag')).text) && n('listing_get') === r0);

  await go('e-title');
  check('title and tag together; apostrophes and quotes arrive as plain text', F.listings[ids.title].title === 'New Year\'s Eve Invitation, Editable "2027" Party' && F.listings[ids.title].tags[3] === "new year's eve" && F.listings[ids.title].tags[2] === "new year's party" && Object.keys(F.lastPatch).sort().join() === 'tags,title', F.listings[ids.title]);
  await go('e-desc');
  check('description: only the named words change, every other line stays', F.listings[ids.desc].description === DESC.replace('5" x 7".', '5" x 7" + A4 (100% yours).') && Object.keys(F.lastPatch).join() === 'description', F.listings[ids.desc].description);

  const p0 = n('listing_patch');
  const nw = await go('e-wait'), sw = await see('e-wait');
  check('not approved: shown without a button, a direct request is refused', nw.status === 409 && /nije odobrena/.test(nw.text) && /Čeka odobrenje/.test(sw.text) && !/<button/.test(sw.text));
  check('listing changed meanwhile: refused', /nije isti/.test((await go('e-moved')).text));
  check('a draft: refused', /nije aktivan/.test((await go('e-draft')).text));
  check("another shop's listing, a listing not in our settings: refused", /nije na spisku/.test((await go('e-foreign')).text) && /nije na spisku/.test((await go('e-unknown')).text));
  check('a price in an edit: refused', /nije ispravno/.test((await go('e-price')).text));
  check('an unknown edit: 404', (await go('no-such-edit')).status === 404);
  check('...and none of these sent a write to Etsy', n('listing_patch') === p0);

  F.patchDelay = 700;
  const both = await Promise.all([go('e-twice'), go('e-twice')]);
  F.patchDelay = 0;
  check('two taps at the same moment: one write', n('listing_patch') === p0 + 1 && both.some((x) => x.status === 200) && F.listings[ids.twice].tags[3] === 'x', both.map((x) => x.status));

  F.fail.patchRefused = true;
  const no = await go('e-refused');
  F.fail.patchRefused = false;
  check('Etsy says no: the page says so, nothing changed', no.status === 409 && /Etsy je odbio/.test(no.text) && F.listings[ids.refused].tags.join() === TAGS.join());
  check('...and it can be tried again', (await go('e-refused')).status === 200 && F.listings[ids.refused].tags[3] === 'x');

  F.fail.patchNoAnswer = true;
  const si = await go('e-silent');
  F.fail.patchNoAnswer = false;
  check('no answer after the write: the listing itself is read, and it is confirmed', si.status === 200 && /provereno/.test(si.text) && F.listings[ids.silent].tags[3] === 'x', si.text.slice(-300));

  F.patchSpoils = true;
  const sp = await go('e-spoil');
  F.patchSpoils = false;
  const p1 = n('listing_patch');
  check('something else changed too: reported, and never repeated by itself', sp.status === 409 && /nije kao u planu/.test(sp.text) && (await go('e-spoil')).status === 409 && n('listing_patch') === p1);

  F.fail.listingDown = true;
  check('Etsy is down: nothing is written', (await go('e-down')).status === 409 && n('listing_patch') === p1);
  F.fail.listingDown = false;
  const day = await go('e-down');
  const last = await go('e-many');
  check('our own cap of writes per day holds', [day, last].some((x) => /Dnevna granica/.test(x.text)) && n('listing_patch') <= p1 + 1, [day.status, last.status, n('listing_patch') - p1]);

  const rd = await call(S, 'GET', '/api/listing/' + ids.tag);
  check('reading a listing: title, 13 tags, description as plain text', rd.status === 200 && rd.body.title === fresh().title && rd.body.tags.length === 13 && rd.body.description === DESC, rd.body);
  const dr = await call(S, 'GET', '/api/listing/' + ids.draft);
  check('a draft gives away only its state; a listing that is not ours gives nothing', dr.body.state === 'draft' && dr.body.title === undefined && (await call(S, 'GET', '/api/listing/12345678')).status === 404);
  check('list of edits', /One tag/.test((await call(S, 'GET', '/etsy/edits')).text));
  F.fail.unauthorized = 1;
  check('an expired token is refreshed once and the reading goes on', (await call(S, 'GET', '/api/listing/' + ids.tag)).status === 200);
  F.receipts['3000000001'] = { listings: [ids.tag] };
  check('the order check works as before', (await call(S, 'POST', '/api/activate', { order: '3000000001', product: 'card-a' })).body.verified === true);
} finally { await svc.stop(); await fake.stop(); }

// ---- the price (updateListingInventory), on a stand-in of its own so that the caps above are not disturbed
const priceEdits = {
  'p-ok': { listing: pids.pr, name: 'Price', approved: OK, change: { price: { from: 9.9, to: 6.9 } } },
  'p-moved': { listing: pids.prMoved, approved: OK, change: { price: { from: 9.9, to: 6.9 } } },
  'p-refused': { listing: pids.prRefused, approved: OK, change: { price: { from: 9.9, to: 6.9 } } },
  'p-spoil': { listing: pids.prSpoil, approved: OK, change: { price: { from: 9.9, to: 6.9 } } },
  'p-wait': { listing: pids.prWait, approved: null, change: { price: { from: 9.9, to: 6.9 } } },
  'p-silent': { listing: pids.prSilent, approved: OK, change: { price: { from: 9.9, to: 6.9 } } },
};
const over2 = { products: { 'card-a': { name: 'Card A', listingIds: Object.values(pids) } }, activation: { maxAttemptsPerHour: 500, maxEtsyPerMinute: 1000 }, listingEdits: priceEdits, listingEditLimits: { perHour: 1000, writesPerDay: 3 } };
const fake2 = await startFakeEtsy({ port: 8813 });
const G = fake2.state;
G.listings = Object.fromEntries(Object.values(pids).map((id) => [id, fresh()]));
G.listings[pids.prMoved].price = 8.9;
const svc2 = await startService({ port: 8814, vars: { ...fake2.vars, VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over2 } });
try {
  section('price, against the stand-in for Etsy');
  const S2 = svc2.url, m = (k) => G.counts[k] || 0, see2 = (id) => call(S2, 'GET', '/etsy/edits/' + id), go2 = (id) => call(S2, 'POST', '/etsy/edits/' + id);
  await connectShop(S2);
  const v = await see2('p-ok');
  check('the page shows the old and the new price and the button, and writes nothing', v.status === 200 && /<del>9\.90</.test(v.text) && /<ins>6\.90</.test(v.text) && /Upiši na Etsy/.test(v.text) && m('inventory_put') === 0, v.text.slice(-700));
  check('not approved: no button, nothing written', !/Upiši na Etsy/.test((await see2('p-wait')).text) && (await go2('p-wait')).status === 409 && m('inventory_put') === 0);
  const a = await go2('p-ok'), L = G.listings[pids.pr];
  check('written and confirmed: 6.90 on the listing', a.status === 200 && /Upisano na Etsy i provereno/.test(a.text) && L.price === 6.9, a.text.slice(-500));
  check('only the price changed: quantity 999, enabled, title, tags and description as before', L.quantity === 999 && L.is_enabled === true && L.title === fresh().title && L.tags.join() === TAGS.join() && L.description === DESC && m('listing_patch') === 0, G.lastInventory);
  check('what was sent: one product, one offering, no Etsy ids', JSON.stringify(G.lastInventory) === JSON.stringify({ products: [{ sku: '', property_values: [], offerings: [{ price: 6.9, quantity: 999, is_enabled: true }] }], price_on_property: [], quantity_on_property: [], sku_on_property: [] }), G.lastInventory);
  const again = await go2('p-ok');
  check('a second tap writes nothing more', again.status === 200 && m('inventory_put') === 1);
  const mv = await go2('p-moved');
  check('the price on Etsy is not the one in the plan: nothing is written', mv.status === 409 && /8\.90/.test(mv.text) && G.listings[pids.prMoved].price === 8.9 && m('inventory_put') === 1, mv.text.slice(-400));
  G.fail.inventoryRefused = true;
  const rf = await go2('p-refused');
  check('Etsy refuses: the old price stays and the page says so', rf.status === 409 && G.listings[pids.prRefused].price === 9.9, rf.text.slice(-400));
  G.fail.inventoryRefused = false;
  G.inventorySpoils = true;
  const sp = await go2('p-spoil');
  check('quantity changed by the write: reported as "not as planned" and locked', sp.status === 409 && /nije kao u planu/.test(sp.text) && (await go2('p-spoil')).status === 409, sp.text.slice(-400));
  G.inventorySpoils = false;
  const cap = await go2('p-silent');
  check('our own cap of writes per day holds for prices too', cap.status === 409 && /Dnevna granica/.test(cap.text) && G.listings[pids.prSilent].price === 9.9, cap.text.slice(-300));
} finally { await svc2.stop(); await fake2.stop(); }

// ---- a new first picture (uploadListingImage at rank 1), on a stand-in of its own
const cids = { ok: 100041, moved: 100042, wait: 100043, refused: 100044, lost: 100045, silent: 100046, wrong: 100047, spoil: 100048 };
const cov = (k, more) => ({ listing: cids[k], name: 'Cover ' + k, approved: OK, change: { cover: { commit: CM, path: '_wip/x/01-naslovna.jpg', sha256: SHA, alt: 'A hand holds a phone at a girls\u2019 night', from: { images: 3 } } }, ...more });
const coverEdits = { 'c-ok': cov('ok'), 'c-moved': cov('moved'), 'c-wait': cov('wait', { approved: null }), 'c-refused': cov('refused'), 'c-lost': cov('lost'), 'c-silent': cov('silent'), 'c-spoil': cov('spoil'),
  'c-wrong': { ...cov('wrong'), change: { cover: { ...cov('wrong').change.cover, sha256: 'd'.repeat(64) } } } };
const over3 = { products: { 'card-a': { name: 'Card A', listingIds: Object.values(cids) } }, activation: { maxAttemptsPerHour: 500, maxEtsyPerMinute: 1000 }, listingEdits: coverEdits, listingEditLimits: { perHour: 1000, writesPerDay: 20 } };
const fake3 = await startFakeEtsy({ port: 8815 });
const C = fake3.state; C.drafts = true; C.repo = { [CM + '/_wip/x/01-naslovna.jpg']: PIC };
const pics = (n) => Array.from({ length: n }, (_, i) => ({ id: 7000 + i, name: 'old-' + (i + 1) + '.jpg', alt_text: 'old' }));
C.listings = Object.fromEntries(Object.values(cids).map((id) => [id, { ...fresh(), images: pics(3), videos: [], files: [], props: {} }]));
C.listings[cids.moved].images = pics(4);
const svc3 = await startService({ port: 8816, vars: { ...fake3.vars, DRAFT_FILES_URL: fake3.base + '/files/', VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over3 } });
try {
  section('a new first picture, against the stand-in for Etsy');
  const S3 = svc3.url, up = () => C.counts.upload || 0, see3 = (id) => call(S3, 'GET', '/etsy/edits/' + id), go3 = (id) => call(S3, 'POST', '/etsy/edits/' + id), names = (k) => C.listings[cids[k]].images.map((x) => x.name || x.fileName).join();
  await connectShop(S3);
  const v = await see3('c-ok');
  check('the page shows 3 pictures now, the new picture and the button, and sends nothing', v.status === 200 && /3 slika, sadašnja naslovna prva/.test(v.text) && /4 slika: nova naslovna prva/.test(v.text) && /<img src="[^"]+01-naslovna\.jpg"/.test(v.text) && /Upiši na Etsy/.test(v.text) && up() === 0, v.text.slice(-700));
  check('not approved: no button, nothing sent', !/Upiši na Etsy/.test((await see3('c-wait')).text) && (await go3('c-wait')).status === 409 && up() === 0);
  const a = await go3('c-ok'), I = C.listings[cids.ok].images;
  check('sent and confirmed: 4 pictures, the new one first, the old three behind it in order', a.status === 200 && /Upisano na Etsy i provereno/.test(a.text) && I.length === 4 && I[0].fileName === '01-naslovna.jpg' && I.slice(1).map((x) => x.name).join() === 'old-1.jpg,old-2.jpg,old-3.jpg', [a.text.slice(-300), names('ok')]);
  check('the file is the prepared one, at rank 1, with its alt text; title, tags, price untouched', Buffer.compare(I[0].bytes, PIC) === 0 && I[0].rank === '1' && I[0].overwrite === 'false' && /girls/.test(I[0].alt_text) && C.listings[cids.ok].title === fresh().title && C.listings[cids.ok].price === 9.9 && !(C.counts.listing_patch || 0), [I[0].rank, I[0].alt_text]);
  check('a second tap sends nothing more', (await go3('c-ok')).status === 200 && up() === 1 && C.listings[cids.ok].images.length === 4);
  const mv = await go3('c-moved');
  check('the listing has another number of pictures than the plan: nothing is sent', mv.status === 409 && /4 pictures/.test(mv.text) && up() === 1, mv.text.slice(-300));
  const wr = await go3('c-wrong');
  check('the file is not the prepared one: nothing is sent', wr.status === 409 && /Fajl slike/.test(wr.text) && up() === 1, wr.text.slice(-300));
  C.fail.upload = 1;
  const rf = await go3('c-refused');
  check('Etsy refuses the picture: the old pictures stay and the page says so', rf.status === 409 && /Etsy je odbio/.test(rf.text) && C.listings[cids.refused].images.length === 3, rf.text.slice(-300));
  C.fail.uploadLost = 1;
  const lo = await go3('c-lost');
  check('Etsy says yes but the picture is not there: not confirmed, and the next tap sends it', lo.status === 409 && /nije potvrdio/.test(lo.text) && (await go3('c-lost')).status === 200 && C.listings[cids.lost].images[0].fileName === '01-naslovna.jpg' && C.listings[cids.lost].images.length === 4, lo.text.slice(-300));
  C.fail.uploadNoAnswer = 1;
  const si = await go3('c-silent');
  check('no answer from Etsy, but the picture is there: confirmed by reading, and never sent twice', si.status === 200 && /Upisano na Etsy i provereno/.test(si.text) && (await go3('c-silent')).status === 200 && C.listings[cids.silent].images.length === 4, si.text.slice(-300));
  C.coverSpoils = true;
  const sp = await go3('c-spoil'), upBefore = up();
  check('the new picture landed last, not first: "not as planned" and locked', sp.status === 409 && /nije kao u planu/.test(sp.text) && (await go3('c-spoil')).status === 409 && C.listings[cids.spoil].images.length === 4, sp.text.slice(-300));
  C.coverSpoils = false;
  // live, 30 Dec: Etsy showed the old order for a while and then the planned one. The held edit, looked at again, is done.
  const late = C.listings[cids.spoil].images; late.unshift(late.pop());
  const ok2 = await go3('c-spoil');
  check('...and when Etsy shows the planned order later, the held edit is confirmed without a second upload', ok2.status === 200 && /Upisano na Etsy i provereno/.test(ok2.text) && C.listings[cids.spoil].images.length === 4 && up() === upBefore, ok2.text.slice(-300));
  // ---- a picture already on the listing becomes the first one (what the spoiled upload above needs)
  section('a picture already on the listing becomes the first one');
  const mid = { fix: 100051, same: 100052, refused: 100053, ignored: 100054 };
  check('reading a listing now gives its pictures in order with their alt texts', (await call(S3, 'GET', '/api/listing/' + cids.spoil)).body.images.map((x) => x.alt).join('|') === 'A hand holds a phone at a girls\u2019 night|old|old|old', (await call(S3, 'GET', '/api/listing/' + cids.spoil)).body.images);
} finally { await svc3.stop(); await fake3.stop(); }

const fids = { fix: 100051, same: 100052, refused: 100053, ignored: 100054, wait: 100055 };
const ALT = 'A woman\u2019s hand holds a phone';
const mv = (k, more) => ({ listing: fids[k], name: 'First ' + k, approved: OK, change: { first: { alt: ALT, from: { images: 4 } } }, ...more });
const over4 = { products: { 'card-a': { name: 'Card A', listingIds: Object.values(fids) } }, activation: { maxAttemptsPerHour: 500, maxEtsyPerMinute: 1000 }, listingEdits: { 'f-fix': mv('fix'), 'f-same': mv('same'), 'f-refused': mv('refused'), 'f-ignored': mv('ignored'), 'f-wait': mv('wait', { approved: null }) }, listingEditLimits: { perHour: 1000, writesPerDay: 20 } };
const fake4 = await startFakeEtsy({ port: 8817 });
const D = fake4.state; D.drafts = true;
const four = (newAt) => { const a = [0, 1, 2].map((i) => ({ id: 7100 + i, name: 'old-' + (i + 1) + '.jpg', alt_text: 'old ' + (i + 1) })); a.splice(newAt, 0, { id: 7999, name: 'new.jpg', alt_text: ALT }); return a; };
D.listings = Object.fromEntries(Object.values(fids).map((id) => [id, { ...fresh(), images: four(3), videos: [], files: [], props: {} }]));
D.listings[fids.same].images = four(0);
const svc4 = await startService({ port: 8818, vars: { ...fake4.vars, VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over4 } });
try {
  const S4 = svc4.url, see4 = (id) => call(S4, 'GET', '/etsy/edits/' + id), go4 = (id) => call(S4, 'POST', '/etsy/edits/' + id), order = (k) => D.listings[fids[k]].images.map((x) => x.id).join();
  await connectShop(S4);
  const v = await see4('f-fix');
  check('the page says where the picture is now and what will happen, and sends nothing', v.status === 200 && /na mestu 4 od 4/.test(v.text) && /postaje prva/.test(v.text) && /Upiši na Etsy/.test(v.text) && !(D.counts.rerank || 0), v.text.slice(-500));
  check('not approved: nothing sent', (await go4('f-wait')).status === 409 && !(D.counts.rerank || 0));
  const a = await go4('f-fix');
  check('moved and confirmed: the new picture first, the old three behind it in order, nothing uploaded', a.status === 200 && /Upisano na Etsy i provereno/.test(a.text) && order('fix') === '7999,7100,7101,7102' && D.counts.rerank === 1, [a.text.slice(-300), order('fix')]);
  check('a second tap sends nothing more', (await go4('f-fix')).status === 200 && D.counts.rerank === 1);
  const sm = await go4('f-same');
  check('already first: nothing is sent', sm.status === 200 && /već stoji/.test(sm.text) && D.counts.rerank === 1, sm.text.slice(-200));
  D.fail.rerankRefused = true;
  const rf = await go4('f-refused');
  check('Etsy refuses the move: the order stays and the page says so', rf.status === 409 && /Etsy je odbio/.test(rf.text) && order('refused') === '7100,7101,7102,7999', rf.text.slice(-300));
  D.fail.rerankRefused = false; D.rerankIgnored = true;
  const ig = await go4('f-ignored');
  check('Etsy says yes but the order is the same: not confirmed, not locked', ig.status === 409 && /nije potvrdio/.test(ig.text) && order('ignored') === '7100,7101,7102,7999', ig.text.slice(-300));
  D.rerankIgnored = false;
  check('...and the next tap moves it', (await go4('f-ignored')).status === 200 && order('ignored') === '7999,7100,7101,7102');
} finally { await svc4.stop(); await fake4.stop(); }

// ---- one picture that is not the first is replaced in its place, on a stand-in of its own
const sids = { ok: 100061, count: 100062, alt: 100063, wrong: 100064, late: 100065, held: 100066, twice: 100067, kept: 100068, wait: 100069, refused: 100070, silent: 100071, lost: 100072, first: 100073 };
const OLD6 = 'Couple\u2019s photo, "old" picture 3', im = (k, more, top) => ({ listing: sids[k], name: 'Picture ' + k, approved: OK, change: { image: { rank: 3, commit: CM, path: '_wip/x/06-night.jpg', sha256: SHA, alt: 'The new picture\u2019s words', from: { images: 4, alt: OLD6 }, ...more } }, ...top });
const imageEdits = Object.fromEntries(Object.keys(sids).map((k) => ['i-' + k, im(k)]));
imageEdits['i-wrong'] = im('wrong', { sha256: 'd'.repeat(64) }); imageEdits['i-wait'] = im('wait', {}, { approved: null }); imageEdits['i-first'] = im('first', { rank: 1 });
const over5 = { products: { 'card-a': { name: 'Card A', listingIds: Object.values(sids) } }, activation: { maxAttemptsPerHour: 500, maxEtsyPerMinute: 1000 }, listingEdits: imageEdits, listingEditLimits: { perHour: 1000, writesPerDay: 20 } };
const fake5 = await startFakeEtsy({ port: 8819 });
const I5 = fake5.state; I5.drafts = true; I5.repo = { [CM + '/_wip/x/06-night.jpg']: PIC };
const set4 = () => [1, 2, 3, 4].map((i) => ({ id: 7200 + i, name: 'old-' + i + '.jpg', alt_text: i === 3 ? OLD6.replace(/"/g, '&quot;') : 'old ' + i }));
I5.listings = Object.fromEntries(Object.values(sids).map((id) => [id, { ...fresh(), images: set4(), videos: [], files: [], props: {} }]));
I5.listings[sids.count].images = set4().slice(0, 3); I5.listings[sids.alt].images[2].alt_text = 'somebody changed it';
const svc5 = await startService({ port: 8820, vars: { ...fake5.vars, DRAFT_FILES_URL: fake5.base + '/files/', VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over5 } });
try {
  section('one picture is replaced in its place, against the stand-in for Etsy');
  const S5 = svc5.url, up = () => I5.counts.upload || 0, see5 = (id) => call(S5, 'GET', '/etsy/edits/' + id), go5 = (id) => call(S5, 'POST', '/etsy/edits/' + id), pic = (k) => I5.listings[sids[k]].images, order = (k) => pic(k).map((x) => x.id).join(), OLD = '7201,7202,7203,7204';
  await connectShop(S5);
  const v = await see5('i-ok');
  check('the page shows the place, the old and the new picture and the button, and sends nothing', v.status === 200 && /Slika na mestu 3 od 4/.test(v.text) && /test\/7203\.jpg"/.test(v.text) && /06-night\.jpg"/.test(v.text) && /Upiši na Etsy/.test(v.text) && up() === 0, v.text.slice(-900));
  check('not approved: no button, nothing sent', !/Upiši na Etsy/.test((await see5('i-wait')).text) && (await go5('i-wait')).status === 409 && up() === 0);
  const f1 = await go5('i-first');
  check('the first place: refused, nothing sent', f1.status === 409 && /nije ispravno pripremljena/.test(f1.text) && up() === 0, f1.text.slice(-300));
  const a = await go5('i-ok'), P = pic('ok');
  check('sent and confirmed: 4 pictures, a new one at place 3, the other three the same and in order', a.status === 200 && /Upisano na Etsy i provereno/.test(a.text) && P.length === 4 && P[2].fileName === '06-night.jpg' && [P[0], P[1], P[3]].map((x) => x.id).join() === '7201,7202,7204', [a.text.slice(-300), order('ok')]);
  check('the file is the prepared one, rank 3, overwrite, its alt text; title, tags and price untouched', Buffer.compare(P[2].bytes, PIC) === 0 && P[2].rank === '3' && P[2].overwrite === 'true' && P[2].alt_text === 'The new picture\u2019s words' && I5.listings[sids.ok].title === fresh().title && I5.listings[sids.ok].tags.join() === TAGS.join() && I5.listings[sids.ok].price === 9.9 && !(I5.counts.listing_patch || 0), [P[2].rank, P[2].alt_text]);
  check('a second tap sends nothing more, and the page still names the old picture', up() === 1 && (await go5('i-ok')).status === 200 && up() === 1 && /slika 7203/.test((await see5('i-ok')).text));
  const c1 = await go5('i-count'), c2 = await go5('i-alt'), c3 = await go5('i-wrong');
  check('another number of pictures: nothing is sent', c1.status === 409 && /3 pictures/.test(c1.text) && pic('count').length === 3, c1.text.slice(-300));
  check('another alt text at that place: nothing is sent', c2.status === 409 && /another alt text/.test(c2.text) && order('alt') === OLD, c2.text.slice(-300));
  check('the file is not the prepared one (sha256): nothing is sent', c3.status === 409 && /Fajl slike/.test(c3.text) && order('wrong') === OLD, c3.text.slice(-300));
  check('...and none of these three sent anything to Etsy', up() === 1);
  const both = await Promise.all([go5('i-twice'), go5('i-twice')]);
  check('two taps at the same moment: one upload', up() === 2 && both.some((x) => x.status === 200) && pic('twice').length === 4, both.map((x) => x.status));
  I5.fail.upload = 1;
  const rf = await go5('i-refused');
  check('Etsy refuses: the old pictures stay, the page says so, and the next tap may try', rf.status === 409 && /Etsy je odbio/.test(rf.text) && order('refused') === OLD && (await go5('i-refused')).status === 200, rf.text.slice(-300));
  I5.fail.uploadNoAnswer = 1;
  const u0 = up(), si = await go5('i-silent');
  check('no answer from Etsy, but the picture is there: confirmed by reading, sent once', si.status === 200 && /provereno/.test(si.text) && up() === u0 + 1 && pic('silent').length === 4, si.text.slice(-300));
  I5.lateReads = 3;
  const u1 = up(), la = await go5('i-late');
  check('Etsy shows the new picture with a delay: the longer check waits for it, sent once', la.status === 200 && /provereno/.test(la.text) && up() === u1 + 1, la.text.slice(-300));
  I5.lateReads = 7;
  const u2 = up(), he = await go5('i-held'), he2 = await go5('i-held');
  I5.lateReads = 0;
  check('a longer delay: not confirmed, the next tap does not send it again', he.status === 409 && /nije potvrdio/.test(he.text) && he2.status === 409 && /nije potvrdio/.test(he2.text) && up() === u2 + 1, [he.text.slice(-300), he2.text.slice(-300)]);
  const he3 = await go5('i-held');
  check('...and when Etsy shows it, the next tap confirms it, still one upload', he3.status === 200 && /provereno/.test(he3.text) && up() === u2 + 1 && pic('held').length === 4, he3.text.slice(-300));
  I5.fail.uploadLost = 1;
  const u3 = up(), lo = await go5('i-lost'), lo2 = await go5('i-lost');
  check('Etsy says yes but the picture never comes: not confirmed, the old one stays, not sent again at once', lo.status === 409 && lo2.status === 409 && /look again/.test(lo2.text) && up() === u3 + 1 && order('lost') === OLD, lo2.text.slice(-300));
  I5.overwriteIgnored = true;
  const u4 = up(), ke = await go5('i-kept'), ke2 = await go5('i-kept');
  check('Etsy keeps the old picture too (5 pictures): "not as planned", locked, nothing is deleted or sent again', ke.status === 409 && /nije kao u planu/.test(ke.text) && ke2.status === 409 && up() === u4 + 1 && pic('kept').length === 5 && pic('kept').some((x) => x.id === 7203), ke.text.slice(-300));
  I5.overwriteIgnored = false;
  pic('kept').splice(3, 1);   // somebody removes the old picture by hand on Etsy
  check('...and once the listing is as planned, the held edit is confirmed without an upload', (await go5('i-kept')).status === 200 && up() === u4 + 1);
} finally { await svc5.stop(); await fake5.stop(); }

const mock = await startService({ port: 8812, vars: { VERIFIER: 'mock', CONFIG_OVERRIDES: over } });
try {
  section('preview (mock)');
  const m = await call(mock.url, 'POST', '/etsy/edits/e-tag');
  check('a preview never writes to Etsy', m.status === 409 && /probna verzija/.test(m.text));
} finally { await mock.stop(); }
process.exit(summary() ? 0 : 1);
