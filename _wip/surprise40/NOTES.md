# Surprise 40th "Shhh" — NOTES (grana surprise40-wip; početak ned 20. dec 2026)

Dokument projekta „DORADA Surprise 40th Shhh - stanje rada“ je glavni; ovde su alati i slike.

## 20. dec 10:03–10:12 (Fable 5.2) — tri pravca za Nikolin izbor
Table: `out/Surprise40-pravac-{A-Lights-Off,B-Top-Secret,C-Hush}.jpg` (alat `tools/make_boards.py`, headless Chrome 1080 px).
Scene su PRAVE (HF Z-Image-Turbo, 1152x2048, 8 koraka); koverta, pečat i kartica na tablama su SKICA (SVG/CSS).

| Slika | Seed | Napomena |
|---|---|---|
| src/A1-velvet-201201.webp | 201201 | NEUPOTREBLJIVO: „velvet cloth“ + „table“ dalo sto sa stolnjakom koji visi (ista pouka kao 50th) |
| src/A2-plum-201211.webp | 201211 | A „Lights Off“: mat šljiva površina, zlatni baloni-zvezde, šampanjac u kibli, pokloni, lampice |
| src/B1-desk-201202.webp | 201202 | B „Top Secret“: konjak koža, fascikle, pečat, naočare; kapkejk sa svećicom (izbaciti ako se bira) |
| src/C1-red-201203.webp | 201203 | C sa TORTOM — ne koristiti (torta sa svećicama = zauzeto, 80th) |
| src/C2-red-201213.webp | 201213 | C „Hush“: mak-crveni papir, beli pokloni sa crnom trakom, crni i beli balon |

Promptovi: obrazac iz 40th NOTES („The entire image, from the bottom edge to the top edge … one continuous flat … surface … runs out of the frame on all four sides“ + rekviziti u gornjoj četvrtini), BEZ reči table / tablecloth / party za površinu.
Fontovi skice (svi SIL OFL, google/fonts): A DM Serif Display + Jost · B Courier Prime + Stardos Stencil · C Anton + Instrument Serif. PRE konačne izrade proveriti Registar fontova (PIPELINE §12).
Pečat: usne + prst (putanje LIPS_UP / LIPS_LO u alatu), reljef SVG svetlom — za konačan pečat ide mapa visine kao u build_envelope_40.py.

## SLEDEĆE
Nikola bira pravac → konačna scena (uspravna + široka 1728x1296), koverta i pečat u kodu (osnova tools sa grane rodjendan-40-wip), lice sa 2 teksta, pa proizvod (R8, R9, dva vremena).
