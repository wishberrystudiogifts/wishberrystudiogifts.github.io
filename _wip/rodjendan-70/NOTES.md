# 70th „The Long Lunch" — radne beleške (priprema bez umetnosti, 6. dec 2026, Opus agent)

Koncept PRIHVAĆEN: Nikola, 6. dec 2026 u 21:24 — „prihvatam za koncept. Sutra ćeš imati računar u toku dana“ (pokriva i muško ime na naslovnoj / žensko na drugoj slici i „omiljenu uspomenu“).
Grana: `rodjendan-70-wip` (iz `main` f32f297). `main` i živi sajt NISU dirani.

(Beleške se dopunjuju tokom rada; završni pregled je na kraju fajla.)

## PRIPREMA BEZ UMETNOSTI — gotovo 6. dec 2026 (Opus 5.5, pomoćni agent)
- **Proizvod:** `product/birthday-70-invitation-1-2026-12-06/` · ključ `birthday-70-1` · stranica kupca `personalize-qobu.html` · probna porudžbina (lokalno / preview) `1000000971`.
- **Registracija:** `shared/config.js` (mode hash, ulaz qobu) · `service/config.json` (rsvp true, listingIds [], mock 1000000971) · `video/videomaker.js` (SAMO dodat šablon `birthday-70-1`, osnovni video `birthday-70-1-a-base.mp4` JOŠ NE POSTOJI — pravi se posle umetnosti; geometrija ista kao 60th/50th) · `404.html` i nove stranice `config.js?v=20261206a`.
- **Fontovi (SIL OFL 1.1, npm @fontsource 5.3.1, LICENSE u `fonts/`):** Sorts Mill Goudy (normal + italic), La Belle Aurore, Marcellus; rezerva Italianno u `tools/fonts-reserve/` (nije na stranici). Nijedan nije u Registru fontova (Marcellus SC iz Božića 2 lice A je druga porodica i ostaje slobodan). TTF za alate: `tools/fonts-ttf/`.
- **Spisak uspomena (najmanja izmena zajedničkog koda):** `shared/rsvp.js` dobio dve opcije — `WBRsvp.event({ words: 'memory' })` (link domaćina nosi `&w=memory`) i `WBRsvp.form({ wishPlaceholder })`; stranica domaćina sa `&w=memory` skuplja uspomene pod „Memories from your guests", red gosta ih ne ponavlja, „Copy the list" ih ima, pravna rečenica „names and memories". Servis, API i baza NEPROMENJENI (isto polje `wish`, 200 znakova). Bez `w` sve je kao pre (LAB/60th/50th). `rsvp.js`/`rsvp.css` `?v=20261206a` u `guests.html` i na stranicama 70th.
- **Nove provere** (`service/tools/check-consistency.mjs`): (1) gost traži uspomenu ⇔ kupac traži link domaćina sa `words: 'memory'`, i takve stranice moraju učitati `rsvp.js?v=20261206a`+; (2) finale 70th: kraj poslednjeg poteza (`STROKES`, `FINALE` u invite.js) = trenutak pune grane u invite.css, limun / kontura / odsjaj isti u oba fajla, sve gotovo pre 4,5 s. Obe provere probane namernom greškom (padaju kako treba).
- **Nov test:** `service/test/rsvp-memory.test.mjs` (14 provera, telefon 390 px; u `run-all.mjs`).
- **Testovi:** `npm test` — 143 API + 82 pregledač + 58 spisak + 19 telefon (LAB) + 14 uspomene + 11 primer = **327/327**, `check-consistency` u redu (napomena: prazan listingIds — očekivano).
- **Finale u kodu:** grane u 6 poteza po grani (2,75–3,95 s posle dodira; meka maska klizi, slika stoji — samo transform), pa pun crtež; limun kontura 3,8 → žut 3,95–4,25 (scale .96→1); odsjaj sunca preko pločica 3,95–4,45; tekst 4,5, dugmad 5,3. Senke lišća: jedna pločica 512 px, multiply .22, 14 px / 9 s, jedno drhtanje pri sletanju (1,0 s), mirne kod reduced motion. Listovi na stolu: pomeranje 8–10 px + 10–12° za 350 ms. Bez čestica.
- **Ispravke posle pogleda na kadrove:** red „1:00 … · 2:00 … · 4:00 …" se lomio usred „Lunch / is served" → delovi drže reči zajedno, lomi se samo na tački; `breakAtDot` sada i za raspored i za tačku na POČETKU reda (najduži tekst je dao „· HOSTED BY …"); odsjaj preko cifara blaži (.55).
- **Kadrovi za pregled:** `/home/claude/out-70/frames/` (01-landing, 02-stamp, 03-card-exit-20-35-50-65, 04-mid-finale, 05-final-wide, 06-final).
- **Manifest za umetnost:** `ART-MANIFEST.md`. **Nacrt listinga:** `out/listing-tekst.txt` (NACRT — čeka pregled).
- **Alati** (iz 50th, imena *_70): `serve_series.sh` (60/50/70 u direct), `frames_series.js` (FMT=png, NAME=Margaret), `editor_check_series.js`, `preview_jpg.js`, `render_series.js` (fontovi 70th), `make_placeholders_70.py`; `build_*_70.py`, `make_listing_70.py`, `make_start_here.py`, `make_package_series.py` su JOŠ na paleti/fontovima 50th — prepraviti u umetnosti / završetku.

## Kako nastaviti — umetnost (pon 7. dec, nov razgovor, prva poruka „70th umetnost", Fable 5.2)
1. PRAVILA 0, STANJE, DORADA 70th; `add_repo` → `git clone --branch rodjendan-70-wip`; ovaj fajl + `ART-MANIFEST.md`.
2. Računar uključen (ComfyUI): scena uspravna + široka, pečatnik, listovi + cvet, (po potrebi) limun za konturu; grane i pločice (ComfyUI ili crtež u alatu — bez cifara).
3. `build_envelope_70.py`, `build_face_70.py`, `build_assets_70.py` (polazište verzije 50th) → `assets/` ISTA imena i veličine.
4. `serve_series.sh` → `FMT=png frames_series.js … port|land` → pogledati; `check-consistency`; commit + push grane posle svake celine. Razgovor se završava čim je umetnost sačuvana (kočnica 5 % Fable dela).

## Ostaje posle umetnosti (Opus, „70th završetak")
Videi jednom (osnovni `video/birthday-70-1-a-base.mp4` sa MEASURE + provera šablona, fajl 05, listing video) · 10 slika (naslovna bez teksta, Thomas; 2. Margaret; slika spiska uspomena) · START-HERE · paket 01–05 · preview.jpg · sveže oko (najviše 2) · testovi · `main` uz Nikolino „da" · provera uživo · Etsy (Nikola klikće) · listing ID u `service/config.json` → `birthday-70-1`.listingIds · registri/Galerija/PROIZVODI/STANJE/Dnevnik.
