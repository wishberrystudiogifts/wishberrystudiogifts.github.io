# 80th „The Family Album" — ART-MANIFEST (šta umetnost zamenjuje)

Kod: 9. dec 2026 (Opus, mehanički deo). Sve slike su u `product/birthday-80-invitation-1-2026-12-09/assets/` sa KONAČNIM
imenom, veličinom i tipom providnosti. Umetnost menja SAMO fajlove — isto ime, ista veličina, isti tip. Kod, vremena i
raspored se ne diraju. Alat koji stavlja umetnost na mesto:

```
T=_wip/rodjendan-80/tools; L=_wip/rodjendan-80/out/layers
python3 $T/build_assets_80.py _wip/rodjendan-80/out/env _wip/rodjendan-80/out/face $L/scena-u.png $L/scena-s.png $L/stamp.png product/birthday-80-invitation-1-2026-12-09/assets
bash $T/serve_series.sh && NODE_PATH=/opt/npm-tools/node_modules node $T/preview_jpg.js birthday-80-invitation-1-2026-12-09 product/birthday-80-invitation-1-2026-12-09/assets/preview.jpg
```
Zamene bez umetnosti: `python3 $T/make_placeholders_80.py <assets> $T/fonts-ttf [ENV] [FACE_OUT]`.

Stanje 9. dec ~13:30 (faza 2, 9. dec popodne: lica-primeri prave `build_face_80.py` sa `LAYOUT=` iz `tools/face_layout_80.js` — tačan raspored stranice; zona detalja sada 256–590): scena (u + s), koverta, pečatnik i lice (face-bg, plaque, plaque-80, face-full) su PRAVA umetnost iz
`out/` (build_assets_80.py); `preview.jpg` je napravljen sa pravom scenom i kovertom.

## Jedinice
Kartica = 480 × 672 jedinica (5 × 7 in); slike lica ×3 (štampa 1500 × 2100 = ×3.125). Koverta = 430 × 312 jedinica (×3 = 1290 × 936).
Scena: uspravna `bg.jpg` se crta ×0.5372 i pomera x −9.4 (`LAYOUTS.port`), široka `bg-land.jpg` ×0.6945 (`LAYOUTS.land`) —
isto kao cela serija (geometrija šablona videa zavisi od toga).

## Gde koverta pada (PRAZNA podloga mora biti tu)
| scena | centar koverte (px slike) | širina koverte (px) | dubina u perspektivi (px) |
|---|---|---|---|
| bg.jpg 1152×2048 | x 564, y 1240 | 700 | ≈ 359 (nagib 45°) |
| bg-land.jpg 1728×1296 | x 880, y 829 | 718 | ≈ 335 (nagib 50°) |
Pečat je na kovertinih (215, 168) jedinica. Pečatnik i kap padaju na to mesto odozgo — iznad koverte ne sme biti ničeg što
bi se „seklo" s drškom. Ništa pored koverte se ne pomera pri sletanju (bez listova kao kod 70th).

## Fajlovi (`assets/`)
| fajl | px | providno | šta prikazuje | gde stoji / napomena |
|---|---|---|---|---|
| bg.jpg | 1152×2048 | ne | uspravna scena: tamnozelena koža, kasno popodne; torta sa svećicama, pokloni, krem cveće, zatvoren kožni album, svežanj pisama, naočare (BEZ fotografija ljudi) | telefon; donje dve trećine prazna koža (koverta gore) |
| bg-land.jpg | 1728×1296 | ne | ista scena široko | široki ekran i preview.jpg |
| env-back.webp | 1290×936 | da | unutrašnjost koverte, postava (zlatna mreža rombova na tamnozelenoj) | `build_envelope_80.py` |
| env-flapin.webp | 1362×594 | da | unutrašnja strana otvorenog preklopa (ista postava) | isto |
| env-pocket.webp | 1290×936 | da | prednji džep: kesten-braon „koža starog albuma" | isto; natpis „You’re invited" piše stranica (Mrs Saint Delafield, zlatno, y 212 jedinica) |
| env-flap.webp | 1290×936 | da | zatvoren preklop, jedna zlatna utisnuta linija | isto |
| env-flapshadow.png | 1290×936 | da | senka preklopa | isto |
| env-dropshadow.png | 1506×1152 | da | senka dodira na koži (MEKA ivica) | `build_assets_80.py` je omekšava (Gauss 26 px) ako stigne oštra — 9. dec stigla je oštra i omekšana je |
| env-wax0.webp | 1290×936 | da | razliven TAMNOZELENI vosak bez utiska | pečat u (645, 504) px |
| env-seal.webp | 1290×936 | da | isti vosak sa „80" u bisernom rubu | isto mesto |
| env-sprig.webp | 1290×936 | da | ispod pečata dva repa zlatne svilene trake | ispod pečata |
| drop.webp | 96×153 | da | kap voska, šumsko zelena (34, 92, 64) | računa `build_assets_80.py` |
| stamp.webp | **240×772** | da | pečatnik: mesingana glava DOLE + visoka drška od ebanovine | stranica crta `sh = sw * 772 / 240`; širina glave `sw` i tačka dodira (sw·0.22 iznad dna) kao u seriji; seče se iz `out/layers/stamp.png` (214×688) |
| glint.webp | 192×192 | da | mek topao odsjaj na svežem vosku | računa `build_assets_80.py` |
| front-a.jpg | 960×1344 | ne | lice za ekran: SAMO krem stranica albuma (~#F7F1E4), bez pločice i bez reči | `face-bg.jpg` umanjen |
| print-a.jpg | 1500×2100 | ne | isto za štampu | `face-bg.jpg` |
| thumb-a.jpg | 300×420 | ne | složeno lice bez reči (papir + pločica + zlatno 80) | iz `face-full.jpg` (ili složeno u alatu); stranica kupca ga trenutno ne prikazuje |
| plaque.webp | 684×480 | da | PRAZNA tamnozelena platnena pločica 204×136 jedinica na x 138–342, y 100–236, crni foto-uglovi, sopstvena meka senka | okvir slike = kartica x 126–354, y 90–250 (×3) |
| plaque-80.webp | 684×480 | da | SAMO zlatno „80" (folija), Old Standard TT 700, 92 jedinice (276 px), OPTIČKI CENTAR (centar mastila cifara) u kartici (240, 158) = (342, 204) px slike | isti okvir; prikazuje se na kraju finala, u štampi, pregledu, sličici, videu; služi i kao MASKA za prelaz svetla |
| preview.jpg | 1200×630 | ne | og:image: široki raspored, koverta zapečaćena i sletela | `preview_jpg.js` (posle svake promene scene/koverte) |

## Pločica i tekst na njoj (kod, ne slika)
- Godine: DOM tekst `.iyrs`, „1947  —  2027" (po dva razmaka oko crte), Spectral SC 500, 13.5 jedinica, razmak .16em, #D9B56A,
  centar (240, 216). Na slici pločice NE SME biti ničeg na y ≈ 208–224 (između x 160 i 320) osim platna.
- Decenije u finalu (10 … 70): DOM tekst, Old Standard TT 700, 92 jedinice, slonovača #EFE6D2, isti optički centar (240, 158)
  kao zlatno 80 → zlatno 80 MORA biti nacrtano tim fontom, veličinom i centrom (inače „skoči" kad padne poslednja strana).
