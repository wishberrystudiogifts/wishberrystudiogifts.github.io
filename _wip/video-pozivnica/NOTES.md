# Video pozivnica na telefonu — "Birthday Dinner" (Canva video šablon) — NOTES (grana video-pozivnica-wip; 14. dec 2026, Fable 5.2)

Dokument projekta „DORADA Video pozivnica Canva - stanje rada“ je izvor stanja; ovde su alati i izvor.

## Koncept
Elegantna večera za rođendan, bez godina, za odrasle (eRank 14. dec: "birthday dinner invitation" 432/mes). Noć, ponoćno-plavi lan,
bele anemone sa tamnim sredinama, eukaliptus, zlatan pribor, čajne svećice. Koverta: slonovača pamuk sa zlatnim listićima,
postava ponoćno-plava sa zlatnim anemonama (računato), ZLATAN vosak sa utisnutom anemonom (bez broja), pečatnik sedef + zlato.
Lice: slonovača karton, akvarel anemone gore, zlatna dvostruka linija okvira koja se iscrta (finale), prelaz svetla.
Bez potpisa radnje i bez ijednog slova u videu (sav tekst su Canva slojevi).

## Kako ponoviti
Rig = kopija stranice 40th (product/birthday-40-invitation-1-2026-12-11 sa main) u /home/claude/vi/site, shared/config.js 40th -> 'direct',
u nju rig/invite.js + rig/invite.css i assets iz build_assets_vi.py. NIKAD na main.
```
python3 tools/build_envelope_vi.py out/env tools/fonts-ttf        # fonts-ttf iz grane rodjendan-40-wip
python3 tools/build_assets_vi.py out/env src/scena-u_141226.webp out/stamp_cut.png src/anemone_141228.webp <rig>/assets
(cd <site> && python3 -m http.server 8771 &)
node tools/shots_vi.js out/shots 1.27,2.2,2.9,4.5,5.4,6.3,7.2,8.2     # kadrovi za proveru
FILL=1.8 X264_EXTRA=bframes=0 MEASURE=out/video/measure.json node tools/render_vi.js "<rig url>#m=<m>&autoplay=1" out/video/full.mp4 1080 1920 14.2 '.itxt *{visibility:hidden!important}.crows,.choice,#controls{display:none!important}'
```
Strane: p1 = kadrovi 38..233 (1,267–7,8 s; koverta leži -> vosak -> pečat -> otvaranje -> kartica -> okvir), p2 = 234..425 (7,8–14,2 s; kartica miruje,
svetlo sveća treperi, dva prelaza svetla). Kartica u videu (1080x1920): x 86,4 y 325,3 š 907,2 v 1270,1 (od 7,6 s).
Raspored: LAYOUTS.port.fin = { s: 1.05, cx: 300, bottom: 903 } (kartica u sredini, scena se vidi oko nje).

## Slike (Hugging Face Z-Image-Turbo, 14. dec)
scena-u seed 141226 (1152x2048), pecatnik seed 141227 (1024, zelena pozadina), anemone akvarel seed 141228 (1248x832, bela). Promptovi: dokument DORADA.

## Canva (14. dec ~20:40)
Dizajn `DAHduqYB8oU` "Birthday Dinner Video Invitation - editable template (Wishberry Studio)", folder "Wishberry - Etsy sabloni" (FAHdoa_E2Lg).
Strana 1 = video VAHdu4pC_m4 (p1), strana 2 = video VAHdu4EZivI (p2) + 9 tekstova + zlatna crtica. Fontovi (search_fonts): great vibes (pisani, #A47E36),
cormorant garamond (ime, #1B2A4E), montserrat (verzal, #1B2A4E). Tekst: x 150, š 780; vrhovi 754 / 794 / 926 / 956 / crta 1159,6 / 1188 / 1236 / 1279 / 1331 / 1418.
Videi su u Canvu uvezeni sa raw.githubusercontent.com ove grane (direktno otpremanje iz radnog okruženja je blokirano - canva.com nije na listi dozvoljenih domena).
Izvoz MP4 iz Canve (Free nalog): 1080x1920, 12,95 s, bez vodenog žiga, fontovi u redu (pregledano u ugrađenom pregledaču).
out/pregled/: lokalni pregled za Nikolu (isti videi + tekst složen istim fontovima iz @fontsource; NIJE fajl iz Canve).
Ostaje u Canva UI (traži Nikolinu prijavu): prelaz između strana (Dissolve), animacija teksta (Fade), template link, test kopije kao kupac.
