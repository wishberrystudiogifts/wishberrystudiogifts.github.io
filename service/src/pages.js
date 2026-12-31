// The few HTML pages the service itself shows (the owner sees them while connecting the shop).
import { settings } from './settings.js';

export const ETSY_NOTICE = "The term 'Etsy' is a trademark of Etsy, Inc. This application uses the Etsy API but is not endorsed or certified by Etsy, Inc.";

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function page(title, bodyHtml) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>${esc(title)}</title>
<style>
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#FBF7EE;color:#2A2620;font:18px/1.55 'Segoe UI',Roboto,Helvetica,Arial,sans-serif}
main{max-width:34em;margin:0 auto;padding:36px 20px 48px}
h1{font:600 28px/1.2 Georgia,'Times New Roman',serif;color:#1F3326;margin:0 0 14px}
p{margin:0 0 14px}
.ok{color:#2E6B3A;font-weight:700}
.bad{color:#9B1C1C;font-weight:700}
code{background:#F1ECE0;padding:2px 6px;border-radius:6px;font-size:16px;word-break:break-all}
.note{font-size:16px;color:#6B6157;border-top:2px solid #EADFCB;margin-top:26px;padding-top:14px}
a{color:#1F3326}
h2{font-size:18px;margin:22px 0 6px}
del{color:#9B1C1C}
ins{color:#2E6B3A;text-decoration:none;font-weight:600}
button{font:600 18px/1 inherit;font-family:inherit;padding:14px 22px;border:0;border-radius:8px;background:#1F3326;color:#fff;cursor:pointer}
</style>
</head>
<body><main>
${bodyHtml}
<p class="note">${esc(ETSY_NOTICE)}</p>
</main></body></html>`;
}

export function html(status, title, bodyHtml) {
  return new Response(page(title, bodyHtml), {
    status,
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer' },
  });
}

export function homePage(env) {
  const cfg = settings(env);
  return html(200, 'Wishberry product link service', `
<h1>Wishberry Studio Gifts</h1>
<p>This address is a small helper for our shop. It checks an Etsy order number and opens the buyer&rsquo;s personal page for the card or invitation they bought.</p>
<p>There is nothing to see here. If you bought one of our cards, open the link in your <b>01 START HERE</b> file.</p>
<p><a href="${esc(cfg.shopUrl)}">Visit our shop on Etsy</a></p>`);
}

export function connectError(code, extra) {
  const msgs = {
    no_api_key: ['Ključevi nisu podešeni', 'Servis nema tajne <code>ETSY_KEYSTRING</code> i <code>ETSY_SHARED_SECRET</code>. Upisuju se u Cloudflare → Worker product-link → Settings → Variables and Secrets.'],
    already_connected: ['Radnja je već povezana', 'Servis je već povezan sa radnjom' + (extra ? ' <b>' + esc(extra) + '</b>' : '') + '. Ništa više ne treba. (Ponovno povezivanje: uputstvo je u <code>service/README.md</code>, odeljak „Etsy — ponovno povezivanje“.)'],
    denied: ['Povezivanje nije odobreno', 'Na Etsy stranici nije kliknuto „Allow“ (Etsy je vratio: <code>' + esc(extra) + '</code>). Otvori ponovo <code>/etsy/connect</code> kad budeš spreman.'],
    bad_request: ['Neispravan zahtev', 'Ova adresa se otvara samo povratkom sa Etsy-ja. Kreni od <code>/etsy/connect</code>.'],
    state: ['Zahtev je istekao', 'Od otvaranja <code>/etsy/connect</code> prošlo je više od 15 minuta ili je ova stranica već jednom iskorišćena. Otvori <code>/etsy/connect</code> ponovo.'],
    token_network: ['Etsy trenutno ne odgovara', 'Zamena koda za pristup nije uspela (mreža). Pokušaj ponovo za nekoliko minuta — otvori <code>/etsy/connect</code>.'],
    token: ['Etsy je odbio povezivanje', 'Etsy nije izdao pristup (HTTP ' + esc(extra) + '). Najčešći uzrok: callback adresa u Etsy aplikaciji nije ista kao ova adresa servisa + <code>/etsy/callback</code>, ili ključevi u Cloudflare-u nisu tačni.'],
    shop_unknown: ['Radnja nije prepoznata', 'Etsy nije vratio broj radnje za ovaj nalog.'],
    shop_network: ['Etsy trenutno ne odgovara', 'Provera radnje nije uspela (mreža). Pokušaj ponovo — otvori <code>/etsy/connect</code>.'],
    shop_lookup: ['Provera radnje nije uspela', 'Etsy nije vratio podatke o radnji (HTTP ' + esc(extra) + '). Ništa nije sačuvano. Javi Claude-u ovu poruku.'],
    scopes_lost: ['Dozvola nije potpuna', 'U novoj dozvoli fali: <code>' + esc(extra) + '</code>. Stara veza je ostala i servis radi kao do sada. Otvori ponovo <code>/etsy/connect</code> i klikni „Allow“.'],
    wrong_shop: ['Ovo nije naša radnja', 'Nalog koji je kliknuo „Allow“ nije vlasnik radnje iz podešavanja servisa. Ništa nije sačuvano.'],
  };
  const m = msgs[code] || ['Greška', 'Nepoznata greška: <code>' + esc(code) + '</code>'];
  const status = code === 'already_connected' ? 200 : 400;
  return html(status, m[0], `<h1>${m[0]}</h1><p class="${code === 'already_connected' ? 'ok' : 'bad'}">${m[1]}</p>`);
}

export function connectDone(shop, missing) {
  const less = missing && missing.length
    ? `
<p class="bad">Etsy nije dao sve dozvole. Fali: <code>${esc(missing.join(' '))}</code>. Provera porudžbina radi. Otvori ponovo <code>/etsy/connect</code> i klikni „Allow“.</p>`
    : '';
  return html(200, 'Povezano', `
<h1>Povezano &#10003;</h1>
<p class="ok">Servis je povezan sa radnjom <b>${esc(shop)}</b>.</p>${less}
<p>Servis broj porudžbine proverava kod Etsy-ja (jedan zahtev po kupcu). Ništa se ne objavljuje i ne menja u radnji samo od sebe. Ovu stranicu možeš da zatvoriš.</p>`);
}

// ---------------------------------------------------------------- changes of our listings (src/listings.js)

const EDIT_MSG = {
  no_edit: 'Ova izmena ne postoji.',
  not_approved: 'Izmena još nije odobrena. Ništa nije upisano na Etsy.',
  bad_edit: 'Izmena nije ispravno pripremljena. Ništa nije upisano.',
  mock: 'Ovo je probna verzija servisa. Ona nikad ne zove Etsy.',
  no_permission: 'Etsy dozvola za upis listinga fali. Otvori <code>/etsy/connect</code>.',
  running: 'Izmena se upravo upisuje. Osveži stranicu za minut.',
  slow_down: 'Previše zahteva u ovom satu. Pokušaj kasnije.',
  day_limit: 'Dnevna granica izmena je dostignuta. Ništa nije upisano.',
  changed_meanwhile: 'Listing na Etsy-ju nije isti kao kad je izmena pripremljena. Ništa nije upisano.',
  not_active: 'Listing nije aktivan na Etsy-ju. Ništa nije upisano.',
  not_ours: 'Taj listing nije na spisku naše radnje.',
  no_listing: 'Etsy ne nalazi taj listing.',
  etsy_refused: 'Etsy je odbio izmenu. Ništa nije promenjeno.',
  not_confirmed: 'Etsy nije potvrdio upis. Proveriti listing pre novog pokušaja.',
  bad_file: 'Fajl slike nije onaj koji je pripremljen. Ništa nije poslato.',
  not_as_planned: 'Posle upisa listing nije kao u planu. Proveriti listing odmah.',
};
const STATE = { done: 'upisano na Etsy', running: 'upisuje se', failed: 'nije uspelo' };

function editDiff(a, b) {
  const row = (h, x, y) => `<h2>${h}</h2><p><b>Staro:</b> <del>${esc(x)}</del></p><p><b>Novo:</b> <ins>${esc(y)}</ins></p>`;
  let out = '';
  if (b.rank) {   // one picture replaced in its place
    const p = b.oldPicture || a, img = (u) => u ? `<p><img src="${esc(u)}" alt="" style="max-width:100%;border-radius:8px"></p>` : '';
    return row('Slika na mestu ' + b.rank + ' od ' + b.images, 'slika ' + (p.id || ''), b.id ? 'slika ' + b.id : 'nova slika na istom mestu; ostale ostaju iste i istim redom') + (b.picture ? '<p><b>Sada na listingu:</b></p>' + img(p.url) + '<p><b>Nova:</b></p>' + img(b.picture) : '');
  }
  if (b.images !== undefined && a.images !== undefined && a.title === undefined) return row('Slike', a.images + ' slika', b.images + ' slika, nova naslovna je prva');
  if (a.place !== undefined && b.place === 1) return row('Prva slika', 'slika je sada na mestu ' + a.place + ' od ' + a.images, 'ta slika postaje prva; ostale ostaju istim redom');
  if (b.cover) return row('Naslovna slika', a.images + ' slika, sadašnja naslovna prva', (a.images + 1) + ' slika: nova naslovna prva, sadašnja postaje druga') + `<p><img src="${esc(b.cover)}" alt="" style="max-width:100%;border-radius:8px"></p>`;
  if (a.price !== undefined && b.price !== undefined && a.price !== b.price) out += row('Cena (USD)', Number(a.price).toFixed(2), Number(b.price).toFixed(2));
  if (a.title === undefined || b.title === undefined) return out; // a price change keeps only the price
  if (a.title !== b.title) out += row('Naslov', a.title, b.title);
  const gone = a.tags.filter((t) => !b.tags.includes(t)), add = b.tags.filter((t) => !a.tags.includes(t));
  if (gone.length || add.length) out += row('Tagovi', gone.join(', '), add.join(', ')) + `<p>Svi tagovi posle izmene (${b.tags.length}): ${esc(b.tags.join(', '))}</p>`;
  if (a.description !== b.description) {
    const x = a.description.split('\n'), y = b.description.split('\n');
    out += row('Opis (samo redovi koji se menjaju)', x.filter((l) => !y.includes(l)).join(' / '), y.filter((l) => !x.includes(l)).join(' / '));
  }
  return out;
}

export function editsPage(list) {
  return html(200, 'Izmene listinga', '<h1>Izmene listinga</h1>' + (list.length
    ? '<ul>' + list.map((e) => `<li><a href="/etsy/edits/${esc(e.id)}">${esc(e.name)}</a> (${esc(STATE[e.state] || (e.approved ? 'odobreno, nije upisano' : 'čeka odobrenje'))})</li>`).join('') + '</ul>'
    : '<p>Nema pripremljenih izmena.</p>'));
}

export function editPage(r, tried) {
  if (r.error === 'no_edit') return html(404, 'Izmena listinga', `<h1>Izmena listinga</h1><p class="bad">${EDIT_MSG.no_edit}</p>`);
  let body = `<h1>${esc(r.edit.name || 'Izmena listinga')}</h1><p>Listing ${esc(r.edit.listing)}</p>`;
  if (r.edit.why) body += `<p>${esc(r.edit.why)}</p>`;
  if (r.state === 'done') {
    body += `<p class="ok">${r.note === 'already' ? 'Na listingu već stoji ovo.' : 'Upisano na Etsy i provereno.'}</p>`;
    if (r.before && r.written) body += editDiff(r.before, r.written);
  } else if (r.error) {
    body += `<p class="bad">${EDIT_MSG[r.error] || 'Etsy trenutno ne odgovara kako treba (<code>' + esc(r.error) + '</code>).'}</p>` + (r.detail ? `<p><code>${esc(r.detail)}</code></p>` : '');
  } else if (r.plan.problem) body += `<p class="bad">${EDIT_MSG.changed_meanwhile}</p><p><code>${esc(r.plan.problem)}</code></p>`;
  else if (r.plan.already) body += '<p class="ok">Na listingu već stoji ovo.</p>';
  else {
    if (r.state === 'failed') body += `<p class="bad">Prethodni pokušaj nije uspeo: <code>${esc(r.note)}</code></p>`;
    body += editDiff(r.now, r.plan.after);
    body += r.edit.approved
      ? `<p>Odobreno: ${esc(r.edit.approved)}</p><form method="post"><button type="submit">Upiši na Etsy</button></form>`
      : '<p class="bad">Čeka odobrenje. Ništa nije upisano na Etsy.</p>';
  }
  return html(tried && r.error ? 409 : 200, 'Izmena listinga', body + '<p><a href="/etsy/edits">Sve izmene</a></p>');
}

// ---------------------------------------------------------------- new listings as drafts (src/drafts.js)

const DRAFT_MSG = {
  no_edit: 'Ovaj nacrt ne postoji.', mock: EDIT_MSG.mock, no_permission: EDIT_MSG.no_permission, bad_draft: 'Nacrt nije ispravno pripremljen.',
  running: 'Korak je u toku. Sačekaj malo.', busy: 'Kratka pauza zbog broja zahteva. Nastavlja se za minut.', etsy_down: 'Etsy trenutno ne odgovara.',
  same_title: 'Na Etsy-ju već postoji nacrt sa istim naslovom. Ništa nije napravljeno.', bad_file: 'Fajl nije isti kao onaj koji je pripremljen. Nije poslat na Etsy.',
  not_draft: 'Listing više nije nacrt. Ništa više se ne upisuje.', not_as_planned: 'Nacrt na Etsy-ju nije kao u planu.', day_limit: 'Dnevna granica novih nacrta je dostignuta.',
};

// Etsy categories we use, by name (the number is what Etsy answers)
const CATEGORY = { 1294: 'Invitation Templates', 2818: 'Website Templates' };
const category = (n) => esc(n) + (CATEGORY[n] ? ' (' + CATEGORY[n] + ')' : '');

export function draftsPage(list) {
  return html(200, 'Novi listinzi', '<h1>Novi listinzi</h1>' + (list.length
    ? '<ul>' + list.map((d) => `<li><a href="/etsy/drafts/${esc(d.id)}">${esc(d.name)}</a> (${d.done ? 'nacrt je gotov' : d.listing ? 'u izradi' : 'nije započet'})</li>`).join('') + '</ul>'
    : '<p>Nema pripremljenih listinga.</p>'));
}

export function draftPage(r) {
  if (r.error === 'no_edit') return html(404, 'Nov listing', `<h1>Nov listing</h1><p class="bad">${DRAFT_MSG.no_edit}</p>`);
  let body = `<h1>${esc(r.draft.name || 'Nov listing')}</h1><p>${esc(r.draft.title)}</p><p>Cena: ${esc(Number(r.draft.price).toFixed(2))} USD. Tagovi: ${esc(r.draft.tags.join(', '))}</p>`;
  if (r.draft.taxonomy_id) body += `<p>Kategorija u planu: ${category(r.draft.taxonomy_id)}</p>`;
  if (r.done) {
    body += `<p class="ok">Nacrt je gotov i proveren na Etsy-ju. Broj listinga: ${esc(r.listing)}.</p>${r.category ? `
<p>Kategorija na Etsy-ju: ${category(r.category)}</p>` : ''}
<p>Ostaje samo ovo, jer Etsy to ne dozvoljava programu:</p>
<ol><li>Otvori <a href="https://www.etsy.com/your/shops/me/tools/listings">Etsy, Listings</a>, zatim Drafts, i otvori ovaj nacrt.</li>
<li>Kod pitanja kako je sadržaj napravljen izaberi <b>With an AI generator</b>.</li><li>Pregledaj i klikni <b>Publish</b> (Etsy naplaćuje 0,20 USD).</li></ol>`;
    if (r.note) body += `<p class="bad">Proveri ručno: ${esc(r.note)}</p>`;
  } else {
    body += `<p>Urađeno: ${r.at} od ${r.of}. ${r.next ? 'Sledeće: ' + esc(r.next) + '.' : ''}</p>`;
    if (r.error) body += `<p class="bad">${DRAFT_MSG[r.error] || 'Etsy nije prihvatio ovaj korak (<code>' + esc(r.error) + '</code>).'}</p>` + (r.detail ? `<p><code>${esc(r.detail)}</code></p>` : '');
    const auto = r.moved || r.error === 'busy';
    if (!['bad_draft', 'mock', 'not_draft', 'same_title'].includes(r.error)) body += `<form method="post" id="go"><button type="submit">${r.listing ? 'Nastavi' : 'Napravi nacrt na Etsy-ju'}</button></form>`
      + (auto ? `<p>Nastavlja se samo. Ne zatvaraj stranicu.</p><script>setTimeout(function(){document.getElementById('go').submit()},${r.error === 'busy' ? 30000 : 400})</script>` : '');
  }
  return html(r.error && r.error !== 'busy' ? 409 : 200, 'Nov listing', body + '<p><a href="/etsy/drafts">Svi novi listinzi</a></p>');
}
