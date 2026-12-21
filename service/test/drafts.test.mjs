// New listings as drafts (src/drafts.js) against the local stand-in for the Etsy API.   node service/test/drafts.test.mjs
import { createHash, randomBytes } from 'node:crypto';
import { startService, startFakeEtsy, connectShop, call, check, section, summary } from './helpers.mjs';
import { draftMistakes } from '../src/listing-rules.js';

const commit = 'a'.repeat(40), repo = {};
const file = (path, more, size = 300000) => { const b = randomBytes(size); repo[commit + '/' + path] = b; return { path, bytes: b.length, sha256: createHash('sha256').update(b).digest('hex'), ...more }; };
const make = (title, more) => ({
  name: title, like: 100001, price: 9.9, title, commit, description: "Year's best & more.\n\nMade with the help of AI image tools.",
  tags: Array.from({ length: 13 }, (_, i) => "galentine's " + i),
  images: [1, 2, 3].map((n) => file(`_wip/${title.length}/${n}.jpg`, { alt: "Picture " + n + ": it's a card" })), video: file(`_wip/${title.length}/v.mp4`, {}, 3400000),
  files: [file(`_wip/${title.length}/01.pdf`, { name: '01_START-HERE.pdf' }), file(`_wip/${title.length}/05.mp4`, { name: '05_Animated-Preview.mp4' })],
  attributes: { Holiday: "Valentine's Day", Room: null }, ...more,
});
const A = make("Galentine's Invitation, Brunch & RSVP"), B = make('No answer when created'), C = make('Same title as another draft'), D = make('Changed file on the way'), E = make('Published in the meantime!'), G = make('Refused by Etsy, longer title');
D.images[1].sha256 = 'b'.repeat(64);

section('rules (no network)');
check('a good draft has no mistakes', draftMistakes(A).length === 0, draftMistakes(A));
check('no word about AI in the description: refused', draftMistakes({ ...A, description: 'Nice.' }).some((m) => /AI/.test(m)));
check('12 tags, a doubled tag, no alt text, 6 files, a path with "..": refused', [{ tags: A.tags.slice(1) }, { tags: [...A.tags.slice(1), A.tags[1]] }, { images: [{ ...A.images[0], alt: '' }] }, { files: Array(6).fill(A.files[0]) }, { video: { ...A.video, path: '../x.mp4' } }].every((x) => draftMistakes({ ...A, ...x }).length > 0));

const fake = await startFakeEtsy({ port: 8830 });
const F = fake.state;
F.drafts = true; F.repo = repo;
F.listings = {
  100001: { state: 'active', title: 'Model', description: 'x', tags: ['a'], price: { amount: 990, divisor: 100 }, taxonomy_id: 77, who_made: 'i_did', when_made: '2020_2026', is_supply: false, shop_section_id: 55, should_auto_renew: false, props: { 46: { property_name: 'Holiday', value_ids: [2], values: ['Christmas'] }, 47: { property_name: 'Room', value_ids: [9], values: ['Kitchen'] }, 48: { property_name: 'Orientation', value_ids: [7], values: ['Vertical'] } } },
  100002: { state: 'draft', title: C.title, description: '', tags: [], images: [], videos: [], files: [] },
};
const over = { listingDrafts: { 'd-a': A, 'd-b': B, 'd-c': C, 'd-d': D, 'd-e': E, 'd-g': G }, activation: { maxEtsyPerMinute: 2 } };
const svc = await startService({ port: 8831, vars: { ...fake.vars, DRAFT_FILES_URL: fake.base + '/files/', VERIFIER: 'etsy', STAGE: 'test-live', CONFIG_OVERRIDES: over } });
const S = svc.url, n = (k) => F.counts[k] || 0, step = (id) => call(S, 'POST', '/etsy/drafts/' + id);
const byTitle = (t) => Object.entries(F.listings).filter(([, l]) => l.title === t && l.images);
/** The per-minute allowance is real; the test waits for the next minute when it is used up, like the page does. */
async function run(id, max = 40) {
  let r;
  for (let i = 0; i < max; i++) {
    r = await step(id);
    if (/Kratka pauza/.test(r.text)) { await new Promise((x) => setTimeout(x, 61000 - (Date.now() % 60000))); continue; }
    if (!/Nastavlja se samo/.test(r.text)) return r;
  }
  return r;
}
try {
  section('against the stand-in for Etsy');
  await connectShop(S);
  const v = await call(S, 'GET', '/etsy/drafts/d-a');
  check('the page only shows the plan', v.status === 200 && /Napravi nacrt na Etsy-ju/.test(v.text) && n('create') === 0);
  const a = await run('d-a');
  const [id, L] = byTitle(A.title)[0] || [];
  check('the draft is ready; the page names the two things left for the owner', a.status === 200 && /Nacrt je gotov i proveren/.test(a.text) && /With an AI generator/.test(a.text) && a.text.includes(id), a.text.slice(-900));
  check('it is a DRAFT, never published', L.state === 'draft' && n('listing_patch') === 0);
  check('text, price, tags, category, section and settings arrive', L.description === A.description && L.tags.join() === A.tags.join() && L.price.amount === 990 && F.lastCreate.type === 'download' && F.lastCreate.taxonomy_id === '77' && F.lastCreate.shop_section_id === '55' && F.lastCreate.who_made === 'i_did' && F.lastCreate.should_auto_renew === 'false', F.lastCreate);
  check('3 pictures in order, with alt texts, byte for byte', L.images.length === 3 && L.images.every((x, i) => Number(x.rank) === i + 1 && x.alt_text === A.images[i].alt && x.bytes.equals(repo[commit + '/' + A.images[i].path])));
  check('video and the buyer files with their names, byte for byte', L.videos.length === 1 && L.videos[0].bytes.equals(repo[commit + '/' + A.video.path]) && L.files.map((x) => x.name).join() === '01_START-HERE.pdf,05_Animated-Preview.mp4' && L.files.every((x, i) => x.bytes.equals(repo[commit + '/' + A.files[i].path])));
  check('attributes: one kept, one changed, one dropped', L.props[48].values[0] === 'Vertical' && L.props[46].value_ids[0] === 1 && L.props[47] === undefined, L.props);
  const c0 = n('create'), u0 = n('upload');
  check('finished: more taps do nothing', /gotov/.test((await step('d-a')).text) && n('create') === c0 && n('upload') === u0);

  F.fail.createNoAnswer = true;
  const b1 = await step('d-b');
  F.fail.createNoAnswer = false;
  F.fail.uploadNoAnswer = 1; // the first picture arrives, its answer does not
  let b = await run('d-b');
  if (!/gotov/.test(b.text)) b = await run('d-b');
  check('no answer from Etsy twice: still ONE draft with 3 pictures and 2 files', b1.status === 409 && /gotov/.test(b.text) && byTitle(B.title).length === 1 && byTitle(B.title)[0][1].images.length === 3 && byTitle(B.title)[0][1].files.length === 2, [byTitle(B.title).length, b.text.slice(-300)]);

  const c = await run('d-c');
  check('a draft of the same name made by somebody else: stop, nothing touched', c.status === 409 && /isti[m]? naslovom/.test(c.text) && F.listings[100002].images.length === 0);
  const d = await run('d-d');
  check('a file that is not the prepared one never reaches Etsy', d.status === 409 && /nije isti/.test(d.text) && byTitle(D.title)[0][1].images.length === 1);
  await step('d-e'); byTitle(E.title)[0][1].state = 'active';
  const e = await run('d-e');
  check('published in the meantime: nothing more is written', e.status === 409 && byTitle(E.title)[0][1].images.length === 0);
  F.fail.create = true;
  const g = await step('d-g');
  F.fail.create = false;
  check('Etsy refuses the text: the page shows its reason, no draft', g.status === 409 && /title is not valid/.test(g.text) && byTitle(G.title).length === 0);
  F.receipts['3000000001'] = { listings: [100001] };
  check("a buyer's order check is not slowed down by drafts", (await call(S, 'POST', '/api/activate', { order: '3000000001', product: 'birthday-40-1' })).status !== 503);
} finally { await svc.stop(); await fake.stop(); }
const mock = await startService({ port: 8832, vars: { VERIFIER: 'mock', CONFIG_OVERRIDES: over } });
try { check('a preview never calls Etsy', /probna verzija/.test((await call(mock.url, 'POST', '/etsy/drafts/d-a')).text)); } finally { await mock.stop(); }
process.exit(summary() ? 0 : 1);
