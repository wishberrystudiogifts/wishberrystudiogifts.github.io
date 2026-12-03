# 50th „Fifty & Fabulous" — radne beleške i BRIF ZA UMETNOST (Fable, sub 5. dec posle 19:00)

Počelo: čet 3. dec 2026 u 13:28 (Opus 5.5, razgovor „Priprema 50th bez umetnosti"). Cilj: Fable u subotu radi SAMO umetnost.
Pravac odobrio Nikola 3. dec u 13:31 („Da, prihvatam" — blush somot, šampanjac, disko-kugla, „Fifty & Fabulous"; wow = „Oba, kratko": čep pukne, pa disko-svetla). Čaše: visoke flaute (Nikola, 14:20).
Isti tekst je dokument projekta „DORADA 50th Fifty and Fabulous - stanje rada" (kopija ovog fajla; grana je izvor). Koncept serije (potpis), eRank i konkurencija: „DORADA Rodjendanska pozivnica - stanje rada" §1–§3, §6.9 i §6.14.

## Za Nikolu (čeka reč)
1. ~~60th preview.jpg na `main`~~ — Nikola 3. dec u 14:20: „da“ → pušteno na `main` (b6dc3ed); uživo 14:26: `assets/preview.jpg` 200, image/jpeg, 1200×630, SHA-256 isti kao fajl (145222ad…), og:image pokazuje na njega.
2. ~~Kupe-čaše ili flaute~~ — **ODLUKA Nikola 3. dec u 14:20: FLAUTE** (roze šampanjac u visokim flautama; kupe i kanta su NYE).
3. ~~Subota posle 19:00: kalendar~~ — upisano (sub 5. dec 19:10–22:30, podsetnik dan ranije i 30 min pre).

## Kako nastaviti u novom razgovoru (Fable 5.2, subota posle 19:00)
1. Pročitati PRAVILA 0, STANJE, ovaj fajl (i DORADA Rodjendanska §6, §7 po potrebi), PIPELINE §12 (Zauzeti koncepti, Registar fontova, Registar koverti) na kanvasu.
2. `add_repo` wishberrystudiogifts/wishberrystudiogifts.github.io (push) → `git clone --depth 1 --branch rodjendan-50-wip`.
3. Računar uključen (ComfyUI) — Nikola napiše „Dodaj folder i dodaj repozitorijum" i „možeš koristiti comfy".
4. Ovaj fajl → „Šta Fable pravi" redom; posle svake celine commit + push grane (PRAVILA 0 §9).

## ŠTA JE GOTOVO (Opus, 3. dec) — ne raditi ponovo
- **Stranica gosta** `product/birthday-50-invitation-1-2026-12-03/` (index.html, invite.js, invite.css): ključ `birthday-50-1`, potpis serije (pad koverte, kap, pečatnik, otvaranje, kartica polegnuta → okret), **novo finale: POP (čep izleti iz donjeg desnog ugla preko kartice i izađe gore, 9 kapi pene) + DISKO (22 tačke svetla pređu preko scene i kartice s leva na desno, sloj iznad kartice, `mix-blend-mode: screen`; jedna jaka tačka 3,25–3,95 s na broju; svetlo preko folije 3,3 s)**. Vremenska osa ista kao 60th (tekst 4,5 s, dugmad 5,3 s) → video šablon i lični video rade sa istom geometrijom. Rečnik 50th (prvi red, „Fifty & Fabulous", Jennifer, „party", „have a glass of bubbly for me", kalendar „party").
- **Stranica kupca** `personalize-f5zq.html`: svi predlozi na dodir za 50th (prvi red ×4, rukopisna linija ×4: Fifty & Fabulous · Cheers to Fifty Years of · Fifty, Flirty & Thriving · The 50th Birthday of; veče, dress code „Glam it up!/Dress to sparkle", napomena „Bring your dancing shoes"), boje forme tamna ruža #6B2A44 + zlato. Najduži tekst staje (7 px), link se pravi, štampa radi.
- **Spisak odgovora** uključen: `service/config.json` → `birthday-50-1` rsvp: true, listingIds [] (upisati broj odmah posle objave); forma gosta „A birthday wish for …".
- **Registracija:** `shared/config.js` (mode hash, ulaz f5zq), `video/videomaker.js` (SAMO dodat šablon `birthday-50-1`, osnovni video `birthday-50-1-a-base.mp4` — JOŠ NE POSTOJI, pravi se posle umetnosti), `404.html` i nove stranice `config.js?v=20261203a`.
- **Nova provera** u `service/tools/check-consistency.mjs`: svaki proizvod mora imati `assets/preview.jpg` 1200×630 i og:image na nju — našla je da **60th na sajtu NEMA preview.jpg** (link u WhatsApp-u bez slike). Popravka (preview.jpg za 60th) je na `main` od 3. dec 14:2x (b6dc3ed), proverena uživo.
- **Testovi 313/313** (143 API + 82 pregledač + 58 spisak + 19 telefon + 11 primer) — 3. dec u 13:5x.
- **Tekst listinga** `out/listing-tekst.txt` (naslov, 13 tagova po eRank-u 3. dec, opis 5.274 znaka, alt tekstovi, plan slika). Rečenice o sceni i licu proveriti posle umetnosti.
- **Alati** (port 8771; `NODE_PATH=/opt/npm-tools/node_modules`): `serve_series.sh` (lokalni sajt, 60th i 50th u režimu direct) · `frames_series.js FOLDER OUT port|land` (kadrovi u tačnim trenucima) · `editor_check_series.js FOLDER ENTRY OUT` · `preview_jpg.js FOLDER OUT.jpg` (og slika 1200×630) · `render_series.js` (video kadar po kadar) · `video_check_50.js` · `listing_shots_50.js`, `listing_scenes_50.js`, `make_listing_50.py` (10 slika listinga; TEKST GOTOV, boje/fontovi još 60th) · `make_start_here.py birthday-50-1-hash OUT.html f5zq` + `render_start_here.py` · `make_package_series.py` (NAME=50th-Birthday-Invitation PEN="rose gold, black or gold") · `from60/` = alati umetnosti 60th kao polazište (koverta, lice, isecanje, scena, assets, storyboard).

## ZAMENE (placeholder) koje Fable menja — ISTA imena i veličine fajlova u `assets/`
| fajl | sada | treba |
|---|---|---|
| bg.jpg (1152×2048), bg-land.jpg (1728×1296) | 60th sto | blush somot, roze šampanjac u visokim flautama, flaša uspravno (bez kante), božuri, disko-kugla — prazno mesto za kovertu |
| env-*.webp/png | 60th slonovača/bordo | koverta boje šampanjca, postava (predlog: blush sa zlatnim art-deko zracima), vosak roze-zlatni, 50 u art-deko zracima (ne lovor — lovor je 60th) |
| env-sprig.webp | ruzmarin | ništa ispod pečata ILI mala grančica gipsofile / pera — po sceni (Samokontrola 4: detalj sa stola) |
| drop.webp | bordo kap | roze-zlatna kap (u `from60/build_assets_toast.py` boja 128,18,36 → nova) |
| stamp.webp | mesing + orah | svoj pečatnik (predlog: zlatna glava, drška od ružičastog mermera/akrila) |
| cork.webp (120×120) | NACRTAN | pravi čep šampanjca (ComfyUI, beli sto → isecanje) |
| spray.webp, spot.webp, glint.webp | izračunati | doterati boju (disko tačke: malo hladnije bele/blago duga) i veličine |
| front-a.jpg, print-a.jpg, thumb-a.jpg, foil.webp | 60th lice | LICE 50th: šampanjac karton, roze-zlatna folija 50 (art deko), rukopis „Fifty & Fabulous" |
| preview.jpg | 60th | `tools/preview_jpg.js birthday-50-invitation-1-2026-12-03 …` posle umetnosti |
| fonts/ + @font-face u invite.css + FACE_FONTS u invite.js | 60th (Gloock, Monsieur La Doulaise, Forum) | svoja tri fonta, SIL OFL, VAN Registra fontova (PIPELINE §12) |
Boje u invite.css (`.cbtn`, `.hint`, lice `.itop .scr .title …`, `#stage` pozadina #0d0a09, `.veil` #0a0706) i u START-HERE `dark=` — uskladiti sa paletom.

## Šta Fable pravi (redom; procena ≤ 5 % Fable dela + Opus za mehaničko)
1. ComfyUI: scena uspravna 1152×2048 + široka 1728×1296 (prompt kao 60th `scena-u`, ugao ~45°, prazno mesto na somotu u donjoj polovini); čep šampanjca; pečatnik; (po potrebi) božur/detalj ispod pečata.
   - PAZI (Zauzeti koncepti): NYE „Ponoć" već ima kupe-čaše, kantu sa šampanjcem i zlatne konfete na crnom mermeru. 50th mora da se čita drugačije: **blush somot (ne mermer), božuri, disko-kugla, roze šampanjac u VISOKIM FLAUTAMA (odluka Nikole 3. dec 14:20)**; bez kupa, kante sa ledom, konfeta i varnica. Flaša može da stoji uspravno na stolu (bez kante) — čep iz finala „izleti" iz nje van kadra.
2. Koverta + pečat (`from60/build_envelope_toast.py`, parametri boje/postave/motiva) → `assets/env-*`.
3. Lice (`from60/build_face_toast.py` kao polazište) → face-bg, face-foil, face-sample, face-writein (verzija za upisivanje: štampani naslov, 50, „Fifty & Fabulous"; linije za ime, datum, vreme, mesto, RSVP).
4. `from60/build_assets_toast.py` (prepraviti: GLASS → CORK; boja kapi) → assets; fontovi; boje CSS.
5. Kadrovi: `frames_series.js` (port i land; 2.5, 2.7, 2.95, 3.3, 3.6 s posle dodira) — proveriti da čep ne pokriva broj, da disko tačke ne izgledaju kao prašina/konfete (Zauzeto!), da tekst staje.
6. Posle izgleda (Opus može): osnovni video (`render_series.js`, FILL 1.8, X264_EXTRA=bframes=0, MEASURE) → `video/birthday-50-1-a-base.mp4` + izmeriti geometriju i ispraviti šablon samo ako se razlikuje; fajl 05 i listing video; START-HERE; paket 02–04; snimci (`listing_shots_50.js`, `listing_scenes_50.js`, v-kadrovi iz videa na 2.6 / 6.5 / 9.0 s); 10 slika (`make_listing_50.py` — prva BEZ teksta, broj 50 čitljiv na 190 px); preview.jpg; testovi; sveže oko (najviše 6–8 kadrova).
7. Objava ned 6. dec: `main` uz Nikolino „da" → provera uživo → Nikola klikće Etsy (veština etsy-objava) → listing ID u `service/config.json`.

## Dnevnik rada (vremena sa sata)
- 13:28 — početak; PRAVILA 0, STANJE, DORADA, STALNE BELEŠKE pročitani.
- 13:30 — eRank 5/5 (dnevna kvota potrošena na 50th): 50th birthday invite 103 (konk. 16.697) · 50th birthday party 105 (58.956) · 50 and fabulous 34 (8.765) · 50th birthday party invitation < 20 · milestone birthday invitation < 20. (1. dec: 50th birthday invitation 798 / 20.306.)
- 13:31 — Nikola: wow „Oba, kratko", pravac „Da, prihvatam".
- 13:33–13:48 — stranica gosta i kupca, finale u kodu, zamene, registracija, preview provera; testovi 313/313; grana `rodjendan-50-wip` 1f347c0; Dnevnik (unosi 3. dec 03:46–03:48 i 13:28–13:48), STANJE, dokument projekta.
- 14:20 — Nikola: „da“ (60th preview na `main`) i „flaute“. 14:2x — `main` b6dc3ed (preview.jpg 60th + provera u check-consistency); Pages build uspeo; uživo 200, 1200×630, SHA isti. Opis listinga: „champagne on ice“ → „pink champagne in tall flutes“.
