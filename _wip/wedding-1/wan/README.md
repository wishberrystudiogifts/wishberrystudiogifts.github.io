# Petlja sa svećama (Wan 2.2 I2V 14B, ComfyUI na Nikolinom računaru) — 27. dec 2026
- `make_workflows.py OUTDIR` pravi tri postupka (API format; u ComfyUI: Ctrl+O): `svece-1-proba-snage` (480×832, 33 kadra, samo za merenje vata), `svece-2-proba` (480×832, 81), `svece-3-konacno` (720×1248, 81).
- Prvi kadar = poslednji kadar (`WanFirstLastFrameToVideo`) → petlja bez skoka; pri izradi mp4 izbaciti poslednji kadar.
- Slika: uspravna scena isečena na 960×1664 (`src/T-terrace-u-261223.webp`, od vrha, puna širina, 1996 px visine).
- Modeli su na računaru: high/low noise fp8, lightx2v 4-step LoRA, umt5 fp8, wan_2.1_vae.
- PRE pokretanja: snaga grafičke ograničena i izmerena (≤ 250 W). Afterburner radi kao administrator → Claude u njemu ne može da klikće, podešava ga Nikola (profil 1).
- Proba je na staroj sceni; konačna petlja tek na novoj sceni sa znakom venčanja.
