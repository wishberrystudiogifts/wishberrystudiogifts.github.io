"""Prigusenje graficke za Wan (napajanje se gasi posle ~45 s pune graficke).
Posle svakog Wan bloka, T5 bloka i VAE bloka: sinhronizacija, pa pauza = WAN_PRIGUSENJE x vreme rada.
0.6 -> graficka radi ~1/1.6 = 62 % vremena. Isti postupak kao PRIGUSENJE u glas3.py (video 3).
Za dugacke sekvence (720p, 81 kadar) i samu paznju (attention) delimo po komadima upita (WAN_KOMAD tokena),
sa pauzom posle svakog komada, da nijedan nalet punog rada ne traje vise od ~1 s.
Ucitava se samo kroz wan-proba\\comfy_putanje.yaml (custom_nodes), ne dira instalaciju ComfyUI-ja."""
import os, time, logging, torch
import comfy.ldm.wan.model as wm

FAKTOR = float(os.environ.get("WAN_PRIGUSENJE", "0.6"))
KOMAD = int(os.environ.get("WAN_KOMAD", "8192"))
_stat = {"blokova": 0, "rad_s": 0.0, "pauza_s": 0.0}
_unutra = [0.0]          # pauze napravljene unutar trenutnog bloka (da se ne racunaju kao rad)

def _pauza(rad):
    p = FAKTOR * max(rad, 0.0)
    time.sleep(p)
    _stat["rad_s"] += max(rad, 0.0); _stat["pauza_s"] += p
    return p

def _omotaj(cls):
    orig = cls.forward
    if getattr(orig, "_prigusen", False):
        return
    def forward(self, *a, **k):
        if not torch.cuda.is_available() or not any(p.is_cuda for p in self.parameters(recurse=False)) and \
                not any(t.is_cuda for t in a if torch.is_tensor(t)):
            return orig(self, *a, **k)
        torch.cuda.synchronize(); t0 = time.perf_counter(); u0 = _unutra[0]
        r = orig(self, *a, **k)
        torch.cuda.synchronize(); dt = time.perf_counter() - t0
        unutra = _unutra[0] - u0
        _unutra[0] += _pauza(dt - unutra)
        _stat["blokova"] += 1
        if _stat["blokova"] % 200 == 0:
            logging.info("prigusenje: %d blokova, rad %.1f s, pauza %.1f s" % (_stat["blokova"], _stat["rad_s"], _stat["pauza_s"]))
        return r
    forward._prigusen = True
    cls.forward = forward

def _paznja_po_komadima():
    from comfy.ldm.modules.attention import AttentionTensorContainer as Kont
    orig = wm.optimized_attention
    def att(q, k, v, *a, **kw):
        qt = q.peek() if isinstance(q, Kont) else q
        if qt.dim() != 3 or qt.shape[1] <= KOMAD or kw.get("skip_reshape") or not qt.is_cuda:
            return orig(q, k, v, *a, **kw)
        kt = k.take() if isinstance(k, Kont) else k
        vt = v.take() if isinstance(v, Kont) else v
        if isinstance(q, Kont): q.take()
        izlaz = []
        for i in range(0, qt.shape[1], KOMAD):
            torch.cuda.synchronize(); t0 = time.perf_counter()
            izlaz.append(orig(qt[:, i:i + KOMAD], kt, vt, *a, **kw))
            torch.cuda.synchronize()
            _unutra[0] += _pauza(time.perf_counter() - t0)
        return torch.cat(izlaz, dim=1)
    wm.optimized_attention = att

if FAKTOR > 0:
    import comfy.text_encoders.t5 as t5
    import comfy.ldm.wan.vae as wvae
    _omotaj(wm.WanAttentionBlock)
    _omotaj(t5.T5Block)                 # tekstualni enkoder (umt5) na grafickoj
    _omotaj(wvae.ResidualBlock)         # VAE na grafickoj (720p na procesoru bi trajao ~40 min)
    _omotaj(wvae.AttentionBlock)
    _paznja_po_komadima()
    logging.info("prigusenje graficke: faktor %.2f (Wan, T5, VAE), paznja po %d tokena" % (FAKTOR, KOMAD))

NODE_CLASS_MAPPINGS = {}
