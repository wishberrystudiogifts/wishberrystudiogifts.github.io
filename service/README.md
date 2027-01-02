# Product link — servis i sajt (novi standard od 26. nov 2026)

Stanje ovog uputstva: 24. nov 2026. Sve ovde je ispitano **lokalno** (servis u `wrangler dev`, sajt na lokalnom serveru
koji se ponaša kao GitHub Pages, pravi pregledač). **Nije ispitano uživo**: Cloudflare (produkcija i preview) i pravi Etsy
API. Šta tačno nije ispitano piše u odeljku 13.

Reči koje se koriste svuda:

- **product link** — link koji dobija KUPAC: `https://wishberrystudiogifts.github.io/<heš>` (22 znaka). Njegova lična stranica za pravljenje.
- **invitation link** — link koji kupac ŠALJE gostima: `https://wishberrystudiogifts.github.io/product/<folder>/#m=<podaci>&s=<potpis>`.
- **ulazna adresa** — jedna stalna adresa proizvoda koja piše u START HERE PDF-u: `…/product/<folder>/personalize-<4 znaka>.html`.

---

## 1. Kako radi (režim „hash“)

1. Kupac iz START HERE PDF-a otvara **ulaznu adresu**. Vidi jedno polje: „Etsy order number“ i jedno dugme.
2. Stranica šalje broj servisu (`POST /api/activate`). Servis pita Etsy da li je to plaćena porudžbina naše radnje sa tim
   proizvodom (jedan zahtev, odgovor se pamti) i vraća **heš** — isti broj porudžbine uvek daje isti heš.
3. Pregledač prelazi na `/<heš>`. Takav fajl ne postoji, pa GitHub Pages prikazuje `404.html` — naš **usmerivač**. On pita
   servis (`POST /api/open/<heš>`): servis u jednoj naredbi proveri rok i brojač i upiše otvaranje.
4. Ako je sve u redu, usmerivač u istu adresu učita stranicu za pravljenje. Na vrhu piše:
   „Your personal link works until <vreme> · opened X of 300“.
5. Kad kupac napravi pozivnicu/čestitku, stranica traži od servisa **potpis** (`POST /api/sign`). Servisu ide samo otisak
   podataka (SHA-256), nikad tekst. Potpis se dobija samo dok product link važi.
6. Gost otvara invitation link. Stranica primaoca proverava potpis **javnim ključem koji je u samom sajtu**
   (`shared/keys.js`) — bez servisa. Zato pozivnice poslate pre isteka rade i posle isteka, i kad servis ne radi.

Ograničenja (Nikolina pravila, 23. nov): **24 sata od PRVOG otvaranja** i **najviše 300 otvaranja**. Posle toga
`/<heš>` prikazuje „This link has expired“. Ista porudžbina nikad ne dobija nov rok.

## 2. Dva režima — ista stranica, jedna linija

| | `mode: 'hash'` (novi standard) | `mode: 'direct'` (rezerva = stari tok) |
|---|---|---|
| Ulazna adresa | traži broj porudžbine | odmah otvara stranicu za pravljenje |
| Rok i brojač | 30 dana od prvog otvaranja, 300 otvaranja, najviše 100 linkova (Nikola, 24. nov u 23:03) | nema |
| Invitation link | potpisan (`&s=…`), stranica primaoca proverava | bez potpisa, sve se prikazuje |
| Servis | potreban kupcu (ne gostu) | **ne zove se nijednom** |

**Koja linija menja režim:** u `shared/config.js`, kod proizvoda, linija `mode: 'hash',   // <-- THE SWITCH`.
Ništa drugo se ne menja — ni fajlovi, ni ulazna adresa, ni PDF.

Važno: **režim se bira PRE prve prodaje.**

- `hash` → `direct` može u svakom trenutku: već poslati potpisani linkovi nastavljaju da rade.
- `direct` → `hash` posle prodaje NE: linkovi poslati u „direct“ periodu nemaju potpis i prestali bi da se otvaraju.

Objavljeni stari proizvodi (Božić, Rođendan, Božićni poklon, Božićna žurka) **nisu** u `shared/config.js` i nisu dirani.

## 3. Šta je već podešeno (ne menjati)

- Cloudflare (besplatan plan): Worker **product-link** → `https://product-link.wishberrystudiogifts.workers.dev`,
  baza D1 **product-link-db** (`9261c19a-3f8b-4b77-891e-0b39074a5a4c`), Workers Builds vezan za GitHub repozitorijum
  `wishberrystudiogifts/wishberrystudiogifts.github.io`: grana `main` → `npx wrangler deploy` (produkcija), ostale grane →
  `npx wrangler preview` (preview), root `/service`, prati `service/*`.
- Tajne Worker-a (Production i Previews), uneo Nikola: `ETSY_KEYSTRING`, `ETSY_SHARED_SECRET`. **Nikad u repozitorijum.**
- Etsy aplikacija „Wishberry Order Check“ (Seller App, odobrena 23. nov). Callback adresa i „Allow“ — odeljak 9.
- Preview ove grane (kad stigne na GitHub): `https://product-link-hash-product-link.wishberrystudiogifts.workers.dev`.
  Preview koristi istu bazu, ali **svoje tabele** (prefiks `pv_`), svoje ključeve i nikad ne zove Etsy (`VERIFIER=mock`).
- Tabele u bazi servis pravi sam pri prvom zahtevu. Ključeve (HASH_KEY i ključ za potpis) pravi sam i čuva u D1.
  Niko ih ne kuca. **Nikad ne brisati** redove `hash_key` i `sign_key_1` iz tabele `kv` — svi linkovi bi prestali da važe.

## 4. Mapa fajlova

```
404.html                         usmerivač: /<heš> -> servis -> stranica kupca; ostalo -> „Page not found“
shared/config.js                 podešavanja SAJTA: adresa servisa, tekst o ograničenjima, proizvodi i REŽIM
shared/keys.js                   javni ključ(evi) za proveru potpisa (puni se jednom, posle prvog puštanja)
shared/product-link.js           sav zajednički kod (ProductLink.*)
shared/product-link.css          izgled forme, poruka i statusne trake
shared/terms.html                uslovi i privatnost (link na formi)
product/lab-party-1-2026-11-24/  LAB: probni proizvod (kopija Božićne žurke od 24. nov, pre izmene u 10:20) — primer za pozivnicu
service/config.json              podešavanja SERVISA: ograničenja, proizvodi -> Etsy listing ID, probne porudžbine
service/wrangler.jsonc           Cloudflare: ime, baza, dnevno čišćenje, preview
service/src/                     index.js (adrese), links.js (aktivacija, otvaranje, potpis), etsy.js (Etsy API),
                                 verifiers.js (Etsy / probni), db.js (tabele, ključevi), crypto.js, settings.js, pages.js
service/tools/check-consistency.mjs   provera da sajt i servis govore isto + da su stranice proizvoda ispravno vezane
service/tools/embed-pubkey.mjs        prepisuje javni ključ servisa u shared/keys.js
service/tools/pages-server.mjs        lokalni „GitHub Pages“ za ispitivanje
service/test/                    api.test.mjs · site.test.mjs · card-recipe.test.mjs (primer za ČESTITKU) · run-all.mjs
```

---

## 5. KAKO NOV PROIZVOD ULAZI U SISTEM (korak po korak)

Dva gotova primera:

- **Pozivnica:** `product/lab-party-1-2026-11-24/` u ovom repozitorijumu. Šta je promenjeno u odnosu na staru stranicu vidi se
  komandom `diff christmas-party/personalize-p8x5.html product/lab-party-1-2026-11-24/personalize-l4b7.html`.
- **Čestitka:** `service/test/card-recipe.test.mjs`, funkcija `convertCard()` — ista pretvorba urađena programom nad
  kopijom objavljene Božićne čestitke, red po red „pre → posle“, sa proverom u pregledaču (uključujući „Make it a video“).

Primer u koracima ispod: Božić 2 = ključ `christmas-card-2`, folder `product/christmas-card-2-2026-11-24/`.

### Korak 1 — folder
`product/<prilika>-<vrsta>-<broj>-<datum nastanka>/`, mala slova, npr. `product/christmas-card-2-2026-11-24/`. U njemu:

| Fajl | Šta je |
|---|---|
| `index.html` | stranica PRIMAOCA (otvara invitation link) |
| `personalize-<4 nasumična znaka>.html` | stranica KUPCA = **ulazna adresa** (mala slova i cifre, npr. `personalize-q7m3.html`) |
| `card.js` / `invite.js`, `.css`, `assets/` | motor i slike proizvoda (sopstvena kopija u folderu, relativne putanje ostaju) |

Zajednički kod se NE kopira — učitava se iz `/shared/`.

### Korak 2 — proizvod u OBA podešavanja (isti ključ)

`shared/config.js` → `products`:
```js
'christmas-card-2': {
  mode: 'hash',   // <-- THE SWITCH for this product: 'hash' or 'direct'
  folder: 'product/christmas-card-2-2026-11-24',
  entry: 'personalize-q7m3.html',
  name: 'Christmas Card — Snowy Cabin',   // piše na formi za broj porudžbine
  kind: 'card',                           // 'card' ili 'invitation' (reč u koracima na formi)
  allowBare: true                         // samo ako gola adresa foldera treba da prikaže uzorak bez ličnih reči
},
```
`service/config.json` → `products` (i jedna probna porudžbina u `mock.orders`):
```json
"christmas-card-2": { "name": "Christmas Card 2 - Snowy Cabin", "listingIds": [] }
```
```json
"1000000201": { "status": "paid", "products": ["christmas-card-2"] }
```
- `listingIds` = Etsy ID listinga (broj). To je broj u adresi stranice za uređivanje listinga i u adresi objavljenog listinga
  (`etsy.com/listing/<broj>/…`). Upisati čim listing postoji. **Dok je prazno, proizvod otključava BILO koja plaćena
  porudžbina naše radnje** (da prvi kupac ne bude odbijen ako ID kasni) — `/api/status` to prijavljuje u `attention`.
- Probna porudžbina radi **samo lokalno i na preview-u**. Na živom servisu probni broj nikad ne otvara pravi proizvod.

### Korak 3 — stranica primaoca (`index.html`)
U `<head>`, posle sopstvenog stila stranice:
```html
<link rel="stylesheet" href="/shared/product-link.css?v=20261124">
<script src="/shared/config.js?v=20261124"></script>
<script src="/shared/keys.js?v=20261124"></script>
<script src="/shared/product-link.js?v=20261124"></script>
<script>ProductLink.recipientPage({ product: 'christmas-card-2' });</script>
```
`og:url` i `og:image` → adresa novog foldera. Na kraju motora (`card.js` / `invite.js`) stranica se pokreće kroz čuvara:

```js
// PRE
window.addEventListener('hashchange', boot);
boot();
// POSLE
var start = window.ProductLink ? window.ProductLink.guard(boot)
  : function () { document.body.textContent = 'This page could not load completely. Please reload it.'; };
window.addEventListener('hashchange', start);
start();
```
Čuvar u režimu „hash“ pušta samo ispravno potpisan link (ili pregled unutar kupčeve stranice); u „direct“ pušta sve.
Ako zajednički kod nije učitan, stranica ostaje zatvorena — nikad se ne otvara „za svaki slučaj“.

### Korak 4 — stranica kupca (`personalize-xxxx.html`)
1. Na kraj `<head>`: ista četiri reda iz koraka 3, a peti je `<script>ProductLink.entry({ product: 'christmas-card-2' });</script>`.
2. Ceo kod stranice se umota: umesto `(function () { … })();` piše **`ProductLink.ready(function (session) { … });`**.
   (U režimu „hash“ kod se izvršava tek kad je stranica otvorena kroz `/<heš>`.)
3. Link koji kupac šalje pravi **samo** `ProductLink.invitationLink(podaci)` — vraća obećanje (Promise):
```js
// PRE
var link = cardUrl();            // ili inviteUrl(): new URL('./', location.href) …
// POSLE  (funkcija cardUrl / inviteUrl se briše)
$('linkerr').hidden = true;
ProductLink.invitationLink(C.encode(data())).then(showLink, function (err) {
  $('linkerr').textContent = ProductLink.linkErrorText(err); $('linkerr').hidden = false;
});
// showLink(link) = dosadašnji nastavak: upis u polje, WhatsApp, mejl, prikaz kutije
```
   U HTML dodati mesto za poruku: `<p id="linkerr" role="alert" hidden></p>` i rečenicu uz link:
   „Send this link — not the address of the page you are on. That one is your personal page.“
4. **Nijedna putanja sa `../`** (pod `/<heš>` pokazuje na pogrešno mesto). Putanje unutar foldera ostaju relativne
   (`index.html#…`, `assets/…`) — usmerivač dodaje `<base>` na folder proizvoda. Sve van foldera ide apsolutno, od `/`.
5. **„Make it a video“:** `<script src="/video/videomaker.js"></script>` i u pozivu `root: '/video/'` (ne `../video/`).
   Šablon i osnovni video novog proizvoda prave se kao i do sada (PIPELINE, odeljak o videu).
6. Ključ nacrta u `localStorage` neka nosi ključ proizvoda (`cardDraft-christmas-card-2`).

### Korak 5 — provera
```
node service/tools/check-consistency.mjs      -> mora da piše „Settings are consistent.“
cd service && npm test                        -> sve (podešavanja, build, API, pregledač, primer čestitke)
```
`check-consistency` hvata: različita ograničenja u dva fajla, pogrešno ime foldera ili ulazne stranice, fajl koji fali,
stranicu bez `ProductLink.entry / ready / invitationLink / recipientPage / guard`, putanju sa `../`, skriptu sa drugog sajta.

Ručno, lokalno (dva prozora terminala):
```
cd service && npm ci && cp .dev.vars.example .dev.vars && npm run dev          # servis: http://127.0.0.1:8787
node service/tools/pages-server.mjs --port=8080 --keys=http://127.0.0.1:8787   # sajt:   http://127.0.0.1:8080
```
Otvoriti `http://127.0.0.1:8080/product/<folder>/personalize-xxxx.html`, ukucati probni broj (za LAB: bilo koji od
`1000001000` do `1000001999`), napraviti link, otvoriti ga u drugom prozoru. Proveriti i režim „direct“ (promeniti onu
jednu liniju, osvežiti): ulazna adresa mora odmah da otvori pravljenje, a link nema `&s=`.

### Korak 6 — START HERE PDF i listing
- U PDF ide **ulazna adresa** (`https://wishberrystudiogifts.github.io/product/<folder>/personalize-xxxx.html`) — ista u oba
  režima — i korak sa brojem porudžbine. Gotovi tekstovi: dokument „Etsy listinzi — prva 3 SEO paketa“, odeljak
  „Product link (heš) — NACRT tekstova, nije na Etsy-ju“.
- Pravila (rok, broj otvaranja, da fajlovi ostaju zauvek) moraju da pišu u listingu PRE kupovine — isti odeljak.

### Korak 7 — pre objave proizvoda u režimu „hash“
`node service/tools/check-consistency.mjs --release` — tada su greške i: prazan `shared/keys.js`, prazan `listingIds`.

---

## 6. Podešavanja

**Rok i broj otvaranja** — jedan broj, na dva mesta koja moraju biti ista (`check-consistency` ih poredi):
`service/config.json → defaults.ttlHours / maxOpens / maxSigns` i `shared/config.js → limits.ttlHours / maxOpens / maxLinks`.
Za 30 dana: `ttlHours: 720` u oba fajla. Važi za linkove nastale posle izmene; postojeći zadržavaju svoj rok.
Proizvod može imati svoja ograničenja (isti nazivi unutar proizvoda, u oba fajla).

`service/config.json → activation` (sve je opisano i u samom fajlu, u `_activation_note`):

| Postavka | Vrednost | Značenje |
|---|---|---|
| `maxAttemptsPerHour` | 10 | pokušaja po posetiocu i satu (brojem se smatra provera kod Etsy-ja ili promašaj) |
| `negativeCacheMinutes` | 2 | koliko dugo se „nema takve porudžbine“ ne pita ponovo |
| `retryCheckSeconds` | 60 | najranije ponovno pitanje za „još nije plaćeno“ i za neproverenu porudžbinu |
| `recheckMinutes` / `maxRechecks` / `slowRecheckHours` | 30 / 5 / 6 | kasnija provera neproverene porudžbine: prvih 5 puta najviše na 30 min, zatim najviše na 6 h |
| `maxUncheckedPerHour` | 30 | najviše NOVIH neproverenih porudžbina na sat, ukupno |
| `uncheckedMaxSigns` | 5 | koliko linkova može da napravi neproveren link dok traje kratak prekid Etsy-ja |
| `maxEtsyPerMinute` / `maxEtsyPerDay` | 20 / 2000 | naša kočnica za zahteve ka Etsy-ju (dozvoljeno je 10/s i 10.000/dan) |
| `maxOpensPerVisitorHour` / `maxSignsPerVisitorHour` | 60 / 40 | otvaranja / novih linkova sa jedne internet adrese na sat |

`defaults.maxSigns: 100` — koliko invitation linkova može da potpiše jedan product link (0 = bez ograničenja).
**Ovo je Claude-ov dodatak posle bezbednosnog pregleda, nije Nikolino pravilo** — vidi odeljak 14.

## 7. Adrese servisa

| Adresa | Odgovor |
|---|---|
| `POST /api/activate` `{order, product}` | 200 `{links:[{product, hash}], verified}` · 400 `bad_order` · 404 `not_found` (isto za „ne postoji“ i „nije naš proizvod“) · 409 `not_paid` · 429 `rate_limited` · 503 `busy` |
| `POST /api/open/<heš>` | 200 `{product, opens, maxOpens, firstOpen, lastOpen, expires}` · 404 · 410 `{reason: time / opens / withdrawn}` · 429 `slow_down` |
| `POST /api/sign` `{hash, d}` | 200 `{s, kid}` · 409 `not_opened` / `signing_off` · 410 · 429 `sign_limit` / `slow_down` |
| `GET /api/pubkey` | javni ključ |
| `GET /api/status` | da li radi, da li je radnja povezana, `etsy.scopes` = dozvole koje je radnja dala, `etsy.missingScopes` = koje fale, `attention` = šta traži pažnju (bez tajni, bez podataka o kupcima) |
| `GET /etsy/connect`, `/etsy/callback` | povezivanje radnje (otvara ih samo Nikola, prijavljen nalogom vlasnika radnje); zatvoreno kad je sve povezano, otvoreno kad fali dozvola |
| `GET /api/listing/<broj>` | naslov, tagovi i opis našeg objavljenog listinga (nacrt: samo stanje) |
| `GET /etsy/edits`, `/etsy/edits/<ime>` | pripremljene izmene listinga, staro → novo; `POST` na istu adresu upisuje odobrenu izmenu (odeljak 16) |
| `POST /api/event` `{hash, date?}` | spisak odgovora kupca: 200 `{event, key, partyAt, deleteAt}` · 404 · 409 `rsvp_off` · 410 `expired` · 400 `bad_date` · 429 (odeljak 15) |
| `POST /api/rsvp/<event>` `{g, name, yes, n, wish?}` | odgovor gosta: 200 `{changed, no}` (`no` = redni broj gosta među onima koji dolaze, po vremenu PRVOG odgovora; 0 za „ne“; od 20. dec) · 400 `no_name` / `bad_answer` / `bad_count` / `bad_guest` · 404 · 409 `list_full` · 429 |
| `POST /api/guests` `{event, key, remove?}` | spisak za domaćina: 200 `{partyAt, deleteAt, totals, replies}` (svadba i `site: true`) · 404 (pogrešan ključ = isto kao nepostojeći) · 429 |

API prima zahteve samo sa našeg sajta i sa `localhost`. Jednom dnevno (03:17 UTC) servis čisti sopstvene tabele; to
čišćenje **nikad ne zove Etsy**.

## 8. Šta servis čuva (privatnost)

- Tekst pozivnice/čestitke **nikad ne stiže** do servisa (šalje se samo otisak za potpis). **Izuzetak: Save the Date i svadbeni sajt**
  (`"site": true`, odeljak 18) — tekst stranice (imena, datum, mesta, raspored i ostalo) STIŽE do servisa i čuva se u tabeli `sites`,
  jer se menja posle slanja a link za goste ostaje isti. Čuva se i **jedna fotografija para**, ako je dodaju (tabela `photos`): smanjena u
  pregledaču, bez lokacije i ostalih podataka iz originalnog fajla, dok je ne uklone ili najduže 60 dana posle svadbe. Čita ih svako ko ima link za goste. Link za izmenu i ključ domaćina se ne
  čuvaju. Sve se briše 60 dana posle datuma svadbe, zajedno sa spiskom gostiju. Isto piše kupcu u `shared/terms.html` („What we keep“).
- Broj porudžbine se ne čuva u izvornom obliku: čuva se kôd (HMAC) napravljen iz njega. Izuzetak: dok Etsy ne može da
  potvrdi porudžbinu, broj se čuva šifrovan, najduže 7 dana.
- IP adresa se ne čuva: u brojaču pokušaja je kôd napravljen iz nje, briše se u roku od dva dana.
- Po hešu: proizvod, nastanak, prvo i poslednje otvaranje, broj otvaranja i potpisa, rok. Zapis linka se nikad ne briše.
- Spisak odgovora (od 2. dec 2026, odeljak 15): po gostu ime, dolazi/ne, koliko ih je, poruka (do 200 znakova) i
  vreme. Bez IP adrese, bez product linka, bez broja porudžbine. Briše se 60 dana posle datuma proslave (bez datuma:
  120 dana od nastanka spiska); posle tog roka spisak je zatvoren odmah, a dnevno čišćenje ga briše.
- Nema administratorskog ključa: zapisi se gledaju u Cloudflare → D1 → product-link-db → Console (odeljak 10).
- Poštena napomena: ključ za te kodove je u istoj bazi. Ko bi dobio celu bazu, mogao bi nagađanjem da vrati brojeve
  porudžbina. Zato u uslovima piše samo ono što je tačno („ne čuvamo broj kako je ukucan“), bez obećanja „nepovratno“.

---

## 9. Puštanje u rad — redosled

| # | Ko | Šta | Min |
|---|---|---|---|
| 1 | Claude (razgovor) | Grana `product-link-hash` na GitHub (iz razgovora koji ima pristup repozitorijumu). Cloudflare sam pravi preview. Provera: `<preview>/api/status` → `"ok": true`, `"tables": "pv_"`, `"verifier": "mock"`. | — |
| 2 | Nikola | Kaže „ide“. Claude spaja granu sa `main`. Cloudflare sam pušta servis, GitHub Pages sajt. | 1 |
| 3 | Claude | Provera produkcije: `https://product-link.wishberrystudiogifts.workers.dev/api/status` → `"ok": true`, `"stage": "production"`, `etsy.apiKey: true`. | — |
| 4 | Claude | Javni ključ u sajt: `node service/tools/embed-pubkey.mjs` (ako radni prostor ne vidi servis: otvoriti `/api/pubkey` u pregledaču i pokrenuti `… embed-pubkey.mjs --key <vrednost "key">`), pa `shared/keys.js` na `main`. | — |
| 5 | Nikola | LAB na telefonu: otvoriti `https://wishberrystudiogifts.github.io/product/lab-party-1-2026-11-24/personalize-l4b7.html`, ukucati `1000001001`, napraviti pozivnicu, poslati link sebi, otvoriti ga na drugom uređaju. | 5 |
| 6 | Nikola | **Etsy — callback adresa** (ručno, može sa telefona): 1) etsy.com/developers/your-apps 2) u redu aplikacije „Wishberry Order Check“ meni → „Edit callback URLs“ 3) dodati `https://product-link.wishberrystudiogifts.workers.dev/etsy/callback` i sačuvati. | 2 |
| 7 | Nikola | **Etsy — „Allow“** (ručno): 1) otvoriti `https://product-link.wishberrystudiogifts.workers.dev/etsy/connect` 2) na Etsy stranici potvrditi pristup 3) mora da piše „Povezano ✓“. | 2 |
| 8 | Claude | Etsy listing ID novog proizvoda u `service/config.json` → `listingIds`, na `main`. Zatim `check-consistency --release`. | — |

Koraci 6 i 7 mogu da sačekaju (vidi izveštaj od 24. nov, ocena za žuti nivo): **dok radnja nije povezana, servis pušta
svaki ispravno napisan broj porudžbine** i to piše u `/api/status → attention`. Rok, brojač i potpisi rade i tada.
Posle povezivanja: dok servis prvi put uspešno ne pročita jednu pravu porudžbinu, Etsy-jevo „ne postoji“ se ne uzima kao
konačno (kupac se pušta, a u dnevnik ide beleška) — kôd nikad nije radio uživo i naša greška ne sme da odbije kupca.

Za preview (pre spajanja): na preview adresi `/etsy/connect` NE koristiti — preview nikad ne zove Etsy.

## 10. Svakodnevno — D1 konzola (Cloudflare → Storage & Databases → D1 → product-link-db → Console)

```sql
-- poslednji linkovi
SELECT hash, product, datetime(created/1000,'unixepoch') AS made, datetime(first_open/1000,'unixepoch') AS first_open,
       datetime(expires/1000,'unixepoch') AS expires, opens, max_opens, signs, max_signs, verified, revoked
FROM links ORDER BY created DESC LIMIT 20;

-- beleške servisa (bez brojeva porudžbina i bez adresa)
SELECT datetime(at/1000,'unixepoch') AS at, kind, detail FROM log ORDER BY id DESC LIMIT 50;

-- kupac traži još vremena: +7 dana / još 300 otvaranja / sve ispočetka (nov rok kreće od sledećeg otvaranja)
UPDATE links SET expires = expires + 7 * 86400000 WHERE hash = 'OVDE_HES';
UPDATE links SET max_opens = max_opens + 300 WHERE hash = 'OVDE_HES';
UPDATE links SET opens = 0, signs = 0, first_open = NULL, last_open = NULL, expires = NULL WHERE hash = 'OVDE_HES';

-- zatvoriti link zbog zloupotrebe (kôd ga nikad sam ne otvara) / otvoriti ga ponovo
UPDATE links SET revoked = 2 WHERE hash = 'OVDE_HES';
UPDATE links SET revoked = 0 WHERE hash = 'OVDE_HES';

-- vlasnikov link za pravi proizvod bez porudžbine (vraća heš; otvoriti https://wishberrystudiogifts.github.io/<heš>)
INSERT INTO links (hash, product, order_key, created, max_opens, ttl_ms, max_signs, verified)
VALUES (substr(lower(hex(randomblob(16))), 1, 22), 'christmas-card-2', 'owner-test',
        CAST(strftime('%s','now') AS INTEGER) * 1000, 300, 86400000, 100, 1) RETURNING hash;
```
Vremena su u UTC. Heš kupca = 22 znaka na kraju adrese njegove lične stranice (zamoliti ga da pošalje adresu), ili ga
naći po vremenu u prvoj listi. `revoked`: 0 = u redu, 1 = povukao servis (sam vraća kad Etsy potvrdi porudžbinu),
2 = zatvorio vlasnik.

**Etsy — ponovno povezivanje.** Ako `/api/status` kaže `reconnectNeeded: true` (pristup nije korišćen 90 dana ili je
uklonjen na Etsy-ju) i `connected: false`: otvoriti `/etsy/connect` i potvrditi. Dok se to ne uradi, kupci se puštaju neprovereni.

**Etsy — nova dozvola (od 21. dec 2026).** Dozvole koje servis traži stoje u `config.json` → `etsy.scopes`
(`transactions_r` = čitanje porudžbina; `listings_r listings_w` = čitanje i upis naših listinga, za objavu preko API-ja —
izmene: odeljak 16; kôd za objavu novih listinga još ne postoji). Kad se spisak proširi, `/api/status` pokaže `connected: true`, `reconnectNeeded: true` i
`missingScopes`: provera porudžbina radi kao pre, a vlasnik jednom otvori `/etsy/connect` i klikne „Allow“. Stara veza važi
dok se nova ne sačuva; tuđa radnja i dozvola bez `transactions_r` se odbijaju, a stara veza ostaje. Dozvola se ne može
proširiti bez novog „Allow“ (Etsy dokumentacija: Authentication). Naša aplikacija je Seller App: sme sve OAuth endpoint-e, ali
samo za svoju radnju.

## 11. Zloupotreba — šta može, šta ne može (PRAVILA §2)

| Pokušaj | Režim „hash“ | Režim „direct“ |
|---|---|---|
| Neko ko nije kupio otvara ulaznu adresu | vidi samo formu; bez plaćene porudžbine nema linka (kad je radnja povezana sa Etsy-jem) | pravi šta hoće — kao kod starih proizvoda |
| Ručno napravljen invitation link sa svojim tekstom | odbijen („This link isn’t complete“) — nema potpisa | radi |
| Kupac podeli svoj product link | svi dele isti rok i isti brojač (300), i najviše 100 linkova | — |
| Kupac podeli broj porudžbine | isto kao da je podelio link; ko zna broj može i da potroši otvaranja (kočnica: 60 otvaranja na sat sa jedne adrese; vlasnik vraća brojač u D1) | — |
| Pogađanje brojeva porudžbina | 10 pokušaja na sat po adresi (IPv6: po mreži /64); Etsy brojevi su retki u ogromnom rasponu | — |
| Pogađanje heša | 22 znaka = 132 bita, nije izvodljivo | — |
| Posle isteka roka | `/<heš>` zatvoren, nema novih potpisa; već poslati linkovi rade; ista porudžbina ne dobija nov rok | — |
| Stranica ostavljena otvorena posle isteka | štampa i video se prave na uređaju, pa u već otvorenom prozoru i dalje rade; nov link ne može | — |
| Slike lica čestitke | javni fajlovi na sajtu — mogu se preuzeti u oba režima (kao i do sada) | isto |

Šta kupcu ostaje posle isteka: svi fajlovi sa Etsy-ja (zauvek) i svaki link koji je već poslao.

## 12. Etsy pravila (zaključak, izvori čitani 24. nov 2026, svaki jednom)

- Digitalni proizvodi su dozvoljeni; listing mora tačno da opiše šta kupac dobija (Seller Policy,
  `etsy.com/legal/sellers/`). Ograničenje koje ne piše u listingu = rizik spora „not as described“.
- Usluge, „pristup“ i iznajmljivanje su zabranjeni (`etsy.com/legal/policy/services/242665313101`): zato je **proizvod pet
  fajlova** koji ostaju zauvek („There are generally no limits for when or how many times you can download a file“,
  `help.etsy.com/hc/articles/115013328108`), a lična stranica je **besplatan dodatak**. Reči „access“, „unlock“,
  „subscription“ ne koristiti kao opis proizvoda.
- Na stranici nema prodaje, plaćanja ni prikupljanja imena/mejla (zabrana transakcija van Etsy-ja; podaci kupca samo za
  Etsy porudžbinu).
- Uslovi Etsy API-ja (`etsy.com/legal/api`, izmena 18. avg 2026): obavezna napomena o žigu (stoji na formi, na stranici
  uslova i na svakoj stranici servisa), odricanje od garancije (u `shared/terms.html`), uslovi i privatnost za korisnike
  (isti fajl, link na formi), najmanje moguće podataka i zahteva (čitamo jednu porudžbinu, čuvamo samo ID-jeve listinga).
- **Nejasno i nepotvrđeno:** uslovi kažu da je lična upotreba „building tools for your own Etsy shop“, a aplikacija je
  odobrena kao Seller App (samo za svoju radnju). Mi čitamo samo sopstvene porudžbine, ali odgovor koristimo na stranici za
  kupce. Predlog: jedno pitanje na `developer@etsy.com` (nacrt je u izveštaju). Uslovi traže i „monitored email address“ —
  odluka za Nikolu (adresa radnje, ne privatna).
- Stranica „Creativity Standards“ (`etsy.com/legal/creativity`) nije mogla da se učita; nije ponovo pokušavano.

## 13. Šta NIJE ispitano uživo

- Pravi Etsy API: OAuth (connect/callback), osvežavanje pristupa, čitanje porudžbine, tačan oblik odgovora i grešaka.
  Kôd je pisan po dokumentaciji (`developer.etsy.com/documentation`) i ispitan na lokalnoj zameni koja je pravljena po
  istoj dokumentaciji — greška u razumevanju dokumentacije bila bi u oba.
- Cloudflare produkcija i preview: `wrangler deploy --dry-run` prolazi; `wrangler preview`, dnevno čišćenje (cron) i
  ponašanje D1 u oblaku nisu pokrenuti. Radni prostor u kome je ovo pravljeno ne vidi `*.workers.dev` ni `github.io`.
- GitHub Pages: da `404.html` zaista dobija adrese `/<heš>` (lokalni server to oponaša; GitHub tako radi po dokumentaciji).
- Pravi telefoni (iPhone Safari, Android Chrome): ispitano u Chromium-u na širini 390 px.

## 14. Odluke koje čekaju Nikolu

1. **Rok — ODLUČENO 24. nov u 23:03: 30 dana od prvog otvaranja i najviše 100 linkova** (uz 300 otvaranja). Ranije pitanje: rok 24 h ili 30 dana. Za pozivnice je 24 h kratko (izmena pozivnice posle dva dana = poruka nama). Jedan broj, dva fajla.
2. **`maxSigns: 100`** (najviše linkova po product linku) — Claude-ov dodatak; bez njega jedan kupac može da potpiše
   neograničeno tuđih pozivnica. Ako ostaje, rečenica je u nacrtu tekstova; ako ne: `0` u oba fajla.
3. **Kad povezati Etsy** (koraci 6 i 7) — ocena je u izveštaju.
4. **Mejl za podršku** na stranici uslova (traže ga uslovi API-ja).
5. Kasnije, po želji: ključ za kodove premestiti iz baze u tajnu Worker-a (jača privatnost ako baza procuri).

## 15. Spisak odgovora gostiju (RSVP) — od 2. dec 2026

Odluka: Nikola, 1. dec 2026 u 17:08 (rođendanska serija 40–70, Osnova A). Kôd: `service/src/rsvp.js`,
`shared/rsvp.js`, `shared/rsvp.css`, `shared/guests.html`. Prvi proizvod koji ga koristi: LAB (`lab-party-1`), radi provere.

**Kako radi.**
1. Kupac na svojoj stranici pravi pozivnicu. Pre potpisa stranica pita servis za **spisak** (`/api/event` sa hešom
   product linka i datumom proslave). Servis ga daje samo za otvoren, važeći product link i samo za proizvod sa
   `"rsvp": true` u `service/config.json`.
2. Id spiska se **izvodi iz product linka** (HMAC sa HASH_KEY): jedna kupovina = jedan spisak; kupac ga uvek dobije
   nazad, i kad promeni tekst pozivnice; iz id-a se ne vidi product link. Id ulazi u podatke pozivnice (`ev`) PRE
   potpisa, pa ga gost ne može promeniti bez kvarenja potpisa.
3. Ključ domaćina se izvodi iz id-a na isti način i **ne čuva se nigde**. Link domaćina:
   `/shared/guests.html#e=<id>&k=<ključ>` — deo posle `#` ne ide na GitHub. Kupac ga vidi ispod linka pozivnice
   („Your guest list“). Ko ima taj link, vidi spisak — to piše na stranici.
4. Gost na pozivnici dodirne „I'll be there“ / „Can't make it“ → forma: ime, koliko vas je (1–10), poruka (neobavezno)
   → `/api/rsvp/<id>`. Isti telefon menja svoj odgovor (lokalni id gosta), ne dodaje nov red.
5. **Ako servis ne odgovori, spisak je pun ili obrisan:** gostu se nudi stara poruka (SMS/mejl domaćinu). Odgovor se
   ne gubi.
6. Domaćin vidi ukupno (koliko osoba dolazi, koliko ne može), listu sa porukama, „Refresh“, „Copy the list“ i
   „Remove“ (dva dodira). Stranica se sama osvežava svakog minuta dok je otvorena.

**Granice (config.json → `rsvp`):** 300 odgovora po spisku · 1–10 osoba · ime do 60, poruka do 200 znakova (čist
tekst: kontrolni i nevidljivi znakovi se brišu; stranice ga uvek prikazuju kao tekst, nikad kao HTML) · kočnice po
adresi i satu: 30 odgovora, 60 zahteva za spisak, 240 čitanja · čuvanje 60 dana posle proslave (`keepDaysAfterParty`
— isti broj je u `shared/rsvp.js` kao `KEEP_DAYS`; `tools/check-consistency.mjs` ih poredi), 120 dana bez datuma.

**Nov proizvod sa spiskom (korak uz odeljak 5):** `"rsvp": true` u `service/config.json`; stranice učitavaju
`/shared/rsvp.css` i `/shared/rsvp.js`; stranica kupca pre `ProductLink.invitationLink` zove
`WBRsvp.event({ date })` i stavlja `ev` u podatke; stranica gosta čuva `ev` u `clean()` (22 znaka) i na dugmad za
odgovor zove `WBRsvp.form(...)` sa `fallback` = stara poruka. Uzor: LAB (`product/lab-party-1-2026-11-24/`).
U START HERE i opisu listinga: „Guests reply right on the invitation; you see every reply on your private guest list.
Replies are stored privately and deleted 60 days after the party.“

**Testovi:** `test/rsvp.test.mjs` (58 provera servisa: pravljenje spiska, odgovori, granice, ključ domaćina,
kočnice, šta se čuva, brisanje posle roka) · `test/rsvp-site.test.mjs` (19 provera na telefonu 390 px: kupac →
dva gosta → domaćin → servis ugašen → stara poruka). Oba su u `test/run-all.mjs`.

**Nije ispitano uživo:** Cloudflare D1 u oblaku (`RETURNING rowid`, `INSERT … SELECT … ON CONFLICT`) — lokalni
wrangler koristi isti SQLite; prva provera posle puštanja: napraviti LAB pozivnicu probnim brojem i odgovoriti kao gost.
Mejl domaćinu za svaki odgovor nije u prvoj verziji (traži poseban servis za mejl).

## 16. Izmene objavljenih listinga preko Etsy API-ja — od 21. dec 2026

Kôd: `src/listings.js` (čitanje i upis), `src/listing-rules.js` (pravila), `listing-edits.json` (spisak izmena).

**Šta može:** naslov, opis i tagovi NAŠIH aktivnih listinga; od 30. dec 2026 i cena i nova prva slika (videti „Cena“ i
„Naslovna slika“ niže); od 31. dec 2026 i zamena jedne slike koja NIJE prva (videti „Zamena jedne slike“). **Šta ne može, namerno:**
stanje (objava, gašenje), dodavanje i brisanje ostalih slika, video, fajlovi, oglasi. Takva izmena se odbija.

**Cena (od 30. dec 2026, na Nikolinu reč: „Uradi promene cene sam. Odobravam ti ovim putem.“).** Izmena cene je uvek zaseban
unos: `"change": { "price": { "from": 9.9, "to": 6.9 } }`, bez naslova, opisa i tagova u istom unosu. Cena je u USD, sa najviše
dve decimale, između 0,20 i 200. Etsy cenu ne prima kroz `updateListing`, nego kroz `updateListingInventory`
(`PUT /listings/<id>/inventory`, JSON). Servis zato: pročita inventar, traži tačno jedan proizvod sa jednom ponudom, bez
varijacija, u USD i uključen; uporedi cenu sa `from`; sačuva staru cenu; pošalje isti inventar (ista količina, isti SKU) samo sa
novom cenom; ponovo pročita inventar i stanje listinga. Ako cena, količina ili stanje „active“ nisu kao u planu, piše „Nije kao u
planu“ i izmena se zaključava. Važi isto pravilo kao za tekst: samo uz Nikolinu reč, zapisanu u `approved`.

**Naslovna slika (od 30. dec 2026, na Nikolinu reč: „uradiš sve što je neophodno za objavu“; bez ručnog rada).** Nova prva slika je
zaseban unos: `"change": { "cover": { "commit": "<40 znakova>", "path": "…/01-naslovna.jpg", "sha256": "…", "alt": "…", "from": { "images": 10 } } }`.
Fajl mora biti na GitHub-u u tom commit-u (grana je dovoljna, ne mora `main`); servis ga čita odatle i šalje samo ako se sha256 poklapa.
Servis: pročita slike listinga, traži da ih je tačno `from.images`, zapamti njihov redosled, pošalje novu sliku na prvo mesto
(`uploadListingImage`, `rank` 1), pa ponovo pročita slike: mora ih biti jedna više, nova prva, a stare iza nje istim redom. Ništa se ne
briše: sadašnja naslovna postaje druga slika. Vraćanje = u Etsy-ju prevući staru sliku na prvo mesto, ili nov unos sa starom slikom.
Ako Etsy ne odgovori, a slika je stigla, sledeće čitanje to prepozna i ne šalje je drugi put. **Nije ispitano uživo.**

**Zamena jedne slike (od 31. dec 2026).** Jedna slika koja nije prva zamenjuje se novom na istom mestu. Zaseban unos:
`"change": { "image": { "rank": 6, "commit": "<40 znakova>", "path": "…/06-night.jpg", "sha256": "…", "alt": "…", "from": { "images": 11, "alt": "<sadašnji alt tekst slike na tom mestu>" } } }`.
Prvo mesto se odbija (za to postoji `cover`). Fajl se čita i proverava kao kod naslovne (commit, sha256).
Servis: pročita slike, traži da ih je tačno `from.images` i da slika na mestu `rank` ima alt tekst `from.alt` (da se ne pregazi pogrešna);
zapamti redosled, broj (ID) i adresu stare slike (`before` u D1); pošalje novu (`uploadListingImage`, `rank` = to mesto, `overwrite` = true);
ponovo pročita slike: broj isti, na tom mestu nova slika sa traženim alt tekstom, sve ostale iste i istim redom. Ako nije tako:
„Nije kao u planu“ i zaključano; sledeći klik samo ponovo pogleda listing i, ako je u međuvremenu kao u planu, potvrdi izmenu bez slanja.
Ako Etsy još pokazuje staru sliku, piše „nije potvrdio“ i 10 minuta se ne šalje ponovo (`IMAGE_WAIT_MS`); klik u tom roku samo čita.
Vraćanje = nov unos sa starom slikom (ona je u našem repou); servis je sam ne vraća.

**Pretpostavka, NIJE ispitano uživo:** da `overwrite: true` zaista zamenjuje sliku na mestu `rank`. Tako piše u Etsy dokumentaciji za
`uploadListingImage`; ponašanje na pravom Etsy-ju nismo videli, a lažni Etsy u testovima samo ponavlja tu pretpostavku. Ako Etsy
zadrži i staru sliku (jedna slika više), servis javlja „Nije kao u planu“ i NIŠTA ne briše: staru sliku tada treba ukloniti ručno na
Etsy-ju, pa kliknuti ponovo da se izmena potvrdi. Ako listing već ima najviše slika (20), nije poznato da li Etsy prima zamenu.

**Postupak.**
1. Claude upiše izmenu u `listing-edits.json` sa `"approved": null`. `from` je tekst koji sada stoji na listingu.
2. Nikola vidi staro → novo i kaže „da“.
3. Claude u `approved` upiše ko je i kada odobrio (`"Nikola, 21 Dec 2026 11:05: da"`) i pošalje na `main`.
4. Na `/etsy/edits/<ime>` klik na „Upiši na Etsy“. Servis pročita listing, uporedi ga sa `from`, sačuva stari tekst, upiše SAMO
   polja koja se menjaju, ponovo pročita listing i uporedi. „Upisano na Etsy i provereno“ znači da listing zaista tako glasi.

**Zaštita.** Stranica je javna, ali može samo da pokrene izmenu koja je već odobrena na `main`, i to jednom. Ako je neko u
međuvremenu promenio listing, ništa se ne upisuje. Najviše 6 upisa dnevno i 40 zahteva na sat (`limits`). Ništa ne ide po
rasporedu. Preview nikad ne zove Etsy. Stari tekst ostaje u D1 (`kv`, ključ `edit:<ime>`, polje `before`); vraćanje = nova izmena
obrnutim redom. „Nije kao u planu“ zaključava izmenu dok neko ne pogleda listing.

**Ispitano uživo 31. dec 2026 (naslov, listing 4652513293): `updateListing` radi, upis je potvrđen ponovnim čitanjem.** Opis i tagovi još nisu upisivani uživo. Tagovi se šalju kao jedan tekst razdvojen zarezima, kako ih opisuje
Etsy dokumentacija. Ako Etsy traži drugačiji oblik, odbija zahtev i listing ostaje kakav je bio.

## 17. Novi listinzi kao nacrti preko Etsy API-ja — od 21. dec 2026

Kôd: `src/drafts.js`; spisak: `listing-drafts.json` (pravi ga `tools/prepare-draft.mjs`, ne ručno).

**Šta servis uradi sam:** nacrt sa naslovom, opisom, cenom i 13 tagova; kategorija, sekcija i podešavanja kao na našem listingu
`like` (kategorija može i drugačije, vidi ispod); atributi (`attributes` menja ili izbacuje pojedine); slike sa alt tekstovima; video; fajlovi za kupca; na kraju provera.

**Šta ostaje Nikoli (oko minut):** na gotovom nacrtu izabrati „With an AI generator“ i kliknuti Publish. Etsy API nema polje za taj
odgovor (`github.com/etsy/open-api/discussions/1630`, otvoreno od 22. jun 2026), a naši proizvodi ga moraju imati. Zato servis
NIKAD ne objavljuje. To je ujedno Nikolino odobrenje. Etsy Ads se takođe ne vode preko ovog API-ja.

**Postupak.** 1) Fajlovi proizvoda su na GitHub-u (bilo koja grana). 2) `node service/tools/prepare-draft.mjs <ime> spec.json <commit>`.
3) `main`. 4) `/etsy/drafts/<ime>` → „Napravi nacrt na Etsy-ju“; stranica sama ide korak po korak, ne zatvarati je.

**Kategorija (od 27. dec 2026).** U `spec.json` neobavezno `"taxonomy_id": <broj Etsy kategorije>`. Bez njega nacrt ide u kategoriju
listinga `like`, kao i do sada (naše pozivnice: 1294, Invitation Templates). **Svadbeni sajtovi i Save the Date: 2818, Website Templates.**
Ako je kategorija drugačija od one na listingu `like`, njegovi atributi se NE prepisuju: idu samo oni koji su navedeni u `attributes`, i
to samo ako u novoj kategoriji postoje pod tim imenom (ostali se vide pod „Proveri ručno“). Na gotovom nacrtu stranica piše kategoriju
pročitanu sa Etsy-ja, a ako nije ona iz plana, i „Proveri ručno“.

**Zaštita.** Svaki fajl se šalje samo ako mu je otisak (sha256) isti kao pri pripremi. Pre svakog koraka se čita stanje na Etsy-ju, pa
se korak bez odgovora ne radi dvaput. Ako listing više nije nacrt, ništa se ne upisuje. Opis bez reči o AI se odbija. Najviše 6
nacrta dnevno. Pravljenje nacrta ima svoju minutnu granicu i ne usporava proveru porudžbina.

**Nije ispitano uživo:** ništa od ovoga. Posebno: da li besplatan Cloudflare plan podnosi obradu fajlova od 3–4 MB, i da li Etsy
preko API-ja prima .mp4 kao fajl za kupca.

---

## 18. Svadbeni sajt — stranica koju par menja i posle slanja (od 25. dec 2026)

**Zašto:** pozivnica nosi svoj tekst u samom linku, pa izmena teksta znači nov link. Svadbeni sajt se šalje mesecima
ranije i podaci se menjaju, zato ovde tekst čuva servis, a link za goste ostaje isti. Kôd: `src/site.js`.

1. Kupac otvori product link → `POST /api/site {hash, date, data}` → `{site, edit, event, key}`. Jedna kupovina = jedan sajt.
   Datum je obavezan (po njemu se sve briše) i sme biti najviše 1100 dana unapred (`SITE_DAYS_AHEAD` u `src/rsvp.js`; ostali proizvodi: 730).
   Ponovni poziv vraća isti sajt i ništa ne pregazi.
2. Gosti: `GET /api/site/<site>` → tekst, datum, `event` za spisak odgovora (odeljak 15). Bez ključa za izmenu i bez ključa domaćina.
3. Par menja: `POST /api/site/mine {site, edit}` otvara, `POST /api/site/save {site, edit, v, date, data}` čuva. Radi i kad
   product link istekne (30 dana). `v` = verzija sa kojom je otvoreno; ako je drugo od njih sačuvalo u međuvremenu → 409, ništa se ne gazi.
   Promena datuma pomera i brisanje spiska gostiju.
4. **Link za izmenu (`edit`) se nigde ne čuva** i ne sme u link za goste; na stranici ide iza `#`. Par ga ponovo dobija preko
   product linka dok on važi; posle toga ga vlasnik radnje ne može pročitati iz baze → stranica kupca mora jasno da kaže „sačuvajte ovaj link“.
5. Podaci: tekst (sa prelomima reda), da/ne, celi brojevi, liste do 24, najviše 3 nivoa, 16 KB; adrese samo u poljima koja se
   završavaju na `Url`, i samo https. Stranice ih prikazuju kao tekst (`textContent`), nikad kao HTML.
6. Briše se 60 dana posle svadbe, zajedno sa spiskom gostiju. Povlačenje: `UPDATE sites SET revoked = 1 WHERE site_id = '…'`.

7. **Save the Date → ceo sajt, isti link:** `POST /api/site/upgrade {hash, site, edit}`; `hash` = product link DRUGE kupovine
   (otvoren i važeći), `site` + `edit` = postojeći sajt para. Proizvod druge kupovine mora imati veći `siteLevel` (Save the Date 1,
   sajt 2). Ostaju link za goste, link za izmenu, tekst i odgovori. Jedna kupovina vredi jednom: ili za svoj sajt ili za jednu nadogradnju.
   Od 28. dec 2026 kupac posle broja porudžbine dolazi PRAVO na obrazac (Nikola: „deluje dosta naporno“); nadogradnja je iza tihog reda „Did you buy a save the date from us before? Keep its link“ i važi samo dok sajt nije sačuvan.

**Nov proizvod:** `"site": true`, `"rsvp": true` i `"siteLevel"` u `config.json`. `shared/terms.html`
(„What we keep“) i odeljak 8 su dopunjeni 26. dec: za ovaj proizvod tekst stranice STIŽE do servisa i čuva se do 60 dana posle svadbe.

**Stranice (od 26. dec 2026):** motor `shared/wedding.js` + `shared/wedding.css`; dizajn = folder sa `design.js` (`window.WBDesign`),
`design.css`, slikama i fontovima. U folderu su `index.html` (gosti, `#w=<sajt>`; gola adresa = demo, `?level=1` = Save the Date),
po jedna `personalize-….html` za svaki ključ proizvoda (oba ključa imaju isti `folder`) i `edit.html` (`#s=<sajt>&k=<edit>`, radi i kad
product link istekne). U `shared/config.js` proizvod ima i `siteLevel` (isti kao ovde), `listingUrl` i `allowBare: true`; link gosta se
ne potpisuje jer nosi samo id. Podaci i njihovi ključevi: zaglavlje `shared/wedding.js`. Ako nadogradnja vodi na DRUGI dizajn, isti
link za goste sam prelazi u folder tog dizajna.

**Fotografija para (27. dec):** jedna, neobavezna, na oba nivoa. `PUT /api/site/<sajt>/photo?k=<edit>` (telo = bajtovi slike) → `{photo, photoV}`;
`DELETE` na istu adresu je uklanja; `GET /api/site/<sajt>/photo` je slika (`max-age=300`) ili 404. Greške: 404 (pogrešan ključ), 413
`too_large`, 415 `not_a_photo`, 429. Prima se samo JPEG ili WebP, po prvim bajtovima, do 350 KB (`sites.photoMaxBytes`). `GET /api/site/<sajt>`
i odgovori za par imaju `photo` i `photoV` (otisak slike, menja se sa slikom). Stranica je smanji na najviše 1600 px i 300 KB pre slanja.
Čuva se u D1 kao base64 tekst, tabela `photos`, jedan red po sajtu. Granice besplatnog plana (Cloudflare dokumentacija, dec 2026): vrednost
u D1 do 2 MB, baza 500 MB (oko 1.000 najvećih slika istovremeno), 10 ms procesora po zahtevu. Briše se sa sajtom, a ostaje kod nadogradnje.
Nije ispitano uživo: potrošnja procesora za sliku od 300 KB u oblaku. Dizajn može dati `WBDesign.samplePhoto` za demo.

**Spisak gostiju za svadbu (27. dec):** link nosi `&w=wedding`, a servis uz spisak vraća `site: true`. Stranica tada kaže „notes“ i
„after the wedding“, pored dolazi / ne dolazi broji odgovore sa beleškom i ima „Show only replies with a note“. Ostali proizvodi: kao pre.

**Testovi:** `test/wedding-site.test.mjs` (servis), `test/wedding-pages.test.mjs` (stranice na telefonu). **Nije ispitano uživo** (Cloudflare D1 u oblaku).
