# 40th "The Greatest Hits" — NOTES (grana rodjendan-40-wip; početak pet 11. dec 2026, Opus 5.5)

Dokument projekta „DORADA 40th The Greatest Hits - stanje rada“ je kopija ovoga (grana je izvor za alate).

## Koncept (11. dec)
- Kupac: partner ili slavljenik, noćna žurka sa društvom (koktel, večera, ples); za njega ili nju.
- Scena: noć, petrol-tirkizni filc (podloga gramofona), ploča sa mandarina etiketom, dva old fashioned koktela, bakarni džiger, topla svetla grada.
- Paleta: petrol #143E44 / mandarina #CF5F2B / bakar #B8734A / krem #F4ECDE. Pozornica #0b1a1d.
- Koverta (tools/build_envelope_40.py): mandarina pamučni papir sa vlaknima; postava bakarni žlebovi ploča na petrol-tirkizu (računato);
  petrol vosak, 40 (Righteous) u prstenu žlebova, bakar u reljefu; potpis radnje petrol mastilom; ispod pečata (SPRIG) kora pomorandže — čeka sliku.
- Lice (tools/build_face_40.py): krem karton bez okvira; gore crna ploča (sjajna), mandarina etiketa, krem 40, „THE GREATEST HITS · SIDE A · 33 1/3 RPM“;
  Grand Hotel (rukopisna linija, napomena, „You’re invited“) + Young Serif (ime) + Space Grotesk 500/600 (verzal, dugmad). Sve OFL.
  Bez rupe na sredini ploče (tačka je čitana kao „4.0“).
- Finale (SPIN u invite.js): ploča se zavrti, puna brzina sa zamućenim blizancem, uspori i stane uspravno posle 3 okreta (2,75–3,95 s);
  odsjaj na žlebovima STOJI; svetlo preko 40 3,95–4,45. Bez čestica.
- Gost: poruka = „Add a song to the playlist (optional)“ (isto polje `wish`).

## Proizvod
`product/birthday-40-invitation-1-2026-12-11/` · ključ `birthday-40-1` (hash) · kupac `personalize-x4rv.html` (JOŠ 80th tekst — prepraviti) ·
probna porudžbina 1000000941 · registrovano u shared/config.js i service/config.json (listingIds []).

## Stanje 11. dec popodne
- GOTOVO: koverta, pečat, postava; lice (papir, ploča, blur, odsjaj, maska); stranica gosta (invite.js/css, fontovi, finale); kadrovi sa PRIVREMENOM scenom.
- ČEKA HF kvotu (~00:10) ili ComfyUI uz Nikolinu reč: scena uspravna 1152x2048 + široka 1728x1296, pečatnik (bakar + ćilibarni akril, zelena pozadina), kora pomorandže (bela pozadina).
- `assets/bg*.jpg` su PRIVREMENE (make_placeholder_scene_40.py), `stamp.webp` je PRIVREMENO 80th pečatnik — NE objavljivati.
- Ostaje: stranica kupca (predlozi 40th), videomaker red, 404.html verzija, test(ovi), videi (posle svežeg oka!), slike listinga, paket, tekst listinga.

## Kako ponoviti
```
T=_wip/rodjendan-40/tools
python3 $T/build_envelope_40.py _wip/rodjendan-40/out/env $T/fonts-ttf          # SPRIG=<kora.png> kad postoji
python3 $T/build_face_40.py _wip/rodjendan-40/out/face $T/fonts-ttf
python3 $T/build_assets_40.py _wip/rodjendan-40/out/env _wip/rodjendan-40/out/face <scena-u> <scena-s> <stamp.png> product/birthday-40-invitation-1-2026-12-11/assets
bash $T/serve_series.sh && NODE_PATH=/opt/npm-tools/node_modules node $T/frames_series.js birthday-40-invitation-1-2026-12-11 /tmp/f40 port
```
## Prompt scene (za HF / ComfyUI, seed 40011)
Close-up still life photograph at night, the camera looks steeply down at about sixty degrees. The entire image, from the bottom edge to the top edge and from the left edge to the right edge, is one continuous flat surface of smooth dense deep petrol teal wool felt, matte and soft with a very fine visible fibre texture, like the felt mat of a record player. The felt surface is the only ground in the picture and it runs out of the frame on all four sides. The lower two thirds of the image show only this smooth empty teal felt in sharp focus, softly lit by a warm amber lamp. In the top quarter of the image, resting on the felt: the edge of a black vinyl record with fine glossy grooves and a plain burnt orange centre label with no text, two heavy cut crystal rocks glasses holding amber old fashioned cocktails with one large clear ice cube and a curl of orange peel, a polished copper cocktail jigger, and a small stack of plain record sleeves in mustard and cream with no text. Warm tungsten lamplight from the upper left, deep cosy shadows, and in the very top edge soft out-of-focus warm golden city lights through a window. Shallow depth of field. Stylish, relaxed, mid-century lounge mood, photorealistic editorial magazine photograph, 50mm lens, vertical composition. The picture shows only the flat teal felt surface, the record, the two cocktails, the jigger and the sleeves.
(Iz prvog nacrta izbačeni „dried orange wheels“ — kolut sušene pomorandže je zauzet: Božić 1.)
