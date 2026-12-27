"""Ruka konobara: od 49 Wan kadrova pravi klip koji se na stranici ne vidi kao zalepljena plocica.
Wan sam posvetli celu sliku do +13 nivoa kad ruka udje (kao automatska ekspozicija) i malo omeksa teksturu. Zato:
 1) po kadru se racuna blaga ravan razlike (po boji) na mirnoj pozadini i oduzima;
 2) sve sto se ne mice uzima se iz PRAVE slike stranice (ruka-prvi.png), a iz Wan-a samo ruka, koverta i njihova senka (meka maska);
 3) poslednji kadrovi se pretapaju u ruka-poslednji.png, pa je kraj klipa piksel u piksel pocetak zive stranice.
  python3 hand_clip.py KADROVI_DIR PRVI.png POSLEDNJI.png OUT_DIR
"""
import cv2, numpy as np, sys, os
src, pa, pz, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
A = cv2.imread(pa).astype(np.float32); Z = cv2.imread(pz).astype(np.float32); H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = np.stack([np.ones(H * W, np.float32), xx.ravel() / W, yy.ravel() / H], 1)

def blank_seal(im):
    """Inicijali na pecatu u klipu su iz probe (S L), a svaki par ima svoje: u klipu je pecat BEZ slova, prava slova daje ziva stranica cim klip stane."""
    u = np.clip(im, 0, 255).astype(np.uint8); hsv = cv2.cvtColor(u, cv2.COLOR_BGR2HSV)
    terra = (((hsv[..., 0] < 14) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 105) & (hsv[..., 2] > 80)).astype(np.uint8)
    terra = cv2.morphologyEx(terra, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); cs, hi = cv2.findContours(terra, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); best = None
    if hi is None: return im, None
    for c, h in zip(cs, hi[0]):
        a = cv2.contourArea(c)
        if h[3] < 0 or a < 350 or a > 5000 or len(c) < 5: continue          # rupa u terakoti prave velicine = pecat
        if cv2.contourArea(cs[h[3]]) < 12000: continue
        (cx, cy), (w, hh), ang = cv2.fitEllipse(c)
        if min(w, hh) / max(w, hh) < .5: continue
        if best is None or a > best[0]: best = (a, (cx, cy), (w, hh), ang)
    if best is None: return im, None
    _, ce, ax, ang = best; m = np.zeros(u.shape[:2], np.uint8); cv2.ellipse(m, (ce, (ax[0] * .66, ax[1] * .66), ang), 255, -1)
    ring = np.zeros_like(m); cv2.ellipse(ring, (ce, (ax[0] * .86, ax[1] * .86), ang), 255, -1); ring[m > 0] = 0
    f = cv2.inpaint(u, m, 5, cv2.INPAINT_TELEA).astype(np.float32); soft = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6)[..., None]
    f = cv2.GaussianBlur(f, (0, 0), 1.2) * soft + f * (1 - soft)
    return im * (1 - soft) + f * soft, ce

GAIN = np.array([float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '1.0,1.08,1.004').split(',')], np.float32)   # B,G,R: ziva koverta na stranici je za nijansu narandzastija od slike iz koje je klip pravljen (izmereno na snimku stranice)
def tone_env(im):
    """Koverta i pecat u klipu dobijaju tacno boju zive koverte, da se pri predaji ne vidi promena."""
    u = np.clip(im, 0, 255).astype(np.uint8); hsv = cv2.cvtColor(u, cv2.COLOR_BGR2HSV)
    t = (((hsv[..., 0] < 14) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 105) & (hsv[..., 2] > 80)).astype(np.uint8); t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cs = [c for c in cs if cv2.contourArea(c) > 6000]
    if not cs: return im
    m = np.zeros(u.shape[:2], np.uint8); cv2.drawContours(m, cs, -1, 255, -1); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    return im * (1 - m) + im * GAIN * m
RAMP = np.clip(yy / 100.0, 0, 1); RAMP = (RAMP * RAMP * (3 - 2 * RAMP))[..., None]
Z, zc = blank_seal(Z); Z = tone_env(Z); N = 49; masks = []; seals = []
for i in range(1, N + 1):
    g = cv2.imread(os.path.join(src, 'k_%05d_.png' % i)).astype(np.float32); d = g - A; keep = np.ones(H * W, bool)
    for it in range(4):                                                    # ravan razlike samo na pozadini (bez ruke i koverte)
        co = [np.linalg.lstsq(X[keep], d[..., c].ravel()[keep], rcond=None)[0] for c in range(3)]
        plane = np.stack([(X @ co[c]).reshape(H, W) for c in range(3)], 2); r = np.abs(d - plane).max(2).ravel(); keep = r < max(6.0, np.percentile(r, 60))
    corr = plane; k2 = keep.reshape(H, W).astype(np.float32)
    for it in range(3):                                                    # pa meko polje (posvetljenje nije ravno): prosek razlike samo po pozadini
        den = cv2.GaussianBlur(k2, (0, 0), 45) + 1e-3; corr = np.stack([cv2.GaussianBlur(d[..., c] * k2, (0, 0), 45) / den for c in range(3)], 2)
        k2 = (cv2.GaussianBlur(np.abs(d - corr).max(2), (0, 0), 2.0) < 6.0).astype(np.float32); k2 = cv2.erode(k2, np.ones((9, 9), np.uint8))
    g2 = g - corr
    e = cv2.GaussianBlur(np.abs(g2 - A).max(2), (0, 0), 2.0)
    core = cv2.morphologyEx((e > 20.0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(core)                 # sitne mrlje nisu ruka ni koverta
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 900: core[lab == k] = 0
    near = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91)))   # senka: slaba razlika, ali samo blizu ruke i koverte
    m = ((core > 0) | ((near > 0) & (e > 4.5))).astype(np.uint8); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    M = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5.0)[..., None]; masks.append(float(m.mean()))
    M = M * RAMP                                                           # gornja ivica klipa je usred stola: ruka i koverta tu izranjaju meko, ne kao odsecene
    o = A * (1 - M) + g2 * M
    o, sc = blank_seal(o); seals.append('-' if sc is None else '%d,%d' % sc)
    o = tone_env(o)
    w = min(1.0, max(0.0, (i - 41) / 5.0)); w = w * w * (3 - 2 * w)          # kadrovi 41-46: pretapanje u pravi poslednji kadar
    o = o * (1 - w) + Z * w
    if i == 1: o = A
    cv2.imwrite(os.path.join(out, '%03d.png' % i), np.clip(o + .5, 0, 255).astype(np.uint8))
print('pecat po kadru:', ' '.join(seals), '| cilj', zc)
print('udeo maske po kadru:', ' '.join('%d' % round(100 * v) for v in masks))
