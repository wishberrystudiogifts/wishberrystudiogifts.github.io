# Surprise 40th "Shhh" — NOTES (grana surprise40-wip; početak ned 20. dec 2026)

Dokument projekta „DORADA Surprise 40th Shhh - stanje rada“ je glavni; ovde su alati i slike.

## 20. dec 10:03–10:12 (Fable 5.2) — tri pravca za Nikolin izbor
Table: `out/Surprise40-pravac-{A-Lights-Off,B-Top-Secret,C-Hush}.jpg` (alat `tools/make_boards.py`, headless Chrome 1080 px).
Scene su PRAVE (HF Z-Image-Turbo, 1152x2048, 8 koraka); koverta, pečat i kartica na tablama su SKICA (SVG/CSS).

| Slika | Seed | Napomena |
|---|---|---|
| src/A1-velvet-201201.webp | 201201 | NEUPOTREBLJIVO: „velvet cloth“ + „table“ dalo sto sa stolnjakom koji visi (ista pouka kao 50th) |
| src/A2-plum-201211.webp | 201211 | A „Lights Off“: mat šljiva površina, zlatni baloni-zvezde, šampanjac u kibli, pokloni, lampice |
| src/B1-desk-201202.webp | 201202 | B „Top Secret“: konjak koža, fascikle, pečat, naočare; kapkejk sa svećicom (izbaciti ako se bira) |
| src/C1-red-201203.webp | 201203 | C sa TORTOM — ne koristiti (torta sa svećicama = zauzeto, 80th) |
| src/C2-red-201213.webp | 201213 | C „Hush“: mak-crveni papir, beli pokloni sa crnom trakom, crni i beli balon |

Promptovi: obrazac iz 40th NOTES („The entire image, from the bottom edge to the top edge … one continuous flat … surface … runs out of the frame on all four sides“ + rekviziti u gornjoj četvrtini), BEZ reči table / tablecloth / party za površinu.
Fontovi skice (svi SIL OFL, google/fonts): A DM Serif Display + Jost · B Courier Prime + Stardos Stencil · C Anton + Instrument Serif. PRE konačne izrade proveriti Registar fontova (PIPELINE §12).
Pečat: usne + prst (putanje LIPS_UP / LIPS_LO u alatu), reljef SVG svetlom — za konačan pečat ide mapa visine kao u build_envelope_40.py.

## 20. dec 10:23–10:36 (Fable 5.2) — ODLUKA: prvo B „Top Secret“; umetnost B
Nikola 10:23: „Sada idemo sa B posle ostale“. Registri pročitani sa kanvasa (PIPELINE §12) PRE izrade — izmene u odnosu na skicu:
- kanap + dva dugmeta na kraft koverti = ZAUZETO (Božićna žurka „Vrata“) → naša koverta nema ni kanap ni dugmad;
- Courier Prime = ZAUZET (Friendsmas B) → Cutive Mono; DM Serif Display i Jost zauzeti (poklon-vaučer) — bitno za pravac A;
- koža je već 80th (tamnozelena koža scene, kesten koža koverte) → površina je MAT TEGET UPIJAČ; kapkejk sa svećicom izbačen (torta sa svećicama = 80th);
- pravac A kasnije: „vrata se odškrinu, zlatno svetlo“ i „lampice se pale“ su wow Božićne žurke — A mora dobiti drugi mehanizam.

**Scena (HF Z-Image-Turbo, 8 koraka):** uspravna `src/B2-navy-u-201221.webp` (seed 201221, 1152x2048), široka `src/B2-navy-s-201222.webp` (seed 201222, 1728x1296). Svetlo: lampa GORE DESNO → koverta LX = +0.35. Prompt: obrazac 40th + „smooth matte midnight navy blue blotting paper“; rekviziti: fascikle, gumeni pečat + crveni jastučić, lupa, naočare, postolje lampe + „badly hidden“: zlatni baloni, truba, crveni poklon, dve čaše šampanjca, konfete iz fascikle.
**Pečatnik:** `src/B-pecatnik-201231.webp` (seed 201231, 576x1344, zelena pozadina): crni bakelit + crveni prsten + HROM. Isecanje `tools/cut_green_s40.py` sa `HEAD="290.5,1058,1092,93,27,257,325,1008"` (hrom ogleda zelenu pa se dodaje po obliku i pretvara u neutralan odsjaj) → `out/layers/stamp.png` 186x894, glava DOLE.
**Koverta:** `tools/build_envelope_s40.py OUT FONTDIR` (iz build_envelope_40.py): manila 226,190,126 sa smeđim i svetlim vlaknima; crvena linija + tanka linija uz dve ivice preklopa (šrafura je odbačena — čitala se kao avionska pošta / lizalica); postava „security tint“ (teget crvići na beloj) + zlatne, crvene i bele konfete; crveni vosak 186,30,28 sa USNAMA (pozlaćene) i PRSTOM preko njih, jedan prsten; otkucano „CASE FILE Nº 40“; potpis radnje smeđe-crvenim; NOV sloj `env-mark.webp` = gumeni žig TOP SECRET (centar 215,233, +4°) — stranica ga „lupi“ umesto ispisa „You’re invited“. Ispod pečata nema ništa. `out/env/`.
**Lice:** `tools/build_face_s40.py OUT FONTDIR`: krem karton, crveni okvir 30 jedinica od ivice sa rečima CLASSIFIED / EYES ONLY, teget grb „BUREAU OF SURPRISE PARTIES · KEEP IT QUIET“ sa crvenim 40 (Alfa Slab One — šablonski 4 je imao crticu „4-0“), otkucano u uglovima; `fstamp.webp` = žig TOP SECRET kao poseban sloj (kutija x 248..440, y 166..262, 3 px po jedinici) za finale. Zona teksta ista kao serija (y 270..590, x 78..402).
**Fontovi (svi SIL OFL, google/fonts /ofl/, licence u fonts-ttf/):** Cutive Mono (detalji, otkucano), Alfa Slab One (ime i broj 40), Reenie Beanie (crvena hemijska: „Shhh… it’s a surprise!“, „Don’t tell <ime>!“), Stardos Stencil (žigovi, grb, okvir). Nijedan nije u Registru (provereno 20. dec) — UPISATI u Registar.
**Storyboard:** `tools/storyboard_s40.py` → `out/sb/`, tabla `out/Surprise40-B-storyboard.jpg`, lice sa primerom `out/Surprise40-B-lice-primer.jpg` (reči postavljene PIL-om samo za prikaz; na proizvodu ih postavlja stranica).
Ponavljanje:
```
T=_wip/surprise40/tools; O=_wip/surprise40/out; F=_wip/surprise40/fonts-ttf
HEAD="290.5,1058,1092,93,27,257,325,1008" python3 $T/cut_green_s40.py _wip/surprise40/src/B-pecatnik-201231.webp $O/layers/stamp.png
python3 $T/build_envelope_s40.py $O/env $F && python3 $T/build_face_s40.py $O/face $F
python3 $T/storyboard_s40.py _wip/surprise40/src/B2-navy-u-201221.webp $O/env $O/face $O/layers/stamp.png $F $O/sb
```

## 20. dec 10:40–10:57 — STRANICA (pomoćnik na Opus-u: mehanički prenos; glavni razgovor: pokret)
- Proizvod: `product/surprise-40-invitation-1-2026-12-20/` · ključ `surprise-40-1` (hash) · kupac `personalize-s4hq.html` · probna porudžbina 1000000942 · registrovano u shared/config.js, service/config.json (listingIds []), video/videomaker.js (osnovni video `surprise-40-1-a-base.mp4` JOŠ NE POSTOJI), 404.html `?v=20261220a`. Commit 0e22f08 (prenos) + sledeći (pokret).
- Alati: `build_assets_s40.py` (STAMP_H = 1154), `serve_s40.sh`, `frames_s40.js` (uzorak DS40), `preview_s40.js`, `render_s40.js`.
- Podaci: `t` = SAMO IME (lice piše „<ime>’s 40th“; kalendar i odgovori koriste ime); NOVO polje `tw` (HH:MM) = kad slavljenik ulazi; `tm` = kad gosti stižu (to je i vreme u kalendaru). Lice: „Guests arrive by 6:30 PM“ / „Sarah walks in at 7:00 PM“.
- Pokret: žig TOP SECRET na koverti LUPI u 2,62 s (`mthump`, posle odlaska pečatnika); žig na dosijeu lupi 3,05 s posle dodira (`fthump`); reči u 4,5 s sa CRNIM TRAKAMA preko vremena i mesta (invite.js `redact`, jedna traka po redu teksta), trake se brišu sleva nadesno od 5,0 s, razmak 0,17 s (`rwipe`). `.instant` (smanjeno kretanje): bez traka.
- Provera: kadrovi port/land bez grešaka; uklapanje teksta Sarah 10,75 px (334/336), „Christopher“ i „Jo“ prolaze (pomoćnik, pre uvođenja „’s 40th“ — PONOVITI sa dugim imenom); check-consistency i run-all prošli (pomoćnik).
- Proba pokreta (NIJE listing video): `out/Surprise40-Top-Secret-proba-pokreta.mp4`, 540x960, 12,4 s, iz prave stranice (`FILL=0.9 node render_s40.js URL out 540 960 12.4`).
- OTVORENO: (1) „Make it a video“: video maker ne crta nagnut tekst (.scr −2,5°) ni podvlaku (.note) i ne zna za trake — rešiti pre osnovnog videa; (2) R8 (korak posle RSVP-a + krupan blok kada/gde) i R9 („Agent #N“, „I swear“); (3) dugo ime sa „’s 40th“; (4) dugmad u Cutive Mono su široka; (5) Registri na kanvasu; (6) široka scena pregledati; (7) sveže oko.

## 20. dec — R9 „Secret keepers“ + R8 „Tvoj red“ (pomoćnik na Opus-u)
- Servis: `POST /api/rsvp/{event}` sada vraća `{ok, changed, no}`; `no` = redni broj gosta među onima koji dolaze po koloni `created` (vreme PRVOG odgovora; izmena je ne dira), 0 za „ne“. Bez izmene šeme. Testovi u rsvp.test.mjs.
- shared/rsvp.js (v 2026-12-20a), opt-in: `words: 'secret'` (+ `who`, `date`) = „You’re in, Agent #N.“, „Not a word to X.“, „I swear“ → žeton `⟦sworn⟧` na početku polja wish; „SWORN TO SECRECY“; od dana žurke „The secret’s out!“; domaćin `&w=secret`: značka „sworn“ + „N of M guests have sworn…“. `madeBy: {url}` = beleška „made by Wishberry Studio“. Ostali proizvodi: isti HTML (rsvp-secret.test.mjs poredi 40th sa starim rsvp.js).
- Proizvod: krupan blok kada/gde (.wwhen, prvi deo .crows); kodek `mb` ('0' = isključeno), kućica na stranici kupca, `listingUrl` u CARD_CONFIG (POPUNITI posle objave), upozorenje „Careful: don’t send this link to X“.
- PAŽNJA: blok kada/gde smanjuje gotovu karticu (c1): 390x664 1,173→0,941 · 390x780 1,373→1,138 · 360x640 1,147→0,845 · 1280x860 0,879→0,761 — odluka u glavnom razgovoru.

## SLEDEĆE
R8 + R9 na stranici gosta i u spisku domaćina → provere (dugo ime, land, telefon 390) → sveže oko → videi jednom (listing, 05, osnovni) → 10 slika → paket 01–05 → tekst listinga (eRank kandidati za preostale tagove) → folder na računaru → Nikolino „da“ za main.
