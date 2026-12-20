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

## 20. dec — 10 slika listinga + paket 01–04 (pomoćnik na Opus-u)
- Slike `out/listing/etsy-listing-1…10.jpg` (2700x2025, JPEG q90 progresivno, kao 40th) — alat `tools/make_listing_s40.py` (HTML 900x675 x3). Slova: naslovi Alfa Slab One, crte velikim slovima Cutive Mono, jedan crveni rukopis najviše (Reenie Beanie #b8241e — samo slika 8), brojevi Stardos Stencil; tekući tekst Source Sans 3 (sistemski; Cutive je pretanak za duži tekst na telefonu). Boje teget/krem/crvena + manila #E2BE7E za isticanje na tegetu. 1 BEZ teksta (40 čitljiv na 190 px — provereno, i kvadratni isečak); 2 Michael (domaćin Anna); ostalo Sarah (Emma).
- Ekrani: `tools/listing_shots_s40.js` → `out/lshots/` — (a) stranica gosta, direct mod (serve_s40_l.sh, PORT 8773, /tmp/site-l): koverta 3,0 s, trake 4,92 s (pre brisanja), detalji; (b) PRAVI tok kao `service/test/rsvp-secret.test.mjs`: wrangler dev --local 8841 (VERIFIER mock) + pages-server 8842, porudžbina 1000000942, gosti Laura, Peter & Kim (Agent #2 → I swear → SWORN TO SECRECY), Clara (ne), Tom, Nina Lopez, Dave & Lisa → spisak domaćina „4 of 5 guests have sworn…". U polju linka na buyer-send lokalna adresa je zamenjena sa https://wishberrystudiogifts.github.io (ista putanja). Kadrovi u formatu videa: `tools/listing_scenes_s40.js` → `out/lscenes/` (540x960 x2, FILL 0,9 kao render_s40.js) — to su kadrovi STRANICE, ne gotovog videa: kad pomoćnik za video završi, uporediti sliku 8 sa pravim videom (trake!).
- Lice sa primerom reči: `tools/face_shot_s40.js` → `out/face/face-sample.jpg`, `face-sample-michael.jpg` (view=face, 1500x2100).
- Lice za upisivanje: `tools/make_writein_s40.py` → `out/face/face-writein.jpg/png` (OPERATION + linija + „’s 40th"; DATE, GUESTS ARRIVE BY, WALKS IN AT, LOCATION, RSVP TO; „Shhh… it’s a surprise!"). Cela kartica crtana na 98,5 % (SAFE) da bi sve bilo ≥ 0,3 in od reza: reči okvira CLASSIFIED / EYES ONLY u samoj umetnosti dolaze do 0,29 in (posle: 0,337 in). Napomena: i „Print it with your details" na stranici koristi tu umetnost u 100 % — tamo je 0,29 in.
- Paket `out/paket/`: 01 `tools/make_start_here_s40.py` + `tools/render_start_here_s40.py` (5,5x8,5 in, link = https://wishberrystudiogifts.github.io/product/surprise-40-invitation-1-2026-12-20/personalize-s4hq.html, adresa se lomi samo posle „/"; telo Roboto suženo osom širine — Barlow serije nije na ovoj mašini; dodat savet „Keep the link away from the guest of honor"); 02/03/04 `tools/make_package_s40.py` (sitna slova na 03 u Cutive Mono, ugrađena; 02 bez ijednog fonta). **05 NIJE napravljen — dolazi od pomoćnika za video** (`make_package_s40.py … <05.mp4> …` ga samo kopira kao 05_Animated-Preview.mp4).
- Alt tekstovi: `out/alt-tekstovi.txt` (svaki ≤ 250 znakova).
Ponavljanje (iz korena repoa):
```
S=_wip/surprise40; T=$S/tools; O=$S/out; F=$S/fonts-ttf; export NODE_PATH=/opt/npm-tools/node_modules
bash $T/serve_s40_l.sh >/dev/null 2>&1                    # port 8773, /tmp/site-l
mkdir -p /tmp/env5 && ENV_S=5 python3 $T/build_envelope_s40.py /tmp/env5 $F   # koverta za sliku 5 (~3 min; out/env se NE dira)
node $T/face_shot_s40.js $O/face/face-sample.jpg && node $T/face_shot_s40.js $O/face/face-sample-michael.jpg Michael Anna
python3 $T/make_writein_s40.py $O/face $F
node $T/listing_shots_s40.js $O/lshots && node $T/listing_scenes_s40.js $O/lscenes
python3 $T/make_listing_s40.py $O/listing $F $O/lshots $O/lscenes $O/face $O/env /tmp/env5 $S/src/B2-navy-s-201222.webp $O/layers/stamp.png
B=/tmp/sh-s40; mkdir -p $B/fonts && cp $F/AlfaSlabOne-Regular.ttf $F/CutiveMono-Regular.ttf $B/fonts/
python3 -c "from PIL import Image; Image.open('$O/face/face-sample.jpg').resize((750,1050),Image.LANCZOS).save('$B/face.jpg',quality=90)"
python3 $T/make_start_here_s40.py surprise-40-1-hash $B/start-here.html s4hq
python3 $T/render_start_here_s40.py $B/start-here.html $O/paket/01_START-HERE.pdf https://wishberrystudiogifts.github.io/product/surprise-40-invitation-1-2026-12-20/personalize-s4hq.html
NAME=Surprise-40th-Birthday-Invitation PEN="black or navy" FONT=$F/CutiveMono-Regular.ttf python3 $T/make_package_s40.py $O/face/face-writein.jpg - $O/paket/01_START-HERE.pdf $O/paket   # "-" = bez 05; kad video postoji: putanja do njega
```

## 20. dec — VIDEI (pomoćnik na Opus-u): lični video, osnovni video, listing video, fajl 05
- Lokalni server za videe: `PORT=8772 DIR=/tmp/site-v bash $T/serve_s40.sh` (8771 i /tmp/siteseries koristi drugi); `render_s40.js` i `video_check_s40.js` primaju `PORT` (render i `BASE`), `render_s40.js` još `CRF` i `STILLS=t1,t2 STILLDIR=dir` (samo PNG kadrovi, bez videa — za provere).
- **video/videomaker.js** (SAMO dodate linije u odnosu na main — test (g)): novo polje šablona `face` (opt-in, samo `surprise-40-1`): `rotate` (red `.scr` se čita neokrenut i crta okrenut oko svog transform-origin istom matricom), `border` (podvlaka `.note` kao oblik: border box minus padding box, eliptični donji uglovi kao u CSS-u), `redact` (trake preko `.time,.place` iz ISTOG rasporeda mernog okvira po pravilima redact() sa stranice; brišu se od 8,0667 s = dodir 3,0667 + 5,0, razmak 0,17 s, 0,44 s, cubic-bezier(.65,0,.3,1), nagib ((n%3)−1)·0,35° oko desnog kraja). Opcije putuju uz merni okvir (`iframe.wbFace`), vreme kadra kroz `FACE_T`; bez `face` kod radi isto kao pre (provereno: platno 57 kadrova 40th lično-video identično starom i novom motoru, `tools/vm_canvas_hash_40.js`).
- Osnovni video `video/surprise-40-1-a-base.mp4`: `X264_EXTRA=bframes=0 MEASURE=… FILL=1.8 PORT=8772 node $T/render_s40.js "<index.html#autoplay=1&m=DS40>" video/surprise-40-1-a-base.mp4 1080 1920 12.4 ".itxt *{visibility:hidden!important}.crows,.choice{display:none!important}"` → 1080×1920, 372 sl., 12,4 s, 4,46 MB, 1 I-kadar, bez B, bt709/tv, moov napred; bez reči i traka, SA lupom žiga na dosijeu (6,117 s). MEASURE: kartica 1036,802 × 1451,522 na (21,604; 142,086) od 7,5333 s, reči od 7,5667 s → geom = 80th/40th (cx 300.003, bottom 913.005, s 1.2375024) — brojevi nepromenjeni, komentar ažuriran. Tečnost: skokovi 0,43 (pojava koverte, serija) i 6,17 (lupa žiga — namerno).
- Kontrole i veličina kartice: render ubacuje CSS posle `arrive`, ali `open()` u trenutku dodira ponovo zove `scaleStage()` → kartica se konačno meri kad su dugmad/blok kada-gde VEĆ sakriveni → kartica serije (isto kao 40th). Na 1080×1920 blok kada/gde ionako ne smeta (vrh .crows 1729 px > 1586); na 1920×1080 sa vidljivim dugmadima bi se kartica podigla (40th −149,76 / s40 −161,68 jed.), u listing videu (dugmad sakrivena) stoji na seriji.
- `out/video/05-video.mp4`: `CRF=19 FILL=1.8 PORT=8772 node $T/render_s40.js "<URL DS40>" … 1080 1920 12.4` (sa dugmadima i blokom kada/gde, kao 80th) → 3,56 MB (CRF 18 je dao 4,11 MB > 3,8 — ponovljen render CRF 19, kao 80th). Skokovi 0,43 i 6,17.
- `out/video/listing-video.mp4`: `FILL=1.4 PORT=8772 node $T/render_s40.js "<URL DS40>" … 1920 1080 12.4 ".crows,.choice{display:none!important}"` → 3,28 MB; skokovi 0,43 i 2,10–2,17 (pečatnik izlazi iz kadra — isto kao listing 80th).
- Provera ličnog videa (`video_check_s40.js`, telefon 390×844, primer i `NAME=Christopher` + „Don’t tell Christopher!“): 372 sl., 5–6 s pravljenja, bez grešaka. Kadrovi 2,9 / 6,2 / 7,9 / 8,3 / 11,5 s naspram stranice (`STILLS`, dugmad sakrivena): redovi na ≤ 1 px (kao 80th), nagnut crveni red i podvlaka isti, trake na pravim redovima i u istoj fazi brisanja, ništa dvostruko.
- Testovi (čist worktree commit-a 72e46a2): `run-all.mjs` → „All steps passed.“ (site 82/82, API 143, RSVP 65 …); `check-consistency.mjs` → „Settings are consistent.“ (napomena: listingIds prazan). U radnom folderu, dok drugi pomoćnik ima neuskladištene izmene, (g) pada zbog NJIHOVIH fajlova; LAB (i) je jednom pao (nije ponovljeno).
- OTVORENO: (1) —; (2) ostali proizvodi koriste svoje `?v=` za videomaker.js — izmena je opt-in, njima nije potreban novi broj.

## 20. dec ~12:40–13:00 — OBNOVA posle nove umetnosti (pečat SHHH / 40 / TOP SECRET, manji žig dosijea, nova naslovna) — pomoćnik na Opus-u
- Server: `PORT=8775 DIR=/tmp/site-r bash $T/serve_s40.sh` (POSLE novog osnovnog videa server ponovo pokrenuti — kopija sajta nosi stari .mp4!). `face_shot_s40.js`, `listing_scenes_s40.js`, `listing_shots_s40.js` i `preview_s40.js` sada primaju `PORT` (podrazumevano kao ranije: 8773 / 8771).
- Videi (iste komande, PORT=8775, URL = index.html#autoplay=1&m=<DS40 bez c i ev>): osnovni 4,42 MB, 05 3,52 MB (CRF 19), listing 3,25 MB; sva tri 372 sl., 12,4 s. MEASURE: kartica 1036,802 × 1451,522 na (21,604; 142,086) — isto kao pre, red u videomaker.js nepromenjen. video_check (Sarah, Christopher): bez grešaka, ~4,7 s; kadrovi naspram stranice ≤ 1 px.
- Ekrani: `listing_shots_s40.js` — kod kupca isključena beleška „made by“ (`mb` '0'); NOV snimak `guest-form.png` (Peter & Kim: ime, „how many“ 2, želja, popunjeno, pre slanja; unutar kutije pomereno da se dugme „Send my reply“ vidi celo); Clarina želja bez „lips“.
- Slike: 2 = objekti naslovne (`card_obj`/`env_obj`, LIGHT, GRAIN) + teget veo ispod teksta desno; 4 = guest-form / guest-sworn / host-top sa novim natpisima; 5 podnaslov „RED WAX · SHHH · A TOP SECRET STAMP“; 7 nova rečenica o dva vremena; 8 = kadrovi PRAVOG `out/video/05-video.mp4` u 2,9 / 7,9 / 11,5 s (`ffmpeg -ss T -i 05-video.mp4 -frames:v 1 out/lscenes/vid-T.png`); 9 pitanje „Will my link stop working?“.
- 01_START-HERE: telo Barlow Semi Condensed → Barlow Condensed (TTF iz google/fonts, `fonts-ttf/Barlow*.ttf` + OFL-barlow*.txt; u build folder `fonts/`); Semi Condensed ne staje na stranu, uzet Barlow Condensed (kao 40th). Vraćeni redovi kao na 40th (lead, „no names to type“, „Copy the list“, cela pomoć, fajlovi u jednoj koloni); „Send it online“ skraćen na „…envelope and tap to reply.“ da stane. Paket sada SA 05 (`make_package_s40.py … $O/video/05-video.mp4 …`).

## 20. dec ~13:00–13:15 — završni pregled glavnog razgovora (posle regeneracije 4fe3eff)
Pregledano svih 10 slika (cele i naslovna na 190 px + kvadratni isečak), kadrovi oba videa, PDF strane paketa. Ispravljeno:
- **05-video bez sitne dugmadi na kraju.** Pri FILL=1.8 dugmad i blok kada/gde ispod kartice bili su nečitljivo sitni (i link „Send an invitation like this“ u fajlu koji kupac prosleđuje). Novi render: `CRF=19 FILL=1.8 PORT=8772 node $T/render_s40.js "<index.html#autoplay=1&m=<DS40 bez c i ev>>" out/video/05-video.mp4 1080 1920 12.4 ".crows,.choice{display:none!important}"` → 3,48 MB, 372 sl., 12,4 s, pageErrors=0. Sada 05 = ono što pravi „Make it a video“ (kartica sama na kraju). RAZLIKA OD SERIJE (80th/40th imaju dugmad u 05) — predlog da se i tamo skloni, kad se ti fajlovi budu dirali. `paket/05_Animated-Preview.mp4` = isti fajl. Stari 05 sa dugmadima nije sačuvan u repou (4fe3eff ga ima).
- **Naslovna:** telefon sada pokazuje ekran gosta BEZ linka radnje (`tools/guest_clean_s40.js` → `out/lshots/guest-done-clean.png`, kodek mb '0'; server serve_s40_l.sh 8773). Slika 3 i dalje pokazuje podrazumevano stanje (link vidljiv) — opis listinga to kaže.
- **Slika 5:** pečatnik LEŽI na koverti (rotate 64°, kontaktna + bačena senka od lampe) — stajao je uspravno na ravnoj koverti i „lebdeo“.
- **Slika 8:** tri veća telefona u lepezi kroz celu visinu (bili su u gornje dve trećine, dole prazno); kadrovi novog 05 (2,9 / 7,9 / 11,5 s); tekst desno 192 px.
- `alt-tekstovi.txt` (5: „lying beside it“; 8) i `listing-tekst.txt` (pečat „SHHH, 40, TOP SECRET“; tačka o linku radnje: „Under the buttons, and after they reply… one tick on your page switches it off“; plan slika 5) usklađeni. Opis 6.332 znaka.
- Pregledne table `out/Surprise40-Top-Secret-naslovna.jpg` i `…-10-slika-pregled.jpg` obnovljene (5×2, 720×540 po slici).
- Nije dirano: stranica proizvoda, servis, video maker (testovi od 4fe3eff važe: run-all „All steps passed.“, check-consistency „Settings are consistent.“).
- Primećeno, nije menjano: checkbox na stranici kupca kaže „…note to guests after they reply“, a isključuje i link ispod dugmadi (ide u korist kupca); 01 kaže „up to 100 invitation links“, ekran stranice „up to 300 openings“ (dva različita ograničenja, kao u seriji).

## 20. dec ~15:20 — sveže oko 2/2: slika 4 vremena, slike 7 i 9 tekst (pomoćnik na Opus-u)
- **Slika 4, desni telefon:** odgovori više nisu svi „Dec 20, 12:47 PM“. `listing_shots_s40.js` posle šest odgovora upisuje vremena u LOKALNI D1 fajl (python sqlite3 na `H.findSqlite(svc.dir)`, kao `service/test/rsvp.test.mjs`): `created = updated` = Laura Jan 6 7:12 PM, Peter & Kim Jan 7 9:41 AM, Clara Jan 9 8:03 PM, Tom Jan 12 12:26 PM, Nina Lopez Jan 15 6:58 PM, Dave & Lisa Jan 22 10:14 PM (vreme Austina, CST = UTC−6; redosled isti kao slanje → spisak i „Agent #N“ po `created` ostaju: Laura #1, Peter & Kim #2). Telefon domaćina radi u `timezoneId America/Chicago` (samo on; kupac i gosti kao pre). „updated …“ na spisku = `now` iz servisa: samo u pregledaču domaćina polje `now` odgovora `/api/guests` postavljeno na poslednji odgovor (Jan 22, 10:14 PM). Kod servisa i sajta nije diran. Srednji telefon nema vreme.
- **Slika 4, levi telefon (`guest-form.png`):** kutija skrolovana dalje (dugme se pomera NAGORE, ostaje celo) dok „Your name“ ne stoji 14 css px ispod vrha — nema više odsečenog reda naslova (log: before 42 → after 45, max 107, btnInside true).
- Snimci napravljeni u `/tmp/lshots-new`, u `out/lshots` preneti SAMO `guest-form.png`, `host-top.png`, `host-list.png` (ostali isti do piksela, osim `buyer-send.png` — nasumični hash u linku; stari zadržan da slika 6 ostane ista).
- **Slike 7 i 9:** tekstovi već izmenjeni u `make_listing_s40.py` („Two times keep the surprise safe…“; 02 „blank, to write by hand“; 05 „…what guests see (sample details)“). Slike 1–10 napravljene u `/tmp/listing-new`, razlika piksela prema starim: 1, 2, 3, 5, 6, 8, 10 = 0 (identične); promenjene samo 4, 7, 9 → kopirane u `out/listing/`. Na 9 redovi 02 i 05 sada idu u dva reda (staje, ništa odsečeno).
- Pregledna tabla `out/Surprise40-Top-Secret-10-slika-pregled.jpg` obnovljena (5×2, 720×540 po slici, razmak 14 px, pozadina (19,22,41), q90 — isti raspored kao ranije).
```
S=_wip/surprise40; T=$S/tools; O=$S/out; F=$S/fonts-ttf; export NODE_PATH=/opt/npm-tools/node_modules
bash $T/serve_s40_l.sh >/dev/null 2>&1                    # 8773; servis 8841 + pages 8842 pokreće sam skript
node $T/listing_shots_s40.js /tmp/lshots-new && cp /tmp/lshots-new/{guest-form,host-top,host-list}.png $O/lshots/
mkdir -p /tmp/env5 && ENV_S=5 python3 $T/build_envelope_s40.py /tmp/env5 $F   # ~1,5 min
python3 $T/make_listing_s40.py /tmp/listing-new $F $O/lshots $O/lscenes $O/face $O/env /tmp/env5 $S/src/B2-navy-s-201222.webp $O/layers/stamp.png
cp /tmp/listing-new/etsy-listing-{4,7,9}.jpg $O/listing/
(lsof -i :8773 -t | xargs -r kill)
```

## 20. dec ~15:30–17:10 — završni deo (glavni razgovor, Opus 5.5)
- Slika 9: redovi 02 i 05 skraćeni da stanu u jedan red. SHARE_TEXT kupca: „Please don’t forward this link.“. Opis: 30 dana od prvog otvaranja, spisak gostiju do 60 dana posle žurke, gde je broj porudžbine, konfete „scattered across the desk“.
- Testovi: `git branch main origin/main` (test (g) traži lokalnu granu main), pa `node service/test/run-all.mjs` → „All steps passed.“
- `main` 73e85f0 = svi fajlovi grane OSIM `_wip` (`git checkout surprise40-wip -- $(git diff --name-only main surprise40-wip -- . ':(exclude)_wip')`).
- Uživo: probna porudžbina 1000000942 na produkciji NE otključava pravi proizvod (samo lab) — to je namerno; provera = SHA fajlova + `/api/status`.
- Posle objave (pon 21. dec): listing ID → service/config.json; Share & Save → CARD_CONFIG.listingUrl u index.html proizvoda + nova `?v=`; push na main uz Nikolino „da“.
