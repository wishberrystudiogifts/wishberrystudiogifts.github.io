# Video pozivnica "Black Tie" (15. dec 2026, Fable 5.2) — zamena za odbijeni "Birthday Dinner" (anemone)

Nikola 15. dec 10:48 odbio prvi koncept (isto cveće na licu i u sceni; "običan, neprivlačan"). Novi pravac A "Black Tie":
šampanj saten (HF seed 151202: crni tanjir sa zlatnim rubom, zlatan pribor, kristal, crna satenska traka, biseri),
CRNA koverta (mat somot) sa zlatnim folijskim dvostrukim linijama, ZLATAN vosak sa osmokrakom zvezdom, postava ZLATNA folija
sa art-deko lepezama, pečatnik crni lak + mesing (HF seed 151203, zelena pozadina), CRNA kartica sa zlatnim deko okvirom
(stepenasti uglovi, iscrtava se), zlatna zvezda-grb (flora.webp), zlatni listići (padaju ceo film + prasak pri otvaranju).
Lice ne ponavlja nijedan motiv scene.

## Kako ponoviti
Rig = /home/claude/vi/site (product/birthday-40-invitation-1-2026-12-11 + shared sa main; config 40th -> 'direct'); u njega rig/invite.js, rig/invite.css.
```
python3 bt/tools/build_envelope_bt.py bt/out/env /tmp/nofonts
python3 bt/tools/build_assets_bt.py bt/out/env bt/src/scena_151202.webp bt/src/pecatnik_151203.webp <rig>/assets
(cd <site> && python3 -m http.server 8771 &)
node tools/shots_vi.js /tmp/shots 1.27,2.05,2.5,3.6,4.3,4.9,5.6,6.6,7.6,9.0
FILL=1.8 X264_EXTRA=bframes=0 MEASURE=bt/out/video/measure.json node tools/render_vi.js "<rig url>#m=<m>&autoplay=1" bt/out/video/full.mp4 1080 1920 14.2 '.itxt *{visibility:hidden!important}.crows,.choice,#controls{display:none!important}'
```
Strane: p1 = kadrovi 38..233 (6,53 s), p2 = 234..425 (6,4 s). Raspored: env {e:1.24,cx:300,cy:668,tilt:30}, fin {s:1.12,bottom:934}.
Kartica u videu (1080x1920): x 56,2 y 296,4 š 967,7 v 1354,8.
Tekst (pregled, bt/out/pregled/text-overlay.png; x 150, š 780, centrirano): Montserrat 500/600 (#EFE6D6 / #F4ECDD), Great Vibes (#E6C67E), Cinzel 400 (ime, #F4ECDD);
vrhovi 770 / 800 / 986 / 1022 / crta 1196 / 1232 / 1290 / 1336 / 1392 / 1500; veličine 25 / 128 / 23 / 112 / 30 / 24 / 24 / 60 / 20.
