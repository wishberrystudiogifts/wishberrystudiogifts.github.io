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

## OTVORENO (sledeći radovi)
0. v2 nije gledan na širokom ekranu ni u 1080×1920; krupni kadrovi veze po Samokontroli 14 (6+ trenutaka) ponoviti u punoj rezoluciji.
1. Pregled pokreta u punoj rezoluciji (1080×1920): ivice balona, traka, senka balona; balon koji lebdi prekriva balone scene — proceniti (pomeriti udesno / manji?).
2. Kartica je 1,8 s bez reči (reči u 4,5 s — pravilo motora zbog ličnog videa); razmisliti da blok „Brunch“ dođe ranije samo na stranici (NE u osnovnom videu).
3. Stranica kupca: pregledati tekstove (pomoćnik ih je preneo po brifu), probati ceo tok lokalno sa servisom (kao `rsvp-bring.test`).
4. Široki ekran: proveriti da balon vezan za otvoreni preklop staje u kadar.
5. Zatim, JEDNOM na kraju: osnovni video + MEASURE, listing video, fajl 05, 10 slika (naslovna: scena + koverta + telefon + balon), lice za upisivanje, START-HERE, paket 01–05, alt tekstovi, tekst listinga (veština etsy-listing), sveže oko (najviše 2×), panel kupaca, Samokontrola PIPELINE §12, Baza §8a red.
