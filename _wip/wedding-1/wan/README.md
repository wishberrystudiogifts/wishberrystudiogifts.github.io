# Petlja sa svećama (Wan 2.2 I2V 14B, ComfyUI na Nikolinom računaru) — 27. dec 2026
- `make_workflows.py OUTDIR` pravi tri postupka (API format; u ComfyUI: Ctrl+O): `svece-1-proba-snage` (480×832, 33 kadra, samo za merenje vata), `svece-2-proba` (480×832, 81), `svece-3-konacno` (720×1248, 81).
- Prvi kadar = poslednji kadar (`WanFirstLastFrameToVideo`) → petlja bez skoka; pri izradi mp4 izbaciti poslednji kadar.
- Slika: uspravna scena isečena na 960×1664 (`src/T-terrace-u-261223.webp`, od vrha, puna širina, 1996 px visine).
- Modeli su na računaru: high/low noise fp8, lightx2v 4-step LoRA, umt5 fp8, wan_2.1_vae.
- PRE pokretanja: snaga grafičke ograničena i izmerena (≤ 250 W). Afterburner radi kao administrator → Claude u njemu ne može da klikće, podešava ga Nikola (profil 1).
- Proba je na staroj sceni; konačna petlja tek na novoj sceni sa znakom venčanja.

## Napajanje — REŠENJE IZ YOUTUBE PROJEKTA (našao Nikola 27. dec; kod: `prigusenje/__init__.py`)
Ne dira se Afterburner. Mali dodatak za ComfyUI posle svakog Wan / T5 / VAE bloka pravi pauzu 0,6× trajanja bloka → grafička radi ~62 % vremena. Izmereno 17. dec: najviše 199 W trenutno, 182 W prosek u 3 s (pun rad na istom senzoru ~220 W), računar se nije ugasio; klip 848×480, 33 kadra = 10 min 48 s. Čuvar gasi ComfyUI ako prosek 3 s pređe 200 W.
Na računaru: `Documents\YouTube istorija\wan-proba` (skripte `wan_proba.py`, `gpu_snaga.py`). UPOZORENJE iz istog izveštaja: vruća tačka grafičke do 109–110 °C (razlika prema ivici ~65 °C, obično 20–30) → klipovi kratki, sa pauzama.
Traži pokretanje ComfyUI-ja sa tim dodatkom; iz razgovora u oblaku nema komandne linije na računaru → dodatak se stavlja u `custom_nodes` ComfyUI-ja (Nikola odobri pristup folderu) i čuvar mora da radi iz istog dodatka.

## Wan na ovom računaru — šta stvarno radi (27. dec 2026, posle ~2 sata traženja)
Dodatak `wishberry_prigusenje/` (u `custom_nodes` ComfyUI-ja; uklanjanje = obrisati folder). Bez SVE četiri stvari ispod video stoji:
1. **`prestartup_script.py`** isključuje gomilanje memorije (`PYTORCH_NO_HIP_MEMORY_CACHING`), samo za ComfyUI. Iz `__init__.py` je prekasno.
2. **LoRA se učitava čvorom `LoraLoaderBypassModelOnly`**, ne običnim: obično spajanje sa fp8 modelom zauzme svu memoriju grafičke (izmereno: 23,6 GB slobodno pre, 0,0 GB posle) i jedan blok traje 50–80 s.
3. **Čvor `WishberryOslobodi`** pre uzorkovanja izbaci tekstualni model i za Wan ostavi 9,5 GB rezerve.
4. **Štedljiva pažnja**: AMD na Windowsu računa celu tabelu pažnje odjednom (20.280 tokena → preko 30 GB). Dodatak je računa u komadima do 0,5 GB, sa pauzama. Rezultat isti (provereno: razlika 8e-5).
Brzina posle toga: ~12–13 s po bloku, 832×480 × 49 kadrova ≈ 35 min. Granica snage 230 W (Nikola 27. dec 12:44: +15 %; pre 200 W), pauze se same podešavaju ka 198 W; preko granice → posao se prekida, pa ComfyUI gasi. Temperatura: pauza od 97 °C do 80 °C; uz komade pažnje 97,5 % očitavanja je ispod 100 °C (ranije su bili dugi periodi na 108–110).
Merenja: `output\wedding1\snaga.csv` (vati, vruća tačka, blokovi) i `dijagnostika.txt` (slobodna memorija).
Poslovi: `stills.py` (slike), `messenger.py` (cela scena 480×832 — prespor i ruka sitna, NE koristiti), ruka: `ruka-49b.json` / `ruka-81b.json` u `Documents\Etsy cestitke\17-…\3-izvor\fable1` (isečak stola 832×480, prvi + poslednji kadar iz `table/table_frames.py`).
Pokretanje: Ctrl+O u ComfyUI prozoru + Run (traži ceo ekran). Restart posle svake izmene dodatka: Home → „…“ uz ComfyUI → Restart.
