"""Wishberry: zastita napajanja za Wan 2.2 u ComfyUI (RX 7900 XTX). Postupak iz projekta "YouTube istorija" (wan-proba, 17. dec 2026).
1) Posle svakog Wan / T5 / VAE bloka i komada paznje: pauza 0,6 x trajanje rada -> graficka radi ~62 % vremena.
2) Cuvar cita snagu i temperaturu kroz AMD ADL (samo citanje) na 0,5 s i pise output\\wedding1\\snaga.csv:
   prosek 3 s > 200 W -> posao se prekida; i dalje > 200 W 4 s kasnije -> ComfyUI se gasi. Vruca tacka >= 108 C -> pauza dok ne padne na 92 C.
3) Ako senzor ne moze da se procita, Wan se NE pokrece (slike rade, uz pauze).
Isto vazi i za slike (z_image: blokovi modela, tekst qwen, VAE), jer se napajanje gasi posle ~45 s pune graficke. Ako je postavljen WAN_PRIGUSENJE (YouTube skripta ima svoju zastitu), ovaj dodatak se sam iskljuci.
Uklanjanje: obrisati ovaj folder i ponovo pokrenuti ComfyUI."""
import os, time, logging, threading, collections, ctypes as C
def _zapis(t):
    try:
        import folder_paths
        with open(os.path.join(folder_paths.get_output_directory(), "wedding1", "dijagnostika.txt"), "a") as f: f.write(time.strftime("%H:%M:%S ") + t + "\n")
    except Exception as e: logging.warning("wishberry zapis: %r" % (e,))

class WishberryOslobodi:
    """Izbaci tekstualni model iz memorije graficke pre crtanja (inace 7 GB ostaje i velika slika radi 3-4 puta sporije)."""
    @classmethod
    def INPUT_TYPES(s): return {"required": {"conditioning": ("CONDITIONING",)}}
    RETURN_TYPES = ("CONDITIONING",); FUNCTION = "go"; CATEGORY = "wishberry"
    def go(self, conditioning):
        import comfy.model_management as mm
        import torch
        pre = torch.cuda.mem_get_info()[0] / 2**30; mm.unload_all_models(); mm.soft_empty_cache()
        wan = conditioning[0][0].shape[-1] == 4096                         # umt5 = Wan: posle spajanja sa LoRA model zauzme mnogo vise od 13,6 GB, pa se deo drzi u obicnoj memoriji
        if hasattr(mm, "EXTRA_RESERVED_VRAM"): mm.EXTRA_RESERVED_VRAM = int((9.5 if wan else 1.0) * 2**30)
        S["dij"] = 0; _zapis("oslobodjeno: pre %.1f GB, posle %.1f GB slobodno, wan=%s" % (pre, torch.cuda.mem_get_info()[0] / 2**30, wan)); return (conditioning,)
NODE_CLASS_MAPPINGS = {"WishberryOslobodi": WishberryOslobodi}
FAKTOR, FAKTOR_SLIKE, GRANICA, VRUCE, HLADNO = 2.0, 1.8, 200.0, 95, 78   # GRANICA 200 W: sa 230 W (Nikola 12:44, +15 %) racunar se UGASIO 27. dec 13:18 posle 28 min -> vraceno i spusteno (Nikola 13:20: 'nastavi sa nesto nizim opterecenjem'). 27. dec: slike sa 0,6 = 203 W prosek i 257 W trenutno -> prekid; zato 1,5
CILJ = 0.72 * GRANICA                                                    # 144 W                                                    # prosek ka kome se pauze same podesavaju
S = {"ok": False, "stani": "", "vruca": 0, "radi": 0.0, "blok": 0, "rad": 0.0, "pauza": 0.0, "k": 1.15, "hladi": False, "mem": 0.0}
_unutra = [0.0]

def _senzor():
    adl = C.WinDLL("atiadlxx.dll"); buf = []
    @C.WINFUNCTYPE(C.c_void_p, C.c_int)
    def malloc(n):
        b = C.create_string_buffer(n); buf.append(b); return C.addressof(b)
    class Info(C.Structure):
        _fields_ = [("iSize", C.c_int), ("iAdapterIndex", C.c_int), ("strUDID", C.c_char * 256), ("iBusNumber", C.c_int), ("iDeviceNumber", C.c_int),
                    ("iFunctionNumber", C.c_int), ("iVendorID", C.c_int), ("strAdapterName", C.c_char * 256), ("strDisplayName", C.c_char * 256),
                    ("iPresent", C.c_int), ("iExist", C.c_int), ("strDriverPath", C.c_char * 256), ("strDriverPathExt", C.c_char * 256),
                    ("strPNPString", C.c_char * 256), ("iOSDisplayIndex", C.c_int)]
    class Sen(C.Structure): _fields_ = [("supported", C.c_int), ("value", C.c_int)]
    class Log(C.Structure): _fields_ = [("size", C.c_int), ("s", Sen * 256)]
    ctx = C.c_void_p(); assert adl.ADL2_Main_Control_Create(malloc, 1, C.byref(ctx)) == 0
    n = C.c_int(); adl.ADL2_Adapter_NumberOfAdapters_Get(ctx, C.byref(n)); infos = (Info * n.value)()
    adl.ADL2_Adapter_AdapterInfo_Get(ctx, infos, C.sizeof(infos)); idx = [a.iAdapterIndex for a in infos if b"7900" in a.strAdapterName][0]
    def citaj():
        d = Log(); d.size = C.sizeof(d); assert adl.ADL2_New_QueryPMLogData_Get(ctx, idx, C.byref(d)) == 0
        return [d.s[i].value for i in (73, 8, 27, 1, 19)]          # W, ivica, vruca tacka, MHz, %
    citaj._drzi = (malloc, buf, adl); return citaj

def _cuvar():
    try: citaj = _senzor(); citaj()
    except Exception as e:
        logging.error("wishberry zastita: senzor ne radi (%r) - Wan se nece pokretati" % (e,)); return
    import folder_paths
    d = os.path.join(folder_paths.get_output_directory(), "wedding1"); os.makedirs(d, exist_ok=True); p3 = collections.deque(maxlen=6); preko = 0; blok0 = pocetak = 0
    S["ok"] = True; logging.info("wishberry zastita: cuvar radi, granica %d W" % GRANICA)
    while True:
        try: w, ivica, vruca, mhz, pct = citaj()
        except Exception: S["ok"] = False; time.sleep(1); continue
        S["ok"] = True; S["vruca"] = vruca; p3.append(w); avg = sum(p3) / len(p3); wan = time.time() - S["radi"] < 20
        if wan:
            with open(os.path.join(d, "snaga.csv"), "a") as f: f.write("%s,%d,%.0f,%d,%d,%d,%d,%d,%.0f,%.0f,%.2f,%.1f\n" % (time.strftime("%H:%M:%S"), w, avg, ivica, vruca, mhz, pct, S["blok"], S["rad"], S["pauza"], S["k"], S["mem"]))
        novih = S["blok"] - blok0; blok0 = S["blok"]                    # pauze se podesavaju samo dok se stvarno crta (ne dok se model ucitava)
        if novih > 0 and S["blok"] - pocetak > 2: S["k"] = min(2.5, max(S.get("minK", 0.65), S["k"] * (1 + (0.25 if avg > CILJ else 0.06) * (avg - CILJ) / CILJ)))
        elif time.time() - S["radi"] > 5: S["k"] = 1.15; pocetak = S["blok"]
        S["hladi"] = avg > 0.85 * GRANICA or (S["hladi"] and avg > 0.6 * GRANICA)                # v21: vec na 170 W stani dok prosek ne padne ispod 120 W (pauza umesto prekida: cuvar je 13:26 i 13:38 prekinuo posao na 222-226 W)
        if wan and len(p3) == 6 and avg > GRANICA:
            preko += 1; S["hladi"] = True; S["stani"] = "prosek %.0f W" % avg if preko > 5 else ""     # prekid tek ako pauza ne pomaze: 3 s neprekidno preko granice
            if preko > 8:
                with open(os.path.join(d, "snaga.csv"), "a") as f: f.write("GASENJE ComfyUI: %.0f W\n" % avg)
                os._exit(1)
        else: preko = 0
        time.sleep(0.5)

def _pauza(rad, wan=False, faktor=FAKTOR):
    import comfy.model_management as mm
    S["radi"] = time.time(); p = faktor * S["k"] * max(rad, 0.0); time.sleep(p); S["rad"] += max(rad, 0.0); S["pauza"] += p
    if S["hladi"]:
        t = time.time()
        while S["hladi"] and time.time() - t < 20: time.sleep(0.2)
        p += time.time() - t; S["pauza"] += time.time() - t
    if S["vruca"] >= VRUCE:
        t = time.time()
        while S["vruca"] > HLADNO and time.time() - t < 60: time.sleep(0.5)
        p += time.time() - t; S["pauza"] += time.time() - t
    mm.throw_exception_if_processing_interrupted()                        # dugme za prekid radi odmah, ne tek posle celog koraka
    if S["stani"] or (wan and not S["ok"]):
        r, S["stani"] = S["stani"] or "senzor ne radi", ""; logging.error("wishberry zastita: posao prekinut, " + r); raise mm.InterruptProcessingException()
    return p

TAKT = {"t": None, "acc": 0.0}
RAFAL = 0.10                                                            # najduzi rad graficke u komadu (s). Gasenje 13:18 nisu izazvali prosecni vati (~120 W) nego naleti 360-380 W po ~2 s
def _takt(torch, kraj=False):
    """Zove se posle svakog sloja i svakog komada paznje u Wan bloku: kad se skupi RAFAL rada, pauza srazmerna tom radu."""
    if TAKT["t"] is None: return
    torch.cuda.synchronize(); TAKT["acc"] += time.perf_counter() - TAKT["t"]
    if TAKT["acc"] >= RAFAL or S["hladi"] or (kraj and TAKT["acc"] > 0): _unutra[0] += _pauza(TAKT["acc"], True, FAKTOR); TAKT["acc"] = 0.0
    TAKT["t"] = time.perf_counter()

KOMAD = 2.8e7                                                           # v20: veliki sloj (20.280 tokena x 13.824) radio je 0,5-1,5 s u komadu = naleti 330-370 W i cuvar je prekinuo posao u 13:26:57
def _komadi(torch, orig, x, w, b, kom, posle):
    """Isti racun kao orig(x, w, b), ali po `kom` tokena: sloj radi nad svakim tokenom posebno, pa je rezultat isti."""
    o = orig(x[:, :kom], w, b); out = torch.empty((x.shape[0], x.shape[1], o.shape[-1]), dtype=o.dtype, device=o.device); out[:, :kom] = o; del o; posle()
    for i in range(kom, x.shape[1], kom): out[:, i:i + kom] = orig(x[:, i:i + kom], w, b); posle()
    return out

def _linearno(torch):
    F = torch.nn.functional; orig = F.linear
    if getattr(orig, "_prigusen", False): return
    def linear(x, w, b=None):
        if TAKT["t"] is None or not torch.is_tensor(x) or x.dim() != 3 or x.shape[1] < 4096 or not x.is_cuda: return orig(x, w, b)
        kom = max(256, int(KOMAD / max(w.shape[0], w.shape[-1])))
        if x.shape[1] <= kom: return orig(x, w, b)
        return _komadi(torch, orig, x, w, b, kom, lambda: _takt(torch))
    linear._prigusen = True; F.linear = linear

def _omotaj(torch, cls):
    orig = cls.forward; wan = cls.__name__ == "WanAttentionBlock"; faktor = FAKTOR if ("wan" in cls.__module__ or cls.__name__ == "T5Block") else FAKTOR_SLIKE
    if getattr(orig, "_prigusen", False): return
    def forward(self, *a, **k):
        if not any(t.is_cuda for t in list(a) + list(k.values()) if torch.is_tensor(t)): return orig(self, *a, **k)
        if wan and S["mem"] >= 0: S["mem"] = torch.cuda.memory_reserved() / 2**30; torch.cuda.empty_cache()   # bez gomilanja memorije (YouTube: PYTORCH_NO_HIP_MEMORY_CACHING): inace Windows seli podatke u obican RAM i blok traje 50-80 s
        S["minK"] = 1.0 if wan else 0.65; S["k"] = max(S["k"], S["minK"])   # stedljiva paznja trosi do 380 W u naletu: na 0,65 prosek je bio 228 W i cuvar je prekinuo posao (27. dec 12:33)
        if wan and S.setdefault("dij", 0) < 3 and S.get("zap") != S["blok"]: S["zap"] = S["blok"]; _zapis("pocetak Wan bloka: slobodno %.1f GB" % (torch.cuda.mem_get_info()[0] / 2**30))
        S["radi"] = time.time(); torch.cuda.synchronize(); t0 = time.perf_counter(); u0 = _unutra[0]
        if wan:
            if not getattr(self, "_wb_takt", False):                      # jednom po bloku: posle svakog sloja pitaj takt
                self._wb_takt = True; n = 0
                for m in self.modules():
                    if not any(True for _ in m.children()): m.register_forward_hook(lambda mod, i, o: _takt(torch)); n += 1
                if S["blok"] < 400 and not S.get("kuke"): S["kuke"] = True; _zapis("takt: %d slojeva u bloku, rafal %.2f s, faktor %.1f" % (n, RAFAL, FAKTOR))
            TAKT["t"] = time.perf_counter(); TAKT["acc"] = 0.0
            try: r = orig(self, *a, **k); _takt(torch, True)
            finally: TAKT["t"] = None
            S["blok"] += 1; return r
        r = orig(self, *a, **k); torch.cuda.synchronize(); dt = time.perf_counter() - t0
        _unutra[0] += _pauza(dt - (_unutra[0] - u0), wan, faktor); S["blok"] += 1
        return r
    forward._prigusen = True; cls.forward = forward

def _stedljivo(torch, q, k, v, heads, pauza, tabela=2.5e8):
    """Paznja u malim komadima (tabela do 0,5 GB). AMD na Windowsu racuna celu tabelu odjednom: za 20.280 tokena > 30 GB,
    to se preliva u obican RAM i blok traje 50 s umesto oko 2 s (izmereno 27. dec: slobodno 0,0 GB)."""
    R = lambda t: t.reshape(t.shape[0], t.shape[1], heads, -1).transpose(1, 2)
    b, n, c = q.shape; Q, K, V = R(q), R(k).float(), R(v).float(); kom = max(32, int(tabela / (4 * heads * K.shape[2] * b))); out = torch.empty((b, n, c), dtype=v.dtype, device=v.device); t0 = time.perf_counter()
    for i in range(0, n, kom):
        o = torch.nn.functional.scaled_dot_product_attention(Q[:, :, i:i + kom].float(), K, V); out[:, i:i + kom] = o.transpose(1, 2).reshape(b, -1, c).to(v.dtype); del o
        pauza(t0)
    return out

def _paznja(torch, wm):
    from comfy.ldm.modules.attention import AttentionTensorContainer as Kont
    orig = wm.optimized_attention
    def pauza(t0):
        if TAKT["t"] is not None: _takt(torch); return time.perf_counter()
        torch.cuda.synchronize(); _unutra[0] += _pauza(time.perf_counter() - t0); return time.perf_counter()
    def att(q, k, v, heads=None, *a, **kw):
        g = lambda t: t.peek() if isinstance(t, Kont) else t
        qt, kt, vt = g(q), g(k), g(v)
        if heads is None or qt.dim() != 3 or kt.shape[1] < 4000 or qt.shape[1] < 4000 or not qt.is_cuda or a or kw.get("mask") is not None or kw.get("skip_reshape") or kw.get("skip_output_reshape"): return orig(q, k, v, *(() if heads is None else (heads,)), *a, **kw)
        for t in (q, k, v):
            if isinstance(t, Kont): t.take()
        u0, t0 = _unutra[0], time.perf_counter(); out = _stedljivo(torch, qt, kt, vt, heads, pauza)
        if S.setdefault("dij", 0) < 3:
            S["dij"] += 1
            _zapis("stedljiva paznja %s: ukupno %.2f s, od toga pauza %.2f s, slobodno %.1f GB" % (tuple(qt.shape), time.perf_counter() - t0, _unutra[0] - u0, torch.cuda.mem_get_info()[0] / 2**30))
        return out
    wm.optimized_attention = att

if os.name == "nt" and "WAN_PRIGUSENJE" not in os.environ:
    os.environ["PYTORCH_NO_HIP_MEMORY_CACHING"] = os.environ["PYTORCH_NO_CUDA_MEMORY_CACHING"] = "1"   # samo za ovaj proces; inace 10 GB stoji zauzeto a prazno (izmereno 27. dec)
    import torch, comfy.ldm.wan.model as wm
    import importlib
    for m, c in (("comfy.ldm.wan.model", "WanAttentionBlock"), ("comfy.text_encoders.t5", "T5Block"), ("comfy.ldm.wan.vae", "ResidualBlock"), ("comfy.ldm.wan.vae", "AttentionBlock"),
                 ("comfy.ldm.lumina.model", "JointTransformerBlock"), ("comfy.text_encoders.llama", "TransformerBlock"),
                 ("comfy.ldm.modules.diffusionmodules.model", "ResnetBlock"), ("comfy.ldm.modules.diffusionmodules.model", "AttnBlock")):
        try: _omotaj(torch, getattr(importlib.import_module(m), c)); logging.info("wishberry zastita: %s.%s" % (m, c))
        except Exception as e: logging.error("wishberry zastita: %s.%s NIJE prigusen (%r)" % (m, c, e))
    try:                                                                  # proveri da li je gomilanje memorije stvarno iskljuceno (promenljiva vazi samo ako je postavljena pre prvog zauzimanja)
        proba = torch.ones(1024, device="cuda"); S["mem"] = -1.0 if torch.cuda.memory_reserved() == 0 else 1.0; del proba
        logging.info("wishberry zastita: gomilanje memorije " + ("ISKLJUCENO" if S["mem"] < 0 else "JE I DALJE UKLJUCENO"))
    except Exception as e: logging.error("wishberry zastita: proba memorije (%r)" % (e,))
    _linearno(torch); _paznja(torch, wm); threading.Thread(target=_cuvar, daemon=True).start(); logging.info("wishberry zastita: prigusenje Wan %.1f, slike %.1f" % (FAKTOR, FAKTOR_SLIKE))
