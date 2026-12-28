# Petlja sa svećama (Wan 2.2 I2V 14B, ComfyUI na Nikolinom računaru) — 27. dec 2026
- `make_workflows.py OUTDIR` pravi tri postupka (API format; u ComfyUI: Ctrl+O): `svece-1-proba-snage` (480×832, 33 kadra, samo za merenje vata), `svece-2-proba` (480×832, 81), `svece-3-konacno` (720×1248, 81).
- Prvi kadar = poslednji kadar (`WanFirstLastFrameToVideo`) → petlja bez skoka; pri izradi mp4 izbaciti poslednji kadar.
- Slika: uspravna scena isečena na 960×1664 (`src/T-terrace-u-261223.webp`, od vrha, puna širina, 1996 px visine).
- Modeli su na računaru: high/low noise fp8, lightx2v 4-step LoRA, umt5 fp8, wan_2.1_vae.
- PRE pokretanja: snaga grafičke ograničena i izmerena (≤ 250 W). Afterburner radi kao administrator → Claude u njemu ne može da klikće, podešava ga Nikola (profil 1).
- Proba je na staroj sceni; konačna petlja tek na novoj sceni sa znakom venčanja.

## Napajanje — REŠENJE (27. dec; kod: `prigusenje/__init__.py`)
Ne dira se Afterburner. Mali dodatak za ComfyUI posle svakog Wan / T5 / VAE bloka pravi pauzu 0,6× trajanja bloka → grafička radi ~62 % vremena. Izmereno 17. dec: najviše 199 W trenutno, 182 W prosek u 3 s (pun rad na istom senzoru ~220 W), računar se nije ugasio; klip 848×480, 33 kadra = 10 min 48 s. Čuvar gasi ComfyUI ako prosek 3 s pređe 200 W.
Skripte: `wan_proba.py`, `gpu_snaga.py`. UPOZORENJE iz istog izveštaja: vruća tačka grafičke do 109–110 °C (razlika prema ivici ~65 °C, obično 20–30) → klipovi kratki, sa pauzama.
Traži pokretanje ComfyUI-ja sa tim dodatkom; iz razgovora u oblaku nema komandne linije na računaru → dodatak se stavlja u `custom_nodes` ComfyUI-ja (uz pristup folderu) i čuvar mora da radi iz istog dodatka.

## Wan na ovom računaru — šta stvarno radi (27. dec 2026, posle ~2 sata traženja)
Dodatak `wishberry_prigusenje/` (u `custom_nodes` ComfyUI-ja; uklanjanje = obrisati folder). Bez SVE četiri stvari ispod video stoji:
1. **`prestartup_script.py`** isključuje gomilanje memorije (`PYTORCH_NO_HIP_MEMORY_CACHING`), samo za ComfyUI. Iz `__init__.py` je prekasno.
2. **LoRA se učitava čvorom `LoraLoaderBypassModelOnly`**, ne običnim: obično spajanje sa fp8 modelom zauzme svu memoriju grafičke (izmereno: 23,6 GB slobodno pre, 0,0 GB posle) i jedan blok traje 50–80 s.
3. **Čvor `WishberryOslobodi`** pre uzorkovanja izbaci tekstualni model i za Wan ostavi 9,5 GB rezerve.
4. **Štedljiva pažnja**: AMD na Windowsu računa celu tabelu pažnje odjednom (20.280 tokena → preko 30 GB). Dodatak je računa u komadima do 0,5 GB, sa pauzama. Rezultat isti (provereno: razlika 8e-5).
Brzina posle toga: ~12–13 s po bloku, 832×480 × 49 kadrova ≈ 35 min. Granica snage 200 W (27. dec 12:44 podignuta na 230 W na Nikolin predlog → RAČUNAR SE UGASIO u 13:18:33 posle 28 min, na ~85 % videa; prosek je bio 120–190 W, ali naleti 360–380 W po ~2 s i vruća tačka do 113 °C. Nikad više iznad 200 W). Od verzije 20: cilj proseka 144 W, faktor pauze 1,5, „takt“ posle svakog sloja i svakog komada (rad najviše ~0,1 s u komadu), a veliki slojevi (torch.nn.functional.linear nad 20.280 tokena) računaju se po ~2.000 tokena – isti rezultat (razlika 0,0), bez rada od 0,5–1,5 s u komadu. Izmereno 13:33–13:34: prosek 117–143 W, vruća tačka najviše 96 °C, pojedinačna očitavanja i dalje do ~390 W (grafička u radu uvek vuče pun vat; softver spušta samo prosek i trajanje naleta – pravo ograničenje vrha je jedino granica frekvencije u AMD drajveru, to je Nikolina odluka). ~18 s po bloku, 49 kadrova ≈ 50 min. Preko granice (prosek 3 s) → posao se prekida, pa ComfyUI gasi. Temperatura: pauza od 97 °C do 80 °C; uz komade pažnje 97,5 % očitavanja je ispod 100 °C (ranije su bili dugi periodi na 108–110).

**Čuvanje posle svakog koraka (27. dec 13:30, Nikola: „Nemaš način da čuvaš rad?“).** Posao `ruka-49d.json` ima 4 KSamplerAdvanced čvora (koraci 0–1, 1–2 visoki šum; 2–3, 3–4 niski) i `SaveLatent` posle svakog → `output/wedding1/ruka-d-k1..k4_00001_.latent`. Ako se računar ugasi ili čuvar prekine posao: učitati `ruka-49d-od-koraka-N.json` (N = prvi korak koji fali; čita `ruka-d-k(N-1)_00001_.latent [output]` preko `LoadLatent`), a ako fali samo slika `ruka-49d-samo-slika.json`. Račun je isti kao bez deljenja (euler, isti raspored sigma; leftover noise). Poslovi su u `Documents\Etsy cestitke\17-…\3-izvor\fable1\`.
Merenja: `output\wedding1\snaga.csv` (vati, vruća tačka, blokovi) i `dijagnostika.txt` (slobodna memorija).
Poslovi: `stills.py` (slike), `messenger.py` (cela scena 480×832 — prespor i ruka sitna, NE koristiti), ruka: `ruka-49b.json` / `ruka-81b.json` u `Documents\Etsy cestitke\17-…\3-izvor\fable1` (isečak stola 832×480, prvi + poslednji kadar iz `table/table_frames.py`).
Pokretanje: Ctrl+O u ComfyUI prozoru + Run (traži ceo ekran). Restart posle svake izmene dodatka: Home → „…“ uz ComfyUI → Restart.


## Ruka konobara — šta je na kraju radilo (27. dec 13:42–14:57)
- Posao `ruka-49d.json`, dodatak verzija 21: 160 blokova ≈ 64 min (21–25 s po bloku), prosek 130–135 W, vruća tačka najviše 99 °C, računar se NIJE ugasio. Koraci sačuvani u 13:58, 14:13, 14:30, 14:48.
- **Slika (VAE) je pala odmah posle uzorkovanja: `ZeroDivisionError` u `slice_attention` (slobodna memorija = 0, Wan model još u grafičkoj).** Ništa nije izgubljeno jer je korak 4 bio na disku. Rešenje: osloboditi memoriju (`POST /free` sa `unload_models` i `free_memory`), pa pustiti `ruka-49d-samo-slika.json` (LoadLatent → VAEDecodeTiled → video + PNG kadrovi) — 1 minut. Sledeći put odmah praviti dva posla: uzorkovanje, pa slika.
- ComfyUI se javlja na `http://localhost:8188` (ne 8000); ugrađeni pregledač aplikacije ga otvara, pa se istorija grešaka (`/history`) čita odatle, i posao u API obliku može da se pusti preko `/prompt` kad ekran nije dostupan (odobrenje za ekran je isteklo posle ~1,5 h, a Nikola je bio odsutan). `LoadLatent` prima `ime.latent [output]`, pa fajl ne mora da se seli u `input`.
- Od Wan kadrova do klipa za stranicu: `_wip/wedding-1/table/hand_clip.py` (pozadina iz prave slike stranice, pečat bez slova, boja koverte kao živa, meko izranjanje na gornjoj ivici).

## Ruka pred zelenim zidom — pripremljeno 28. dec (film je napravljen istog dana, vidi poslednji odeljak)
- Zašto zeleno: bela rukavica na svetlom lanu ne može pouzdano da se iseče (proba 28. dec na ključnim slikama `table/ruka5/`: isnet uzme i dasku i nož, a rukavicu ostavi polu-providnu — tačno greške koje su odbijene). Pred ravnim zelenim zidom isecanje je čisto (razlika od poznate boje + isnet), senke računa stranica.
- Ključne slike 832×608, 1:1 sa uspravnom scenom (isečak x=320, y=1290): `table/ruka6/` (`tools/hand_keys_green.mjs`): 0-prazno, 1b-u-ruci, 1-spustena, 2-koverta.
- Poslovi: `make_hand_jobs.py` → `poslovi/zelena-A.json` (prazno → spuštena, 49 kadrova), `zelena-B.json` (spuštena → sama koverta, 33 kadra), i `-slika.json` za svaki (posle `POST /free`). Slike prvo u ComfyUI `input` kao `ruka6-0-prazno.png`, `ruka6-1-spustena.png`, `ruka6-2-koverta.png`. Procena: A ≈ 85–100 min, B ≈ 55–65 min (25.688 i 17.784 tokena prema 20.280 u `ruka-49d`).
- NE puštati dok je na računaru otvorena igra (28. dec 14:45 bio je otvoren WoW): grafička deli memoriju i vate, čuvar meri ukupnu snagu.
- Brži put: HF Space `mcp-tools/wan-2-2-first-last-frame` sa istim slikama i tekstovima iz `make_hand_jobs.py` (28. dec dnevna ZeroGPU kvota potrošena).

## Zeleni zid: kako je film na kraju napravljen (28. dec, 15:15-16:30)
- Dva modela (high i low noise) zajedno ne staju u 24 GB za 49 kadrova. Zato zasebni poslovi, sa `/free` između: pokret na 480x352 u 4 koraka, uvećanje (lanczos) i VAE encode, pa samo low-noise model, koraci 6-8 od 8, na 832x608.
- Prvi i poslednji kadar moraju da se slože po strani: ruka koja u prvom kadru ne stoji sa desne strane dolazi odozdo (proba A).
- Računar se koristi samo kad Nikola kaže da je slobodan; 200 W se ne diže.
