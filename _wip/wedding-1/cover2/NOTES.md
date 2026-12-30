# Nova naslovna svadbenog sajta (listing 4650542390) — rad u toku, 30. dec 2026 (fabrika)

Povod: sadašnja naslovna (`listing/slike/01-naslovna.jpg`) pokazuje telefon naslonjen na knjige, buket i sveće; telefon je oko 28 % kadra,
ruke nema, sajt se ne vidi u širini. PRAVILA 0 §8.6 i §8.6a: na naslovnoj se vidi ŠTA se kupuje, u najjačem trenutku (ruka donosi kovertu),
i slika mami klik. Listing je u merenju (E25: 7. dan 4. jan, 14. dan 11. jan) → zamena tek posle merenja 7. dana i uz vlasnikovu reč.

## Šta postoji (30. dec)
Tri OSNOVNE fotografije sa praznim belim ekranima (Hugging Face, Z-Image-Turbo, 1728×1296, 8 koraka, shift 3). Naši ekrani NISU još projektovani.

| Fajl | Seme | Šta je na slici | Beli ekrani | Ocena |
|---|---|---|---|---|
| `src/A-telefon-ruka-301201.webp` | 301201 | jedan veliki telefon pravo ka kameri, naslonjen na dve knjige; desno ruka u beloj rukavici spušta kovertu | 11,1 % kadra | telefon čist za projekciju; koverta je CRVENA sa zlatnim pečatom → zameniti našom (`tools/env_on_table.py`) |
| `src/B-laptop-telefon-ruka-301202.webp` | 301202 | laptop + telefon naslonjen na knjige; ruka spušta kovertu | 14,8 % | koverta crvena, pečat zlatan → zamena; kadar širok, ekrani manji |
| `src/C-laptop-telefon-ruka-301203.webp` | 301203 | laptop krupno, telefon naslonjen uz njega, ruka spušta TERAKOTA kovertu sa pečatom slonovače | 17,2 % | **najbolja**; pečat ima tuđ utisnut znak → naš pečat S·L preko njega; služi i za sliku 11 („telefon i laptop“, nalog kontrolora 28. dec) |

Ruka je ista kao u proizvodu: desna ruka konobara, crn rukav, bela manžetna, bela pamučna rukavica, ulazi s desne ivice.
Proveriti na 6× pre upotrebe: prsti rukavice (broj, zglobovi), dodir rukavice i koverte, senka koverte na lanu, ivice ekrana.

## Promptovi (tačno)
A: Close-up editorial product photograph at dusk on the stone terrace of a Tuscan villa. A large modern smartphone with a completely blank pure white screen stands upright in portrait orientation in the left-centre of the frame, leaning back slightly against a small stack of two old cloth-bound books, the phone is big and fills almost the full height of the frame, its blank white screen facing the camera straight on, thin black bezels, no text and no image on the screen. To the right of the phone, entering from the right edge of the frame, a waiter's right hand in a clean white cotton glove, with a white shirt cuff and a black jacket sleeve, gently lays a sealed terracotta-red paper envelope with a round ivory wax seal onto a pale grey-ivory linen table runner, the fingers still holding the far edge of the envelope, natural relaxed grip, five fingers. Weathered light-brown wooden table. Soft out-of-focus background: white garden roses and olive branches, two lit ivory taper candles in aged brass candlesticks, warm glowing festoon bulbs, rolling Tuscan hills and cypress trees under a pink and blue dusk sky. Shallow depth of field, phone and hand sharp, warm candle light from the right, soft contact shadows under the phone and the envelope, realistic photograph, 50mm lens, natural colours.

B: Editorial product photograph at dusk on the stone terrace of a Tuscan villa, shot slightly from above. On a weathered light-brown wooden table with a pale grey-ivory linen runner stands an open silver laptop in the centre-right, its screen completely blank pure white, facing the camera, and in front of it on the left a large modern smartphone with a completely blank pure white screen leans upright in portrait orientation against a small stack of two old cloth-bound books. Both screens are big, bright, evenly white, with no text and no image, and together they fill most of the frame. In the lower right corner, on the linen in front of the laptop, a waiter's right hand in a clean white cotton glove with a white shirt cuff and a black jacket sleeve enters from the right edge and lays down a sealed terracotta-red paper envelope with a round ivory wax seal. A few white garden roses and an olive branch lie on the table at the left edge. Soft out-of-focus background: lit ivory taper candles in brass candlesticks, warm glowing festoon bulbs, cypress trees and Tuscan hills under a pink and blue dusk sky. Shallow depth of field, screens and hand sharp, warm candle light, soft contact shadows, realistic photograph, 35mm lens, natural colours.

C: Tight editorial product photograph at dusk on the stone terrace of a Tuscan villa. An open silver laptop stands on a weathered light-brown wooden table with a pale grey-ivory linen runner, the laptop is very large in the frame and its screen, completely blank pure white, faces the camera almost straight on and fills the upper centre of the picture. Leaning against the left side of the laptop stands a large modern smartphone in portrait orientation with a completely blank pure white screen, tall, reaching more than half the height of the laptop screen. Both screens are evenly bright white with no text and no image. In the lower right, in front of the laptop keyboard, a waiter's right hand in a clean white cotton glove with a white shirt cuff and a black jacket sleeve comes in from the right edge and sets down a sealed envelope made of matte burnt-orange terracotta clay-coloured paper, closed with one round ivory-white wax seal, the gloved fingers resting on its right edge. One white garden rose and a small olive branch lie at the lower left. Background strongly out of focus: two lit ivory taper candles in aged brass candlesticks, a curve of warm glowing festoon bulbs, dark cypress trees and soft Tuscan hills under a pink and blue dusk sky. Shallow depth of field, screens, envelope and glove sharp, warm candle light, soft contact shadows, realistic photograph, 50mm lens, natural muted colours.

Pouka za prompt: „terracotta-red“ daje crvenu kovertu i zlatan pečat; „matte burnt-orange terracotta clay-coloured paper … ivory-white wax seal“ daje našu boju.

## Sledeće (ned 3. jan, posle obnove limita; umetnost radi glavni razgovor fabrike, ne pomoćnik)
1. Kadrovi sa stranice PRAVOG gosta (ne sa probe): telefon `GUEST=1 NODE_PATH=/opt/npm-tools/node_modules node _wip/wedding-1/tools/film_wed.mjs OUT 24 3.9`
   (kadar 0047 ruka spušta kovertu, 0324 imena, 0636 RSVP); široki ekran `journey_wed.mjs OUT 1440 810` (za laptop: ruka nad dugim stolom).
2. Tri nacrta, isti porodični izgled kao naslovna Save the Date od 30. dec (`listing-std/slike/01-naslovna.jpg`, alat `tools/cover_std.py`:
   naslov koji imenuje proizvod + pravi ekrani; 9 od 9 vodećih naslovnih nosi naslov):
   - N1: naslov „WEDDING WEBSITE“ + dva ili tri telefona (ruka spušta kovertu → otvoreno pismo → sajt sa RSVP), po `cover_std.py`;
   - N2: fotografija C sa projektovanim ekranima (laptop: široka scena sa rukom; telefon: otvoreno pismo) + naslov;
   - N3: fotografija A ili C bez naslova (čista fotografija, kao kontrola).
   Projekcija na više ekrana: `origin/galentines-wip:_wip/galentines/tools/make_cover_gal.py --screen X,Y=SNIMAK.png` (na laptopu nije proban);
   `tools/make_cover_wed.py` uzima samo jedan, najveći ekran.
3. Poređenje na 190 px (4:3 i kvadrat) pored vodećih za „wedding website“ i „wedding website template“; bira se najjača; sveže oko jednom.
4. Pon 4. jan: vlasniku uz merenje E25 (7. dan). Zamena na listingu samo uz njegovu reč. Predviđanje pre zamene: Baza §8a, dopuna 30. dec.

Besplatna kvota Hugging Face-a je oko 8 slika dnevno i deli se sa drugim razgovorima; 30. dec su ovde potrošene 3.

## URAĐENO 30. dec uveče (razgovor sa vlasnikom; on je primetio da stara naslovna još stoji) — NASLOVNA GOTOVA, ČEKA „OBJAVI“
Slika: `slike/01-naslovna.jpg` (2700×2025, sha256 77f830ff…f3da, commit 108e870 na ovoj grani) + `-900`, `-190`, `-sq190`.
- Osnova: fotografija C, isečak `70,45,1658,1236` (uređaji oko 9 % krupniji). Pečat: naš S·L (`table/art/seal-SL.webp`) preko izmišljenog.
- Ekrani su sa stranice PRAVOG gosta (lokalni servis, par iz uzorka, slika `src/par-za-sajt.jpg`), alat `tools/cover_shots.mjs`:
  telefon 390×796 (+ traka stanja) = pismo sa imenima i dugme RSVP (`screens/phone-12-letter.webp`);
  laptop prozor 880×640 = slika para + „Welcome“ (`screens/laptop-880-welcome.webp`). Sa prozorom od 1440 px kartica je 39 % širine ekrana i u sličici se ne vidi; sa 880 px je oko 64 %.
- Projekcija na oba ekrana, pečat i natpis: `tools/cover_site.py make PHOTO PHONE LAPTOP OUT 70,45,1658,1236` (`T2S=58`). Natpis „WEDDING WEBSITE / ANIMATED INVITATION · RSVP · SAVE THE DATE“, oba reda staju u srednji kvadrat.
- Nacrti (`nacrti/`): N1 par na laptopu, N2 imena na laptopu, N3 scena sa rukom na laptopu, N4 imena na laptopu krupnije. Izabran par na laptopu: u sličici se jedino slika para čita kao „venčanje“, a tako je i na naslovnoj Save the Date.
- Poređenje sa prvih 19 za „wedding website“ (eRank 30. dec, sličice sa Etsy servera slika, ugrađeni pregledač): `nacrti/mreza-sa-konkurentima-30dec.jpg`.
- Sveže oko 1 od 2 (Opus): sličica 7 · izrada 7,5 · jasno šta se prodaje 8 · bolja od sadašnje: da. Obavezno: svetla nit u donjem desnom uglu ekrana laptopa → ispravljeno (ivica stranice popunjava rub, `BORDER_REPLICATE`).
  Po njegovim predlozima još: krupnija stranica na laptopu (880 px), deblji drugi red. Nije usvojeno: imena umesto slike para na laptopu (N4 ostaje kao rezerva). Posle ispravki nije ponovo ocenjeno; lestvica 8 za sličicu nije potvrđena.
  Jači za klik po njemu: TheInvitationEscape (#11), BrushstrokeInvites (#3), Swanknot (#8) — svetli, tri krupna uređaja, bedževi.
- Zamena na listingu: grana `svadba-naslovna-objava` (od `main` d83e437), unos `2026-12-30-svadbeni-sajt-naslovna` u `service/listing-edits.json`, `approved: null`; provere izmena listinga 87 od 87.
  Na „objavi“: upisati `approved`, poslati na `main`, sačekati Cloudflare, `GET` pa `POST /etsy/edits/2026-12-30-svadbeni-sajt-naslovna`, eRank (11 slika), upis dana zamene (E25a).
