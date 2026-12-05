# 50th „Fifty & Fabulous" — radne beleške (umetnost 5. dec Fable; ZAVRŠETAK 5. dec Opus — SPREMNO ZA OBJAVU)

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

## UMETNOST — URAĐENO sub 5. dec 2026, 19:11–19:50 (Fable 5.2, razgovor „Šta imamo od rada za Fable“)
**Stanje: umetnost je u `product/birthday-50-invitation-1-2026-12-03/assets/` i na stranici; testovi 313/313 (143 + 82 + 58 + 19 + 11), `check-consistency` u redu. `main` i živi sajt NISU dirani. Ostaje korak 6 i 7 (videi, slike listinga, START-HERE, paket, tekst listinga po eRank-u, sveže oko, objava).**

### Šta je izabrano (i zašto)
- **Fontovi (SIL OFL, van Registra):** Bodoni Moda (broj 700 u slici; ime 600 na stranici) · Parisienne (rukopisna linija, napomena, „You’re invited“ na koverti) · Tenor Sans (verzal, dugmad). TTF za alate: `tools/fonts-ttf/` (iz npm @fontsource, woff2 → ttf; treba `pip install brotli`). Na stranici: `fonts/` (latin + latin-ext), @font-face i FACE_FONTS zamenjeni.
- **Paleta:** tamna ruža #6B2A44 / #5E2340 / #74304E (tekst), roze-zlatna #B9776A (ukras), pozadina #0f0a0c, dugme „I’ll be there“ #F9EBE4.
- **Scena (ComfyUI, `output\rodjendan50-5dec\`):** uspravna `scena3-u_00001_` (natpis na etiketi flaše uklonjen — `tools/fix_label.py`), široka `scena3-s_00001_`. Blush somot preko cele slike, dve visoke flaute roze šampanjca, flaša uspravno, božuri u zlatnoj vazi, disko-kugla, roze pero, tačke svetla od kugle. Kopije: `src/`.
  - **Pouka za promptove (upisati u PIPELINE):** „velvet tablecloth“ + „table“ + „party“ daje ceo sto sa stolnjakom koji visi i balone (1. i 2. tura — neupotrebljivo: donja polovina je zavesa). Radi: BEZ reči table/tablecloth/party — „The entire image, from the bottom edge to the top edge…, is one continuous flat surface of … velvet … runs out of the frame on all four sides“ + „Close-up still life photograph“. Pun tekst promptova: dole.
- **Koverta (`tools/build_envelope_50.py`):** biserni šampanjac papir (bez „laid“ linija — to je 60th), postava blush sa zlatnim art-deko lepezama (izračunato), roze-zlatni vosak, **50 u vencu kratkih zraka** (Bodoni Moda 700), ispod pečata **roze pero sa stola** (`env-sprig.webp`; `SPRIG=out/layers/pero.png`, FLEN 165, FDEG 47).
- **Lice (`tools/build_face_50.py`):** topao beli pamučni karton, roze-zlatna folija: **50 ispred sunca koje izlazi** (art-deko zraci sa linije horizonta; „EST.“ ispod), dvostruki okvir sa stepenastim uglovima (okvir ≥ 0,3 in od ivice — Samokontrola 6). Zone teksta iste kao 60th → geometrija stranice i videa ista. `out/face/` (face-bg, face-foil, face-sample, face-writein).
- **Rekviziti:** čep `cep_00001_` (isecanje `cut_props_50.py white` sa `CUT_SMOOTH=0.035` — skida senku; zatim čišćenje sivog ostatka), pečatnik `pecatnik_00001_` (roze mermer + roze-zlatna glava), pero `pero_00002_` (crna pozadina → `cut_props_50.py feather` → `upright_feather.py`). Isečeno: `out/layers/`.
- **Disko-tačke:** `spot.webp` mekši, a u `invite.js` veće i slabije (z 56–104, providnost 0,28–0,52) — da se čitaju kao svetlo, ne kao konfete/sneg (Zauzeto).

### Kako ponoviti (redom)
```
T=_wip/rodjendan-50/tools; F=$T/fonts-ttf; U=<folder sa slikama iz ComfyUI>
python3 $T/cut_props_50.py white $U/pecatnik_00001_.png stamp.png
CUT_SMOOTH=0.035 python3 $T/cut_props_50.py white $U/cep_00001_.png cork.png      # + čišćenje (vidi dnevnik 19:28)
python3 $T/cut_props_50.py feather $U/pero_00002_.png pero-raw.png && python3 $T/upright_feather.py pero-raw.png pero.png
SPRIG=pero.png python3 $T/build_envelope_50.py ENV $F
python3 $T/build_face_50.py FACE $F
python3 $T/fix_label.py $U/scena3-u_00001_.png scena-u.png 657 484 752 562 748 506 764 536
python3 $T/build_assets_50.py ENV FACE scena-u.png $U/scena3-s_00001_.png stamp.png cork.png product/birthday-50-invitation-1-2026-12-03/assets
bash $T/serve_series.sh && NODE_PATH=/opt/npm-tools/node_modules node $T/frames_series.js birthday-50-invitation-1-2026-12-03 OUT port
NODE_PATH=/opt/npm-tools/node_modules node $T/preview_jpg.js birthday-50-invitation-1-2026-12-03 product/.../assets/preview.jpg
```
(Gotovi isečci su već u `out/layers/` — koraci isecanja se mogu preskočiti.)

### Promptovi (ComfyUI, Z-Image-Turbo, 8 koraka) — 3. tura, ona koja radi
- **scena3-u (1152×2048):** Close-up still life photograph, the camera looks steeply down at about sixty degrees. The entire image, from the bottom edge to the top edge and from the left edge to the right edge, is one continuous flat surface of smooth dense dusty blush pink velvet, even and matte like the lining of a jewelry box. The velvet surface is the only ground in the picture and it runs out of the frame on all four sides. The lower two thirds of the image show only this smooth empty velvet in sharp focus, with three small soft round spots of warm light lying on it. In the top quarter of the image, standing on the velvet: two tall slender crystal champagne flutes filled with sparkling pink rose champagne with fine rising bubbles, one dark glass bottle of rose champagne with rose gold foil around the neck, a low lush arrangement of blush and pale pink peonies in a small gold vase, one soft blush pink feather lying on the velvet, and one small silver mirror disco ball resting on the velvet, catching the light. Dim evening light, warm lamplight from the upper left, the far velvet at the very top of the image falls into soft warm shadow with a few out-of-focus golden lights. Shallow depth of field. Glamorous, feminine, luxurious, moody, photorealistic editorial magazine photograph, 50mm lens, vertical composition. The picture shows only the flat velvet surface, the two flutes, the bottle, the peonies, the feather and the mirror ball.
- **scena3-s (1728×1296):** isto, sa „The center and the whole lower half of the image show only this smooth empty velvet…“, „In the upper left corner … bottle … two flutes“, „In the upper right corner: … peonies … feather … disco ball“, „wide horizontal composition“.
- **cep (1024²):** Studio product photograph of one single natural champagne cork, the classic mushroom shape with a wide rounded top and a narrower base, light tan cork with fine natural texture, lying on its side at a slight diagonal, seen from a slightly high angle … Pure white seamless background … The picture shows only the cork. (Od tri, dva imaju slova na dnu — birati onaj bez.)
- **pecatnik (1024²):** Studio product photograph of one single luxurious wax seal stamp tool: a turned handle of polished deep rose pink marble with fine white veins and a polished round rose gold metal head, standing perfectly upright with the rose gold head down … high angle of about sixty degrees … Pure white seamless background …
- **pero (1024²):** Studio product photograph of one single small soft blush pink ostrich feather with a fine curved quill and long fluffy wispy barbs, lying flat, photographed from directly above … Pure black seamless background … (Crna pozadina: providnost pramenova iz svetline.)

### ComfyUI 5. dec (brzina)
1024² = 15 s · 1152×2048 = 54 s · 1728×1296 = 48 s. Promena prompta: 26 s (scena → čep), ~100 s (čep → pečatnik, pečatnik → pero), ~250 s (pero → scena) — i dalje se oba modela učitavaju cela pri promeni; ništa nije menjano. Comfy Desktop je pri otvaranju pisao „Downloading update…“. Brisanje reda: crveno dugme pored „queued“. Nikola je za to vreme radio u Excel-u — pre klikova pozvati `computer_open_application` (prozor mora biti napred) i odmah otpustiti ekran.

### Samokontrola (PIPELINE §12) — 5. dec
1 ✓ (ništa „isto kao prethodni“: papir, postava, vosak, motiv pečata, pečatnik, detalj pod pečatom, lice, fontovi, finale — svoje; zajedničko je samo potpis serije) · 2 ✓ fontovi van Registra, latin-ext učitan · 3 ✓ poređeno sa 60th (lovor/bordo/slonovača ↔ zraci/roze-zlato/šampanjac) · 4 ✓ pero i zraci (pečat ↔ lice) · 6 ✓ 50 čitljiv na 190 px; okvir 92 px = 0,31 in · 9 ✓ koverta pogledana 1:1; dolazak = potpis serije · 10 ✓ (kod serije nepromenjeno) · Zauzeto ✓ bez kupa, kante, konfeta, varnica; NYE je crni mermer.
**Šta bi Nikola prvo zamerio (moja ocena):** (a) somot je „lomljeni“ (crushed) — model ga tako crta i kad se traži mat; čita se kao somot i fotografija je uverljiva, ali nije gladak pliš iz brifa; (b) broj 50 na pečatu je na telefonu sitan dok kamera ne priđe (isto kao 60th); (c) disko-tačke su meke kockice svetla — u pokretu proveriti na videu da ne liče na sneg.

### Ostaje (novi razgovor, Opus 5.5 — mehaničko; reč „50th završetak“)
1. Osnovni video `video/birthday-50-1-a-base.mp4` (`render_series.js`, FILL 1.8, bframes=0, MEASURE) + provera šablona; fajl 05; listing video — videi JEDNOM, kadar po kadar.
2. `make_listing_50.py`, `make_start_here.py`, `listing_shots_50.js`: boje i fontovi su još 60th → zameniti (Bodoni Moda / Parisienne / Tenor Sans iz `tools/fonts-ttf/`, paleta gore); 10 slika (prva BEZ teksta: scena + telefon sa otvorenom pozivnicom + koverta sa pečatom 50 i perom; 50 čitljiv na 190 px).
3. START-HERE (01), paket 02–04 (`face-writein` je gotov u `out/face/`), `make_package_series.py`.
4. `out/listing-tekst.txt`: uporediti 13 tagova sa eRank-om od 4. dec (STANJE); rečenice o sceni i licu uskladiti (blush velvet, pink champagne in tall flutes, peonies, disco ball, feather; rose-gold foil 50 with art-deco sunburst).
5. Sveže oko (6–8 kadrova, najviše dvaput). Računar: folder `10-Pozivnica-50-rodjendan` (`3-izvor` popunjen 5. dec).
6. Objava: `main` uz Nikolino „da“ → provera uživo → Nikola klikće Etsy → listing ID u `service/config.json` → Registri u PIPELINE §12 (fontovi, koverte, zauzeti koncepti), Galerija, PROIZVODI, STANJE, Dnevnik.

## ZAVRŠETAK — sub 5. dec 2026, 20:13–21:05 (Opus 5.5, razgovor „50th završetak") — SPREMNO ZA OBJAVU
**Stanje: proizvod gotov na grani `rodjendan-50-wip` (68fcd3d), testovi 313/313, `check-consistency` u redu; `main` i živi sajt NISU dirani. Računar: `10-Pozivnica-50-rodjendan\1-listing` (10 slika, listing-video.mp4, listing-tekst.txt, PROCITAJ.md) i `2-fajlovi-za-kupca\novi-recept` (01–05); `3-izvor\lice-primer.jpg` i `alati.zip` osveženi.**

### Urađeno
1. **Osnovni video** `video/birthday-50-1-a-base.mp4` (render_series.js, FILL 1.8, bframes=0, MEASURE, bez teksta i dugmadi — extraCss `.itxt *{visibility:hidden!important}.crows,.choice{display:none!important}`). Geometrija izmerena na svakom kadru: kartica 1036,802 × 1451,522 na (21,604; 142,086) od 7,5667 s — ISTA kao 60th → šablon `birthday-50-1` u videomaker.js ostaje nepromenjen. Tečnost: 0 skokova (sva tri videa). `render_series.js` sada proverava fontove 50th.
2. **Fajl 05** (1080×1920, FILL 1.8, primer podataka) i **listing video** (1920×1080, FILL 1.4), dugmad sakrivena. Lični video kroz stranicu kupca (`video_check_50.js`): 4,6 s, bez greške, tekst na mestu.
3. **Slike listinga (10)** — `make_listing_50.py` prebačen na paletu i fontove 50th (Gl = Bodoni Moda, Fo = Tenor Sans, Mo = Parisienne; #6B2A44, #B9776A, #FBF1EA). Naslovna bez teksta, 50 čitljiv na 190 px (provereno).
4. **START-HERE** (alt tekst usklađen sa licem; fit 14,02 pt / dugme 20,25 pt, isto kao 60th) i **paket 01–05** (0,27 / 2,30 / 1,11 / 3,33 / 4,20 MB).
5. **Tekst listinga** konačan (`out/listing-tekst.txt`): naslov 98 znakova („Animated" → „Digital"), 13 tagova po eRank-u od 4. dec (izbačeni fiftieth birthday, 50th cocktail party, disco party invite, cocktail invitation, animated invitation), opis 5.375 znakova (scena: biserna koverta sa roze perom; lice: topao beli karton, 50 iz art-deko sunca, stepenasti okvir; Est. 1977), alt 1, 2, 6 usklađeni.
6. **preview.jpg** ponovo napravljen.

### Ispravke posle svežeg oka (dva pregleda, najviše dva — PRAVILA 0 §3)
- **Disko-svetla:** prva verzija (velike meke mrlje) → sveže oko 1: „liči na sneg" (Zauzeto: Božić). Druga (lukovi sitnih tačaka) → sveže oko 2: „šljokice / lampice". **Nikola ~21:00 izabrao C: srednji topli ovali** (`make_spot_50.py`, soft 0,22; 15 grupa po 2–3 ovala, 17–27 px, toplo / zlatno / lila / roze preko hue-rotate; samo na stolu i kartici, ne u vazduhu iznad).
- **Čep:** bio IZA kartice (z 6 < kartica 7) — sad `.pop` z 8, veći (62/70), let 0,75 s, kratak trag (dve senke 12 i 24 ms, blur) → čita se kao let.
- **Koverta u širokom kadru maslinasta** (veo je tamnio kovertu) → veo ispod koverte (z 1) i topliji (#170a12); koverta ostaje šampanjac.
- **Usamljena tačka** na kraju reda „RSVP … ·" kad se red prelomi → `breakAtDot()` u invite.js: tačka postaje prelom reda (jedan tekstualni čvor, video čita isto; `.rsvp` white-space: pre-line). **ISTA GREŠKA verovatno postoji na 60th (živ) — popravka uz Nikolino „da" za `main`.**
- **Naslovna: kartica i telefon pokazivali dve različite žurke** (Boston/Anna & David vs Miami/Mike) → lice-primer (`build_face_50.py`) sada ista žurka kao telefon i videi (17. april, The Rooftop, Miami, Mike & the kids).
- Slika 2: podnaslov više ne udara u dršku pečatnika (kadar 38 %); slika 6: kartica iz scene više ne proviruje ispod teksta.
**Nije rađeno (umetnost, Fable — zapisano kao otvoreno):** sveže oko 1 kaže da koverta deluje kao „CG" (ravan preliv, pero spljošteno, slaba senka dodira) i da pečatnik na slici 2 „lebdi". Moja ocena: na telefonu u pokretu prihvatljivo; ako Nikola primeti — dorada koverte na Fable-u posle 80th.

### Ostaje — objava (ned 6. dec, nov razgovor, Opus 5.5, reč „50th objava")
1. Nikolino „da" → grana na `main` (bez `_wip/`; kao 60th) → Pages build → provera uživo (stranica gosta, kupca, preview.jpg 200 1200×630, osnovni video).
2. ~~eRank za devet tagova~~ — URAĐENO 5. dec u 21:35 (Nikola se prijavio; od sada Claude sam klikne na jedini prijavljeni Google nalog): četiri < 20 zamenjena (birthday invite 1.620, digital invite 248, party invitation 258, invite template 175) — svih 13 tagova provereno, `out/listing-tekst.txt`.
3. Veština etsy-objava: Nikolin blok (slike iz `1-listing`, video, 5 fajlova iz `novi-recept`) → provera → Publish → listing ID u `service/config.json` → `birthday-50-1`.listingIds (do tada test javlja napomenu) → `main`.
4. Oglas: Greater visibility (ulazi u postojeću kampanju; kampanja se ne menja do ~29. dec).
5. Registri u PIPELINE §12 (fontovi Bodoni Moda / Parisienne / Tenor Sans; koverta biserni šampanjac + roze pero + vosak 50 u zracima; zauzeti koncepti: blush somot, disko-svetla, čep), Galerija, PROIZVODI, STANJE, Dnevnik.
