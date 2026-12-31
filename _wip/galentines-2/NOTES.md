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

## Naslovna 4 (31. dec) - VAZI: nacrti/naslovna-4-dve-drugarice.jpg
Fotografija q1 (Z-Image Turbo, 1728x1296, seme 901): dve drugarice levo gledaju udesno, desna polovina prazna zavesa. Dva telefona se crtaju u scena22.py (rub telefona iz d20bez.png), bez ijedne ruke.
Redosled: cg5.py (ekran ogledala + karmin) i hvala3.py -> hvala4.py (ekran "you're in!", pa uvecan 1.24x oko sredine, pomak -60 px = ekran-hvala5.png) -> scena22.py -> shot.py v22.html V22.png 1350 1012 2.
Odbaceno: svaka slika sa rukom koja drzi telefon (scB, d11, d20, scC, g2, k8, n8, n5) - sveze oko je svaki put spustalo na 7.5-8 zbog sake i noktiju. Rezerve: n5 i n8 (prirodni nokti).
Stranica gosta od 31. dec: ogledalo ispunjava ekran (w/905), deblja slova, "e" otvoreno, meko staklo bez linije plafona, novi ekran posle odgovora ("you're in!").

## Naslovna 4b i 5 (31. dec, 04:50)
4b = naslovna 4 sa manjim malim telefonom delom iza ivice velikog (radi u kvadratu): cg6.py -> scena23.py 1.72 52 52 1356 1900 -> shot.py v23.html V23.png 1350 1012 2.
5 = dva telefona, karmin, foto-traka, crvena zavesa (iz q1): cg7.py -> shot.py B-red.html B-red.png 1350 1012 2. ekran-hvala5 (mali telefon, bez "See you"), ekran-hvala6 (desni telefon).

## Naslovna 6 (31. dec, 07:10) - tri telefona, koverta sa plisanom masnom i pecatom-poljupcem
Napravljena po uslovima iz recepta 2i (alat za naslovne: 8-9 bodova; 4b i 5 imaju -1 do 3).
Fotografije sa laptopa (N-012, Z-Image Turbo): koverta-511/513 (1088x2336), telefoni-501 (zid) i 503 (telefon), 1728x1296.
Redosled: koverta6b.py (masna iz src/vA.webp preko papira i preklopa + pecat sa koverte 513 -> ekran-koverta) -> cg7.py (ekran ogledala) -> c8.py (zid, tri telefona, senke) -> shot.py c8.html C6.png 1350 1012 2.
site/invite.js: tanji potez za ime (da se "ivi" ne spaja), "Galentine?" pomeren od rama.
VAZNO: koverta sa masnom jos NE postoji u proizvodu. Mora da postane pocetak stranice gosta (dodir -> masna se razvezuje -> koverta se otvara -> ogledalo) pre objave, inace naslovna nije istinita.

## Koverta na pocetku stranice (31. dec, 09:45)
site/envelope.js + env-*.webp (oko 270 KB): jedan dodir -> krajevi masne se povuku, petlje udju u cvor, traka sklizne, preklop sa pecatom se digne, koverta padne, iza nje ogledalo i karmin odmah pise. Ukupno 3 s.
Masna je fotografija na mrezi od 12x12 tacaka po delu (WebGL); bez WebGL-a mirna slika koja nestane. "Smanji pokrete" u telefonu: bez koverte, odmah ogledalo.
Slojevi: tools/slojevi.py (koverta6b.py podeljen) -> tools/env_assets.py. Provera trenutka: __env.at(t).
Provereno u oblaku (Chrome) 390x844, 390x664, 1280x760, smanjeni pokreti, proba drugog imena; pravi telefon i iPhone NISU.
