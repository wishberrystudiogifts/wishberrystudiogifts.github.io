# Galentine's — nova naslovna (30. dec 2026), grana `galentines-naslovna-wip`

Povod: Nikola 30. dec 15:36–15:41 (glasom): pozadina naslovne je bitna; „želim da ubaciš u njih ono što misliš da treba, iako ja to nisam pomenuo“; „da mi daješ lepe slike … da ja kažem objavi“. Sadašnja naslovna (dva telefona na roze kariranom stolnjaku) imala je u oglasima oko 160 prikaza i 0 klikova.
Istraživanje: dokument projekta „ISTRAZIVANJE POZADINE NASLOVNE - sta stoji iza telefona i ruke (30. dec)“.

## Šta je na slici i zašto
- **Svrha proizvoda, na ekranu:** balon-srce nosi crvenu kovertu sa bisernim pečatom (pravi kadar žive stranice, `frames_gal.js`, VH=810, DSF=3, dolazak 2,9 s; uvećan isečak 860 px od 1170).
- **Dopune koje Nikola nije tražio:** prst leži na koverti (kaže „otvara se dodirom“ bez reči) · drugarice nazdravljaju van fokusa · pravi balon-srce iza · crven lak · oblačić „Count me in!“ koji izlazi iz telefona (to je dugme sa stranice; kaže da gosti odgovaraju) · natpis iznad telefona: Galentine’s / INVITATION / ANIMATED · WITH RSVP LIST.
- **Pozadina:** veče kod kuće, sveće i lampice, tamna topla; jedina takva među 24 vodeće za „galentines invitation“ (sve ostalo je roze ili crvena grafika). Najjača boja je na ekranu.

## Fotografije (HF Z-Image-Turbo, 8 koraka, 1728×1296; promptovi su ispod, ceo tekst)
| Fajl | Seed | Šta je |
|---|---|---|
| src/G-naslovna-foto-A-301241.webp | 301241 | doručak na dnevnom svetlu, krem sto — odbačena (stapa se sa svetlim komšijama) |
| src/G-naslovna-foto-B-301242.webp | 301242 | **IZABRANA**: veče, sveće, lampice, balon ceo u kadru |
| src/G-naslovna-foto-C-301243.webp | 301243 | zid boje žalfije, eukaliptus — druga po redu; čita se više kao večera nego Galentine's |
Zajednički deo prompta: „Photograph from a woman's own point of view … In the center of the frame her left hand holds a modern smartphone upright, facing the camera; the phone is large and fills most of the height of the picture. The phone's screen is completely blank, pure white, evenly lit, with thin black bezels. Her right hand comes in from the lower right corner and its index finger is about to touch the lower middle of the screen. Her nails are short and painted glossy cherry red, and she wears one thin gold ring. Sharp focus on the hands and the phone. Far behind, strongly out of focus …“. B: „… at a cozy girls' night in at home in the evening … large soft golden bokeh: a low wooden coffee table with lit candles, two friends' hands clinking glasses of rosé on the left, a cheese board, warm string lights, and one red heart-shaped foil balloon floating at the upper right in the dim room. Warm candlelight, deep amber and chocolate brown shadows …“. Bez negacija; završava se rečenicom „The picture shows only …“.
Kvota Hugging Face-a 30. dec je potrošena posle ovih slika (ukupno 7 tog dana); četvrti pokušaj (jedna ruka, palac) nije prošao.

## Kako se pravi (iz korena repoa)
```
T=_wip/galentines-naslovna/tools; S=_wip/galentines-naslovna/src; FD=<folder sa Shrikhand-Regular.ttf i Figtree[wght].ttf, grana galentines-wip: _wip/galentines/fonts-ttf>
python3 $T/cover_gal3.py $S/G-naslovna-foto-B-301242.webp _wip/galentines-naslovna/frames/port-a-2.90.png OUT.jpg $FD     # → OUT.jpg 2700×2025, -900, -190, -sq190, -bez-natpisa
python3 $T/cover_gal2.py FOTO FRAME OUT.jpg A|B|C $FD                                                                     # prve probe (tri pozadine)
```
`quad.py` nalazi četiri ugla belog ekrana i kad prst ili palac leže preko ivice (svaka strana je prava kroz SPOLJNI niz tačaka).
U `cover_gal3.py`: dva suvišna nokta pretvorena u kožu; leva strana sobe podignuta i blago ka rozoj; zid produžen naviše za natpis; ekran topliji i tamniji, odsjaj lampica, senka prsta na staklu, svetlo ekrana na prstima; balon iza omekšan.

## Provere
- U mreži sa 24 konkurenta (sličice oko 135 px) i na 190 px (4:3 i kvadrat): naslov, INVITATION, ANIMATED · WITH RSVP LIST, telefon, koverta i „Count me in!“ se čitaju; sve je unutar kvadratnog isečka.
- Sveže oko 1 (tri probe): red 2 > 1 > sadašnja; večernja 7 / 7 / 6,5. Sveže oko 2 (posle prepravke): 7 / 6 / 7, „objaviti posle tri male ispravke“ — sve tri urađene posle pregleda (prst na koverti + senka, krupniji red ponude i oblačić samo „Count me in!“, čišća ivica ekrana i odsjaj). Treći pregled se ne radi (najviše dva). Ostaje poznato: obe ruke ulaze sa desne strane, pa prst može da se pročita kao deo iste ruke; nova fotografija sa jednom rukom traži novu kvotu.
- Slika sa tuđim sličicama (mreža konkurenata) se NE čuva u repozitorijumu (javan je); poslata je Nikoli u razgovoru.

## Objavljivanje
Zamenu prve slike radi servis (README §16, „Naslovna slika“): unos `2026-12-30-galentines-naslovna` u `service/listing-edits.json`, `approved: null` dok Nikola ne kaže „objavi“. Stara naslovna ostaje kao druga slika (ništa se ne briše).
