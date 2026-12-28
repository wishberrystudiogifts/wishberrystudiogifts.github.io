"""The waiter's hand as a layer, third way (28 Dec 2026, Nikola: "opet se vide neki providni pixeli oko koverte i oko ruke").
From the Wan film come only the arm (glove, cuff, sleeve) and the MOVEMENT of the envelope. The envelope itself is the page's own art (art/closed.webp),
laid into the four corners read from the film: straight, sharp edges and the same paper from the first moment to the last. The arm's outline is a smoothed
distance field drawn at full size; its colours are carried out over the rim (nothing of the film's table can show); shadows are computed, not taken from the film.
Film for the page: colour (h) / solid alpha (h) / shadow (h/2, half width) one under the other.
  python3 hand_layer3.py u|s OUTDIR"""
import cv2, numpy as np, sys, os, subprocess, shutil
KIND, out = sys.argv[1], sys.argv[2]; shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/f')
C = dict(u=dict(d='ruka3', v='snimak-281301.mp4', k=896 / 480, o=(256, 1152), lie=[[375, 1581], [715, 1569], [739, 1741], [363, 1755]], IN=8, OUT=32, room=160, H=960, name='hand.mp4'),
         s=dict(d='ruka3s', v='snimak-281311.mp4', k=1.0, o=(480, 512), lie=[[742, 958], [1014, 948], [1052, 1047], [712, 1059]], IN=9, OUT=33, room=0, H=640, name='hand-wide.mp4'))[KIND]
k, P = C['k'], C['room']; A0 = cv2.imread(C['d'] + '/prvi.png').astype(np.float32); W = A0.shape[1]; SW = round(W / k); SH = round(A0.shape[0] / k); A = cv2.resize(A0, (SW, SH), interpolation=cv2.INTER_AREA); LIE = (np.float32(C['lie']) - np.float32(C['o'])) / k
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); LAB = lambda g: cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
c = cv2.VideoCapture(C['d'] + '/' + C['v']); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f.astype(np.float32))
LA = LAB(A); low = np.arange(SH)[:, None]; IN, OUT = C['IN'], C['OUT']; J = list(range(IN, OUT + 1))
def even(g):
    d = g - A; m = np.ones((SH, SW), np.float32)
    for _ in range(3): den = B(m, 45) + 1e-3; q = np.dstack([B(d[..., i] * m, 45) / den for i in range(3)]); m = cv2.erode((B(np.abs(d - q).max(2), 2) < 7).astype(np.float32), K(9))
    return g - np.clip(q * np.clip((den[..., None] - .04) * 8, 0, 1), -10, 10)
def masks(g):
    e = B(np.abs(g - A).max(2), .8); lab = LAB(g); L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    if KIND == 'u': terra = (a > 14) & (b > 14) & (L > 30) & (e > 20); black = (L < 34) & (np.abs(a) < 9) & (e > 22); glove = (b < 1) & (L > 80) & (e > 11); wax = (L > 150) & (b > 4) & (a < 8) & (e > 14)
    else: terra = (a > 7) & (b > 7) & (L > 16) & (e > 16); black = (np.arange(SW)[None] > 500) & (L < 60) & (np.abs(a) < 7) & (np.abs(b) < 9) & (LA[..., 0] - L > 45) & (low > 420); glove = (((b - LA[..., 2] + 128) < -5) | (L - LA[..., 0] > 9)) & (b < 2) & (L > 95) & (e > 9) & (low > 380); wax = (L > 130) & (b > 6) & (a < 6) & (e > 14) & (low > 180)
    return terra, wax, glove, black, e
def big(m, n):
    q, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); r = np.zeros_like(m, np.uint8)
    for i in range(1, q):
        if st[i, 4] > n: r[lb == i] = 1
    return r
def quad(terra, wax, arm):                          # four straight sides from the outline, away from the hand; corners = where they meet
    t = cv2.morphologyEx((terra & (arm == 0)).astype(np.uint8), cv2.MORPH_OPEN, K(5)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = max(cs, key=cv2.contourArea); h = cv2.convexHull(o); p = cv2.approxPolyDP(h, .012 * cv2.arcLength(h, True), True)[:, 0].astype(np.float32)
    n = len(p); sides = sorted(range(n), key=lambda i: -np.hypot(*(p[(i + 1) % n] - p[i])))[:4]; sides.sort(); near = cv2.dilate(arm, K(9)); pts = o[:, 0].astype(np.float32); ln = []
    for i in sides:
        a, b = p[i], p[(i + 1) % n]; u = (b - a) / np.hypot(*(b - a)); L = np.hypot(*(b - a)); s = (pts - a) @ u; d = np.abs((pts - a) @ np.array([-u[1], u[0]])); ok = (s > .08 * L) & (s < .92 * L) & (d < 4) & (near[pts[:, 1].astype(int), pts[:, 0].astype(int)] == 0); q = pts[ok] if ok.sum() > 12 else np.array([a, b]); vx, vy, x, y = cv2.fitLine(q.astype(np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel(); ln.append((np.array([x, y]), np.array([vx, vy])))
    cr = []
    for i in range(4): (p0, d0), (p1, d1) = ln[i - 1], ln[i]; t_ = np.linalg.solve(np.array([d0, -d1]).T, p1 - p0); cr.append(p0 + d0 * t_[0])
    cr = np.array(cr); m = cr.mean(0); an = np.arctan2(cr[:, 1] - m[1], cr[:, 0] - m[0]); cr = cr[np.argsort(an)]; return np.roll(cr, -int(np.argmin(cr.sum(1) if KIND == 'u' else cr[:, 0] * .6 + cr[:, 1])), 0)      # top left, top right, bottom right, bottom left
def grown(m, n=9): return cv2.morphologyEx(m, cv2.MORPH_CLOSE, K(n))
Q, ARM, COL, TONE = {}, {}, {}, {}; BAD = [20, 23, 24, 25, 26, 27]        # wide film: here the glove hides the right side and its corners cannot be read
for i in J:
    g = even(F[i]); terra, wax, glove, black, e = masks(g); arm = cv2.morphologyEx((glove | black).astype(np.uint8), cv2.MORPH_OPEN, K(5)); arm = big(grown(arm, 11), 1500 * (1 if KIND == 's' else .6))
    if KIND == 'u': arm[wax & (cv2.dilate(terra.astype(np.uint8), K(25)) > 0) & (arm > 0) & (LAB(g)[..., 2] - 128 > 5)] = 0
    m = np.full((SH, SW), cv2.GC_BGD, np.uint8); m[cv2.dilate(arm, K(9)) > 0] = cv2.GC_PR_BGD; m[arm > 0] = cv2.GC_PR_FGD; m[cv2.erode(arm, K(9)) > 0] = cv2.GC_FGD; m[terra & (cv2.erode(arm, K(5)) == 0)] = cv2.GC_BGD; m[(e < 5) & (arm == 0)] = cv2.GC_BGD
    u, v = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(np.clip(g, 0, 255).astype(np.uint8), m, None, u, v, 3, cv2.GC_INIT_WITH_MASK); s = ((m == 1) | (m == 3)).astype(np.uint8); s = cv2.morphologyEx(grown(s, 9), cv2.MORPH_OPEN, K(9)); s = big(s, 900); cs, _ = cv2.findContours(s, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); s[:] = 0; cv2.drawContours(s, cs, -1, 1, -1)
    ARM[i], COL[i] = s, g; Q[i] = quad(terra, wax, s); ins = np.zeros((SH, SW), np.uint8); cv2.fillConvexPoly(ins, np.round(Q[i]).astype(np.int32), 1); ins = cv2.erode(ins, K(9)) * (cv2.dilate(s, K(25)) == 0) * terra; TONE[i] = np.median(g[ins > 0], 0) if (ins > 0).sum() > 300 else None
print('corners', {i: Q[i].round().astype(int).tolist() for i in J[::6]}, '\nlie', LIE.round().astype(int).tolist())
q = np.array([Q[i] for i in J]); base = np.median(np.abs(q - LIE).max((1, 2))[-3:]); near_ = [n for n, i in enumerate(J) if np.abs(q[n] - LIE).max() < 9]; land = near_[0] if near_ else len(J) - 6; print('lies from film picture', J[land])
# corners that jump away from their neighbours are a misreading: replaced, then all are smoothed in time
if KIND == 's':
    q[[n for n in range(len(J)) if J[n] >= 28]] = LIE
    ok = [n for n in range(len(J)) if J[n] not in BAD]; q = np.stack([np.stack([np.interp(range(len(J)), ok, q[ok, a, b]) for b in (0, 1)], 1) for a in range(4)], 1)
for n in range(1, len(J) - 1):
    md = np.median(q[max(0, n - 2):n + 3], 0); bad = np.abs(q[n] - md).max(1) > 14; q[n][bad] = md[bad]
gk = np.array([.06, .24, .40, .24, .06]); q = np.stack([np.stack([np.convolve(np.pad(q[:, a, b], 2, 'edge'), gk, 'valid') for b in (0, 1)], 1) for a in range(4)], 1)
for n in range(len(J)): w = np.clip((n - land + 5) / 5, 0, 1); w = w * w * (3 - 2 * w); q[n] = q[n] * (1 - w) + LIE * w
ENV = cv2.imread('art/closed.webp', -1).astype(np.float32); EA = ENV[..., 3:] / 255; EC = ENV[..., :3]; med = np.median(EC[600:900, 200:1200].reshape(-1, 3), 0); LIT = np.array([.80, .755, .80])            # how the page shows it lying there (brightness .84, saturation .84)
last = [TONE[i] for i in J if TONE[i] is not None][-1]; tone = np.array([np.clip((TONE[i] if TONE[i] is not None else last) / med, .30, 1.) for i in J]); tone = np.stack([np.convolve(np.pad(tone[:, b], 3, 'edge'), np.ones(7) / 7, 'valid') for b in range(3)], 1)
gray = np.array([.114, .587, .299]); page = lambda x: (x * .84 + (x * .84 @ gray)[..., None] * .16) * .84
fin = page(med[None])[0] / med; EC = page(EC); tone = np.repeat(((tone * med) @ gray / ((fin * med) @ gray))[:, None], 3, 1); fin = np.ones(3)
for n in range(len(J)): w = np.clip((n - land + 6) / 6, 0, 1); w = w * w * (3 - 2 * w); tone[n] = np.clip(tone[n], .66, 1.) * (1 - w) + fin * w
def bleed(g, m):
    c_ = cv2.erode(m, K(5)).astype(np.float32); o = g.copy(); done = c_ > 0
    for s in (2.5, 6, 14, 40):
        w = B(c_, s); f_ = B(g * c_[..., None], s) / np.maximum(w, 1e-5)[..., None]; t = ~done & (w > .004); o[t] = f_[t]; done |= t
    o[~done] = np.median(g[c_ > 0], 0) if (c_ > 0).any() else 0; return o
def cloth(g, m):
    s = ((g.max(2) < 74) & (g.max(2) - g.min(2) < 18) & (m > 0)).astype(np.float32); s = cv2.morphologyEx(s, cv2.MORPH_OPEN, K(5)); s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, K(9)); b = B(s, 9); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) / 8; l = np.clip((.55 * gx + .83 * gy) * 26, 0, 1); s = B(s, .8)[..., None]
    return g * (1 - s) + (np.array([21, 18, 17]) + l[..., None] * np.array([34, 27, 25]) + .25 * np.clip(g, 0, 60)) * s
R = 420 if KIND == 'u' else 0; D_ = 420 if KIND == 's' else 0                                        # room beside / below, for the part of the arm that is out of the picture
up = lambda x, m='constant': np.pad(x, ((P, D_), (0, R)) + ((0, 0),) * (x.ndim - 2), m)
def sdf(m): return cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 5)
if KIND == 'u':
    ln = {}
    for i in J:
        X = [(y, r[0]) for y in range(1, 42) for r in [np.nonzero((ARM[i][y] > 0) & (COL[i][y].max(1) < 60))[0]] if len(r) > 6 and r[-1] > SW - 60]
        if len(X) > 14: X = np.array(X, float); ln[i] = np.polyfit(X[:, 0], X[:, 1], 1)
    ix = sorted(i for i in ln if ln[i][0] < -.45); sm = lambda v: np.convolve(np.pad(v, 4, 'edge'), np.hanning(11)[1:-1] / np.hanning(11)[1:-1].sum(), 'valid'); a0, a1 = sm(np.array([ln[i][0] for i in ix])), sm(np.array([ln[i][1] for i in ix]))
def whole(i):
    g, m = COL[i], ARM[i].copy()
    if KIND == 'u':
        g, m = up(g, 'edge'), up(m); sl, x0 = np.interp(i, ix, a0), np.interp(i, ix, a1); r = np.nonzero((ARM[i][:, SW - 4] > 0) & (COL[i][:, SW - 4].max(1) < 60))[0]; lo = P + (r.max() if len(r) else 60); W2 = SW + R; o = m.copy()
        cv2.fillPoly(m, [np.round(np.array([(x0 + 3 * sl, P + 3), (x0 - P * sl, 0), (W2, 0), (W2, lo - 420 / 1.5), (SW - 3, lo), (SW - 3, P + 3)])).astype(np.int32)], 1); g[(m > 0) & (o == 0)] = (8, 7, 7)
        g[:, SW:][m[:, SW:] > 0] = (8, 7, 7)
    else: m[-3:] = m[-4]; g, m = up(g, 'edge'), up(m, 'edge')
    return bleed(cloth(g, m), m), sdf(m)
N = (round((SW + R) * k), round((SH + P + D_) * k)); OUTH = C['H']; T0 = np.array([0, P]) 
def usm(x): return cv2.addWeighted(x, 1.28, B(x, 1.5 * k ** .5), -.28, 0)
def big_(g, d): return np.clip(usm(cv2.resize(g.astype(np.float32), N, interpolation=cv2.INTER_CUBIC)), 0, 255), cv2.resize(B(d.astype(np.float32), 2.4), N, interpolation=cv2.INTER_CUBIC) * k
def envelope(cr, tn, M=None):                       # our envelope in these four corners (film pixels), full size
    q_ = ((cr + T0) * k).astype(np.float32)
    if M is not None: q_ = cv2.transform(q_[None], M)[0].astype(np.float32)
    H_ = lambda dy: cv2.getPerspectiveTransform(np.float32([[0, 0], [1400, 0], [1400, 1000], [0, 1000]]), q_ + np.float32([0, dy])); f_ = dict(flags=cv2.INTER_AREA); s_ = np.hypot(*(q_[1] - q_[0])) / 1400
    src = B(EC * EA, max(.4 / s_ * .55, .1)) if s_ < .7 else EC * EA; sa = B(np.repeat(EA, 3, 2), max(.4 / s_ * .55, .1))[..., :1] if s_ < .7 else EA
    sa = sa if sa.ndim == 3 else sa[..., None]; col = cv2.warpPerspective(src * tn, H_(0), N, **f_); al = cv2.warpPerspective(sa[..., 0], H_(0), N, **f_); und = cv2.warpPerspective(sa[..., 0], H_(2.0 * k ** .5), N, **f_); ed = np.maximum(und - al, 0); return col + ed[..., None] * (page(np.array([[29, 50, 106.]]))[0] * tn), np.clip(al + ed, 0, 1), q_
def shadow(al_e, al_a, h):                          # h: 1 = high above the table, 0 = lying
    lo = lambda x: cv2.resize(x, (N[0] // 4, N[1] // 4), interpolation=cv2.INTER_AREA); sh = lambda x, dx, dy: cv2.warpAffine(x, np.float32([[1, 0, dx], [0, 1, dy]]), (x.shape[1], x.shape[0])); z = k ** .5 / 4 * 1.2
    e_, a_ = lo(al_e), lo(al_a); s1 = B(sh(e_, 0, (7 + 46 * h) * z), (8 + 26 * h) * z) * (.50 - .30 * h); s2 = B(sh(e_, 0, 3 * z), 3.2 * z) * .42 * max(0, 1 - 4 * h); s3 = B(sh(a_, -8 * z, (30 + 30 * h) * z), (22 + 16 * h) * z) * (.20 - .08 * h); return 1 - (1 - s1) * (1 - s2) * (1 - s3)
frames = []
def put(ec, ea, ac, aa, sh): 
    al = aa + ea * (1 - aa); col = (ac * aa[..., None] + ec * (1 - aa)[..., None]); frames.append((np.clip(col[:OUTH, :W] + .5, 0, 255).astype(np.uint8), al[:OUTH, :W].astype(np.float16), sh[:OUTH // 4 + 1, :W // 4].astype(np.float32)))
height = lambda n: float(np.clip(1 - (n / max(land, 1)), 0, 1)) ** 1.3
aof = lambda d: np.clip(d * .9 - .35, 0, 1)          # about one pixel of soft rim, a little inside the outline
sha = {}
def shade(i):                                       # the fingers' shade on the envelope, from the film: only next to the hand, smooth
    g, a = COL[i], ARM[i]; ins = np.zeros((SH, SW), np.uint8); cv2.fillConvexPoly(ins, np.round(Q[i]).astype(np.int32), 1); v = (ins > 0) & (cv2.dilate(a, K(3)) == 0) & ((LAB(g)[..., 1] > 133) | (g.max(2) < 70)); L = g.max(2); md = np.median(L[v]) if v.sum() > 200 else 1; w = v.astype(np.float32); r = B(L * w, 3) / np.maximum(B(w, 3), .02) / md; r[B(w, 3) < .03] = .72; nr = B(cv2.dilate(a, K(21)).astype(np.float32), 5); return np.clip(1 - (1 - np.clip(r, .42, 1)) * nr, .42, 1)
# in: the first film picture's arm and envelope, moved in from outside
ga, da = whole(IN); GA, DA = big_(ga, da); SHD = cv2.resize(up(shade(IN), 'edge').astype(np.float32), N, interpolation=cv2.INTER_LINEAR)
qk = 1 - np.linspace(0, 1, 27)[:-1]
if KIND == 'u': key = np.array([2.0, 3, 4, 5, 6, 7, 8]); pt = np.stack([np.array([470, 330, 212, 125, 84, 36, 0.]), np.array([-250, -168, -108, -72, -54, -25, 0.]), np.array([-9, -8, -7, -6, -4.5, -2, 0.])], 1); tt = np.linspace(2, 8, 241); hn = np.hanning(61) / np.hanning(61).sum(); ps = np.stack([(lambda vv: vv + (0 - vv[-1]) * np.linspace(0, 1, 241) ** 3)(np.convolve(np.pad(np.interp(tt, key, pt[:, j]), 30, 'edge'), hn, 'valid')) for j in range(3)], 1); pos = lambda x: np.array([np.interp(2 + 6 * (1 - x ** 1.55), tt, ps[:, j]) for j in range(3)])
else: pos = lambda x: np.array([26 * x ** 2, 560 * x ** 2.0, 0.])
for n, x in enumerate(qk):
    x2 = qk[n + 1] if n + 1 < len(qk) else 0.; acc = None
    for t in np.linspace(-.15, .15, 7):
        p_ = pos(np.clip(x + (x - x2) * t, 0, 1)); M = cv2.getRotationMatrix2D((230 * k, (P + 120) * k), p_[2], 1); M[:, 2] += p_[:2] * k; w = lambda im, bm=cv2.BORDER_CONSTANT, bv=0: cv2.warpAffine(im, M, N, flags=cv2.INTER_LINEAR, borderMode=bm, borderValue=bv)
        ec, ea, _ = envelope(q[0], tone[0], M); s_ = w(SHD, cv2.BORDER_REPLICATE)[..., None]; r = [ec * s_, ea, w(GA, cv2.BORDER_REPLICATE), aof(w(DA, cv2.BORDER_CONSTANT, -99))]; r[2] = r[2] * r[3][..., None]; acc = r if acc is None else [a + b for a, b in zip(acc, r)]
    ec, ea, ac, aa = [a / 7 for a in acc]; put(ec, ea, ac / np.maximum(aa, 1e-3)[..., None], aa, shadow(ea, aa, 1.) * (1 - x) ** .5)
# the film's own movement, twice as many pictures: the envelope by its corners, the arm by optical flow over plain grey
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); prev = None; yy, xx = np.mgrid[0:SH + P + D_, 0:SW + R].astype(np.float32)
for n, i in enumerate(J):
    g, d = whole(i); s_ = up(shade(i), 'edge').astype(np.float32); todo = []
    if prev is not None:
        fl = dis.calc(*[np.clip(cv2.cvtColor(np.where((d_ > 0)[..., None], g_, 150).astype(np.float32), cv2.COLOR_BGR2GRAY), 0, 255).astype(np.uint8) for g_, d_ in (prev[:2], (g, d))], None); w = lambda z, h: cv2.remap(z.astype(np.float32), xx - h * fl[..., 0], yy - h * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); todo.append((n - .5, (w(prev[0], .5) + w(g, -.5)) / 2, (w(prev[1], .5) + w(d, -.5)) / 2, (prev[2] + s_) / 2))
    todo.append((float(n), g, d, s_)); prev = (g, d, s_)
    for t, g_, d_, z in todo:
        a, b = int(np.floor(t)), int(np.ceil(t)); cr = (q[a] + q[b]) / 2; tn = (tone[a] + tone[b]) / 2; GA, DA = big_(g_, d_); ec, ea, _ = envelope(cr, tn); aa = aof(DA); fs = float(np.clip((len(J) - 1 - t) / 6, 0, 1)); put(ec * (1 - (1 - cv2.resize(z, N, interpolation=cv2.INTER_LINEAR)) * min(1, fs * 1.6))[..., None], ea, GA, aa, shadow(ea, aa, height(t)))
# out: the same arm moved off; the envelope lies
d0 = np.r_[0, np.cumsum(np.linspace(9, 34, 19) if KIND == 'u' else np.linspace(6, 30, 18))]; di = np.array([1, -.36]) if KIND == 'u' else np.array([.25, 1]); ec, ea, _ = envelope(LIE, tone[-1])
for n in range(1, len(d0)):
    acc = None
    for t in np.linspace(-.15, .15, 7): M = np.float32([[1, 0, 0], [0, 1, 0]]); M[:, 2] = di * (d0[n] + (d0[n] - d0[n - 1]) * t) * k; a = aof(cv2.warpAffine(DA, M, N, borderMode=cv2.BORDER_CONSTANT, borderValue=-99)); r = [cv2.warpAffine(GA, M, N, borderMode=cv2.BORDER_REPLICATE) * a[..., None], a]; acc = r if acc is None else [x_ + y_ for x_, y_ in zip(acc, r)]
    aa = acc[1] / 7; put(ec, ea, acc[0] / 7 / np.maximum(aa, 1e-3)[..., None], aa, shadow(ea, aa, 0.))
for _ in range(5): put(ec, ea, ec * 0, ea * 0, shadow(ea, ea * 0, 0.))
# colours go on past the solid outline in the film too (halved colour resolution of video cannot darken an edge)
for n, (col, al, s) in enumerate(frames):
    col, al = col.astype(np.float32), al.astype(np.float32)
    solid = (al > .97).astype(np.float32); o = np.where(solid[..., None] > 0, col, 0); done = solid > 0; sm_ = (W // 2, OUTH // 2); 
    for s_ in (1.6, 4, 10): w = B(solid, s_); f_ = B(o * solid[..., None], s_) / np.maximum(w, 1e-4)[..., None]; t = ~done & (w > .01); col = np.where(t[..., None], f_, col) if s_ == 1.6 else np.where((t & (al < .5))[..., None], f_, col); done |= t
    col = np.where(done[..., None], col, 40); sh = np.zeros((OUTH // 2, W), np.float32); sh[:, :W // 2] = cv2.resize(s, sm_, interpolation=cv2.INTER_CUBIC) * 255
    cv2.imwrite(f'{out}/f/{n:03d}.png', np.vstack([np.clip(col, 0, 255), np.dstack([al * 255] * 3), np.dstack([sh] * 3)]).astype(np.uint8))
print('film covers scene', C['o'][0], C['o'][1] - round(P * k), W, OUTH, '| pictures', len(frames), '| s', round(len(frames) / 32, 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '32', '-i', out + '/f/%03d.png', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast', '-g', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', out + '/' + C['name']], check=True); print(os.path.getsize(out + '/' + C['name']) // 1024, 'KB')
