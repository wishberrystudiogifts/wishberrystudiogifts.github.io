# 80th „The Family Album“ — NOTES (grana `rodjendan-80-wip`, od `main` 8fb1439)

Počelo: sre 9. dec 2026 u 12:07 (Fable 5.2; Nikola: „Počni 80th birthday“). Dokument projekta: „DORADA 80th The Family Album - stanje rada“.

## Stanje (9. dec u 12:56)
- **Računar se ugasio ~12:15** (Nikola potvrdio u 12:53: „računar se ponovo ugasio“) — posle DRUGE slike, na početku treće (promena prompta A → B). Stigle: `scenaA-u_00001_` i `_00002_` (obe u `src/`). ComfyUI NIJE ponovo pokretan (dva gašenja pod ComfyUI: 7. i 9. dec) — čeka Nikolinu reč.
- **Scene se zato prave preko Hugging Face-a** (`mcp-tools/Z-Image-Turbo`, alat `gr1_z_image_turbo_generate`, 1152x2048, isti promptovi BEZ „the top of an antique writing desk“ i „from a window“): 9. dec potrošene 2 slike (dnevna kvota ~5) — `src/hf-scenaB-u_8101.png` (**B „svečano“, seed 8101 — NAJBOLJA do sada**: torta sa svećicama na mesinganom stalku, dva poklona, cveće, zatvoren kožni album, četiri fotografije; mana: vodoravan šav kože na y≈1085 i ivica stola pri vrhu — šav skinuti ili pokriti kovertom) i `src/hf-scenaA2-u_8301-odbacena.jpg` (album otvoren — koža ispala kao sofa, poklon na albumu; odbačena).
- Koverta 80th: `tools/build_envelope_80.py` → `out/env/` (GOTOVA prva verzija, 9 s).
- Lice: samo PROTOTIP `tools/proto_face_80.py` → `out/proto/face-mrs.jpg` (konačno lice praviti iz `build_face_70.py`, iste zone teksta kao serija).
- Probe na sceni: `out/proto/storyboard-A1.jpg` (12:22) i `out/proto/storyboard-B.jpg` (12:55) — poslate Nikoli.
- Stranica, kod, videi, listing: NIJE početo (posle Nikoline reči o konceptu; mehanički deo na Opusu — kopija 70th: `product/birthday-70-invitation-1-2026-12-06/`).

## Koncept (predlog, čeka Nikolu)
- Svet: unutra, kasno popodne, radni sto sa TAMNOZELENOM KOŽOM, stari mesing, porodični album, fotografije, naočare, poklon, krem cveće. Bez ičega iz 70th (plavo-belo, limun, kamen, lan), 60th (sivi lan, bordo, sveće), 50th (blush somot, disko).
- Koverta: papir kao koža starog albuma (kesten-braon, sitno zrno), JEDNA zlatna utisnuta linija uz ivicu preklopa; postava: zlatna mreža rombova sa četvorolistom na tamnozelenoj (izračunato; hrastovo lišće odbačeno — čitalo se kao jelke/božićno); vosak TAMNOZELEN, „80“ u BISERNOM rubu kao medalja, reljef protrljan starim zlatom; ispod pečata dva repa zlatne svilene trake (izračunato) — pečat + traka = medalja (poštovanje). Pečatnik (ComfyUI, još nije): stari mesing + drška od ebanovine.
- Lice: krem stranica albuma; tamnozelena platnena pločica sa zlatnim „80“ i godinama „1947 — 2027“, „zalepljena“ crnim foto-uglovima; tekst tamnozelenim mastilom; ime rukopisom. Fontovi (SIL OFL 1.1, van Registra — provereno u repozitorijumu 9. dec): **Old Standard TT** (broj 700, naslov 400, kurziv) · **Mrs Saint Delafield** (ime; rezerva Mr De Haviland) · **Spectral SC** (verzal). TTF: `tools/fonts-ttf/`.
- „Wow“ (u kodu, bez čestica): na pločici se godine listaju kao stranice albuma (1947 → 1957 → … → 2027) i staju na zlatno „80“; svetlo pređe preko zlata.
- Gost: „Since when have you known Patricia?“ — izbor decenije → domaćin dobija spisak „Friends from every decade“ (mala izmena `shared/rsvp.js`, kao `words:'memory'` kod 70th; rezerva: uspomene).
- Napomena na dodir: „Please bring a favorite photograph“.
- PAZI: zelena + zlato u decembru lako sklizne u BOŽIĆ — bez crvene, bez lišća koje liči na zelenilo, bez zvezdica.

## ComfyUI 9. dec
Comfy Desktop pokrenut alatom (computer_open_application), server `http://127.0.0.1:8188` posle ~2 min; red preko `fetch('/prompt')` iz ugrađenog pregledača (graf kao 7. dec). Prva velika slika posle paljenja 78 s (4,7 s po koraku). Izlaz: `…\ComfyUI-Shared\output\rodjendan80-9dec\`.

### Promptovi (1152×2048, Z-Image-Turbo, 8 koraka)
HEAD: Close-up still life photograph, the camera looks steeply down at about sixty degrees. The entire image, from the bottom edge to the top edge and from the left edge to the right edge, is one continuous flat surface of deep bottle green leather, the top of an antique writing desk, with a fine soft grain and a gentle worn sheen. The green leather is the only ground in the picture and it runs out of the frame on all four sides. The lower two thirds of the image show only this smooth empty green leather in sharp focus, lit by warm afternoon sun.
TAIL: Warm golden late afternoon sunlight from a window at the upper left, long soft-edged shadows beside the objects, the far leather at the very top of the image falls into soft warm shadow. Shallow depth of field. Nostalgic, elegant, celebratory, timeless and refined, photorealistic editorial magazine photograph, 50mm lens, vertical composition.
- **A (8001, 8002)** „album“: In the top quarter of the image, resting on the leather: an open vintage photograph album with thick black pages holding small old black and white snapshots fixed with photo corners, a few loose deckle-edged sepia photographs fanned out beside it, a pair of round gold wire reading glasses, a small antique brass magnifying glass, a gift box wrapped in cream paper and tied with a wide dark green velvet ribbon in a generous bow, and a low lush arrangement of cream garden roses and ivory dahlias in a small aged brass cup. + „The picture shows only the flat green leather surface, the album, the photographs, the glasses, the magnifying glass, the gift and the flowers.“
- **B (8101, 8102)** „svečano“: … standing on the leather: a small elegant birthday cake with smooth ivory frosting on a low aged brass cake stand, with a few slender gold candles burning with small warm flames, a gift box wrapped in cream paper and tied with a wide dark green velvet ribbon in a generous bow, a second smaller gift wrapped in dark green paper with a gold satin ribbon, a low lush arrangement of cream garden roses and ivory dahlias in a small aged brass cup, a closed old photograph album bound in worn brown leather, and three loose deckle-edged sepia photographs lying beside it.
- **C (8201, 8202)** „sat i lampa“: … an open vintage photograph album …, a few loose deckle-edged sepia photographs, an antique brass pocket watch with its chain curled beside it, a black fountain pen with a gold nib, a gift box wrapped in cream paper and tied with a wide old gold satin ribbon in a generous bow, a small bouquet of cream garden roses with dark green leaves lying on the leather, and the round base of a brass desk lamp with a warm glow falling from it.
**A 8001 — ocena:** atmosfera i svetlo odlični; mane: vidi se prozor (gore levo) i ivica stola (dole desno, šav) — „desk“ i „window“ u promptu vuku ceo sto; album je ispao knjiga; dve lupe. Sledeća tura: izbaciti „the top of an antique writing desk“ i „from a window“ (ostaviti „sunlight from the upper left“).

## Kako ponoviti
```
cd _wip/rodjendan-80
python3 tools/build_envelope_80.py out/env tools/fonts-ttf          # env: PAPER="132,88,58", AGE, LX
python3 tools/proto_face_80.py out/proto/face-mrs.jpg tools/fonts-ttf   # env: NAME, Y0, Y1, SCRIPT=mrs|mr
```

## eRank
Pomoćni agent (Sonnet) nije uspeo: eRank traži prijavu, a Google prozor za prijavu je u ugrađenom pregledaču blokiran (iskačući prozor). Nijedna pretraga nije potrošena. Poznato (4. dec): 80th birthday invitation 837 / 5.022 / KD 39; 80th birthday 1.210 / 19.861; „80th birthday invite“ < 20. Ostaje: tagovi i Top Listings — kad računar bude upaljen.

## SLEDEĆE
1. Nikolina reč: koncept (braon koverta „album“ ili krem rezerva; scena B „svečano“) i da li se ComfyUI sme ponovo paliti.
2. Preostale slike preko Hugging Face-a (kvota ~5 dnevno; 9. dec ostalo ~3): široka scena B 1728x1296, pečatnik (mesing + ebanovina, bela pozadina), po potrebi druga uspravna B.
3. Konačno lice iz `build_face_70.py` (zone serije), slojevi u `assets/`, stranica = kopija 70th (Opus agent), kadrovi dolaska PRE rendera (pouke 70th: providnost slojeva, senka, rep slova imena).
4. eRank (tagovi, Top Listings) — prijava u ugrađenom pregledaču.
