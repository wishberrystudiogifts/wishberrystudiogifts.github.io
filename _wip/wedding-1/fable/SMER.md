# SMER — „A Seat at the Long Table" (Fable, art direktor, 27. dec 2026)

## Ideja u dve rečenice
Gost ne dobija kovertu na praznoj podlozi, nego svoje mesto za svadbenim stolom u Toskani: konobar u beloj rukavici spušta mu pozivnicu između viljuške i noža, tamo gde bi stajao tanjir. Dok čita raspored, nad istim stolom prolazi ceo svadbeni dan, od zlatnog sata do noći, a kad odgovori „dolazim", sijalice nad stolom se pale zbog njega.

## Zašto je ovo samo naše
- **Etsy, „wedding website template" (eRank, 27. dec):** PaletteStudioDigital (br. 1, 25 €), NazhaDeNazha („cinematic envelope reveal", 30 €), CasaPrelude („lace envelope opening"), SoniaWebstudio, WhiteOrchidTemplates. Svi su Canva šabloni: koverta na ravnoj bež podlozi, gotova animacija, gotova muzika, adresa my.canva.site. Nema mesta, nema vremena, niko ništa ne donosi.
- **Greenvelope:** koverta, postava, marka, karta izlazi; demo bez zvuka i bez scene.
- **Video pozivnice (LumivelleInvites „Animated Tuscany", 14 $):** ilustracija vile, MP4, pozadina se ne menja.
- **Razlika:** (1) pozivnicu neko zaista donosi, i to gostu na njegovo mesto; (2) svetlo scene prati skrol i raspored para; (3) gostov odgovor menja scenu. Prvo je jedan Wan klip, drugo i treće naš WebGL kod nad jednom fotografijom. Canva šablon ne može ni drugo ni treće, zato ovo niko nema.

## Scene, sekundu po sekundu
- **0 s:** link se otvori. Uspravna fotografija: dug svadbeni sto, laneni nadstolnjak, luk od belih ruža na kraju stola, kroz njega vila i čempresi, dva niza sijalica. Bliže mesto je prazno: viljuška levo, nož desno. Plamenovi sveća žive (kod).
- **1–5 s, video bez zvuka:** s desne strane ulazi ruka u crnom rukavu, beloj manžetni i beloj pamučnoj rukavici, spušta terakota kovertu između pribora, vrhovima prstiju je poravna i povuče se. Poslednji kadar klipa je ista slika kao mirna scena, pa je prelaz neprimetan.
- **6 s:** pečat zasija jednom. „Tap to open".
- **Dodir:** zvuk kreće tek sada, dugme za isključivanje gore desno. Pečat pukne, preklop se podigne, vidi se mramorna postava, karta izlazi. Mandolina počinje, sunce zalazi.
- **Pozivnica:** imena, datum i mesto kao pravi tekst; iza nje sveće preuzimaju svetlo.
- **Skrol:** odbrojavanje u zlatnom satu, raspored u plavom satu (prozori vile se pale), put i pitanja u noći sa svicima. Između odeljaka uvek se vidi sto.
- **RSVP:** „Joyfully accept" pali sijalice jednu po jednu, uz tihe staklene tonove i zveckanje dve čaše. Tekst: „The lights are on for you." Na „Can't make it" ostaju samo sveće i rečenica „We'll save you a story."
- **Kraj:** noć, zvezde, sve sijalice, imena para, „A seat is waiting for you", tiha repriza mandoline.

## Šta ostaje, šta se menja
**Ostaje:** motor sajta i svi odeljci, karta, fontovi, živo veče (`living.js`), sveće (`candles.js`), terakota i pečat boje slonovače sa inicijalima.
**Menja se:** scena (svadbeni sto umesto večere za dvoje), početak (zlatni sat umesto sivog sumraka), dolazak koverte (ruka umesto koverte koja već leži), postava (mramor umesto pejzaža, da lice ne ponavlja pozadinu), zvuk (novo), sijalice na „da" (novo), kraj.
**Glasnik:** konobar, ne poštar. Poštar donosi pismo kući, a mi gosta već vodimo za sto. Rukavica je i sigurnija za Wan jer nema golih prstiju.

## Paleta, svetlo, koverta, pečat
- Terakota „pečena glina" #B25E3E, mat pamučni papir, cepana ivica preklopa. Mandarina 40th je #CF6633 sa tirkiznim pečatom; naša je tamnija i prašnjavija, sa pečatom slonovače.
- Slonovača #F0E9DB, maslina #54603E za dugmad, noć #1B2140, plamen #FFB85C.
- Postava: firentinski mramorni papir (slonovača, maslina, terakota, zlatna žila).
- Pečat: prazan vosak sa slike, inicijali utisnuti kodom kao pravi tekst.
- Svetlo: prvi kadar topao, sunce tek zašlo, meke senke, da noć iz iste fotografije bude uverljiva.

## Tri najveća rizika i brza proba
1. **Ruka u Wan klipu (deformacija, treperenje).** Proba 480×832, pregled šest kadrova na 100 %. Ako dve probe ne uspeju: bez klipa, koverta čeka na mestu, a preko stola pređe senka ruke (kod). Tada glasnika nema i to se kaže Nikoli.
2. **Scena ne kaže „svadba" na 190 px ili model ne složi luk, sijalice i prazno mesto.** Svaku sliku smanjiti na 190 px i pitati svež model „koji je ovo događaj?" bez teksta. Rezerva je posao 6 (cvetna instalacija nad stolom umesto luka).
3. **Sintetička mandolina zvuči jeftino; WebGL i video na običnom telefonu.** Prvih 10 s zvuka poslušati na zvučniku telefona prvog dana; rezerva je samo ambijent i zvono. Brzinu izmeriti na pravom telefonu do 30. dec, jer to dosad nije rađeno.

## Rok
27. slike · 28. scena u kodu i Wan proba · 29. Wan konačno i koverta · 30. zvuk i sijalice · 31. telefon i kontrola · 1. jan rezerva.
