# IZBOR 2 — koverta, noć, široka scena, tuđe otvaranje (Fable, 27. dec 2026)

Pogledano: koverta-zatvorena, koverta-otvorena-zatvorena, scena-u-koverta (telefon, 190 px, uvećanje), svih pet vece-*.jpg (11.5 u punoj veličini), tri scena-s, out/moments/sheet.jpg i out/env/preview-both.jpg. Film nova-scena-vece-pada.mp4 nisam gledao.

## 1. Šta se menja pre zaključavanja

**Pečat (kupac vidi):** na stolu izgleda kao zlatnik, ne kao slonovača.
- Sada: krug (186,170,139), ivica (169,137,95). Cilj: krug oko (228,217,194) = #E4D9C2, najtamnija senka ivice ne ispod (190,174,146). To je oko 22 % svetlije i 40 % manje zasićeno.
- Inicijali: visina slova 34 % prečnika unutrašnjeg kruga (sada oko 24 %); senka slova 30 % tamnija od kruga, svetla ivica sa suprotne strane.
- Senka pečata na papiru: u „zatvorenoj" je sada nema, pa pečat lebdi. Vratiti meku: 5 px desno-dole na širini koverte 1100 px, zamućenje 7 px, 35 %. Bez smeđeg polumeseca.

**Sumrak (kadar vece-4, onaj iza pozivnice):** nebo postaje sivo. Izmereno: vrh neba (153,153,161), horizont (178,151,142). Cilj: horizont oko (205,160,140), vrh oko (150,150,175). Dakle zadržati breskvu na horizontu do n = 0,5 i gore ići u lila, ne u sivo.

**Svici:** na vece-11.5 pet svitaca stoji u gomili desno iznad kamena (x 940–1050, y 800–940) i liči na lampice. Rasporediti: najviše dva u krugu od 150 px, sa obe strane stola, iznad travnjaka (y 600–900).

**Preklop:** postaje lučni (vidi tačku 3).

## Šta je dobro i ostaje
- Boja koverte: izmereno (176,92,61) = #B05C3D; na stolu (151,74,51). Jasno drugačija od mandarine 40th. Ne dirati.
- Papir 270303, cepane ivice šavova, veličina i mesto koverte na stolu, dodirna senka.
- Mramorna postava: pravi češljani lukovi, pola površine svetlo, crnog 1,5 %. Ostaje kakva jeste.
- Noć: sijalice, luk koji prima toplo svetlo, prozori vile (i tvoj prozor na (896,543) umesto moje procene), zvezde, svetlo sveća na lanu.

## 2. Široka scena: scena-s-270512
- **Zašto:** simetrična, niz sijalica ide preko celog neba iznad luka, čist pribor sa dovoljno lana između. 270511 ima toplije drvo, ali sijalica stoji preko vrha luka i mesto je zbijeno uz cveće. 270513 nema pribor.
- **Koverta (2048×1152):** GL (742,958) · GD (1014,948) · DD (1052,1047) · DL (712,1059). Sredina (880,1003), okrenuta 2° suprotno od kazaljke. Probano sa pravom kovertom: leži između viljuške i noža.
- **Sijalice (13, izmereno):** (47,88) (264,140) (436,174) (588,197) (736,212) (892,217) (1037,213) (1183,201) (1324,184) (1433,164) (1558,139) (1701,109) (1853,69).
- **Plamenovi (3, središta svetlog jezgra):** (808,544) (870,516) (940,555). **Prozor vile:** (1255,448), 12×20.

## 3. Tuđe otvaranje: šta uzimamo
Slažem se sa tvojim predlogom, uz tri izmene.

**Uzimamo:**
- **Lučni cepani preklop.** Ponavlja svadbeni luk iz scene i nijedna naša koverta ga nema. Najniža tačka luka ostaje tačno u sredini koverte (50 % visine), da pečat ne promeni mesto u odnosu na sadašnju kovertu i kadar klipa.
- **Presavijeno pismo koje izlazi i rasklapa se.** To je pravi pokret za „pismo" i daje drugi događaj posle ruke.
- **Slonovača sa cepanim ivicama, živi inicijali, njihov slog datuma verzalom.** Kod iz design.js kao osnova.

**Ne uzimamo:**
- **Akvarel Toskane u postavi.** Ponavlja scenu iza koverte, a to je Nikolina izričita zamerka. Ostaje naš mramor; u lučnom preklopu se vidi kao polukrug i njegovi lukovi ponavljaju luk još jednom.
- **Vinjetu vile na pismu.** Isti razlog. Umesto nje: monogram para utisnut bez boje (isti krug kao na pečatu, pravi tekst), prečnika 18 % širine pisma, i tanka terakota linija ispod.
- **Njihovu scenu** (travnjak sa stolicama, buket, burme na stolu). Naša je 270103.

**Ispraviti u njihovom otvaranju:**
- „Tap to open" stoji na ekranu tokom celog otvaranja; mora nestati na dodir.
- Dva kadra pismo je prazan beli list. Na spoljnu stranu presavijenog pisma staviti isti utisnuti monogram, da nijedan kadar ne bude prazan.
- Scena iza koverte je kod njih skoro crna. Kod nas ostaje vidljiva: zatamnjenje najviše do 55 % svetline, sveće i sijalice izuzete.

**Meni ili kartica mesta umesto pisma: ne.** Kupac traži pozivnicu; meni bi zbunio šta se kupuje. Ideja mesta za stolom živi u ruci konobara, u priboru i u dva reda teksta („The lights are on for you", „A seat is waiting for you"), ne u obliku papira.

## Posledica za klip
Poslednji kadar konačnog klipa (`dostava-konacno`) mora imati kovertu sa lučnim preklopom i svetlijim pečatom. Proba koja se sada pravi i dalje važi kao proba ruke.
