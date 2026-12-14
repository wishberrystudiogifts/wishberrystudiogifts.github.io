import re
p='build_envelope_vi.py'; s=open(p).read()
def rep(a,b,count=1):
    global s
    assert a in s, a[:70]
    s=s.replace(a,b,count)
# paper colour + fibres + gold flecks
rep("os.environ.get('PAPER', '196,98,50')","os.environ.get('PAPER', '236,227,208')")
rep("""    fb = fibres(seed + 31, 1300)
    out = out * (1 - 0.30 * fb[..., None]) + np.array([246, 196, 150], np.float32)[None, None] * 0.30 * fb[..., None]
    return out""","""    fb = fibres(seed + 31, 900)
    out = out * (1 - 0.16 * fb[..., None]) + np.array([206, 190, 160], np.float32)[None, None] * 0.16 * fb[..., None]
    # VIDEO INVITE (14 Dec): handmade ivory cotton with sparse GOLD-LEAF flecks pressed into the sheet
    r = np.random.default_rng(seed + 77); fm = np.zeros(sh, np.float32)
    for _ in range(int(os.environ.get('FLECKS', 120))):
        cx_, cy_ = r.uniform(0, W * S), r.uniform(0, H * S); rad = r.uniform(0.35, 1.25) * S; k_ = r.integers(4, 7)
        an = np.sort(r.uniform(0, 2 * np.pi, k_)); rr_ = rad * r.uniform(0.45, 1.0, k_)
        pts = np.stack([cx_ + np.cos(an) * rr_, cy_ + np.sin(an) * rr_ * r.uniform(0.5, 1.0)], 1)
        cv2.fillPoly(fm, [pts.round().astype(np.int32)], float(r.uniform(0.55, 1.0)), cv2.LINE_AA)
    fm = cv2.GaussianBlur(fm, (0, 0), 0.5)
    shn = np.clip(0.5 + 0.9 * noise(sh, 1.6 * S, seed + 78), 0, 1)[..., None]
    gold = np.array([176, 132, 58], np.float32)[None, None] * (1 - shn) + np.array([250, 222, 150], np.float32)[None, None] * shn
    out = out * (1 - 0.9 * fm[..., None]) + gold * 0.9 * fm[..., None]
    return out""")
# liner
a=s.index("def _liner("); b=s.index("_LIN = _liner()")
s=s[:a]+'''def _liner(w=1500, h=1200, seed=14):
    # VIDEO INVITE: GOLD anemone outlines scattered on MIDNIGHT NAVY (computed): six rounded petals, a full centre with a ring of
    # stamens; small leaf pairs between the flowers; the gold catches the candles unevenly
    K2 = 2; Wp, Hp = w * K2, h * K2
    rng = np.random.default_rng(seed)
    m = np.zeros((Hp, Wp), np.float32)
    def poly(pts, th, v=1.0, closed=False): cv2.polylines(m, [np.asarray(pts, np.float32).round().astype(np.int32)], closed, v, int(th), cv2.LINE_AA)
    step = 250 * K2; row = 0; y = -40.0 * K2
    while y < Hp + 80 * K2:
        x = (-60.0 if row % 2 == 0 else 65.0) * K2
        while x < Wp + 80 * K2:
            cx = x + rng.uniform(-28, 28) * K2; cy = y + rng.uniform(-24, 24) * K2; R = rng.uniform(78, 104) * K2; ph = rng.uniform(0, 6.28)
            t = np.linspace(0, 2 * np.pi, 400)
            rho = R * (0.63 + 0.37 * np.abs(np.cos(3 * (t - ph))) ** 0.55)
            poly(np.stack([cx + np.cos(t) * rho, cy + np.sin(t) * rho], 1), 3 * K2 // 2 + 1, 1.0, True)
            for k_ in range(6):
                a_ = ph + np.pi / 6 + k_ * np.pi / 3
                poly([[cx + np.cos(a_) * R * 0.30, cy + np.sin(a_) * R * 0.30], [cx + np.cos(a_) * R * 0.63, cy + np.sin(a_) * R * 0.63]], 2 * K2 // 2 + 1, 0.9)
                a2 = ph + k_ * np.pi / 3
                poly([[cx + np.cos(a2) * R * 0.42, cy + np.sin(a2) * R * 0.42], [cx + np.cos(a2) * R * 0.74, cy + np.sin(a2) * R * 0.74]], K2, 0.55)
            cv2.circle(m, (int(cx), int(cy)), int(R * 0.15), 1.0, -1, cv2.LINE_AA)
            for k_ in range(16):
                a_ = ph + k_ * 2 * np.pi / 16
                cv2.circle(m, (int(cx + np.cos(a_) * R * 0.24), int(cy + np.sin(a_) * R * 0.24)), max(2, int(R * 0.022)), 1.0, -1, cv2.LINE_AA)
            # a leaf pair between this flower and the next
            lx, ly = cx + step * 0.5 + rng.uniform(-14, 14) * K2, cy + step * 0.22 + rng.uniform(-14, 14) * K2; la = rng.uniform(0, 3.14); Ll = rng.uniform(46, 62) * K2
            for sgn in (-1, 1):
                tt = np.linspace(0, 1, 40); ax = lx + np.cos(la) * Ll * (tt - 0.5) * 2 * 0.5; ay = ly + np.sin(la) * Ll * (tt - 0.5) * 2 * 0.5
                bulge = np.sin(tt * np.pi) * Ll * 0.20 * sgn
                poly(np.stack([ax - np.sin(la) * bulge, ay + np.cos(la) * bulge], 1), K2 + 1, 0.85)
            poly([[lx - np.cos(la) * Ll * 0.5, ly - np.sin(la) * Ll * 0.5], [lx + np.cos(la) * Ll * 0.5, ly + np.sin(la) * Ll * 0.5]], K2, 0.5)
            x += step
        y += step * 0.80; row += 1
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 0.8), (w, h), interpolation=cv2.INTER_AREA); m = np.clip(m * 1.15, 0, 1)
    ground = np.array([19, 29, 64], np.float32)[None, None] * (1 + 0.05 * noise((h, w), 1.0, seed + 1) + 0.06 * noise((h, w), 40, seed + 2))[..., None]
    sheen = np.clip(0.5 + 0.55 * noise((h, w), 60, seed + 5), 0, 1)[..., None]
    gold = (np.array([150, 108, 46], np.float32)[None, None] * (1 - sheen) + np.array([244, 208, 132], np.float32)[None, None] * sheen) * (1 + 0.05 * noise((h, w), 0.8, seed + 3))[..., None]
    return ground * (1 - m[..., None]) + gold * m[..., None]
'''+s[b:]
# signature: none on this product (a template the buyer sends as their own)
rep("pk = pk * (1 - 0.80 * sg[..., None]) + sgold * 0.80 * sg[..., None]","if os.environ.get('SIGN'): pk = pk * (1 - 0.80 * sg[..., None]) + sgold * 0.80 * sg[..., None]")
# wax: gold
rep("WAX = np.array([22, 82, 90], np.float32)","WAX = np.array([196, 146, 52], np.float32)")
rep("AMBER = np.array([5, 30, 36], np.float32)","AMBER = np.array([88, 54, 12], np.float32)")
# motif
a=s.index("NUM = text_mask(AGE"); b=s.index("D *= (dc < RF + 0.6)")
s=s[:a]+'''# VIDEO INVITE: a pressed ANEMONE (six rounded petals, a domed centre with a ring of stamens) inside one fine ring
PHI = 0.30; RFL = RF * 0.80
rho = RFL * (0.63 + 0.37 * np.abs(np.cos(3 * (ang - PHI))) ** 0.55)
D = aa(dc - rho) * 0.42                                              # the petals stand a little proud of the field
D = np.maximum(D, aa(np.abs(dc - rho) - 0.34))                      # their outline
ux, uy = xx - SC[0], yy - SC[1]
for k_ in range(6):
    a_ = PHI + np.pi / 6 + k_ * np.pi / 3; al_ = ux * np.cos(a_) + uy * np.sin(a_); pe_ = np.abs(ux * np.sin(a_) - uy * np.cos(a_))
    D = np.maximum(D, aa(pe_ - 0.26) * (al_ > RFL * 0.30) * (al_ < RFL * 0.64))                    # between the petals
    a2 = PHI + k_ * np.pi / 3; al2 = ux * np.cos(a2) + uy * np.sin(a2); pe2 = np.abs(ux * np.sin(a2) - uy * np.cos(a2))
    D = np.maximum(D, aa(pe2 - 0.14) * (al2 > RFL * 0.44) * (al2 < RFL * 0.80) * 0.7)              # a vein down each petal
D = np.maximum(D, aa(dc - RFL * 0.17))                                                           # the centre
for k_ in range(14):
    a_ = PHI + k_ * 2 * np.pi / 14
    D = np.maximum(D, aa(np.hypot(ux - np.cos(a_) * RFL * 0.27, uy - np.sin(a_) * RFL * 0.27) - 0.52))
D = np.maximum(D, aa(np.abs(dc - (RF - 1.5)) - 0.30) * 0.85)
NUM = D
'''+s[b:]
rep("cob = np.array([206, 128, 78], np.float32)","cob = np.array([255, 224, 146], np.float32)")
rep("cs = cs * (1 - 0.90 * G[..., None]) + cob * 0.90 * G[..., None]","cs = cs * (1 - 0.50 * G[..., None]) + cob * 0.50 * G[..., None]")
rep("np.array([4, 18, 20], np.float32), np.clip(sh, 0, 0.86)","np.array([3, 6, 16], np.float32), np.clip(sh, 0, 0.86)")
open(p,'w').write(s)
