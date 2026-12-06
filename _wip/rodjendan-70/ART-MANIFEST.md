# 70th „The Long Lunch" — ART-MANIFEST (šta umetnost zamenjuje)

Priprema bez umetnosti: 6. dec 2026 (Opus). Umetnost: pon 7. dec, nov razgovor „70th umetnost" (Fable 5.2), računar uključen (ComfyUI).
Sve slike ispod su sada PLACEHOLDER (`tools/make_placeholders_70.py`) sa KONAČNIM imenom i veličinom u
`product/birthday-70-invitation-1-2026-12-06/assets/`. Umetnost menja SAMO fajlove — isto ime, ista veličina, isti tip
(providno / neprovidno). Kod, vremena i raspored se ne diraju (izuzetak: `STROKES`, `TILES`, `LEMON` u `invite.js` ako se
oblik grane / položaj limuna promeni — `check-consistency` proverava da finale i dalje staje u 4,5 s).

## Pravila za ComfyUI (pouke iz 50th — od prve ture)
- U promptu scene NIKAD reči „table", „tablecloth", „party" (daju ceo sto sa stolnjakom koji visi, balone, zavesu).
- Radi: „Close-up still life photograph, the camera looks steeply down at about sixty degrees. The entire image, from the bottom
  edge to the top edge and from the left edge to the right edge, is one continuous flat surface of pale honed limestone …
  The limestone surface is the only ground in the picture and it runs out of the frame on all four sides."
- PRAZNA SREDINA za kovertu: uspravna — donje dve trećine samo kamen (koverta leži oko y 1240 / 2048, širina ~750 px);
  široka — sredina i donja polovina samo kamen (koverta oko x 880, y 830 / 1296).
- Rekviziti posebno, na BELOJ pozadini (pečatnik, listovi, cvet) → isecanje `cut_props_70.py white`.
- AI NE SME da crta cifre ni tekst (ni na pečatu, ni na pločicama, ni na etiketama). Cifre 7 i 0 crta kod; 70 u vosku
  pravi `build_envelope_70.py` (izračunat reljef, Sorts Mill Goudy).
- BEZ čestica bilo koje vrste (prašina, iskre, konfete, sneg, svetlucanje) — Zauzeto i protiv koncepta.
- Ton: ZREO i MIRAN (publika 70+). Keramika, kamen i maslina nose scenu; limun je AKCENAT (2–4 limuna, ne gomila).
- Z-Image-Turbo, 8 koraka; brzina 5. dec: 1024² = 15 s, 1152×2048 = 54 s, 1728×1296 = 48 s.

## Konkurencija — zahtevi za naslovnu (eRank Top Listings „70th birthday invitation", USA, 6. dec, 20 listinga)
- Od prvih 15: 12 svetlih naslovnih, 3 tamne; telefon na 4; jasno „za žene" 6, „za muškarce" 0, neutralno 9; bedž ili
  promo tekst na 2–3; „70" veliko i čitljivo na ~11.
- Cene 1,99–10,83 $; najčešće 4,7–6,6 $ (8 od 15). Naših 9,90 $ je pri vrhu.
- Najviše procenjenih prodaja: listinzi sa FOTOGRAFIJOM slavljenika u ili uz „70" (OccasionCreativeCo 258,
  PaperDoodleCreation 107) — mi to svesno nemamo (traži server); naš odgovor je spisak uspomena (slika 4).
- Nijedna od 20 nije u plavo-belo-limun paleti; voštani pečat nema niko. Mreža je krem / bež / bordo / zlato sa cvećem.
- **Zahtev za naslovnu:** cifre „7" i „0" na pločicama VELIKE i u jakom kontrastu (kobalt na belom) — čitljive na 190 px;
  žuti pečat 70 vidljiv; telefon sa otvorenom pozivnicom (Thomas); bez bedževa i teksta. Rizik (posmatrač): limun i
  pečat mogu delovati „mladalački" za 70+ → držati ton zreo i miran.
- Najčešći tagovi konkurencije (listinzi 11–20): milestone birthday (6; < 20 pretraga — ne koristimo), 70th birthday
  invite (6), digital invitation (4), birthday invitation (3), editable invitation (3), canva template (3).

## Fajlovi (sve u `assets/`)
| fajl | px | providno | šta prikazuje (koncept) | gde stoji / kako se seče |
|---|---|---|---|---|
| bg.jpg | 1152×2048 | ne | uspravna scena: svetao brušeni krečnjak na suncu, senke lišća, u gornjoj četvrtini belo-plava keramika (tanjir, činija), 2–4 limuna sa listom, zdelica maslina, možda bokal vode; donje dve trećine prazan kamen | telefon; scena ×0.5372, pomak x −9.4 (`LAYOUTS.port`) |
| bg-land.jpg | 1728×1296 | ne | ista scena široko; rekviziti u gornjim uglovima, sredina i donja polovina prazne | široki ekran, preview.jpg; ×0.6945 |
| env-back.webp | 1290×936 | da | unutrašnjost koverte (430×312 jedinica ×3): POSTAVA limunovih grana na KOBALTU | `build_envelope_70.py` (polazište `build_envelope_50.py`) |
| env-flapin.webp | 1362×594 | da | unutrašnja strana otvorenog preklopa (ista postava) | isto |
| env-pocket.webp | 1290×936 | da | prednji džep: FRANCUSKO-PLAVI pamučni papir (≈ #8FA9C9), bez „laid" linija (60th) i bez bisera (50th) | isto |
| env-flap.webp | 1290×936 | da | zatvoren preklop, isti papir | isto |
| env-flapshadow.png, env-dropshadow.png | 1290×936, 1506×1152 | da | senka preklopa / senka dodira na kamenu | isto (sada iz 50th — mogu ostati ako odgovaraju svetloj sceni; senka dodira svetlija, topla) |
| env-wax0.webp | 1290×936 | da | razliven LIMUN-ŽUT vosak BEZ utiska (valovit rub) | pečat u (215,168) jedinica = (645,504) px |
| env-seal.webp | 1290×936 | da | isti vosak sa utisnutim 70 u VALOVITOM RUBU (reljef izračunat, Sorts Mill Goudy) | isto mesto |
| env-sprig.webp | 1290×936 | da | ispod pečata: DVA LIMUNOVA LISTA i jedan BELI CVET (detalj sa stola) | ispod pečata, kao pero na 50th (SPRIG=…) |
| drop.webp | 96×153 | da | kap limun-žutog voska | pada na šiljak preklopa |
| stamp.webp | 240×599 | da | KERAMIČKI pečatnik: bela glazirana drška sa PLAVOM TRAKOM, glava odozdo; uspravno, glava dole | ComfyUI na beloj → isecanje |
| glint.webp | 192×192 | da | mek odsjaj na vosku | može ostati (iz 50th) |
| leaf-a.webp, leaf-b.webp | 220×132 | da | dva LIMUNOVA LISTA za sto pored koverte (sivozeleni, prirodni; vrh lista desno) | stranica ih crta 62–84 px široko; dašak pri sletanju ih pomeri |
| leafshadow.webp | 512×512 | da | JEDNA mala pločica senke lišća, siva na providnom, BEZ šava kad se ponavlja (wrap); mekane ivice | sloj preko scene i kartice: `multiply`, providnost .22, 320 px pločica; pomera se ~14 px / 9 s. Proveriti da kartica ne izgleda „prljavo" — po potrebi ređe lišće |
| tile-1.webp, tile-2.webp | 360×360 | ne | DVE RUČNO SLIKANE PLOČICE (belo-plava keramika, kobaltni ram, sitan ornament u uglovima) — RAZLIČITE jedna od druge, BEZ CIFARA; sredina čista bela da kobaltna cifra ima jak kontrast | na licu 118×118 px na y 100; cifra 94 px |
| branch-left.webp, branch-right.webp | 1440×2016 | da | PLAVA (kobaltna) LIMUNOVA GRANA kao naslikana četkicom (akvarel / keramičko slikanje), raste iz donjeg ugla; desna je slika u ogledalu leve (ili sopstvena) | cela kartica ×3. Grana MORA ostati u pojasu x 34–76 (leva) / 404–446 (desna), y 290–640 jedinica kartice, uz putanju `STROKES.left` u `invite.js` (tačke 62,636 → 70,296; poteze širine 58) — inače četka „slika" pored grane |
| lemon-outline.webp | 168×150 | da | JEDAN LIMUN samo kao PLAVA KONTURA (isti crtež kao popunjeni) | na licu x 390, y 584, 56×50 |
| lemon-fill.webp | 168×150 | da | isti limun POPUNJEN ŽUTIM (#F2C230), sa plavom konturom | isto mesto (unakrsno pretapanje 300 ms) |
| front-a.jpg | 960×1344 | ne | lice za ekran: beli PAMUČNI karton (≈ #FBFAF6) sa SLEPO UTISNUTIM ramom (bez boje, samo reljef) na ≥ 0,3 in (≥ 29 px od ivice na 480) | pozadina lica; pločice, grane, limun i tekst su slojevi |
| print-a.jpg | 1500×2100 | ne | isto za štampu (300 DPI) | štampa 5×7 |
| thumb-a.jpg | 300×420 | ne | SLOŽENO lice (papir + pločice sa 7 0 + grane + limun), za stranicu kupca | `build_face_70.py` |
| preview.jpg | 1200×630 | ne | og:image: široki raspored, koverta zapečaćena i sletela | `tools/preview_jpg.js` POSLE umetnosti |
Ukupno slike koverte do ~700 KB (PIPELINE §12).

Lice za paket (02–04, write-in) i „lice-primer": `build_face_70.py` (polazište `build_face_50.py`): papir, pločice sa 7 0
(kobalt, Sorts Mill Goudy, lining cifre), grane, limun; zone teksta = zone stranice (gornji red 42–94, pločice 100–218,
„Est." 228, detalji 270–590 između grana x 78–402).

## Naslovna i slike (posle umetnosti — Opus)
Slika 1: scena + telefon sa otvorenom pozivnicom (Thomas) + plava koverta sa žutim pečatom 70, BEZ teksta. Slika 2: isto sa
Margaret. Slika 4: spisak uspomena („Memories from your guests", `listing_shots_70.js` otvara link domaćina sa `&w=memory`).
Plan i tekst: `out/listing-tekst.txt` (NACRT).
