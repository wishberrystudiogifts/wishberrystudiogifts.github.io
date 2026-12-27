"""Ruka konobara, drugi put (27. dec 2026, posle Nikolinog 'providna, treperi, katastrofalna greska').
Pravila: (1) sve sto se mice ulazi i izlazi SAMO preko ivica kadra koje su i ivice slike (--open, npr. 'right,bottom'); dodir bilo koje
druge ivice = kadar se ODBIJA (izlaz 2), nista se ne maskira ni utapa; (2) maska je PUNA: obris ruke, rukava i koverte se popunjava,
mek je samo rub (~1 px) i senka; (3) pretapanje u poslednji kadar pocinje tek kad ruka izadje iz kadra; ako ne izadje do kraja = ODBIJA se.
  python3 hand_clip2.py VIDEO.mp4 PRVI.png POSLEDNJI.png OUT_DIR --open right[,bottom]
PRVI/POSLEDNJI su isecci slike u punoj velicini (isti koji su dati modelu); kadrovi videa se dovode na tu velicinu.
"""
import cv2, numpy as np, sys, os, json
vid, pa, pz, out = sys.argv[1:5]; OPEN = set(sys.argv[sys.argv.index('--open') + 1].split(',')) if '--open' in sys.argv else {'right'}
os.makedirs(out, exist_ok=True); A = cv2.imread(pa).astype(np.float32); Z = cv2.imread(pz).astype(np.float32); H, W = A.shape[:2]
cap = cv2.VideoCapture(vid); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32))
N = len(F); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); s = W / 480.0   # s: koliko je kadar uvecan (pragovi u pikselima videa)
envZ = (cv2.GaussianBlur(np.abs(Z - A).max(2), (0, 0), 2) > 14).astype(np.uint8); envZ = cv2.dilate(envZ, K(int(25 * s) | 1))   # gde koverta lezi na kraju (sa senkom)
rep, alphas = [], []
for i, g in enumerate(F, 1):
    d = g - A; k2 = np.ones((H, W), np.float32); corr = np.zeros_like(d)
    for it in range(3):                      # model malo promeni svetlo cele slike: meko polje razlike racunato samo na mirnoj pozadini
        den = cv2.GaussianBlur(k2, (0, 0), 40 * s) + 1e-3; corr = np.stack([cv2.GaussianBlur(d[..., c] * k2, (0, 0), 40 * s) / den for c in range(3)], 2)
        k2 = (cv2.GaussianBlur(np.abs(d - corr).max(2), (0, 0), 2 * s) < 7.0).astype(np.float32); k2 = cv2.erode(k2, K(int(9 * s) | 1))
    g2 = g - corr; e = cv2.GaussianBlur(np.abs(g2 - A).max(2), (0, 0), 1.2 * s)
    core = cv2.morphologyEx((e > 18).astype(np.uint8), cv2.MORPH_OPEN, K(int(3 * s) | 1))
    n, lab, st, _ = cv2.connectedComponentsWithStats(core)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 250 * s * s: core[lab == k] = 0
    solid = cv2.morphologyEx(core, cv2.MORPH_CLOSE, K(int(13 * s) | 1)); cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    solid[:] = 0; cv2.drawContours(solid, cs, -1, 1, -1)                                       # PUN obris: rupe unutra (bela rukavica na svetlom lanu) se zatvaraju
    solid = cv2.dilate(solid, K(int(3 * s) | 1)); a_obj = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 0.9 * s)
    near = cv2.dilate(solid, K(int(45 * s) | 1)); sh = np.clip((e - 3.0) / 9.0, 0, 1) * near * (1 - solid)   # senka: samo uz predmet, meka
    sh = cv2.GaussianBlur(sh, (0, 0), 2.0 * s); a = np.maximum(a_obj, sh)[..., None]
    touch = {'top': solid[:3].any(1).any() and solid[:3].any(0), 'bottom': solid[-3:].any(0) if solid[-3:].any() else False, 'left': solid[:, :3].any(1) if solid[:, :3].any() else False, 'right': solid[:, -3:].any(1) if solid[:, -3:].any() else False}
    r = {'i': i, 'area': round(float(solid.mean()) * 100, 2)}
    for side, v in touch.items():
        if v is not False and np.any(v): ix = np.nonzero(v)[0]; r[side] = [int(ix.min()), int(ix.max())]
    hand = solid.copy(); hand[envZ > 0] = 0; hand = cv2.morphologyEx(hand, cv2.MORPH_OPEN, K(int(5 * s) | 1)); r['hand'] = round(float(hand.mean()) * 100, 3)
    rep.append(r); alphas.append((a, g2))
gone = next((r['i'] for r in rep if r['i'] > N // 2 and all(q['hand'] < 0.02 for q in rep[r['i'] - 1:])), None)   # prvi kadar posle kog ruke vise nema
bad = [(r['i'], side, r[side]) for r in rep for side in ('top', 'bottom', 'left', 'right') if side in r and side not in OPEN]
for i, (a, g2) in enumerate(alphas, 1):
    o = A * (1 - a) + g2 * a
    if gone:
        w = min(1.0, max(0.0, (i - gone + 1) / 4.0)); w = w * w * (3 - 2 * w); o = o * (1 - w) + Z * w
    if i == 1: o = A
    if i == N and gone: o = Z
    cv2.imwrite(os.path.join(out, '%03d.png' % i), np.clip(o + .5, 0, 255).astype(np.uint8)); cv2.imwrite(os.path.join(out, 'a%03d.png' % i), np.clip(a[..., 0] * 255, 0, 255).astype(np.uint8))
json.dump({'frames': N, 'size': [W, H], 'open': sorted(OPEN), 'hand_gone_at': gone, 'forbidden_edge_touches': bad, 'per_frame': rep}, open(os.path.join(out, 'report.json'), 'w'))
print('kadrova', N, '| ruka izasla u kadru', gone, '| dodiri zabranjenih ivica:', len(bad), bad[:6])
if bad or not gone: print('ODBIJENO'); sys.exit(2)
print('PROSLO geometriju')
