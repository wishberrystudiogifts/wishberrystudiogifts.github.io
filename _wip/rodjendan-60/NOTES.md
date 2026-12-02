# 60th „Zdravica" — radne beleške (da se rad ne izgubi ako istekne limit)

Počelo: sre 2. dec 2026 u 16:06 (Fable 5.2, razgovor „po dogovoru počinjemo koncept 60 rođendan").
Koncept (prihvaćen 15:59): dokument projekta „DORADA Rodjendanska pozivnica - stanje rada", §6. Registri: PIPELINE §12 na kanvasu.

## Kako nastaviti u novom razgovoru
1. Pročitati PRAVILA 0, STANJE, DORADA §6 i §7.
2. `add_repo` wishberrystudiogifts/wishberrystudiogifts.github.io (push) → `git clone --depth 1 --branch rodjendan-serija-wip`.
3. Otvoriti ovaj fajl; odeljak „Dnevnik rada" kaže šta je gotovo, gde je i šta je sledeće.

## Folderi
- `tools/` — alati (scene, koverta, lice, rekviziti)
- `src/`   — izvorne slike iz ComfyUI (umanjene kopije; originali na računaru u ComfyUI output\rodjendan60-2dec\)
- `out/`   — gotovi slojevi i pregledi

## Dnevnik rada
- 16:06 — grana klonirana (8e3fa86), folder `_wip/rodjendan-60/` napravljen. Sledeće: ComfyUI scena.
- 16:16 — ComfyUI red postavljen (Comfy Desktop, kartica image_z_image_turbo), izlaz `output\rodjendan60-2dec\`: scena-u ×3 (1152×2048), scena-s ×2 (2048×1152), pecatnik ×3 (1024²), ruzmarin ×2 (1024²), casa ×3 (1024×1536, crna pozadina). Promptovi: dole („Promptovi").
- 16:20 — `tools/build_envelope_toast.py OUT FONTDIR` radi (8 s): vodoravna koverta 430×312 jedinica, S=3; slojevi env-back/pocket/flap/flapin/flapshadow/wax0/seal/dropshadow + closed.png, open.png, geom.json. Fontovi: npm @fontsource/{gloock,monsieur-la-doulaise,forum,sacramento} → TTF preko fonttools (woff2 → ttf), folder FONTDIR sa `gloock-latin.ttf`, `sacramento-latin.ttf`. Pečat: mapa visine → normale → senčenje; 60 (Gloock) + lovor, pozlata na reljefu.

## Promptovi (ComfyUI, Z-Image-Turbo, 8 koraka)
- scena-u: High-angle photograph looking down at about sixty degrees at an elegant dinner table set for an intimate evening birthday dinner, after dusk, lit only by warm candlelight. Charcoal grey linen tablecloth with visible weave. In the lower half of the frame, centered and large, one white porcelain dinner plate with a thin gold rim, and lying on the plate a flat, neatly folded rectangular burgundy linen napkin, smooth and empty, covering most of the plate. Gold cutlery beside the plate, a fork on the left and a knife on the right. In the upper third of the frame: two crystal glasses of red wine, three tall ivory taper candles in brass candlesticks with small flames, a low arrangement of dark red and blush garden roses, a few sprigs of fresh rosemary on the cloth. The far background falls into warm darkness with soft golden bokeh. Shallow depth of field, the plate and napkin in sharp focus. Moody, rich, luxurious, photorealistic editorial magazine photograph, 50mm lens, vertical composition.
- scena-s: isto, „In the exact center of the frame, large, one white porcelain dinner plate … On the far left: tall ivory taper candles … and a crystal glass of red wine. On the far right: a low arrangement of dark red and blush garden roses, another crystal glass of red wine, a few sprigs of fresh rosemary. Wide empty charcoal linen around the plate … wide horizontal composition."
- pecatnik: Studio product photograph of one single vintage wax seal stamp tool: a turned dark walnut wood handle with a polished round brass head, standing perfectly upright with the brass head down on the surface, seen from a high angle of about sixty degrees … pure white seamless background …
- ruzmarin: Studio product photograph of one single fresh sprig of rosemary … lying flat, photographed from directly above … pure white seamless background …
- casa: Studio product photograph of one single elegant crystal red wine glass, one third filled with dark red wine, photographed from the side and slightly from above, the whole glass visible including the long stem and the round base … Pure black background, crisp bright highlights …

## Dnevnik rada (nastavak; vremena sa sata)
- 16:23 — tri uspravne scene stigle (oko 80 s po slici dok je WoW otvoren). IZBOR: `scena-u_00001_.png` (dve čaše uz sveću, ruže, ruzmarin; tanjir sa bordo salvetom dole). Ugao kamere oko 45° (tanjir je elipsa 0,71) → koverta LEŽI na salveti preko tanjira sa perspektivom stola: širina 700 px od 1152, visina × 0,71, dalja ivica 4,5 % uža (proba `tools/comp_test.py`: cx 564, cy 1240). Izgleda kao fotografija — ostaje ovaj ugao (pečatnik i čaše se iz njega vide kao predmeti, odozgo bi bili krugovi).
- 16:25 — `tools/build_face_toast.py OUT FONTDIR` radi (9 s): lice 1500×2100 — slonovača (filc), bordo utisak, zlatna folija 60 u otvorenom lovorovom vencu (motiv pečata), dvostruki zlatni okvir sa izdubljenim uglovima; izlaz face-bg.jpg (bez teksta kupca), face-foil.png (maska zlata za prelaz svetla), face-sample.jpg. Pregledi u `out/`. Široke scene stigle (scena-s ×2) — pregled sledi.
- 16:30 — pečatnik ×3 stigao (IZBOR: `pecatnik_00003_.png` — viši ugao, vidi se vrh drške; isecanje `tools/cut_props_toast.py white`: pozadina = bledo i bezbojno, dostignuto od ivice slike → beli odsjaji UNUTAR mesinga ostaju), ruzmarin ×2 stigao. Široka scena IZBOR: `scena-s_00001_.png` (16:9; proizvodi do sada koriste 4:3 1728×1296 — odlučiti pri izradi stranice: iseći ili napraviti još jednu). `tools/build_scene_toast.py` (gradacija za svetlo sveća), `tools/storyboard_toast.py` (6 kadrova priče iz pravih slojeva; pregled `out/storyboard-v1.jpg`). Zapažanja: kamera 1,75 seče ivice koverte → 1,5; kartica pri izlasku klizi PREKO otvorenog preklopa (tačno, ali krije postavu — prvo pokazati otvoren preklop sa postavom ~0,7 s, pa tek onda kartica); ime zlatnim mastilom je preblizu potpisu radnje → pomeriti. Promena prompta u ComfyUI: 15 s (scena→scena, scena→pečatnik), ~100 s (pečatnik→ruzmarin); 1024² = 19–30 s, 1152×2048 = 80 s (WoW otvoren).
