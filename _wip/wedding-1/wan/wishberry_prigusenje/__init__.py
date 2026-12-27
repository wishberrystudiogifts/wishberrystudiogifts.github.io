"""Wishberry: zastita napajanja za Wan 2.2 u ComfyUI (RX 7900 XTX). Postupak iz projekta "YouTube istorija" (wan-proba, 17. dec 2026).
1) Posle svakog Wan / T5 / VAE bloka i komada paznje: pauza 0,6 x trajanje rada -> graficka radi ~62 % vremena.
2) Cuvar cita snagu i temperaturu kroz AMD ADL (samo citanje) na 0,5 s i pise output\\wedding1\\snaga.csv:
   prosek 3 s > 200 W -> posao se prekida; i dalje > 200 W 4 s kasnije -> ComfyUI se gasi. Vruca tacka >= 108 C -> pauza dok ne padne na 92 C.
3) Ako senzor ne moze da se procita, Wan se NE pokrece.
Slike (z_image) i ostalo rade kao pre. Ako je postavljen WAN_PRIGUSENJE (YouTube skripta ima svoju zastitu), ovaj dodatak se sam iskljuci.
Uklanjanje: obrisati ovaj folder i ponovo pokrenuti ComfyUI."""
import os, time, logging, threading, collections, ctypes as C
NODE_CLASS_MAPPINGS = {}
FAKTOR, KOMAD, GRANICA, VRUCE, HLADNO = 0.6, 8192, 200.0, 108, 92
S = {"ok": False, "stani": "", "vruca": 0, "radi": 0.0, "blok": 0, "rad": 0.0, "pauza": 0.0}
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
    d = os.path.join(folder_paths.get_output_directory(), "wedding1"); os.makedirs(d, exist_ok=True); p3 = collections.deque(maxlen=6); preko = 0
    S["ok"] = True; logging.info("wishberry zastita: cuvar radi, granica %d W" % GRANICA)
    while True:
        try: w, ivica, vruca, mhz, pct = citaj()
        except Exception: S["ok"] = False; time.sleep(1); continue
        S["ok"] = True; S["vruca"] = vruca; p3.append(w); avg = sum(p3) / len(p3); wan = time.time() - S["radi"] < 20
        if wan:
            with open(os.path.join(d, "snaga.csv"), "a") as f: f.write("%s,%d,%.0f,%d,%d,%d,%d,%d,%.0f,%.0f\n" % (time.strftime("%H:%M:%S"), w, avg, ivica, vruca, mhz, pct, S["blok"], S["rad"], S["pauza"]))
        if wan and len(p3) == 6 and avg > GRANICA:
            preko += 1; S["stani"] = "prosek %.0f W" % avg
            if preko > 8:
                with open(os.path.join(d, "snaga.csv"), "a") as f: f.write("GASENJE ComfyUI: %.0f W\n" % avg)
                os._exit(1)
        else: preko = 0
        time.sleep(0.5)

def _pauza(rad):
    import comfy.model_management as mm
    S["radi"] = time.time(); p = FAKTOR * max(rad, 0.0); time.sleep(p); S["rad"] += max(rad, 0.0); S["pauza"] += p
    if S["vruca"] >= VRUCE:
        t = time.time()
        while S["vruca"] > HLADNO and time.time() - t < 60: time.sleep(0.5)
        p += time.time() - t; S["pauza"] += time.time() - t
    if S["stani"] or not S["ok"]:
        r, S["stani"] = S["stani"] or "senzor ne radi", ""; logging.error("wishberry zastita: posao prekinut, " + r); raise mm.InterruptProcessingException()
    return p

def _omotaj(torch, cls):
    orig = cls.forward
    if getattr(orig, "_prigusen", False): return
    def forward(self, *a, **k):
        if not any(t.is_cuda for t in list(a) + list(k.values()) if torch.is_tensor(t)): return orig(self, *a, **k)
        S["radi"] = time.time(); torch.cuda.synchronize(); t0 = time.perf_counter(); u0 = _unutra[0]
        r = orig(self, *a, **k); torch.cuda.synchronize(); dt = time.perf_counter() - t0
        _unutra[0] += _pauza(dt - (_unutra[0] - u0)); S["blok"] += 1
        return r
    forward._prigusen = True; cls.forward = forward

def _paznja(torch, wm):
    from comfy.ldm.modules.attention import AttentionTensorContainer as Kont
    orig = wm.optimized_attention
    def att(q, k, v, *a, **kw):
        qt = q.peek() if isinstance(q, Kont) else q
        if qt.dim() != 3 or qt.shape[1] <= KOMAD or kw.get("skip_reshape") or not qt.is_cuda: return orig(q, k, v, *a, **kw)
        kt = k.take() if isinstance(k, Kont) else k; vt = v.take() if isinstance(v, Kont) else v
        if isinstance(q, Kont): q.take()
        out = []
        for i in range(0, qt.shape[1], KOMAD):
            torch.cuda.synchronize(); t0 = time.perf_counter(); out.append(orig(qt[:, i:i + KOMAD], kt, vt, *a, **kw)); torch.cuda.synchronize(); _unutra[0] += _pauza(time.perf_counter() - t0)
        return torch.cat(out, dim=1)
    wm.optimized_attention = att

if os.name == "nt" and "WAN_PRIGUSENJE" not in os.environ:
    import torch, comfy.ldm.wan.model as wm, comfy.text_encoders.t5 as t5, comfy.ldm.wan.vae as wvae
    for c in (wm.WanAttentionBlock, t5.T5Block, wvae.ResidualBlock, wvae.AttentionBlock): _omotaj(torch, c)
    _paznja(torch, wm); threading.Thread(target=_cuvar, daemon=True).start(); logging.info("wishberry zastita: prigusenje %.1f" % FAKTOR)
