# 80th „The Family Album" — CODE-NOTES (mehanički deo, sre 9. dec 2026, Opus pomoćni agent)

Grana `rodjendan-80-wip` (od `main` 8fb1439). `main` i živi sajt NISU dirani. Umetnost radi glavni razgovor (NOTES.md).

## Proizvod i registracija
- Folder `product/birthday-80-invitation-1-2026-12-09/` · ključ `birthday-80-1` (mode `hash`) · stranica kupca `personalize-kz3w.html`
  · probna porudžbina (lokalno / preview) `1000000981`.
- `shared/config.js` (unos kao 70th) · `service/config.json` (`rsvp: true`, `listingIds: []`, mock 1000000981) ·
  `video/videomaker.js` — SAMO dodat red `birthday-80-1` (osnovni video `birthday-80-1-a-base.mp4` JOŠ NE POSTOJI; geometrija
  ista kao 60/50/70) · `404.html` i nove stranice `config.js?v=20261209a` · `invite.*?v=20261209a`.
- Red za godine u videu: ništa posebno — videomaker čita SVE redove `.iin` sa stranice (mesto, font, boju, razmak slova), pa
  „1947  —  2027" dolazi kao i ostali detalji u 7,567 s. Proveriti kad postoji osnovni video (`video_check`).

## Šta je isto kao 70th (potpis serije)
Raspored i vremena koverte/kartice (LAYOUTS, ENV, keyframes), `drophid`, meka senka, `.iin .orn` margin 2.05em,
`breakAtDot` sve-ili-ništa, tekst 4,5 s, dugmad 5,3 s. Uklonjeno sve iz 70th: grane, limun, senke lišća, listovi pored koverte,
pločice, STROKES/LEMON/TILES, njihovi CSS/preload.

## Lice
- Zone serije: gornji red 42–94, pločica 100–236 (slika 126..354 × 90..250), detalji 270–590 (x 78–402).
- Pločica = slika `plaque.webp`; zlatno 80 = `plaque-80.webp` (statično svuda; na stranici gosta poslednja „strana" finala).
- Godine `.iyrs`: Spectral SC 500, 13.5 jed., .16em, #D9B56A, centar (240, 216), `white-space:pre`, sakriven kad je godina prazna.
  Fiksne px veličine (ne smanjuje se sa fit-om), kao „Est." kod 70th.
- Ime: Mrs Saint Delafield 8.1em (= 1,45 × 5.6em 70th), JEDAN red (`nowrap`), `fitName()` meri MASTILO (canvas
  `actualBoundingBox`, uz potez) i smanjuje em dok mastilo ne stane u x 78–402. Izmereno (lice 480×672, ceo primer):
  Eleanor 68,9 px (bez smanjenja) mastilo x 165–325 · Robert 174–339 · Christopher 140–348 · Margaret Anne 55,7 px 111–375 ·
  Grandma Dorothy 53,1 px 107–379 · Wolfgang 142–341. Rep slova najniže y 382 (Wolfgang), ukras počinje 398 → ne dodiruje;
  potez gore najviše y 298,5 (Maximiliana Jo), red „Eighty Years of" završava 297 → ne dodiruje (`.title` margin-top .1em, lh 1.12).
- Mala slova: Spectral SC BEZ `text-transform` (prava kapitalka: veliko početno + mala kapitala). Fit primera Eleanor: 8,5 px
  (70th primer: 9,75). Veće ime košta visinu; sitna kapitala je mala za 80+ — vidi „Otvoreno".
- Fontovi (SIL OFL 1.1, @fontsource 5.3.1, LICENSE u `fonts/`): Old Standard TT 400/400 italic/700, Mrs Saint Delafield 400,
  Spectral SC 500 — svi imaju i latin i latin-ext (ništa ne fali).

## Finale „stranice albuma" (`PAGES` u invite.js, jedina definicija)
- `PAGES = { at: 2.75, glint: 3.95, d: [0.111, 0.121, 0.133, 0.144, 0.156, 0.167, 0.178, 0.190] }` — 8 okretaja (10,20,…,70, pa
  zlatno 80), svaki sporiji; 70 pada u 3,759 s, zlatno 80 se okreće 3,759–3,95 i ostaje; prelaz svetla 3,95–4,45 (maskiran
  samim zlatom `plaque-80.webp`, ne celom pločicom). Strana ulazi oko gornje ivice (rotateX −90° → 0, providnost .25 → 1),
  prethodna odlazi nadole oko donje ivice (0 → 88°, nestaje). Samo transform/opacity. Pre finala pločica je PRAZNA.
- `prefers-reduced-motion`: sve strane trenutno, ostaje zlatno 80, bez svetla (provereno: `.pg` opacity 0×7 + 1, sweep 0).
  „Watch again": strane se vraćaju na prazno i ponovo okreću (provereno).
- `check-consistency`: nova provera za proizvode sa `PAGES` — broj vremena = decenije + 1, rastuća, poslednja strana pada
  tačno u `PAGES.glint`, svetlo u invite.css počinje u istom trenutku, sve gotovo do 4,5 s (provera 70th ostaje za 70th).

## Spisak gostiju po decenijama (`words:'decade'`)
- `shared/rsvp.js` (`R.version 2026-12-09a`), `shared/rsvp.css`, `shared/guests.html` (`rsvp.*?v=20261209a`). Servis, API i
  baza NEPROMENJENI. Bez `words:'decade'` sve kao pre (LAB/60/50/70 — test potvrđuje za LAB).
- Gost (samo uz „I'll be there"): „How long have you known {ime}?" — 9 dugmića 3×3 (≥ 48 px, na 390 px tri u redu), jedan izbor,
  ponovni dodir ga skida; poruka: oznaka „Your message (optional)", placeholder „A birthday wish or a favorite memory (optional)".
- Čuvanje: `[1970s] tekst` / `[Family]` u polju `wish`; sopstveni tekst najviše 191 znak (+ „[Family] " = 200). Strogo:
  `^\[(Family|1950s|…|2020s)\](?: (.*))?$`. „Change my reply" vraća izbor i tekst bez prefiksa.
- Domaćin (`&w=decade`): „Friends from every decade", grupe Family → Since the 1950s … → More guests → Can’t come (samo
  neprazne), broj osoba po grupi, tekst bez prefiksa; ukupno, Refresh, Copy the list (grupisano), Remove, osvežavanje, napomena
  o brisanju („names and messages"). Bez `&w=decade` prefiks se vidi (prihvaćeno).
- `check-consistency`: gost traži deceniju ⇔ kupac traži link sa `words:'decade'`, i obe stranice `rsvp.js?v=20261209`+.

## Ispravka koja važi i za 70th (NIJE menjano u 70th)
`breakAtDot` je merio „jedan red" po pravougaonicima na ekranu; na stranici gosta kartica je u trenutku merenja okrenuta
na bok, pa je SVAKI red sa tačkama proglašavan prelomljenim → stranica gosta je lomila raspored/RSVP, a lice / štampa / merni
okvir videa nisu (različiti redovi i veličina: 8 vs 8,5 px). U 80th: meri se visina rasporeda (`offsetHeight` / line-height), a
svako novo prilagođavanje kreće od originalnog teksta (`data-text`). Sada stranica gosta = lice = štampa (8,5 px).
**Isto ponašanje verovatno postoji na živom 70th** (i 50th/60th ako imaju isti kod) — predlog: ista ispravka tamo posle provere.

## Boje i kontrast (WCAG)
| tekst / pozadina | odnos |
|---|---|
| dugme „I'll be there": #16271E na #E9CF8E | **10,26 : 1** |
| ostala dugmad: #F7F1E4 na #1E3C2F (+ 1px #B98A3A) | **10,71 : 1** |
| mastilo lica #1E3C2F na papiru #F7F1E4 | 10,71 : 1 |
| uputstvo (hint) #EFE6D2 na #0c120e | 15,26 : 1 |
| godine #D9B56A na platnu ≈ #1F4231 | 5,72 : 1 (ukrasni red, 13.5 jed.) |
| beli tekst forme na #1E3C2F | 12,05 : 1 |
Pozornica #0c120e, veo #08100b (ispod koverte), forma gosta: `--wbr-*` tamnozelena + staro zlato, stranica kupca: #1E3C2F + #B98A3A.

## Testovi i provere (9. dec)
- `npm test`: 143 API + 82 pregledač + 58 spisak + 19 telefon (LAB) + 14 uspomene (70th) + **37 decenije (80th, nov
  `service/test/rsvp-decade.test.mjs`, u `run-all.mjs`)** + 11 primer = **364/364**; `check-consistency` u redu (napomena:
  prazan listingIds — očekivano).
- Kadrovi: `out/frames-code/` (port + land; dolazak 0,3–3,0 s, posle dodira 0,6–5,5 s + done) — sa pravom scenom, kovertom,
  pečatnikom i licem (`build_assets_80.py`, 13:30). Pregledano: koverta bez providnih slojeva, meka senka, pečat 80, broj se
  okreće, zlatno 80 na kraju, godine u pločici, imena staju, ništa od 70th.
- `editor_check_series.js` (stranica kupca, pregled, najduži tekst „Grandma Dorothy" + sva polja do granice: fit 7,5 px, staje),
  štampa 5×7 i Letter pogledane.

## Otvoreno / za odluku (faza 1; tačke 1 i 2 rešene u fazi 2)
1. Sitna kapitala detalja (8,5 px osnova): čitljiva, ali manja od 70th. Ako Nikola želi krupnije: ili `text-transform:uppercase`
   (pun verzal, kao 70th), ili ime 7.2em umesto 8.1em.
2. Natpis „You’re invited" (Mrs Saint Delafield) — apostrof ima vidljiv razmak („You’ re") u tom fontu; po potrebi
   `letter-spacing` ili drugi oblik.
3. `thumb-a.jpg` stranica kupca ne prikazuje (jedan dizajn, kao 70th).
4. Osnovni video, listing video, slike, START-HERE, paket — posle umetnosti (render_series.js već zna fontove 80th).

## FAZA 2 — 9. dec 2026 popodne (Opus): krupniji tekst, videi, listing, paket

### A. Izmene stranice
- **Verzal**: datum, vreme, mesto, raspored, oblačenje, RSVP/domaćini u PUNOM verzalu (Spectral SC + `text-transform:uppercase`,
  razmaci kao 70th: .15/.14/.12em; veličine 1.55/1.2/1.08em kao 70th).
- **Novi fit** (`FIT` u invite.js): veličine se probaju od 11 px NADOLE; na svakoj veličini red sa „ · " koji ne staje u jedan red
  lomi se na SVAKOJ tački (sve-ili-ništa); ime dobija najveći em kojim mastilo staje u x 78–402; uzima se PRVA (najveća) veličina
  koja staje u zonu. Pre nego što padne ispod 9,25 px, ime se smanjuje (do 7.2em). Izabrana veličina je na `.iin` u px (ne na
  `.itxt`), pa merni okvir videa (koji .itxt namešta od 10 px naniže) čita TAČNO iste redove.
- Zona detalja počinje na **256** (bila 270; senka pločice se završava na 250), `itop`/`iyrs` pomereni da ostanu na 42 / 216.
  Ime `line-height` 1, `word-spacing .14em` (u skripti „MargaretAnne" se slepljivalo); razmaci rasporeda/RSVP .65em, napomena .5em.
- **Primer (Eleanor / Robert): osnova 9,25 px**, ime 7.6em; najduži primer „Grandma Dorothy" 9,5 px; sva polja do granice 8 px.
- Mesto u primeru **„The Garden Room, Savannah"** (jedan red) — stranica kupca, alati, test; nema reda od jedne reči.
- Koverta: **„You are invited"** (apostrof skripte ostavljao rupu), `word-spacing .14em`; centriran, ispod repova trake.
- Lice za listing/paket: `tools/face_layout_80.js` izvlači sa stranice položaj SVAKOG slova (font, veličina, osnovna linija) →
  `LAYOUT=out/face/layout-<ime>.json python3 tools/build_face_80.py …` (izmenjen samo deo sa rečima). Poređenje sa štampom 5×7
  stranice (1500×2100): redovi ±1–2 px (u gornjem delu još +3 px pomak isečka snimka), vodoravno 0–2 px.
  ```
  bash tools/serve_series.sh
  NODE_PATH=/opt/npm-tools/node_modules node tools/face_layout_80.js out/face/layout-eleanor.json Eleanor
  LAYOUT=out/face/layout-eleanor.json python3 tools/build_face_80.py out/face tools/fonts-ttf
  (isto William: face_layout_80.js … layout-william.json William; NAME=William SUFFIX=-william, izlaz u /tmp/face-w, pa face-sample-william.jpg + face-thumb-william.jpg u out/face)
  ```

### B. Videi (render_series.js, jednom)
- `video/birthday-80-1-a-base.mp4`: FILL 1.8, bframes=0, 372 sličice / 12,4 s, bez reči i dugmadi, sa zlatnim 80. MEASURE na svakoj
  sličici: kartica 1036,802 × 1451,522 na (21,604; 142,086) od 7,5667 s — isto kao serija.
- **Nađeno — greška serije u šablonu videa:** `faceMatrix` računa razmeru kao min(1080/600, 1920/1100) = 1,745, a osnovni videi
  serije su snimljeni sa FILL 1,8. Redovi 60th/50th/70th (cx 300, bottom 902, s 1.2) zato crtaju reči ~3 % sitnije i do ~24 px
  pomerene u odnosu na karticu u videu (proverom na 80th: lični video vs 05 — vidljivo pomeranje). Za 80th je u NOVOM redu
  upisana izmerena kartica u jedinicama reda: `cx 300.003, bottom 913.005, s0 = s1 = 1.2375024` → lični video i 05 su sada
  piksel u piksel (prosečna razlika na kartici 3/255 = šum kodiranja). **Redovi 60th/50th/70th NISU dirani** — predlog: ista
  zamena brojeva i za njih (posle provere jednog ličnog videa po proizvodu).
- `out/video/05-video.mp4` (1080×1920, primer, sa dugmadi) i `out/video/listing-video.mp4` (1920×1080, FILL 1.4, bez dugmadi),
  oba 12,4 s; lični video kroz `personalize-kz3w.html` (`tools/video_check_80.js`) za 6,7 s, isti redovi i mesta kao 05.
- Provera tečnosti: ponovljene sličice samo u mirnim trenucima; **„skokovi"**: 3,53 i 3,57 s (preklop koverte se otvara —
  najbrži deo krive serije; braon preklop nad krem karticom daje veći kontrast nego plavo kod 70th, gde je bilo 0) i u 05 još
  0,43 s (kraj pojavljivanja koverte, opacity 0→1 serije). Nisu preskočene sličice; vreme serije nije menjano.

### C. Slike listinga — `tools/make_listing_80.py` (+ `listing_shots_80.js`, `listing_scenes_80.js`) → `out/listing/etsy-listing-1…10.jpg`
Pozadina naslovne = gornji deo uspravne scene (torta sa upaljenim svećicama). „80" čitljivo na 190 px (provereno).

### D. Paket — `out/paket/` 01 START-HERE (fit 14,02 pt / dugme 20,25 pt, link kz3w), 02 (1,93 MB), 03 (0,94 MB), 04 (2,71 MB),
05 (3,79 MB = 05-video). Fontovi Barlow iz npm @fontsource 5.3.1 (u /tmp, samo za PDF). preview.jpg ponovo (1200×630).

### E. Testovi: `npm test` 143 + 82 + 58 + 19 + 14 + 37 + 11 = **364/364**, check-consistency u redu.
### F. Folder za računar: `out/racunar/12-Pozivnica-80-rodjendan/` (NIJE u gitu).

## REVIZIJA (posle svežeg oka) — 9. dec 2026, ~14:30
- Primer rasporeda bez sati: **„Afternoon tea · Toasts & stories · Cake"** (prvi predlog na stranici kupca; sa satima je drugi).
  Fit primera Eleanor/William sada **9,75 px** (bilo 9,25), ime 8.1em bez smanjenja, 12 redova.
- Pečatnik nikad providan: dolazi odozgo IZVAN pozornice i odlazi gore potpuno neproziran (`--sup` = −(sealY + 0.22·sw + 120) iz
  invite.js); bledi samo u poslednjih 12 % puta, kad je već van slike. Kontakt i vreme serije isti. Kadrovi 2,4/2,5/2,6/2,7 s
  (uspravno i široko): 2,4 neproziran visoko, od 2,5 van kadra.
- „You are invited": #E9CF8E, 40 px, jača senka; čitljivo, ispod repova trake. „Watch again": `gap:.4em`. Stranica kupca:
  „Tip: fewer lines mean bigger text for your guests."
- Drugo ime **William** (umesto Robert) — `face-sample-william.jpg` iz rasporeda stranice; Robert fajlovi uklonjeni.
- Videi ponovo (osnovni, 05, listing): geometrija kartice ista (1036,802 × 1451,522 na 21,604; 142,086). „Skokovi": osnovni i
  lični 3,53/3,57 (preklop); 05 + 0,43 (pojavljivanje koverte); listing + 2,13/2,17 (pečatnik sada pada sa veće visine u istom
  vremenu — brz, ali neprekidan pokret). Lični video = 05 red za red (razlika položaja redova ≤ 1 px).
- 05 u paketu ponovo kodiran CRF 19 (3,54 MB; ispod 3,8 MB za otpremanje kroz Claude in Chrome); isti fajl je i `out/video/05-video.mp4`.
- Listing: naslovna bez otvorene koverte (telefon 236 px umesto 188, ispred; zatvorena koverta sa senkom dodira i svetlom
  odozgo levo); slika 2 William + nova rečenica; slike 3 i 8: srednji telefon = zlatno 80 tek sletelo (3,98 s posle dodira) —
  red mini-pločica „60 → 70 → 80" NIJE dodat (nema mesta između telefona i natpisa); slika 4 „Tom (grandson)"; slika 5
  „Sealed while your guests watch", pečatnik sa senkom i mirnijim mesingom; slika 9 „Can I add a photo?".
- Testovi 364/364.

## ZAVRŠNI PROLAZ (drugo sveže oko) — 9. dec 2026, ~15:00
- Novi slojevi koverte (zlatni otisak potpisa, meka senka iz alata) kroz `build_assets_80.py`; dodatno omekšavanje senke se NE
  primenjuje (najveći skok alfe 11 < 20). „You are invited" i potpis „Wishberry Studio" su jasno razdvojeni (provereno na kadru 3,0 s).
- Red vremena 1.45em (14,1 jed. kod 9,75 px; datum 1.55em ostaje najveći). Osnova primera Eleanor/William i dalje **9,75 px**.
- Videi ponovo: osnovni / 05 / listing 12,4 s, geometrija kartice ista; lični video = 05 (redovi ±1 px). 05 kodiran CRF 19 (3,37 MB).
- Naslovna na `out/layers/naslovna-pozadina.png` (torta sa sedam svećica bez mašne); slike 2 i 7 takođe (zamućeno); slika 5 senka
  pečata jača, pečatnika mekša; tekstovi slika 2, 3, 9 po reviziji; cifre u slikama sada ravne (lining) — `font` shorthand ih je vraćao na starinske.
- Primećeno, NIJE menjano (stranica je zaključana): Spectral SC na kartici crta STARINSKE cifre („3:oo PM", „MAY 15"); za starije
  goste bi ravne cifre (`font-variant-numeric:lining-nums` na .iin) bile čitljivije — traži ponovo videe, lica i slike.
- Testovi 364/364.

## RAVNE CIFRE (poslednji mehanički prolaz) — 9. dec 2026
- Spectral SC ima always-on `ccmp` koji cifre pretvara u starinske („3:oo"); canvas videomakera ne može da traži `lnum`. Zato
  `fonts/spectral-sc-latin-500-normal-lnum.woff2` (i `tools/fonts-ttf/…-lnum.ttf`) = kopija bez cifara u `ccmp` (fontTools; OFL 1.1,
  bez rezervisanog imena) → detalji kartice svuda ravne cifre (stranica, štampa, lica, lični video). Godine na pločici zadržavaju
  starinske cifre: `'Spectral SC Years'` = nepromenjen fajl. `.iin` dobio i `font-variant-numeric:lining-nums`.
- Osnova primera i dalje 9,75 px. Ponovo: 05, listing video (osnovni NE — nema reči), lica Eleanor/William, svih 10 slika, START-HERE,
  paket 05. Lični video = 05 (redovi ±1 px, iste ravne cifre i starinske godine). Testovi 364/364.
