"""The waiter's hand as a LAYER (28 Dec 2026; replaces hand_clip.py / hand_clip2.py, whose films were laid over the page like a tile).
Takes the Wan film (ruka3/snimak-281301.mp4: first and last picture = the page itself) and keeps only what moves: arm, glove, envelope, shadow.
Out: hand.mp4 = colour (premultiplied) above, alpha below. The page draws it with WebGL over the live scene, so nothing of the film's table is ever seen.
 - solid: the alpha of an object is 1 inside its outline, only the rim is soft; the shadow is a separate, purely dark part
 - the sleeve is carried on past the film's top edge to the picture's own right edge; the quick way in and out is that same solid cut-out, moved
   python3 hand_layer.py ruka3/snimak-281301.mp4 ruka3/prvi.png ruka3/poslednji.png OUTDIR"""
import cv2, numpy as np, sys, os, subprocess, shutil
vid, pa, pz, out = sys.argv[1:5]; shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/f')
A9, Z9 = cv2.imread(pa).astype(np.float32), cv2.imread(pz).astype(np.float32); S = 480; P = 160                       # work at the film's size, P rows of room above it
A, Z = [cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA) for x in (A9, Z9)]
c = cv2.VideoCapture(vid); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f.astype(np.float32))
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def even(g):                                       # the model changes the light of the whole picture a little: measured on the still parts, taken out
    d = g - A; k = np.ones((S, S), np.float32)
    for _ in range(3): den = B(k, 45) + 1e-3; q = np.dstack([B(d[..., i] * k, 45) / den for i in range(3)]); k = cv2.erode((B(np.abs(d - q).max(2), 2) < 7).astype(np.float32), K(9))
    return g - q
def cut(g):                                        # -> alpha of the solid things
    e = B(np.abs(g - A).max(2), .8); lab = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    terra = (a > 14) & (b > 14) & (L > 40) & (e > 22); black = (L < 26) & (e > 24); glove = (b < 0) & (L > 95) & (e > 12); wax = (L > 150) & (b > 4) & (e > 14)
    sure = (terra | black | glove).astype(np.uint8); sure = cv2.morphologyEx(sure, cv2.MORPH_OPEN, K(5))
    n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(sure, cv2.MORPH_CLOSE, K(7)))
    keep = np.zeros((S, S), np.uint8)
    for i in range(1, n):
        if st[i, 4] > 900: keep[lb == i] = 1
    near = cv2.dilate(keep, K(9)); m = np.full((S, S), cv2.GC_BGD, np.uint8); m[near > 0] = cv2.GC_PR_BGD; m[(keep > 0)] = cv2.GC_PR_FGD; m[cv2.erode(keep, K(7)) > 0] = cv2.GC_FGD; m[(e < 5) & (keep == 0)] = cv2.GC_BGD
    if keep.sum() < 900: return np.zeros((S, S), np.float32)
    u, v = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(np.clip(g, 0, 255).astype(np.uint8), m, None, u, v, 3, cv2.GC_INIT_WITH_MASK); s = ((m == 1) | (m == 3)).astype(np.uint8)
    s = cv2.morphologyEx(cv2.morphologyEx(s, cv2.MORPH_CLOSE, K(7)), cv2.MORPH_OPEN, K(5)); cs, _ = cv2.findContours(s, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); s[:] = 0
    for q in cs:
        if cv2.contourArea(q) > 700: cv2.drawContours(s, [q], -1, 1, -1)
    t = cv2.morphologyEx(((terra | wax) & (s > 0)).astype(np.uint8), cv2.MORPH_OPEN, K(5)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cs and cv2.contourArea(max(cs, key=cv2.contourArea)) > 9000:              # the envelope has straight edges, never the nibbled outline of a cut-out
        h = cv2.convexHull(max(cs, key=cv2.contourArea)); q = cv2.approxPolyDP(h, 1.6, True)
        if cv2.contourArea(h) > 9000:
            e4 = np.zeros((S, S), np.uint8); cv2.fillPoly(e4, [q], 1); ys, xs_ = np.nonzero(e4); ax, bx, ay, by = xs_.min(), xs_.max(), ys.min(), ys.max(); w_, h_ = bx - ax, by - ay      # the two lower corners: where the straight sides meet
            cx = np.arange(int(ax + .2 * w_), int(ax + .8 * w_)); cy = np.arange(int(ay + .40 * h_), int(ay + .80 * h_)); bo = np.polyfit(cx, [np.nonzero(e4[:, x])[0].max() for x in cx], 1); le = np.polyfit(cy, [np.nonzero(e4[y])[0].min() for y in cy], 1); ri = np.polyfit(cy, [np.nonzero(e4[y])[0].max() for y in cy], 1)
            co = lambda l: (lambda y: (l[0] * y + l[1], y))((bo[0] * l[1] + bo[1]) / (1 - bo[0] * l[0])); ym = ay + .5 * h_; cv2.fillPoly(e4, [np.round(np.array([(le[0] * ym + le[1], ym), co(le), co(ri), (ri[0] * ym + ri[1], ym)])).astype(np.int32)], 1);
            ct_ = np.arange(int(ax + .08 * w_), int(ax + .50 * w_)); to = np.polyfit(ct_, [np.nonzero(e4[:, x])[0].min() for x in ct_], 1); ct2 = lambda l: (lambda y: (l[0] * y + l[1], y))((to[0] * l[1] + to[1]) / (1 - to[0] * l[0])); T1, T2 = ct2(le), ct2(ri)      # and the upper ones (the right one lies in the shade of the fingers)
            if abs(T1[1] - ay) < 26 and abs(T2[1] - ay) < 26 and T2[0] < bx + 16: cv2.fillPoly(e4, [np.round(np.array([(le[0] * ym + le[1], ym), T1, T2, (ri[0] * ym + ri[1], ym)])).astype(np.int32)], 1)
            rim_ = cv2.dilate(e4, K(17)); arm = cv2.morphologyEx(((glove | black) & (s > 0)).astype(np.uint8), cv2.MORPH_OPEN, K(7)); s = np.where((rim_ > 0) & (cv2.dilate(arm, K(3)) == 0), e4, s | e4).astype(np.uint8)
    return s.astype(np.float32)
def cloth(g, m):                                   # the sleeve is black cloth, not a hole: a little sky on its upper side and a weave
    k = ((g.max(2) < 46) & (m > 0)).astype(np.float32); k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, K(9)); b = B(k, 9); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) / 8
    l = np.clip((.55 * gx + .83 * gy) * 26, 0, 1); w = np.random.default_rng(2).standard_normal(k.shape).astype(np.float32); return np.where(k[..., None] > 0, np.maximum(g, 0) * .6 + (np.array([17, 14, 13]) + l[..., None] * np.array([34, 27, 25])) + (w * 1.6)[..., None], g)
G = [even(f) for f in F]; M = [cut(g) for g in G]
def up(x): return np.pad(x, ((P, 0), (0, 0)) + ((0, 0),) * (x.ndim - 2))
def sleeve(g, m):                                  # adds the part of the sleeve above the film: its upper edge goes on in the same direction
    g, m = up(g), up(m); L = g.max(2); X = []
    for y in range(P + 1, P + 40):
        r = np.nonzero((m[y] > 0) & (L[y] < 40))[0]
        if len(r) > 6 and r[-1] > S - 60: X.append((y, r[0]))
    if len(X) < 12: return g, m, None
    X = np.array(X, float); k, q = np.polyfit(X[:, 0], X[:, 1], 1); return g, m, (k, q)
E3 = [sleeve(g, m) for g, m in zip(G, M)]
ln = [e[2] for e in E3]; good = [i for i, l in enumerate(ln) if l and 7 <= i <= 33]; ks = np.array([ln[i][0] for i in good]); xs = np.array([ln[i][0] * P + ln[i][1] for i in good])
sm = lambda v: np.convolve(np.pad(v, 3, 'edge'), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), 'valid'); ks, xs = sm(ks), sm(xs); line = {i: (float(k), float(x)) for i, k, x in zip(good, ks, xs)}
print('sleeve edge (slope, x at the film\'s top):', {i: (round(a, 2), round(b)) for i, (a, b) in list(line.items())[::6]})
def whole(i):
    g, m, _ = E3[i]; g, m = g.copy(), m.copy(); W2 = S + 420; g = np.pad(g, ((0, 0), (0, 420), (0, 0))); m = np.pad(m, ((0, 0), (0, 420))); k, x0 = line[min(max(i, good[0]), good[-1])]; k = min(k, -.8)
    sl = m[P:, S - 3] * (g[P:, S - 3].max(1) < 45); r = np.nonzero(sl)[0]; low = P + (r.max() if len(r) else 60)                                      # lower edge of the sleeve at the film's right side
    poly = np.array([(x0 - 1, P + 2), (x0 + (-P) * k, 0), (W2, 0), (W2, low + 420 / k * .9), (S - 2, low), (S - 2, P + 2)], np.float32); t = np.zeros((P + S, W2), np.uint8); cv2.fillPoly(t, [np.round(poly * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    t = (t > 0) & (m == 0); dark = np.median(g[P:P + 30][(m[P:P + 30] > 0) & (g[P:P + 30].max(2) < 40)], 0) if ((m[P:P + 30] > 0) & (g[P:P + 30].max(2) < 40)).any() else np.array([6, 5, 5]); g[t] = dark; m[t] = 1; return bleed(cloth(g, m), m), m
def bleed(g, m):
    c = cv2.erode((m > .5).astype(np.uint8), K(5)).astype(np.float32); o = g.copy(); done = c > 0
    for q in (2.2, 5, 12):
        w = B(c, q); f = B(g * c[..., None], q) / np.maximum(w, 1e-4)[..., None]; t = ~done & (w > .02); o[t] = f[t]; done |= t
    return o
def soft(m): return np.clip((B(m, 1.1) - .32) / .5, 0, 1)                                                # rim pulled in by half a pixel: no table colour on it
def shadow(i):                                     # how much darker the table is next to the things: a ratio, never the film's own table
    g, m = G[i], M[i]; r = B(G[i].mean(2) * (1 - m), 5) / np.maximum(B(A.mean(2) * (1 - m), 5), 1); near = B(cv2.dilate(m, K(41)), 9); s = np.clip(1 - r - .025, 0, .6) * near; s[B(1 - m, 5) < .06] = 0
    s = np.maximum(s, B(m, 7) * .22 * (1 - m)); return up(s)
rgb, alp, sha = [], [], []
def add(g, m, s): rgb.append(g[:, :S]); alp.append(m[:, :S]); sha.append(s[:, :S])
def moved(g, m, s, dx, dy, rot=0, blur=(0, 0)):
    R, a, h = 0, 0, 0; piv = (230, P + 120)
    for t in np.linspace(-.17, .17, 9):
        T = cv2.getRotationMatrix2D(piv, rot, 1); T[:, 2] += (dx + blur[0] * t, dy + blur[1] * t); n = (g.shape[1], g.shape[0]); w = cv2.warpAffine(m, T, n, flags=cv2.INTER_LINEAR); R = R + cv2.warpAffine(g, T, n, borderMode=cv2.BORDER_REPLICATE) * w[..., None]; a = a + w
        h = h + cv2.warpAffine(s, T, n)
    return R / np.maximum(a, 1e-3)[..., None], a / 9, h / 9
blank = np.zeros((P + S, S + 420), np.float32); IN, OUTF = 8, 32
# way in: positions of the wax seal in the film's own first frames (3 … 8), read from it, the things themselves from frame IN
g0, m0 = whole(IN); m0 = soft(m0); s0 = np.pad(shadow(IN), ((0, 0), (0, 420))); s0 = s0 * (1 - m0)
key = np.array([2.0, 3, 4, 5, 6, 7, 8]); dx = np.array([470, 330, 212, 125, 84, 36, 0.]); dy = np.array([-250, -168, -108, -72, -54, -25, 0.]); rot = np.array([-9, -8, -7, -6, -4.5, -2, 0.])
from numpy import interp
def smooth(v, t): 
    tt = np.linspace(key[0], key[-1], 241); vv = np.convolve(np.pad(interp(tt, key, v), 20, 'edge'), np.hanning(41) / np.hanning(41).sum(), 'valid'); return float(interp(t, tt, vv + (v[-1] - vv[-1]) * np.linspace(0, 1, 241) ** 3))
def pace(q): return 2 + 6 * (1 - (1 - q) ** 1.55)              # comes in calmly: 24 pictures, slowing into the film's own speed
TT = [pace(q) for q in np.linspace(0, 1, 25)[:-1]]
for n_, t in enumerate(TT): dt = (TT[n_ + 1] - t if n_ < 23 else .2) / 2; x, y, r = smooth(dx, t), smooth(dy, t), smooth(rot, t); add(*moved(g0, m0, s0 * .5, x, y, r, (smooth(dx, t + dt) - smooth(dx, t - dt), smooth(dy, t + dt) - smooth(dy, t - dt))))
# the slow part: the film itself, one more picture between every two (optical flow)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:P + S, 0:S + 420].astype(np.float32); Zc = np.pad(up(Z), ((0, 0), (0, 420), (0, 0)))
prev = None
for i in range(IN, OUTF + 1):
    g, m = whole(i); sm_ = np.pad(shadow(i), ((0, 0), (0, 420)))
    if prev is not None:
        a, b = [np.clip(q[0] * q[1][..., None] + np.pad(up(A), ((0, 0), (0, 420), (0, 0))) * (1 - q[1][..., None]), 0, 255).astype(np.uint8) for q in (prev, (g, m))]; fl = dis.calc(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
        w = lambda q, k: cv2.remap(q, xx - k * fl[..., 0], yy - k * fl[..., 1], cv2.INTER_LINEAR); m2 = (w(prev[1], .5) + w(m, -.5)) / 2; g2 = (w(prev[0], .5) + w(g, -.5)) / 2; add(g2, soft((m2 > .5).astype(np.float32)), (prev[2] + sm_) / 2)
    add(g, soft(m), sm_); prev = (g, m, sm_)
mid_end = len(rgb) - 1
# way out: the glove alone (above the lying envelope), moved off to the upper right
gE, mE = whole(OUTF); n, lb, st, ce = cv2.connectedComponentsWithStats((mE > 0).astype(np.uint8)); parts = sorted([i for i in range(1, n) if st[i, 4] > 700], key=lambda i: ce[i][1]); print('parts in the last film picture', [(int(st[i, 4]), [round(float(q)) for q in ce[i]]) for i in parts])
hand = (lb == parts[0]).astype(np.float32); hs = soft(hand); lying = np.pad(up(soft(cut(even(F[-1])))), ((0, 0), (0, 420))); d = np.array([0] + list(np.cumsum(np.linspace(9, 34, 19)))); print('way out', d[-1])
zero = blank * 0
for j in range(1, len(d)): add(*moved(gE, hs, zero, d[j], -.36 * d[j], 0, (d[j] - d[j - 1], -.36 * (d[j] - d[j - 1]))))
for _ in range(5): add(np.zeros_like(gE), zero, zero)
# the lying envelope: from the moment it lies still it is the page's own (last picture), melted in over eight pictures
lm = lying[:, :S]; zs = np.clip(1 - B(up(Z).mean(2) * (1 - (lm > .5)), 3) / np.maximum(B(up(A).mean(2) * (1 - (lm > .5)), 3), 1) - .01, 0, .7) * (1 - lm) * B(cv2.dilate((lm > .5).astype(np.float32), K(31)), 5); zs[:P] = 0; zrgb = up(Z)
start = mid_end - 9; frames = []
for i in range(len(rgb)):
    a, g, s = alp[i], rgb[i], sha[i] * (1 - alp[i]); w = float(np.clip((i - start) / 8, 0, 1)); w = w * w * (3 - 2 * w)
    if w > 0:                                      # env under hand
        ha = a * (1 - (cv2.dilate((lm > .3).astype(np.float32), K(5)) > 0)) if i <= mid_end else a
        if i <= mid_end: hh = hs[:, :S] if i == mid_end else None
        env = np.zeros_like(a); 
        n, lb, st, ce = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8)); big = [q for q in range(1, n) if st[q, 4] > 700]
        ev = [q for q in big if ce[q][1] > P + 235]; ev = ev[0] if ev else None
        ea = a * (cv2.dilate((lb == ev).astype(np.uint8), K(5)) > 0) if ev and len(big) > 1 else (a * (lm > .02) if ev else np.zeros_like(a)); ha = np.clip(a - ea, 0, 1)
        if i > mid_end: ea = np.zeros_like(a); ha = a; w = 1.
        eA = ea * (1 - w) + lm * w; eC = (g * (ea * (1 - w))[..., None] + zrgb * (lm * w)[..., None]); es = s * (1 - w) + zs * w
        col = g * ha[..., None] + eC * (1 - ha)[..., None]; al = ha + eA * (1 - ha); s = es * (1 - al)
    else: col, al = g * a[..., None], a
    frames.append((col, np.clip(al + (1 - al) * s, 0, 1), al))
X0, Y0 = 256, 1152 - round(P * 896 / 480); W = 896; H = 960; print('film covers scene', X0, Y0, W, H, '| pictures', len(frames), '| s', len(frames) / 32)
sh = lambda x: cv2.addWeighted(x, 1.55, B(x, 1.7), -.55, 0)
for i, (col, al, ob) in enumerate(frames):
    k = 896 / 480; n = (W, round((P + S) * k)); C = sh(cv2.resize(col.astype(np.float32), n, interpolation=cv2.INTER_CUBIC)); L = np.clip(cv2.resize(al.astype(np.float32), n, interpolation=cv2.INTER_CUBIC), 0, 1); O = np.clip(cv2.resize(ob.astype(np.float32), n, interpolation=cv2.INTER_CUBIC), 0, 1)
    C = np.minimum(np.clip(C, 0, 255), L[..., None] * 255)[:H]; L = L[:H]; cv2.imwrite(f'{out}/f/{i:03d}.png', np.vstack([C, np.dstack([L * 255] * 3)]).astype(np.uint8))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '32', '-i', out + '/f/%03d.png', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'slow', '-g', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', out + '/hand.mp4'], check=True); print(os.path.getsize(out + '/hand.mp4') // 1024, 'KB')
