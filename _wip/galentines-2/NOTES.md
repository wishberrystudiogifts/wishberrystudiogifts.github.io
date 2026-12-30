# Galentine's 2 - nacrti naslovne (30. dec 2026)
Fotografije: Z-Image Turbo na laptopu, 8 koraka, cfg 1, res_multistep/simple, shift 3. Seme: scA 301240, scB 301241, scC 301242 (1728x1296, telefon sa zelenim ekranom), vA 301243, vB 301244, vC 301245 (1088x2336).
Redosled: mirror.py (zamagljeno ogledalo i foto-traka iz vB, vC) -> shot.py B.html B.png 1284 2700 -> chroma.py scB B.png covB.png (ekran u telefon po zelenoj boji) -> shot.py "cover.html#B" 1350 1012 2.
Alati ocekuju PNG originale i fontove iz npm @fontsource (covered-by-your-grace, gloock, figtree) u istom folderu; putanje su upisane za radni folder iz oblaka.
Izabran pravac: B, karmin na ogledalu. Zene na slikama su izmisljene (generisane).

## Druga tura (30. dec, uvece)
Izabrane fotografije: upB = scB (seme 301241) uvecana u istom grafu (LatentUpscaleBy 1.5 bislerp + drugi KSampler, denoise 0.4, seme 301248) -> 2592x1944; m2 (301272) ogledalo; vC2 (301266) foto-traka; lip (301274) karmin na zelenoj podlozi; kiss (301281) otisak usana. m2up (uvecano ogledalo) odbaceno: torbica izgubi sare.
site/ = radna stranica gosta (jos bez servisa i porudzbine). letters.js: EMS Allure (SIL OFL 1.1), slovo "v" i tackice i/j menjani zbog citljivosti imena. lipstick.js: cetkica koja ispisuje bilo koje ime, potez po potez.
tools: assets.py pravi slike za site/assets; view.py i rt.py snimaju i prolaze stranicu; cov.py + chroma.py + cover2.html prave naslovnu. Putanje su iz oblaka (/home/claude/gal2).

## Naslovna 3 (30-31. dec)
Fotografije sa dva zelena ekrana: d10/d11 jutro (seme 301301-2), d20/d21 drugarice (301303-4), 1728x1296. Izabrana d20. chroma.py sada puni dva ekrana: `chroma.py foto izlaz ekran-veliki ekran-manji`; ekran za veliki telefon snima c20.py (390x859, da se ne stisne). Sastavljanje: v4.html#d20. Za konacnu: probati istu scenu u 2688x2016.
