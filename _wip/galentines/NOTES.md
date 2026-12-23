# Galentine's pozivnica „Love Is in the Air“ — NOTES (grana `galentines-wip`; početak pon 21. dec 2026, fabrika 10:13)

Glavni dokument: projekat „DORADA Galentines Love Is in the Air - stanje rada“. Ovde su alati, slike i kako se sve ponavlja.
Proizvod: `product/galentines-invitation-1-2026-12-21/` · ključ `galentines-1` (hash) · kupac `personalize-g7lv.html` · probna porudžbina 1000000943.

## Koncept (izabrao Claude po mandatu, PRAVILA 0 §16)
Jedna priča: **balon-srce donosi pozivnicu.** v2 (22. dec, VAŽI): bela satenska traka crvenog balona je VEZANA POD PEČATOM-SRCEM (vosak sipan preko trake, dva repa vire ispod) → balon spusti kovertu koja visi ravno sa pečata, koverta legne na karirani stolnjak, balon ostane iznad i njiše se → dodir: balon se podigne i POVUČE PREKLOP (kraj trake ostaje na vrhu preklopa) → balon ostaje vezan za otvoreni preklop, pozivnica izađe sama i uspravi se ispred balona → tri slobodna balona-srca prolete iza pozivnice → reči.
v1 (21. dec, ODBAČEN): traka je ulazila pod preklop, balon je izvlačio pozivnicu i puštao je. Nikola 21. dec ~23:40: „balon koji nije vezan ni za šta … koverta se otvara preko njega i sam kanap koji koverta pri otvaranju nekako preskače i nije realistično vezan ni za šta deluje neozbiljno“. Pouka: Samokontrola 14 (PIPELINE §12).
Odbačeni pravci: B „Sealed with a Kiss“ (karmin; blizu 50th blush, potezi karmina ≈ „naslikano rukom“ 70th, sveže oko 20. dec: usne dvosmislene) · C „Box of Chocolates“ (kutija koja se otvara = pica kutija Friendsmas; braon sličica ne kaže Galentine's za sekund).

## Slike (HF Z-Image-Turbo, 8 koraka; promptovi po obrascu 40th: „The entire image … one continuous flat surface covered with … gingham fabric“)
| Fajl | Seed | Napomena |
|---|---|---|
| src/A-gingham-u-211201.webp | 211201 | USPRAVNA scena (1152×2048): roze-beli karirani stolnjak, tri folija-balona srca (crven, roze, puder), dve kupe rozea, makaronsi, ranunkulusi, papirna srca; prozor gore levo → svetlo gore LEVO (LX −0,35) |
| src/A-gingham-s-211212.webp | 211212 | ŠIROKA scena (1728×1296), sto viđen spreda, kockice paralelne ivici |
| src/A-gingham-u-211202-rezerva.webp, A-gingham-s-211211-rezerva.webp | 211202, 211211 | rezerve (uzan sto / sto ukoso) — 211211 je lepa za listing slike |
| src/baloni-211221.webp | 211221 | tri balona-srca na belom (1872×1248) → isečci |

## Alati (iz korena repoa)
```
G=_wip/galentines; T=$G/tools; O=$G/out; F=$G/fonts-ttf; P=product/galentines-invitation-1-2026-12-21; export NODE_PATH=/opt/npm-tools/node_modules
python3 $T/cut_balloons_gal.py $G/src/baloni-211221.webp $O/layers          # balloon-red/pink/blush.png (Lab a* + zasićenje; bez GrabCut-a — širio se u senke)
python3 $T/build_envelope_gal.py $O/env $F                                 # ~15 s; ENV_S=5 za krupni kadar
python3 $T/build_face_gal.py $O/face $F                                    # face-bg.jpg (bez reči), face-full.jpg (PRIMER reči, samo za table)
python3 $T/build_assets_gal.py $O/env $O/face $G/src/A-gingham-u-211201.webp $G/src/A-gingham-s-211212.webp $O/layers $P/assets
bash $T/serve_gal.sh                                                       # lokalna kopija, mode direct, port 8781 (posle: lsof -i :8781 -t | xargs kill)
node $T/frames_gal.js OUT port 0.0,1.0,2.9 1.5,2.75,3.9,5.6                 # kadrovi (dolazak s, posle dodira s); land = široko; buyer = stranica kupca
FILL=0.9 node $T/render_gal.js "http://127.0.0.1:8781/$P/index.html#autoplay=1&m=<DGAL>" $O/video/proba-pokreta-540.mp4 540 960 12.4   # PUNA adresa!
python3 $T/check-video-smoothness.py $O/video/proba-pokreta-540.mp4
```
DGAL (primer): t Brunch · s „bubbly, bites & my favorite girls“ · d 2027-02-13 (subota) · tm 11:00 · p „Emma’s Place, 24 Maple Street, Austin“ · dc „Wear something pink“ · n „bring your favorite bottle“ · r Emma · rd 2027-02-06 · h „Emma & Chloe“ · q b.

## Koverta (`build_envelope_gal.py`) — svoja, ništa od druge
VODORAVNA A7 430×312 (motor stranice), mat TREŠNJA-CRVEN pamučni papir (200,34,50) sa tamnijim i svetlijim vlaknima; preklop „dno srca“ (ivice su ispupčene krive y = TIP·(1−t)^0,70, vrh blago zaobljen) sa jednom puder linijom uz ivicu; postava puder-roze sa papirnim srcima (crvena, roze, bela — srca sa stola scene); pečat = SRCE od bisernog puder voska (246,182,196) sa izdignutim „xo“ (Shrikhand) pretrljanim trešnja bojom i tankom linijom srca; „You’re invited“ belom gel olovkom (Oooh Baby) na džepu; potpis radnje puder mastilom. Ispod pečata DVA REPA bele satenske trake u `env-seal.webp` (od (SC.x, SC.y+6) do (SC.x−21, SC.y+57) i (SC.x+17, SC.y+60), krajevi „lastin rep“) — traka balona je uhvaćena pod voskom. BEZ sipanja voska i pečatnika (potpis rođendanske serije), bez žiga, kanapa, dugmadi, traka.
geom: TIP 176, BT 125, QF 0,70, pečat (215,163) poluširina 37.

## Lice (`build_face_gal.py`) — štampa u dve boje, ništa sa scene
Topla bela (253,247,242); gornja trećina TREŠNJA blok do y=232 sa REKAMA (16 polukrugova r=15); u bloku ton-u-ton srca (lak), mala slova „YOU’RE INVITED TO“ (Figtree 650, puder) i „Galentine’s“ (Shrikhand 67 jed., topla bela + roze pomerena senka), sedam malih srca; dole „xoxo“ (Shrikhand, puder). Reči kupca ispod reckâ (zona y 272..616, x 62..418): vrsta žurke (Shrikhand, trešnja) → rukopisni red (Oooh Baby, roze) → datum/vreme/mesto (Figtree verzal, vino) → raspored, dress code → napomena (Oooh Baby) → RSVP / Hosted by.

## Stranica (21. dec; mehanički prenos pomoćnik na Opus-u ~264 hilj. tokena, 18 min; pokret glavni razgovor na Fable-u)
- Podaci: t (vrsta žurke, 22), s (red, 44), h, d, tm, p, sc, dc, n, r, c, rd, ev, mb, **q** ('' poruka domaćinu · 'b' „What are you bringing?“ · 'd' „Your go-to drink?“). Bez k / y / tw.
- `shared/rsvp.js` 2026-12-21a: nove vrste reči `bring` („Who’s bringing what“) i `drink` („Drink orders“) — kao `song`; ostali proizvodi bajt-isti (test). Novi test `service/test/rsvp-bring.test.mjs` (37 provera), pravilo u `check-consistency.mjs`.
- Registrovano: shared/config.js, service/config.json (listingIds [] — POPUNITI posle objave), video/videomaker.js `TEMPLATES['galentines-1']` (red 40th, bez `face`; osnovni video `galentines-1-a-base.mp4` JOŠ NE POSTOJI — pravi se jednom na kraju, pa MEASURE).
- Dugmad „Count me in“ / „Can’t make it“; blok kada/gde (pravi tekst 16 px) iznad dugmadi; `listingUrl` prazan → POSLE OBJAVE Share & Save link.
- **Pokret v2 (invite.js build + invite.css; 22. dec):** list `.envroot.rbl` (z 6 dok je zatvoreno → 2 u 0,5 s otvaranja, `rbldown`, da kartica pređe PREKO trake) sa `.slide > .bal > .balsway > [svg traka od ureza srca naviše, balon]`. Sidra u jedinicama koverte: `rootY(v, tilt)` projektuje tačku koverte; NOTCH = seal.y − 16,5 (urez srca), TIPD = 174 (vrh otvorenog preklopa).
  - Dolazak 0,2–2,4 s: `.slide` (svi listovi) `floatdown` jednom krivom + klatno kao zasebno svojstvo `rotate` (`swing`), oslonac = balon (`transform-origin:215px var(--boy)`); koverta visi RAVNO (nagib stola) — `hang` / `balhang` više ne postoje; senke `eair` / `econ` / `bshin`; `.balsway` se njiše stalno.
  - Otvaranje: `balflapa` 0,1–0,5 s i `balflapb` 0,5–0,95 s — po 17 ključnih kadrova koje `flapCurve()` računa iz stvarnog okretanja preklopa (v = ±d·cos a·1600/(1600 − d·sin a)) i upisuje u `<style id="balkf">`; zato kraj trake ostaje na pečatu/vrhu preklopa u svakom kadru (prva v2 proba sa pravom linijom je bežala ispred preklopa). Balon ostaje vezan (`.instant .bal` = krajnji položaj). Finale `.fb1–3` (roze, puder, roze) 2,55–4,45 s iza kartice.
  - `.cam` NEMA transformaciju (serija je zumirala na pečat): sa njom je meki rub scene (z 6) prelazio preko uglova kartice.
- Provera 21. dec: kadrovi port/land bez grešaka, fontovi učitani, primer staje na najvećoj veličini (11,5 px); proba pokreta 540×960: 372 sl., skokova 0, ponovljeni kadrovi samo 0,03–0,2 s i od 9,2 s (mirno); `run-all` „All steps passed.“, `check-consistency` „Settings are consistent.“ (napomena: listingIds prazan).

## 22. dec (fabrika, dan 2; Fable 5.2) — pregled u punoj rezoluciji, ceo tok, demo, sveže oko 1/2, dorade, naslovna
- **Alati novi:** `tools/walk_gal.mjs OUT [q]` (ceo tok kupac → gost → domaćin na telefonu 390×844, svoj servis 8841 + stranice 8842; slike walk-1…10, veličine teksta) · `tools/phone_shot_gal.js OUT.png [sealed]` (ekran gosta 1170×2532 za slike listinga: kraj sa dugmadima, `mb` '0', izmišljen `ev`; `sealed` = koverta čeka dodir) · `tools/make_cover_gal.py PHOTO OUT.jpg [--screen X,Y=SNIMAK.png]… [--card x1,y1,…,x4,y4=LICE.png]` (FOTOGRAFISAN MOCKUP: Z-Image fotografija stola sa PRAZNIM belim ekranima / karticom; naš ekran i lice se projektuju na njih i primaju svetlo fotografije; radi u 2× pa smanjuje; ekran = svetla povezana oblast oko zadate tačke, uglovi iz pravih delova ivice na omotaču — urez ne vuče gornju liniju).
- **Fotografije za mockup (HF Z-Image-Turbo, 8 koraka, 1728×1296):** `src/cover-two-phones-close-221221.webp` (seed 221221 — NASLOVNA: dva telefona krupno, crvena koverta, crven i roze balon, ranunkulusi, čaša) · `src/cover-two-phones-221211.webp` (221211, širi kadar) · `src/cover-mockup-221202.webp` (221202: prazna kartica 5×7 na crvenoj koverti + telefon — za sliku štampe; uglovi kartice TL 289,468 · TR 806,387 · BR 1018,1016 · BL 429,1132) · `…221201-rezerva.webp`. Prompt: „(Close-up) high-angle product photograph looking down at about 65 degrees onto a table covered with a pink and white gingham checked cotton tablecloth, soft morning daylight from a window on the upper left … two identical modern smartphones … both screens completely blank pure white and switched on … No text anywhere, no logos, no hands.“
- **Naslovna (važi): `out/listing/etsy-listing-1.jpg` = `out/cover/cover-v4.jpg`** — `python3 $T/make_cover_gal.py $G/src/cover-two-phones-close-221221.webp OUT --screen 700,700=$O/cover/phone-sealed.png --screen 1250,700=$O/cover/phone-end.png`. Levo: koverta sa balonom čeka dodir; desno: otvorena pozivnica sa dugmadima. Bez teksta. v2 (štampana kartica + telefon) dobila 7/7 kod svežeg oka: „ništa ne kaže animirano / link / RSVP; kartica i koverta sugerišu poštu“.
- **Stranica — izmene (sve u `product/…/invite.js|css`, `index.html`; `?v=20261222a`):** (1) koverta i balon blede iza kartice 3,7–4,4 s (`envgone`); (2) JAVNI DEMO: goli link (bez `#m`) = primer (`sample()`, uvek sledeći 13. feb), `allowBare` u shared/config.js, obrazac `WBRsvp.form({demo:true})` — ništa se ne čuva i ne šalje (shared/rsvp.js 2026-12-22a, opt-in; test `service/test/rsvp-demo.test.mjs`, 17 provera, u run-all); pločica „LIVE DEMO · Make it yours on Etsy →“ dok koverta čeka, poslednje dugme „Get this invitation on Etsy“; (3) STRANICA POPUNJAVA EKRAN: `#view` (fixed, clip — bez njega su delovi van prozora širili raspored na telefonu i sve je bilo ~1,5× veće), scena sama raste oko sredine pozornice dok ne pokrije prozor (`scaleStage`, do 1,3×), iza nje zamućena kopija `#fill`, ivice scene maskom; `--bandx/--bandy` (koliko prozor prelazi pozornicu) za veo i balone finala; `#stage` više ne seče; (4) traka = JEDNA satenska traka 5 jedinica (svg 3 poteza), počinje 3 jedinice iznad ureza srca (NOTCH = seal.y − 19,5) na patrljku koji izlazi ispod voska; (5) preklop: `.flapBbox` 454×244, `top:-241.8px` (2,2 preklapanja na pregibu), TIPD 171,8; flapA 0,45 s (.42,0,.85,.55), flapB od 0,55 s; (6) `ENV.out` 318 (kartica legne jasno IZNAD koverte); (7) baloni finala: roze, crven, roze — svaki sa svojom trakom, kreću ispod donje ivice prozora; bež (blush) izbačen iz sredstava.
- **Koverta (`build_envelope_gal.py`):** papir — zub umesto oblaka; BEZ odštampane linije uz preklop (ivicu daju reljef i senka); senka na stolnjaku tanka i usmerena (dole-desno); pečat nepravilniji, „xo“ UTISNUT (bez boje), greben trake pod voskom; repovi 5 jedinica + patrljak kod ureza; `env-flapin.webp` 1362×732 (ROWS_U 228): iza vrha otvorenog preklopa vire poleđina voska i dva repa; gornjih 10 jedinica čisto (np.roll je prebacivao senku pregiba na vrh slike = bleda linija preko stolnjaka).
- **Odluke:** reči ostaju u 4,5 s (isti trenutak na stranici i u ličnom videu; zaglavlje „Galentine’s“ je na kartici od trenutka kad se okrene). Na telefonu naslovne levo je ZAPEČAĆENA koverta (jedinstven motiv + „tap to open“ = digitalno), desno otvorena pozivnica (RSVP dugmad).
- **Sveže oko 1/2 (10:40, pre dorada): naslovna 7, realizam naslovne 7, stranica 6.** Lista i šta je urađeno: DORADA §9.
- Provere: `rsvp-demo` 17/17; `run-all` posle izmena — vidi DORADA STATUS.

## OTVORENO (sledeći radovi) — stanje 22. dec
A. Videi JEDNOM (stranica je sada konačna osim ako pregled 23. dec nešto nađe): osnovni (`galentines-1-a-base.mp4`, MEASURE → videomaker.js), listing 1920×1080, fajl 05 1080×1920 — PROVERITI kako `render_gal.js` (FILL) radi sa novim `#view` / skaliranjem scene; `check-video-smoothness.py`; lični video (`video_check`) naspram stranice.
B. Slike 2–10 (alat po uzoru na `make_listing_s40.py`; slike sa stolom praviti kao mockup, ne lepljenjem): 2 štampana kartica + telefon (`cover-mockup-221202`), 3 šta gost vidi (3 telefona), 4 odgovori i spisak („What are you bringing?“), 5 koverta krupno (ENV_S=5), 6 dva minuta do linka (kupac), 7 lice krupno, 8 video, 9 šta dobijaš (5 fajlova), 10 štampa. Demo adresa na slici „Try it first“?
C. Lice za upisivanje, START-HERE, paket 01–05, alt tekstovi, `preview.jpg` (og slika) iz nove stranice.
D. Tekst listinga (etsy-listing; eRank tagovi ponovo proveriti; naslov počinje „Galentines Invitation“), Baza §8a E19 dopuna, panel kupaca.
E. Sveže oko 2/2 na gotovom (naslovna + sličica, 4–5 kadrova, 2 slike listinga), Samokontrola PIPELINE §12 (1–14), Registri na kanvasu (koverta: bez linije, traka 5 jed.; nova stavka Samokontrole o `#view`), pa Nikola (najkasnije sub 26. dec).

## (staro) OTVORENO 21. dec

0. v2 nije gledan na širokom ekranu ni u 1080×1920; krupni kadrovi veze po Samokontroli 14 (6+ trenutaka) ponoviti u punoj rezoluciji.
1. Pregled pokreta u punoj rezoluciji (1080×1920): ivice balona, traka, senka balona; balon koji lebdi prekriva balone scene — proceniti (pomeriti udesno / manji?).
2. Kartica je 1,8 s bez reči (reči u 4,5 s — pravilo motora zbog ličnog videa); razmisliti da blok „Brunch“ dođe ranije samo na stranici (NE u osnovnom videu).
3. Stranica kupca: pregledati tekstove (pomoćnik ih je preneo po brifu), probati ceo tok lokalno sa servisom (kao `rsvp-bring.test`).
4. Široki ekran: proveriti da balon vezan za otvoreni preklop staje u kadar.
5. Zatim, JEDNOM na kraju: osnovni video + MEASURE, listing video, fajl 05, 10 slika (naslovna: scena + koverta + telefon + balon), lice za upisivanje, START-HERE, paket 01–05, alt tekstovi, tekst listinga (veština etsy-listing), sveže oko (najviše 2×), panel kupaca, Samokontrola PIPELINE §12, Baza §8a red.

## 23. dec — slike 2–10, paket, lični video (pomoćnik na Opus-u)
- **Slike 2–10** `out/listing/etsy-listing-2…10.jpg` (2700×2025, q90 progresivno) — `tools/make_listing_gal.py` (HTML 900×675 ×3; naslovi Shrikhand ≥ 54 px, tekst Figtree 600 ≥ 26 px, sitna velika slova u trešnja traci sa reckama sa kartice; na 5 traka je VINO jer se trešnja stapala sa kovertom). Pregled `out/Galentines-10-slika-pregled.jpg`. Oooh Baby se u naslovima ne koristi (rukopis je već na licu).
- **Ekrani** `tools/listing_shots_gal.js` → `out/lshots/` — (a) stranica gosta direct (dolazak 1,3 s; otvaranje 0,8 s posle dodira), (b) PRAVI tok (8841/8842, porudžbina 1000000943, šest gostiju, vremena u lokalnom D1, domaćin America/Chicago; na ekranu kupca lokalna adresa zamenjena javnom). Fraunces se služi iz `video/fonts` (Google Fonts ovde nije dostupan; bez toga su naslovi u zamenskom fontu).
- **Slika 5:** `tools/make_env_closeup_gal.py` → `out/lshots/art-5.jpg` (koverta ENV_S=5 bez pečata → traka → `env-seal.webp`, pa traka izlazi ISPOD voska; traka ravna, dvaput se okrene; senke dole-desno). **Slika 7:** `make_cover_gal.py` → `out/lshots/mock-7.jpg`.
- **Slika 8:** srednji kadar je 4,4 s (pozivnica izlazi iz koverte), NE 6,2 s: tada je kartica još bez reči i izgleda kao prazan šablon. **Slika 9:** kartica pored telefona je verzija ZA UPISIVANJE (to je u fajlovima 02–04).
- **Lice za upisivanje** `tools/make_writein_gal.py` → `out/face/face-writein.jpg|png` (THE PARTY, DATE, TIME, PLACE u dva reda, RSVP TO; redovi na 0,48 in). **Paket** `out/paket/` 01–05 (svi < 3,5 MB); 02 sada ima TrimBox i BleedBox. START-HERE: savet za pisaljku je u redu fajla 02 (nije stajao u „Print it“).
- **Slika za pregled linka:** stvarni fajl je `product/…/assets/preview.jpg` (index.html ga tako zove). Bio je OD SURPRISE 40th — napravljen nov iz konačne stranice (`tools/preview_gal.js`, 1200×630, isečak y 165 da stanu ceo balon i koverta).
- **Lični video** (`tools/video_check_gal.js`, 390×844; primer i t „Cocktails & Appetizers“ 22, s 44, mesto 100 znakova): 372 sl., 12,4 s, 4,1 s pravljenja, bez grešaka stranice (jedina poruka: blokiran Google Fonts u ovom okruženju). Naspram stranice u 2,9/6,2/7,9/8,3/11,5 s: isti broj redova, pomeraj reči ≤ ~1 px (1080×1920), ništa dvostruko. PAŽNJA: „Cocktails & Charcuterie“ ima 23 znaka — polje prima 22.
```
G=_wip/galentines; T=$G/tools; O=$G/out; F=$G/fonts-ttf; export NODE_PATH=/opt/npm-tools/node_modules PORT=8783
DIR=/tmp/site-gal-l bash $T/serve_gal.sh                                   # posle: lsof -i :8783 -t | xargs kill
mkdir -p /tmp/env5 && ENV_S=5 python3 $T/build_envelope_gal.py /tmp/env5 $F   # ~1,5 min
node $T/listing_shots_gal.js $O/lshots; node $T/phone_shot_gal.js $O/lshots/guest-end.png
node $T/face_shot_gal.js $O/face/face-sample.png                            # FACE='{"t":"…",…}' → face-girlsnight.png, face-winepaint.png
for t in 2.9 4.4 11.5; do ffmpeg -y -ss $t -i $O/video/05-video.mp4 -frames:v 1 $O/lshots/vid-$t.png; done
python3 $T/make_cover_gal.py $G/src/cover-mockup-221202.webp $O/lshots/mock-7.jpg --card 289,468,806,387,1018,1016,429,1132=$O/face/face-sample.png --screen 1180,700=$O/lshots/guest-end.png
python3 $T/make_env_closeup_gal.py /tmp/env5 $O/layers $G/src/A-gingham-s-211212.webp $O/lshots/art-5.jpg
python3 $T/make_writein_gal.py $O/face $F
python3 $T/make_listing_gal.py $O/listing $F $O/lshots $O/face $O/lshots/art-5.jpg $G/src $O/lshots/mock-7.jpg   # + etsy-listing-N za jednu
B=/tmp/sh-gal; mkdir -p $B/fonts && cp $F/Shrikhand-Regular.ttf $F/BarlowCondensed-*.ttf $B/fonts/
python3 -c "from PIL import Image; Image.open('$O/face/face-sample.png').convert('RGB').resize((750,1050),1).save('$B/face.jpg',quality=90)"
python3 $T/make_start_here_gal.py galentines-1-hash $B/start-here.html g7lv
python3 $T/render_start_here_gal.py $B/start-here.html $O/paket/01_START-HERE.pdf https://wishberrystudiogifts.github.io/product/galentines-invitation-1-2026-12-21/personalize-g7lv.html
NAME=Galentines-Party-Invitation PEN="dark red or black" FONT=$F/BarlowCondensed-Regular.ttf python3 $T/make_package_gal.py $O/face/face-writein.jpg $O/video/05-video.mp4 $O/paket/01_START-HERE.pdf $O/paket
node $T/preview_gal.js galentines-invitation-1-2026-12-21 product/galentines-invitation-1-2026-12-21/assets/preview.jpg
node $T/video_check_gal.js /tmp/pv.mp4                                      # FILL_IN='{"t":"…"}'; štampa m za render_gal.js STILLS
```

## 23. dec — glavni razgovor (Fable 5.2): E21, videi, pregled slika, tri dorade proizvoda
- **E21 (Baza §4e):** `shared/rsvp.js` 2026-12-23a — `showDone` vraća kutiju na vrh (`container.scrollTop = 0`), beleška „made by“ je jedan red („Planning one of your own? Wishberry Studio made this.“). Test `rsvp-secret` više NE pomera skrol sam i meri šta gost vidi posle pravog klika na 390×780 i 390×664. `?v=20261223a` u index.html Galentine's i Surprise 40th i u `shared/guests.html`. Brojač (E21 tačka 3) NIJE rađen — traži izmenu servisa i teksta o privatnosti; posle slanja pozivnice Nikoli.
- **Videi (jednom):** `video/galentines-1-a-base.mp4` (FILL 1.8, bframes=0, reči i dugmad sakriveni; MEASURE = kartica serije 1036,802 × 1451,522 na (21,604; 142,086), reči od 7,5667 s → red u videomaker.js nepromenjen, samo komentar), `out/video/05-video.mp4` (CRF 19, 2,85 MB, bez dugmadi), `out/video/listing-video.mp4` (1920×1080, **FILL 1.2** = prirodna veličina širokog ekrana: pri 1.4 je balon posle otvaranja bio presečen gornjom ivicom, a balon je priča). Skokova 0 na sva tri. `render_gal.js` radi sa novim `#view` bez izmena.
- **Gost koji ne dolazi (našao pregled slike 3):** forma ga je pitala „What are you bringing?“, a domaćin je njegovu poruku video pod „Who’s bringing what“. Sada (opt-in `noWishLabel` / `noWishPlaceholder`; `yesOnly` za reči bring / drink): „Can’t make it“ → polje „A note for Emma (optional)“, hint „So sorry to miss it…“; na spisku domaćina se pod naslovom skupljaju samo odgovori gostiju koji DOLAZE, a poruka gosta koji ne dolazi stoji u njegovom redu (i u „Copy the list“). Test `rsvp-bring` +14 provera (51/51). Ostali proizvodi isti HTML (testovi).
- **Adresa na kartici:** `keepAtCommas` u invite.js — kratki delovi adrese između zareza drže se zajedno (nema više „MIA’S APARTMENT, 8 / PEARL STREET, DENVER“); kalendar, mapa i blok kada/gde dobijaju tekst kako je otkucan. Lični video sa adresom od 80 znakova: 372 sl., isti prelomi kao stranica (`/tmp/pv-long`).
- **Slike:** 5 — dublja bačena i kontaktna senka koverte; 6 — nova lica (Mia & Harper; adrese se lome na zarezu); 9 — telefon leži PREKO ivice kartice (kartica je sekla dugmad); 3 — nov spisak domaćina (Hannah u svom redu). Ostale kako ih je napravio pomoćnik.
