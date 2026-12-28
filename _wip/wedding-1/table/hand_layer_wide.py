"""The waiter's hand as a layer for the WIDE picture (28 Dec 2026): the arm comes from the picture's own lower edge. Same rules as hand_layer.py (solid, only the rim soft, shadow separate).
   python3 hand_layer_wide.py ruka3s/snimak-281311.mp4 ruka3s/prvi.png ruka3s/poslednji.png OUTDIR"""
import cv2, numpy as np, sys, os, subprocess, shutil
vid, pa, pz, out = sys.argv[1:5]; shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/f')
A, Z = cv2.imread(pa).astype(np.float32), cv2.imread(pz).astype(np.float32); SH, SW = A.shape[:2]
c = cv2.VideoCapture(vid); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f.astype(np.float32))
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def even(g):                                       # the model changes the light of the whole picture a little: measured on the still parts, taken out
    d = g - A; k = np.ones((SH, SW), np.float32)
    for _ in range(3): den = B(k, 45) + 1e-3; q = np.dstack([B(d[..., i] * k, 45) / den for i in range(3)]); k = cv2.erode((B(np.abs(d - q).max(2), 2) < 7).astype(np.float32), K(9))
    return g - np.clip(q * np.clip((den[..., None] - .04) * 8, 0, 1), -10, 10)          # never where nothing still is left to measure on
def cut(g):                                        # -> alpha of the solid things
    e = B(np.abs(g - A).max(2), .8); lab = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    low = np.arange(SH)[:, None]                       # here the envelope is held against the light: dark brown, darker than on the phone's film
    terra = (a > 7) & (b > 7) & (L > 16) & (e > 16); LA = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); black = (L < 60) & (np.abs(a) < 7) & (np.abs(b) < 9) & (LA[..., 0] - L > 45) & (low > 420); glove = (((b - LA[..., 2] + 128) < -5) | (L - LA[..., 0] > 9)) & (b < 2) & (L > 95) & (e > 9) & (low > 380); wax = (L > 130) & (b > 6) & (a < 6) & (e > 14) & (low > 180)
    sure = (terra | black | glove).astype(np.uint8); sure = cv2.morphologyEx(cv2.morphologyEx(sure, cv2.MORPH_OPEN, K(5)), cv2.MORPH_CLOSE, K(13))
    n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(sure, cv2.MORPH_CLOSE, K(7)))
    keep = np.zeros((SH, SW), np.uint8)
    for i in range(1, n):
        if st[i, 4] > 1500: keep[lb == i] = 1
    near = cv2.dilate(keep, K(9)); m = np.full((SH, SW), cv2.GC_BGD, np.uint8); m[near > 0] = cv2.GC_PR_BGD; m[(keep > 0)] = cv2.GC_PR_FGD; m[cv2.erode(keep, K(7)) > 0] = cv2.GC_FGD; m[(e < 5) & (keep == 0)] = cv2.GC_BGD
    if keep.sum() < 900: return np.zeros((SH, SW), np.float32)
    u, v = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(np.clip(g, 0, 255).astype(np.uint8), m, None, u, v, 3, cv2.GC_INIT_WITH_MASK); s = ((m == 1) | (m == 3)).astype(np.uint8)
    s = cv2.morphologyEx(cv2.morphologyEx(s, cv2.MORPH_CLOSE, K(7)), cv2.MORPH_OPEN, K(5)); cs, _ = cv2.findContours(s, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); s[:] = 0
    for q in cs:
        if cv2.contourArea(q) > 1500: cv2.drawContours(s, [q], -1, 1, -1)
    t = cv2.morphologyEx(((terra | wax) & (s > 0)).astype(np.uint8), cv2.MORPH_OPEN, K(5)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cs and cv2.contourArea(max(cs, key=cv2.contourArea)) > 14000:              # the envelope has straight edges, never the nibbled outline of a cut-out
        h = cv2.convexHull(max(cs, key=cv2.contourArea)); q = cv2.approxPolyDP(h, 1.6, True)
        if cv2.contourArea(h) > 9000:
            e4 = np.zeros((SH, SW), np.uint8); cv2.fillPoly(e4, [q], 1); ys, xs_ = np.nonzero(e4); ax, bx, ay, by = xs_.min(), xs_.max(), ys.min(), ys.max(); w_, h_ = bx - ax, by - ay      # the two lower corners: where the straight sides meet
            cx = np.arange(int(ax + .2 * w_), int(ax + .8 * w_)); cy = np.arange(int(ay + .40 * h_), int(ay + .80 * h_)); bo = np.polyfit(cx, [np.nonzero(e4[:, x])[0].max() for x in cx], 1); le = np.polyfit(cy, [np.nonzero(e4[y])[0].min() for y in cy], 1); ri = np.polyfit(cy, [np.nonzero(e4[y])[0].max() for y in cy], 1)
            co = lambda l: (lambda y: (l[0] * y + l[1], y))((bo[0] * l[1] + bo[1]) / (1 - bo[0] * l[0])); ym = ay + .5 * h_; cv2.fillPoly(e4, [np.round(np.array([(le[0] * ym + le[1], ym), co(le), co(ri), (ri[0] * ym + ri[1], ym)])).astype(np.int32)], 1); rim_ = cv2.dilate(e4, K(17)); arm = cv2.morphologyEx(((glove | black) & (s > 0)).astype(np.uint8), cv2.MORPH_OPEN, K(7)); s = np.where((rim_ > 0) & (cv2.dilate(arm, K(3)) == 0), e4, s | e4).astype(np.uint8)
    return s.astype(np.float32)
def cloth(g, m):                                   # the sleeve is black cloth, not a hole: a little sky on its upper side and a weave
    k = ((g.max(2) < 70) & (g.max(2) - g.min(2) < 16) & (m > 0)).astype(np.float32); k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, K(9)); b = B(k, 9); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) / 8
    l = np.clip((.55 * gx + .83 * gy) * 26, 0, 1); w = np.random.default_rng(2).standard_normal(k.shape).astype(np.float32); return np.where(k[..., None] > 0, np.maximum(g, 0) * .6 + (np.array([17, 14, 13]) + l[..., None] * np.array([34, 27, 25])) + (w * 1.6)[..., None], g)

def bleed(g, m):
    c = cv2.erode((m > .5).astype(np.uint8), K(5)).astype(np.float32); o = g.copy(); done = c > 0
    for q in (2.2, 5, 12):
        w = B(c, q); f = B(g * c[..., None], q) / np.maximum(w, 1e-4)[..., None]; t = ~done & (w > .02); o[t] = f[t]; done |= t
    return o

def soft(m): return np.clip((B(m, 1.3) - .32) / .5, 0, 1)
IN, OUTF = 9, 33                                   # film pictures used as they are; before and after them the same cut-out is moved over the lower edge
G = {i: even(F[i]) for i in list(range(IN, OUTF + 1)) + [len(F) - 1]}; M = {i: cut(g) for i, g in G.items()}
def whole(i): return bleed(cloth(G[i], M[i]), M[i]), M[i]
def shadow(i):
    m = M[i]; r = B(G[i].mean(2) * (1 - m), 6) / np.maximum(B(A.mean(2) * (1 - m), 6), 1); near = B(cv2.dilate(m, K(61)), 12); s = np.clip(1 - r - .025, 0, .6) * near; s[B(1 - m, 6) < .06] = 0; return np.maximum(s, B(m, 9) * .2 * (1 - m))
PAD = 420; dn = lambda x: np.pad(x, ((0, PAD), (0, 0)) + ((0, 0),) * (x.ndim - 2), 'edge')
rgb, alp, sha = [], [], []
def add(g, m, s): rgb.append(g[:SH]); alp.append(m[:SH]); sha.append(s[:SH])
def moved(g, m, s, dx, dy, bx, by):
    R = a = h = 0; n = (SW, g.shape[0])
    for t in np.linspace(-.17, .17, 9): T = np.float32([[1, 0, dx + bx * t], [0, 1, dy + by * t]]); w = cv2.warpAffine(m, T, n); R = R + cv2.warpAffine(g, T, n, borderMode=cv2.BORDER_REPLICATE) * w[..., None]; a = a + w; h = h + cv2.warpAffine(s, T, n)
    return R / np.maximum(a, 1e-3)[..., None], a / 9, h / 9
g0, m0 = whole(IN); g0, m0, s0 = dn(g0), dn(soft(m0)), dn(shadow(IN)); q = 1 - np.linspace(0, 1, 25)[:-1]; oy = 560 * q ** 2.0; ox = 26 * q ** 2.0
for i in range(24): add(*moved(g0, m0, s0 * .4, ox[i], oy[i], -(ox[i] - (ox[i + 1] if i < 23 else 0)), -(oy[i] - (oy[i + 1] if i < 23 else 0))))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); prev = None
for i in range(IN, OUTF + 1):
    g, m = whole(i); s = shadow(i)
    if prev is not None:
        a, b = [np.clip(p[0] * p[1][..., None] + A * (1 - p[1][..., None]), 0, 255).astype(np.uint8) for p in (prev, (g, m))]; fl = dis.calc(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None); w = lambda q_, k: cv2.remap(q_, xx - k * fl[..., 0], yy - k * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m2 = (w(prev[1], .5) + w(m, -.5)) / 2; add((w(prev[0], .5) + w(g, -.5)) / 2, soft((m2 > .5).astype(np.float32)), (prev[2] + s) / 2)
    add(g, soft(m), s); prev = (g, m, s)
mid = len(rgb) - 1
# out: the glove (what is not envelope in the last used picture) down over the lower edge; the envelope is the page's own from here
lm = soft(cut(G[len(F) - 1])); gE, mE = whole(OUTF); lab = cv2.cvtColor(np.clip(G[OUTF], 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); env = (lab[..., 1] - 128 > 12) & (lab[..., 2] - 128 > 12)
hm = ((mE > 0) & ~env).astype(np.uint8); hm = cv2.morphologyEx(hm, cv2.MORPH_OPEN, K(9)); n, lb, st, ce = cv2.connectedComponentsWithStats(hm); hi = max(range(1, n), key=lambda i: st[i, 4] * (ce[i][0] > 480)); hm = cv2.morphologyEx((lb == hi).astype(np.uint8), cv2.MORPH_CLOSE, K(9)).astype(np.float32); print('hand', st[hi], ce[hi].round())
hg = bleed(gE, hm); hs = soft(hm); d = np.r_[0, np.cumsum(np.linspace(6, 30, 18))]
for j in range(1, len(d)): add(*moved(dn(hg), dn(hs), dn(hs * 0), .25 * d[j], d[j], .25 * (d[j] - d[j - 1]), d[j] - d[j - 1]))
for _ in range(5): add(hg, hs * 0, hs * 0)
o = (lm > .5).astype(np.float32); zs = np.clip(1 - B(Z.mean(2) * (1 - o), 3) / np.maximum(B(A.mean(2) * (1 - o), 3), 1) - .01, 0, .7) * (1 - lm) * B(cv2.dilate(o, K(45)), 8)
start = mid - 9; L0 = len(rgb)
for i in range(L0):
    a, g, s = alp[i], rgb[i], sha[i] * (1 - alp[i]); w = float(np.clip((i - start) / 8, 0, 1)); w = w * w * (3 - 2 * w)
    if w > 0:
        if i > mid: ha, ea, w = a, a * 0, 1.
        else:
            lb_ = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); e = cv2.morphologyEx(((lb_[..., 1] > 138) & (lb_[..., 2] > 138) & (a > .02)).astype(np.uint8), cv2.MORPH_CLOSE, K(9)); wax = (cv2.dilate((lm > .5).astype(np.uint8), K(9)) > 0) & (xx < 430); e = np.maximum(e, (wax & (a > .02)).astype(np.uint8)).astype(np.float32); e = B(e, 1); ea = a * e; ha = np.clip(a - ea, 0, 1)
        col = g * ha[..., None] + (g * (ea * (1 - w))[..., None] + Z * (lm * w)[..., None]) * (1 - ha)[..., None]; al = ha + (ea * (1 - w) + lm * w) * (1 - ha); s = (s * (1 - w) + zs * w) * (1 - al)
    else: col, al = g * a[..., None], a
    L = np.clip(al + (1 - al) * s, 0, 1); C = np.minimum(np.clip(cv2.addWeighted(col.astype(np.float32), 1.3, B(col.astype(np.float32), 1.4), -.3, 0), 0, 255), L[..., None] * 255); cv2.imwrite(f'{out}/f/{i:03d}.png', np.vstack([C, np.dstack([L * 255] * 3)]).astype(np.uint8))
print('film covers scene 480 512 832 640 | pictures', L0)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '32', '-i', out + '/f/%03d.png', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'slow', '-g', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', out + '/hand-wide.mp4'], check=True); print(os.path.getsize(out + '/hand-wide.mp4') // 1024, 'KB')
