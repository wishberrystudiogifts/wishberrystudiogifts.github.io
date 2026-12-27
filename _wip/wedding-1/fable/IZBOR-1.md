# IZBOR 1 — prve slike (Fable, 27. dec 2026)

Pogledano u punoj veličini: scena-u 270102 i 270103 (nebo, sredina stola, prednji deo), 270101 sa table; pečati i postave sa table. Proba koverte na pobedniku: `izbor-1-proba.jpg` (telefon, 190 px, uvećanje mesta).

## 1. Scena: pobednik je scena-u-270103
- **Zašto:** skoro trećina kadra je čisto nebo, pa ima mesta za noć, zvezde, talas sijalica i imena na kraju. Luk stoji na nebu, pa se na 190 px čita kao beli venac (kod 270102 luk leži preko brda i gubi se). Niz sijalica ima lep luk i 10 jasno razdvojenih sijalica. Pribor je čist i simetričan; svetlo je meko, bez tvrdih senki, što treba za noć iz iste fotografije.
- **270102:** rezerva. Toplije drvo i bogatiji sto, ali nož je nazubljen, niz sijalica je skoro prava crta i neba je malo.
- **270101:** odbačena, nema pribora na praznom mestu.
- **Vila desno od luka, a ne kroz njega:** prihvatam. Luk na nebu je jači znak svadbe nego vila u luku.
- **Retuš (obavezan, mali):** pet tamnih tačkica na lanu oko (370,1705) (392,1640) (486,1735) (505,1670) (713,1735). Ništa drugo.
- **Sijalice:** jedan niz je dovoljan. Deset sijalica u nizu preko neba daje čitljiv talas sleva nadesno; drugi niz dodat kodom izgledao bi nalepljeno. Nema nove runde.

## 2. Pečat: 270201
Najveći ravan prazan krug (mesto za inicijale), jedan čist prsten, pravilan oblik. Retuširati kapljicu na donjoj ivici oko (568,828) na slici 1024×1024; tačkica na podlozi nestaje isecanjem. Rezerva: 270203 (dublji dvostruki prsten, manji krug). 270202 odbačen, krug je pomeren iz sredine.

## 3. Postava: računati u kodu
Model i bez reči „peacock" teško pravi pravo mramorisanje, a kod daje tačnu paletu i meru. Opis je u komande.json, posao `postava-mramor-kod`: kapi boje, pa češalj u dva smera; slonovača oko 55 % površine; ne sme da liči ni na perje ni na pejzaž.

## 4. scena-s: prompt promenjen
Usklađen sa pobednikom (jedan niz sijalica preko neba, luk na nebu, vila sa jednim prozorom desno, sive tanjire, kristalne čaše, šest sveća). Novi seedovi 270511–270513, u komande.json.

## 5. Koordinate (slika 1152×2048)
- **Koverta:** uglovi GL (375,1581) · GD (715,1569) · DD (739,1741) · DL (363,1755). Sredina (548,1662), širina oko 360 px, visina oko 173 px, okrenuta 2° suprotno od kazaljke. Senka 3 px desno, 7 px dole. Boja spuštena na oko 86 % da legne u sumrak.
- **Sijalice (10, sleva nadesno, izmereno):** (20,227) (129,268) (242,298) (356,320) (478,332) (604,335) (734,322) (863,298) (986,265) (1105,223).
- **Plamenovi (6; x, y podnožja, visina):** (493,888,34) (516,811,24) (549,762,26) (549,899,40) (588,794,27) (607,890,30). Položaji su izmereni; visine su procena iz svetlog jezgra i treba ih proveriti kroz `make_sheet.py`.
- **Prozori vile:** osvetljen prozor (919,549), 15×23; dvorišna lampa (1093,566), 13×12. Drugi prozor za noć oko (962,548) je moja procena sa umanjene slike, fasadu pogledati na 400 % pre crtanja.

## 6. Klip sa rukom
Ruka ulazi sa **desne ivice, nisko, iznad noža**, i istim putem izlazi. Odozdo ne sme: izgledalo bi kao gostova ruka. Tačan prompt i uglovi koverte u kadru 960×1664 su u komande.json (`dostava-proba`, `dostava-konacno`). Pri pregledu probe gledati: pet prstiju u rukavici, nož i viljuška nepomični, koverta iste boje od ulaska do kraja.

## Nije provereno
- papir-terakota još nije stigao.
- U punoj veličini gledao sam samo pobednički pečat 270201; ostale pečate i postave samo na tabli.
- Kovertu na sceni probao sam sa nacrtanom kovertom iz skice, ne sa pravom.
