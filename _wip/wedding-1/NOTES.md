# Svadbeni sajt 1 „A Letter from Tuscany“ — NOTES (grana `svadba-wip`; početak sub 26. dec 2026, fabrika 10:13)

Glavni dokument: projekat „DORADA Svadbeni sajt 1 - A Letter from Tuscany - stanje rada“. Temelj linije: „NOVI TEMELJ RADNJE - svadbeni sajtovi (25. dec)“.
Šta se gradi i kako: `_wip/wedding-1/SPEC.md` (engleski; motor `shared/wedding.js|css`, dizajn `product/wedding-tuscany-1-2026-12-26/`).
Ključevi: `save-the-date-1` (siteLevel 1, 14,90 $) i `wedding-site-1` (siteLevel 2, 24,90 $). Servis: `service/src/site.js`, README §18.

## Koncept (izabrao Claude po mandatu, PRAVILA 0 §16)
**Pismo iz Toskane.** Sumrak na terasi vile: dugačak drveni sto, laneni nadstolnjak, tri sveće, dva spritza, iza vila i čempresi.
Koverta maslinasto zelena, ručni papir sa cepanom ivicom preklopa; pečat od voska boje slonovače sa INICIJALIMA PARA (pravi tekst, utisnut);
postava = naslikan toskanski pejzaž (akvarel). Dolazak: KAMERA se spušta sa brda na sto (koverta već leži) — nijedan naš proizvod nema dolazak kamerom.
Posle otvaranja: svici (lucciole) se pale nad travom i stolom — nema ih u Registru. Sajt = stranice pisma (papir na tamnoj maslini), odeljke obeležavaju male gravirane „poštanske marke“.
Save the Date iste umetnosti = razglednica sa poštanskim žigom u kome su mesto i datum (pravi tekst po krugu).
Odbačeno: A „Golden Hour Table“ (najbliže OakleyCoDesigns 4620290422 i našim 60th / 70th; sama scena ne kaže „destination“) · C „Limunov gaj / Amalfi pločice“ (limun i plavo-bela keramika su naš 70th, koji je Nikola odbio; nije Toskana).
Ne uzimati: maslinove grane kao glavni motiv i čipkanu kovertu (OakleyCoDesigns), bisere i hortenziju (WaxandWillowStudio), limun, plavo-belu keramiku, ruzmarin, crno vino.

## Slike (HF Z-Image-Turbo, 8 koraka) — 26. dec; besplatna kvota potrošena posle 8 slika (obnavlja se dnevno; rezerva Canva konektor)
| Fajl | Seed | Napomena |
|---|---|---|
| src/T-terrace-u-261223.webp | 261223 | USPRAVNA scena (1152×2048), VAŽI: sto niz kadar, nadstolnjak ravan y ≈ 890–1700 (od 2048: ~910–1740), vila sa dva osvetljena prozora i dva čempresa, tri sveće u sredini; svetlo od daljeg kraja → senke ka gledaocu |
| src/T-terrace-s-261231.webp | 261231 | ŠIROKA scena (1728×1296): dva čempresa, vila na brdu, maslina desno; stolica desno (retuš po potrebi) |
| src/T-terrace-u-261222-rezerva.webp, …261221-rezerva.webp | 261222, 261221 | rezerve (261221: dva noža na stolu, sto se završava u kadru) |
| src/T-golden-u-261212-rezerva.webp | 261212 | isti sto u zlatnom satu (sunce sleva, duge senke) — za slike listinga ako zatreba svetlija |
| src/T-cloth-u-261201-rezerva.webp | 261201 | pun stolnjak; odbačeno: sto je sniman prenisko, stolnjak visi spreda, nema ravne površine za kovertu |
Prompt uspravne (važeći): „Vertical photograph taken at dusk just after sunset on the stone terrace of a Tuscan villa, shot from standing height at the near end of a long old weathered wooden farm table, looking down along its length toward the landscape. The table top fills the lower two thirds of the frame as one flat surface receding into the distance, and its near end is cut off by the bottom edge of the frame. A wide natural ivory linen runner lies flat along the middle of the table, and the near two thirds of the runner is completely empty, clean and smooth. Only at the far end of the table: two large wine glasses of orange Aperol spritz with ice and orange slices, three lit ivory taper candles in aged brass candlesticks, a low terracotta bowl of white garden roses and jasmine, a small plate of ripe figs and apricots. Beyond the table, softly out of focus: rolling Tuscan hills, a row of tall dark cypress trees, a stone farmhouse with warm glowing windows, the sky glowing peach and gold at the horizon and fading to dusty blue above. Soft even dusk light with a warm candle glow on the linen, no hard shadows, realistic linen and wood texture, natural film grain, editorial wedding photography, 35mm lens. No people, no text, no letters, no paper on the table, no chairs in the foreground.“ Široka: isto sa „Wide horizontal photograph…“, „tall dark cypress trees on the left and right“, „no cutlery“.
Pouka: „high angle looking down across a long table“ daje prenizak kadar (stolnjak visi); „shot from standing height at the near end of a long table, looking down along its length“ daje ravnu površinu.

## Fontovi (van Registra, SIL OFL): Della Respira (naslovi, verzal) · Cardo (tekst) · Corinthia (pisani akcenti). Konačno posle probe imena na licu.

## OTVORENO — vidi DORADA „Šta sledi“

## Motor (26. dec, pomoćnik na Opus-u)
Engine and pages work end to end locally. Interface for the art: head comment of `shared/wedding.js`; the placeholder is marked in
`product/wedding-tuscany-1-2026-12-26/design.css` (between the PLACEHOLDER lines) and is what `mount / open / instant` in `design.js` draw.

**Start everything locally** (from the repo root; `cd service && npm ci` once):
```
NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/walk_wed.mjs --serve
```
It starts the service (8861) and the pages (8862), makes one sample page of each product and prints every address: demo, demo of the
save the date (`?level=1`), the buyer's page of each product with its test order, a guest page and an edit link of each level. In your
browser run once, on http://127.0.0.1:8862 : `localStorage.setItem('wb.serviceUrl','http://127.0.0.1:8861')`. Stop: `kill <the pid it prints>`.
By hand instead: `cd service && npm run dev` (8787; needs `VERIFIER=mock` in `.dev.vars`, see `.dev.vars.example`) and
`node service/tools/pages-server.mjs --port=8080 --keys=http://127.0.0.1:8787`; then no localStorage line is needed.

| Page (under `/product/wedding-tuscany-1-2026-12-26/`) | Address |
|---|---|
| buyer, `save-the-date-1` | `personalize-d6sv.html?new=1` — orders 1000000951, 1000000952 |
| buyer, `wedding-site-1` | `personalize-w9tk.html?new=1` — orders 1000000953, 1000000954, 1000000955 |
| the couple's edit link | `edit.html#s=<site>&k=<edit>` |
| guest | `#w=<site>` |
| demo | bare address; `?level=1` = save the date |

**Screenshots of the whole path:** `NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/walk_wed.mjs` → `out/shots/` + `contact-sheet.jpg`
(also reports text under 16 px, buttons under 44 px and sideways overflow; `H=664`, `W=1280 H=800` for other screens; the PNGs are not in git).
**Tests:** `node service/test/wedding-pages.test.mjs`; everything: `NODE_PATH=/opt/npm-tools/node_modules node service/test/run-all.mjs`.

**Before publishing:** the real art and `assets/preview.jpg` (now a plain crop of the wide scene) · `listingUrl` of both products in
`shared/config.js` (until the website's one is filled, the couple's "Turn this into your whole wedding website" box is not shown; other links
go to the shop) · `listingIds` in `service/config.json` · raise `?v=` of changed files · the shared guest list page still says "wishes" and
"after the party".

## UMETNOST — dan 2 (ned 27. dec 2026, fabrika 10:13; nalozi KONTROLORA rešeni: scena kaže „svadba“, koverta u terakoti)
**Nova scena (važi; stara `T-terrace-*` je povučena — po njoj su još podešeni `living/` i `demo/`):** `src/T-wed-u-271203.webp` (uspravna, seed 271203) i `src/T-wed-s-271231.webp` (široka, 271231). Isti prompt kao gore + „on a wedding day“, bidermajer od belih ruža sa dugim svilenim trakama na stolu, tanjirić sa dve burme, na travnjaku cvetni luk i dva reda belih stolica, dve kupe umesto spritza, bez terakota posude. Rezerve: 271201, 271202. U širokoj se burme vide dvaput (tanjirić i same na lanu) — retuš pre objave.
**Akvarel (postava + vinjeta na pismu):** `src/T-akvarel-271211.webp` (1536×1024). Prompt: „Loose hand-painted watercolor on cold-press cotton paper of the Tuscan countryside at dusk, a wide panoramic landscape: soft rolling hills in muted sage green, ochre and warm terracotta washes, a winding row of tall dark cypress trees, one small stone farmhouse with a terracotta roof on a far hill, the sky washed wet-on-wet in peach, apricot and dusty blue … fills the entire frame from edge to edge, no border, no text“.
**Fotografija za naslovnu:** `src/T-naslovna-foto-271221.webp` (telefon sa praznim belim ekranom naslonjen na terakota saksiju, bidermajer, burme, sveće; rezerva 271222). Bez ruke (ruka je zauzeta: Galentine's).
**Alati (sve se pokreće iz korena repoa):**
- `python3 _wip/wedding-1/tools/build_envelope_wed.py OUT _wip/wedding-1/src/T-akvarel-271211.webp _wip/wedding-1/fonts-ttf` — slojevi koverte (`ENV_S=2` za stranicu → `assets/env-*.webp`; `ENV_S=3` ili 5 za krupne kadrove). Terakota (171,95,73), LUČNI preklop sa cepanom ivicom, postava = akvarel kao jedan list preko pregiba, pečat slonovača BEZ slova (inicijale kao reljef crta `design.js`, funkcija `seal`).
- `python3 _wip/wedding-1/tools/build_card_wed.py OUT …akvarel…` → `card-paper.webp` (papir pisma, cepane ivice, pregib na sredini, vinjeta vile); za stranicu smanjen na 800×1120.
- `NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/moments_wed.mjs [OUT] [W] [H]` — snimci trenutaka (`T=1.05,2.3` sekunde posle dodira; `CLEAN=1|2` sakriva demo pločicu / i „Tap to open“); koristi `WBDesign.at(sekunde)`.
- `python3 _wip/wedding-1/tools/make_cover_wed.py FOTO EKRAN.png OUT.jpg [x0,y0,x1,y1]` — naslovna: naš ekran projektovan na beli ekran fotografisanog telefona; pravi i sličice 190 px (4:3 i kvadrat).
- TTF fontovi za Python: `fonts-ttf/` (iz woff2: `pip install brotli`, fontTools).
**Stranica:** `design.js` i `design.css` su sada prava umetnost (verzija `?v=20261227b`): koverta LEŽI na lanu u perspektivi stola (`LIE` na vrhu `design.js`: mesto, širina, nagib, zum kamere), posle dodira se podiže ka čitaocu, luk se otvara, pismo izlazi PRESAVIJENO i rasklapa se (crtano ravno, bez 3-D). Svi pokreti su funkcija vremena (`frame`), samo `transform` / `opacity`.
**Nije urađeno:** dolazak kamerom, živo veče i svici na NOVOJ sceni, razglednica (Save the Date lice), marke odeljaka, `WBDesign.samplePhoto`, retuš široke scene, pravi iPhone.

## „A SEAT AT THE LONG TABLE“ — ZAKLJUČANO (ned 27. dec 2026 ~13:20; umetnost vodi Fable, razgovor „Računar je upaljen“)
Odluke: `fable/SMER.md`, `fable/IZBOR-1.md`, `fable/IZBOR-2.md`. Sve iznad u „UMETNOST — dan 2“ što se tiče scene, postave i vinjete je ZAMENJENO ovim; lučni preklop, pismo koje se rasklapa i papir pisma su uzeti odatle.
**Slike (ComfyUI na Nikolinom računaru, Z-Image-Turbo; promptovi u `fable/komande.json` i istoriji grane):** scena uspravna `table/src/scena-u-270103` (retuš 5 tačkica → `table/art/scena-u.png`), široka `scena-s-270512`, pečat `pecat-prazan-270201`, papir `papir-terakota-270303`. Postava: firentinski mramorni papir IZRAČUNAT (`table/marble.c`, seme 7).
**Alati (`table/`, pokreću se iz tog foldera):**
- `gcc -O3 marble.c -o /tmp/marble -lm; /tmp/marble /tmp/marble.ppm 1536 1024 7` → mramor; `python3 make_art.py` → `art/` (koverta 1400×1000: env-back, env-flap (luk, najniža tačka na 50 % visine), env-flapin, env-pocket, seal; `closed-SL` = zatvorena sa probnim inicijalima).
- `python3 make_masks.py` i `make_masks_wide.py` → maske (R = prima svetlo sveća, G = luk i cveće, B = nebo), sličica plamenova, `scena-u.json` / `scena-s.json` (plamenovi, sijalice, prozori — sve IZMERENO na slici).
- `python3 make_card.py OUT` → papir pisma bez vinjete. `python3 sound.py OUT` → `ambijent`, `zvono`, `serenada` (note: `melodija.json`, pisao Fable; niko je nije čuo pre Nikole).
- `python3 build_assets.py ../../../product/wedding-tuscany-1-2026-12-26 SNDDIR` → sve što gost preuzima (assets/, sound/, evening.js, evening-data.js).
- `python3 table_frames.py OUT` → koverta položena na sto (uglovi iz IZBOR-1) i prvi / poslednji kadar za Wan (`ruka-*` = isečak 1152×664 od y = 1262, smanjen na 832×480).
**Stranica (`product/wedding-tuscany-1-2026-12-26/`):** `evening.js` (WebGL: jedna slika → sumrak, noć, sveće, sijalice, zvezde, svici; `WBEvening.start(canvas, {photo, mask, sheet, spec})` → `draw(t, {n, dim, bulbs[], flame})`), `design.js` (pozadina cele stranice `.t-sky`, koverta u perspektivi stola preko `matrix3d` iz četiri ugla `LIE`, pečat iz dve polovine, monogram kao reljef iz pravog teksta, `replied(yes, before)`), `sound.js` (zvuk tek na dodir; dugme pamti izbor). Motor: `WBDesign.replied` je nov, neobavezan (`shared/wedding.js`).
**Provera:** `tools/moments_wed.mjs` (trenuci otvaranja), `tools/journey_wed.mjs OUT [W] [H]` (ceo put, i širok ekran), `tools/film_wed.mjs OUT 24 2.4` (treći broj = sekunde za ruku konobara; 0 kad je `HAND` prazan) + `table/film_sound.py` + `tools/compose_wed.mjs` (film u telefonu sa zvukom, za Nikolu).
**Ruka konobara:** `HAND` na vrhu `design.js` je prazan → koverta već leži. Kad klip prođe pregled: `assets/hand.mp4` (832×480 isečak, bez zvuka, ≤ 1,5 MB) i `HAND = 'assets/hand.mp4'`; `FILM.u` kaže koji deo slike klip pokriva.
**Nije urađeno:** pravi telefon (brzina, zvuk na iPhone-u), naslovna sa novom scenom, razglednica za Save the Date, marke odeljaka, `samplePhoto`.

## LISTING — 28. dec 2026 (fabrika 10:13): slike i videi sa stranice PRAVOG gosta, bez ruke
- **Film:** `GUEST=1 NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/film_wed.mjs OUT 24 0` (lokalni servis 8863, pravi sajt uzornog para, odgovor se stvarno šalje; ~4 min, 840 kadrova). Proba (goli link) se za slike i videe NE koristi: pokazuje „Make it yours on Etsy“ i „This is a demo“.
- **Slike 2–10:** `python3 tools/listing_images.py FILM WALK SW listing/slike` (`ONLY=02,09` za pojedine). WALK = `walk_wed.mjs OUT` (sada 8 odgovora gostiju pre snimka spiska), SW = `switch_check.mjs OUT` (`2b-form-website.png` = obrazac bez trake o roku stranice za podešavanje). Fraunces: Google Fonts ovde ne radi → `npm pack @fontsource-variable/fraunces`, woff2 → ttf (fontTools + brotli) u `~/.fonts`, `fc-cache -f`; bez toga su naslovi stranice kupca i spiska u zamenskom fontu.
- **Naslovna:** `python3 tools/make_cover_wed.py src/T-naslovna-foto-271221.webp listing/cover-screen.png OUT.jpg 130,190,1450,1180` — `cover-screen.png` = kadar filma 9,6 s + traka statusa telefona (96 px). Ivica ekrana se seče na 3× iz zaglađene maske.
- **Videi:** `python3 tools/etsy_cut.py FILM CUT v1 '1.3,10.4,1;10.4,13.9,1' "0,2.6,A wedding invitation at their seat|2.6,7.0,One tap breaks the wax seal|7.0,10.4,Your names, your date, your place|10.4,13.9,Then your whole wedding website"` · `v2 '11.0,21.4,2.1;21.4,24.0,1;24.0,28.6,1;28.6,33.2,2' "11.0,21.4,Night falls while guests read|21.4,23.9,Guests reply right on the page|23.9,28.6,The lights come on for them|28.6,33.2,A seat is waiting for every guest"` → `compose_wed.mjs CUT/vN none listing/video-N.mp4` (12,6 s i 14,5 s, 1080×1920, 24 sl/s, BT.709, bez zvuka). Imena para čitljiva od ~5,7 s.
- **Pečat:** puca u trenutku dodira — CEO pečat sa inicijalima vidi se samo dok koverta leži (prvi ekran). Zato natpis uz krupnu kovertu glasi „One tap breaks the seal“.
- **Sveže oko 28. dec (2 od 2): naslovna 7, realizam naslovne 6, proizvod 6,5, ostale slike 6,5 → 7.** Ispod lestvice 8. Nalazi i radni nalog: DORADA, STATUS 28. dec.

## OTVARANJE, PAR I NASLOVNA — 28. dec 2026 popodne (razgovor sa Nikolom; zamenjuje „Pečat puca“ i naslovnu 271221 iznad)
- **Koverta (`table/make_art.py`):** ručno sečen obris, svetlo ispunjene koverte (`LIGHT`), senka ivice džepa na pismu, preklop sa podignutom ivicom, poleđina voska (`sealback`). `build_assets.py` traži /tmp/marble.ppm i zvukove (mogu da se uzmu iz `sound/`: evening→ambijent, bell→zvono, serenade→serenada).
- **Pokret (`design.js`):** pečat ostaje CEO i ide sa preklopom (nema pukotine ni patrljka); preklop i pismo se okreću u perspektivi; pozadina se zamuti kad je koverta blizu (`.t-soft`: mala kopija WebGL slike); dve senke na lanu; `OPEN` 5,1 s; zvuk voska na 1,24 s posle dodira.
- **Par na fotografiji:** izmišljen (HF Z-Image, seme 281201, `src/T-par-281201.webp`) → `assets/couple.webp` (proba, `samplePhoto`) i `src/par-za-sajt.jpg` (film ga stvarno pošalje servisu). U opisu piše da su Sofia i Luca i par izmišljeni.
- **Naslovna:** foto seme 281211 → `tools/env_on_table.py FOTO OUT` (naša koverta na sto) → `make_cover_wed.py … 330,130,1660,1127.5`.
- **Film:** redosled skrola je sada par → odbrojavanje → vikend → put → RSVP; `GUEST=1 film_wed.mjs OUT 24 0`. Videi: `v1 '1.3,10.4,1;10.4,13.8,1'`, `v2` isto kao pre.

## RUKA KONOBARA — 28. dec 2026, ~13:45 (Nikola: „JA ZELIM DA SE VIDI RUKA“, „svaki put kada kupac pokrene animaciju“) — zamenjuje sve ranije o ruci
- Snimci: HF Space `mcp-tools/wan-2-2-first-last-frame`, 3 s, 49 kadrova; prvi i poslednji kadar iz same stranice (`tools/hand_frames.mjs OUT X Y W H [wide]`). Telefon: `ruka3/` seme 281301 (896×896 od 256,1152). Računar: `ruka3s/` seme 281311 (832×640 od 480,512; ruka odozdo, jer je donja ivica i ivica slike).
- Obrada: `table/hand_layer.py` i `hand_layer_wide.py` → SLOJ (gore boja, dole providnost): samo ruka, koverta i senka, nikad sto iz snimka. Unutar obrisa providnost je uvek 1. Rukav je produžen do ivice slike; ulaz i izlaz su isti čvrst izrez koji se pomera.
- Stranica: `film()` u `design.js` crta sloj preko žive scene (WebGL); `WBDesign.arrived()` → „Watch the opening again“ čeka ruku pa otvara (`shared/wedding.js`). Bez snimka (štednja baterije, spora veza, „reduce motion“): koverta već leži.
- Film za listing: `GUEST=1 film_wed.mjs OUT 24 3.6`; `listing_images.py` ima `LEAD = 3.6`; `v1 '0.3,3.95,1;5.6,12.6,1;14.1,17.3,1'` (13,9 s), `v2 '14.6,25.0,2.1;25.0,27.6,1;27.6,32.2,1;32.2,36.8,2'`.

## 28. dec, 13:35-14:15 - sloj ruke 3 i prazan sto na početku
- `table/hand_layer3.py u|s OUTDIR` zamenjuje `hand_layer.py` i `hand_layer_wide.py`. Film ima TRI slike jednu ispod druge: boja, punoća, senka (pola veličine, levo). Koverta u ruci je naša oštra koverta položena u uglove iz filma; obris ruke je zaglađen; senka se računa. Pokretati jedno po jedno (memorija).
- Crtanje je u `highp`: sa `mediump` telefon nema dovoljno preciznosti za sliku visoku 2400 tačaka i pravi nazubljene ivice.
- Sto je prazan dok ruka ne donese kovertu: spor internet čeka; telefon koji ne pušta film sam pokazuje „Tap to open“, dodir dovodi ruku; rani dodir ubrzava ruku; okrenut ekran pušta drugi film; kartica u pozadini čeka. Koverta leži sama samo ako filma nema ili su animacije isključene.
- Provera: `node tools/start_check.mjs OUT` (9 stavki).

## 28. dec, 14:10-15:00 - RUKA JE FOTOGRAFIJA, NE FILM (zamenjuje sve slojeve filma iznad)
- Film ruke je izbačen (480 tačaka, tuđi komadići na rukavici, boja kao lan: delovalo je providno). `table/make_hand.py OUT` pravi `hand-back` (cela ruka i rukav), `hand-thumb` (palac ispred koverte), `hand-shade` (senka palca) i `hand-shadow` (senka ruke) iz `ruka4/ruka-281411.webp` (Z-Image-Turbo, seme 281411) i `ruka4/obris.png` (izrez isnet-general-use). Skriveni deo kažiprsta je dorađen u kodu.
- Pokret je u `design.js` (`bring`, `carried`): stranica nosi SVOJU kovertu sa inicijalima; ruka ulazi sa desne strane gosta, na telefonu i na računaru. `WBDesign.arr(sekunde)` je samo za alate.
- Provera `tools/start_check.mjs`. Film za listing ide po starom postupku; `film_wed.mjs` vodi ruku preko `arr`.

## 28. dec, 15:15-17:00 - RUKA JE OPET FILM, ALI PRED ZELENIM ZIDOM (zamenjuje fotografiju iznad: delovala je kao drška, bez pokreta)
- Snimci sa Nikolinog računara (Wan 2.2, prvi i poslednji kadar, 832x608, 49 kadrova): `table/ruka6/dolazak-puna-C.mp4` (seme 281603, od `1c-iznad.png` do `1-spustena.png`) i `pusta-puna-B.mp4` (seme 281602, od `1-spustena.png` do `2-koverta.png`). Postupak: `wan/README.md`, poslednji odeljak.
- Sklapanje: `python3 table/hand_film.py u|s DIR_C DIR_B 4 18 OUT` (kadrovi kao PNG). Naša koverta je položena u uglove iz filma, prorez između prstiju i papira je zatvoren, na računaru je dovršen kažiprst. Tri slike jedna ispod druge: boja, punoća, senka. Uz film ide json sa mestom pečata, da inicijali putuju sa kovertom.
- `table/check_solid.py DIR H` meri rupe u svakoj slici. Jedine su u slikama 87-89, kada prsti puštaju papir (pravi razmak).
- Stranica: `film()` u `design.js`. Odsečen film nestaje odmah; samo prirodni kraj se pretapa u kovertu sa stranice. Promeni `?v=` filma kad se film promeni.
- Provera: `tools/start_check.mjs OUT`, `tools/hand_look.mjs OUT "sekunde" u s`.
- Film za listing: `GUEST=1 film_wed.mjs OUT 24 3.9`, `LEAD = 3.9`; `v1 '0.3,3.88,1;5.9,12.9,1;14.4,17.6,1'` (13,8 s), `v2 '14.9,25.3,2.1;25.3,27.9,1;27.9,32.5,1;32.5,37.1,2'` (14,5 s).

## 28. dec, 17:05-18:00 - RUKA: PRSTI IZNAD KOVERTE (Nikola: „gornji prsti na ruci iznad koverte nestaju i stvaraju se“)
- Tri uzroka: (1) beli vrh noža uz rukavicu izgledao je kao prst; (2) pri puštanju kažiprst je izlazio iznad gornje ivice koverte; (3) na širokom ekranu koverta leži položenije od ruke, pa je iznad ugla virio odsečen prst.
- `table/clear_place.py` sklanja viljušku i nož sa gostovog mesta (`art/scena-u.png`, `art/scena-s.png`). Pribor se tu ne vraća.
- `hand_film.py`: otvorena ruka tone (`SINK`) i cela je ispod papira (`under`); na širokom ekranu ruka se poleže koliko i koverta (`follow`). `MEASURE=1 python3 hand_film.py ...` ispisuje koliko šta prelazi gornju ivicu (posle `SINK` mora biti ispod nule, osim palca).
- Pregled pre slanja: SVI kadrovi jedan za drugim u veličini gosta, na telefonu I na širokom ekranu; tek onda uvećano i merenje.
- Promenjeni su i `preview.jpg` i slike 2-8 i 10 listinga (isti čist sto).

## 28. dec, 22:00-23:00 - TREPTAJ I TANJENJE RUKE (poslednja dorada ruke; dalje se ne dira bez nove reči)
- Treptaj desno od koverte: u `hand_film.py` je petlja povlačenja ruke slala visinu .25 i za kovertu, pa je njena senka u poslednja 4 kadra skočila za 131 nivo. Sada je visina 0.
- Prelaz film -> stranica: senka se predaje postepeno (`uS` u šejderu, 600 ms), pa se papir pretopi. Provera: razlika susednih kadrova filma stranice oko koverte (srednja <= 1,7; ranije 3,8).
- Tanjenje na širokom ekranu: `follow()` je spljoštavao ruku zajedno sa kovertom. Sada ruka ima jednu veličinu od početka do kraja.
- Uzorni `giftsUrl` izbačen; opis: „a place kept for them at the table“.

## 31. dec 2026 - Save the Date, slika 6 (`listing-std/slike/06-night.jpg`) ispravljena
- Kvar: na prvom telefonu, umesto naslova „Counting the days“, narandžast pravougaonik. `framed()` u `tools/std_images.py` pravi traku sa satom razvlačenjem prva 3 reda snimka, a kroz njih je u kadru 14,2 s prolazila tanka terakota crta ispod naslova.
- Ispravka: prvi telefon je sada kadar 14,04 s (ceo naslov se vidi, u prva 3 reda je samo čist papir). `framed()` nije menjan. Kadar 14,08 s već seče naslov, pa se razvuku slova: posle svake promene sekunde pogledati traku sa satom u punoj veličini.
- Film je snimljen ponovo (`GUEST=1 film_std.mjs OUT 24 3.9`, isti zamrznut sat, 164 dana), pa `ONLY=06 std_images.py`. Razlika prema staroj slici postoji samo unutar prvog telefona (x 319-912, y 447-1831); ostatak je isti piksel u piksel.
- Na Etsy-ju je do zamene i dalje stara slika.
