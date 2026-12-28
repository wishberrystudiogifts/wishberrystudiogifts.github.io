"""The film of the waiter's hand for the page (28 Dec 2026): python3 hand_film.py u|s DIR_A DIR_B KA KB OUTDIR
DIR_A = frames of the arrival (held above the table -> laid down), DIR_B = frames of the release (laid down -> alone), NN.png, 832 x 608, 16 a second.
KA / KB = first picture of A / last picture of B in which cuff and sleeve are whole at the picture's edge: before and after them the solid arm is simply moved in / out.
Out: three pictures one under another (colour, solidity, shadow at half size), 32 a second, and a .json (the envelope's corners for every picture, for the initials on the seal)."""
import sys, os, json, subprocess, shutil; from hand_green import *
KIND, DA, DB, KA, KB, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/f')
C = dict(u=dict(sc=1., box=(320, 1290, 832, 752), lie=LIE + O, kk=1.867, name='hand.mp4', nin=40, nout=15), s=dict(sc=.855, box=(640, 704, 1408, 448), lie=np.float32([[742, 958], [1014, 948], [1052, 1047], [712, 1059]]), kk=1.0, name='hand-wide.mp4', nin=48, nout=26))[KIND]
R, D_ = (0, 160) if KIND == 'u' else (900, 160); EW, EH = W + R, H + D_; X0, Y0, OW, OH = C['box']; AU = (LIE[1] + LIE[2]) / 2; AO = (C['lie'][1] + C['lie'][2]) / 2 - np.float32([X0, Y0]); sc = C['sc']
if KIND == 'u': AU = AO = np.float32([0, 0])
MAP = np.float32([[sc, 0, AO[0] - sc * AU[0]], [0, sc, AO[1] - sc * AU[1]]]); lieO = C['lie'] - np.float32([X0, Y0]); quadO = lambda q: lieO + sc * (q - LIE)
DARK = np.float32([22, 18, 17])
def load(d, i):
    F = read('%s/%02d.png' % (d, i)); q, s = corners(F); a, c, sd = arm(F, q); return dict(F=F, q=q, s=s, a=a, c=c)
def finish(c, a):                                   # white glove = its own light and shade in one clean white; black cloth stays cloth
    l = c @ np.float32([.114, .587, .299]); w = sm(B(l, 1.2), 62, 96)[..., None]; white = np.clip(l * .985 - 4 * sm(l, 215, 255), 0, 244)[..., None] * np.float32([.968, .982, 1.]); black = np.clip(.4 * (l * .9 + 7) + .6 * 20, 0, 60)[..., None] * np.float32([1.10, 1.0, .97]); return white * w + black * (1 - w)
def whole(f):                                       # arm on the larger canvas, the sleeve carried on past the picture
    a, c = f['a'], finish(f['c'], f['a']); m = np.zeros((EH, EW), np.uint8); m[:H, :W] = a; g = np.zeros((EH, EW, 3), np.float32) + DARK; g[:H, :W] = c
    dark = (c.max(2) < 92) & (a > 0); X = [(x, r[0], r[-1]) for x in range(W - 74, W - 3, 2) for r in [np.nonzero(a[:, x])[0]] if len(r) > 30 and dark[r[0]:r[-1], x].mean() > .5]
    if len(X) > 14:
        X = np.array(X, float); t = np.polyfit(X[:, 0], X[:, 1], 1); v = X[X[:, 2] < H - 5]; b = np.polyfit(v[:, 0], v[:, 2], 1) if len(v) > 12 else [t[0] + .04, np.polyval(t, W) + 190 - (t[0] + .04) * W]; t[0] = np.clip(t[0], -.1, .55); b[0] = np.clip(b[0], t[0], t[0] + .16); t[1] = X[-1, 1] - t[0] * X[-1, 0]; b[1] = (v[-1, 2] - b[0] * v[-1, 0]) if len(v) else b[1]
        xs = float(W - 6) if len(v) else float(v[-1, 0]) if len(v) else W - 60.
        p = [(xs, np.polyval(t, xs)), (EW + 40, np.polyval(t, EW + 40)), (EW + 40, np.polyval(b, EW + 40)), (xs, np.polyval(b, xs))]; new = np.zeros((EH, EW), np.uint8); cv2.fillPoly(new, [np.round(np.float32(p) * 8).astype(np.int32)], 1, cv2.LINE_8, 3); new[(m > 0)] = 0
        yy, xx = np.mgrid[0:EH, 0:EW].astype(np.float32); fold = 6 * np.sin((xx + yy * .5) / 57) * np.sin((xx - yy * .35) / 151 + 1) + 13 * np.exp(-((yy - np.polyval(t, xx) - 22) / 20) ** 2); g[new > 0] = (DARK + fold[..., None])[new > 0]; m |= new; seam = sm(np.abs(xx - W + 4), 26, 0)[..., None] * (m > 0)[..., None] if R else 0; g = g * (1 - seam) + B(g, 7) * seam if R else g
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5); core = cv2.erode(m, K(5)).astype(np.float32); o = g.copy(); done = core > 0
    for s in (1.6, 4, 10):
        w = B(core, s); f_ = B(g * core[..., None], s) / np.maximum(w, 1e-5)[..., None]; t_ = ~done & (w > .004); o[t_] = f_[t_]; done |= t_
    return o, B(sd.astype(np.float32), 1.3)
NA = len([f for f in os.listdir(DA) if f.endswith('.png')]); seq = [load(DA, i) for i in range(KA, NA + 1)] + [load(DB, i) for i in range(3, KB + 1)]; nA = NA + 1 - KA
# the corners: read, misreadings replaced, calm in time, and exactly the page's own at the end
q = []; ref = None
for f in seq: q.append(f['q'] if f['q'] is not None else q[-1])
q = np.array(q); q = np.concatenate([q[:nA], q[nA:] + (LIE - np.median(q[-4:], 0))])
for n in range(1, len(q) - 1):
    md = np.median(q[max(0, n - 2):n + 3], 0); bad = np.abs(q[n] - md).max(1) > 9; q[n][bad] = md[bad]
gk = np.array([.06, .24, .40, .24, .06]); q = np.stack([np.stack([np.convolve(np.pad(q[:, a, b], 2, 'edge'), gk, 'valid') for b in (0, 1)], 1) for a in range(4)], 1); print('corners', {n: q[n].round().astype(int).tolist() for n in range(0, len(q), 7)})
dl = np.abs(q - LIE).max((1, 2)); land = next(n for n in range(len(q)) if dl[n:].max() < 14); print('laid at', land, 'of', len(q), 'lowest side scores', [round(f['s'], 2) for f in seq][::5])
for n in range(len(q)): w = float(sm(n, nA + 6, nA + 13)); q[n] = q[n] * (1 - w) + LIE * w
ENV = cv2.imread(os.path.dirname(os.path.abspath(__file__)) + '/art/closed.webp', -1).astype(np.float32); EA = ENV[..., 3:] / 255; EC = ENV[..., :3]; gray = np.array([.114, .587, .299]); page = lambda x: (x * .84 + (x * .84 @ gray)[..., None] * .16) * .84; EC = page(EC)
def envelope(cr, tn):
    q_ = quadO(cr).astype(np.float32); s_ = np.hypot(*(q_[1] - q_[0])) / 1400; H_ = lambda dy: cv2.getPerspectiveTransform(np.float32([[0, 0], [1400, 0], [1400, 1000], [0, 1000]]), q_ + np.float32([0, dy])); src = B(EC * EA, .22 / s_); sa = B(np.repeat(EA, 3, 2), .22 / s_)[..., 0]; N = (OW, OH); f_ = dict(flags=cv2.INTER_LINEAR); col = cv2.warpPerspective(src * tn, H_(0), N, **f_); al = cv2.warpPerspective(sa, H_(0), N, **f_); und = cv2.warpPerspective(sa, H_(2.6 * (1 if KIND == 'u' else .8)), N, **f_); ed = np.maximum(und - al, 0); return col + ed[..., None] * (page(np.array([[29, 50, 106.]]))[0] * tn), np.clip(al + ed, 0, 1), q_
def shadow(e, a, h):                                # h: 1 = high above the table, 0 = lying
    lo = lambda x: cv2.resize(x, (OW // 4, OH // 4), interpolation=cv2.INTER_AREA); sh = lambda x, dx, dy: cv2.warpAffine(x, np.float32([[1, 0, dx], [0, 1, dy]]), (x.shape[1], x.shape[0]), borderMode=cv2.BORDER_REPLICATE); z = C['kk'] ** .5 / 4 * 1.2; e_, a_ = lo(e), lo(a)
    s1 = B(sh(e_, 0, (7 + 46 * h) * z), (8 + 26 * h) * z) * (.50 - .30 * h); s2 = B(sh(e_, 0, 3 * z), 3.2 * z) * .42 * max(0, 1 - 4 * h); s3 = B(sh(a_, -6 * z, (22 + 40 * h) * z), (16 + 20 * h) * z) * (.34 - .14 * h); return 1 - (1 - s1) * (1 - s2) * (1 - s3)
def follow(g, d, cr):                               # wide screen: that envelope lies flatter than the hand was filmed. The hand keeps ONE size from start to end (28 Dec, 22 h: it used to grow thin as the envelope was laid) and holds the paper's side at its middle
    if KIND == 'u': return g, d
    inv = lambda o: (o - AO) / sc + AU; Q_ = [inv(v) for v in quadO(cr)]; L_ = [inv(v) for v in quadO(LIE)]; R = (L_[2][1] - L_[1][1]) / (LIE[2][1] - LIE[1][1]); X = .86; yy, xx = np.mgrid[0:EH, 0:EW].astype(np.float32)
    sm_, tm_ = (np.array(cr[1]) + cr[2]) / 2, (np.array(Q_[1]) + Q_[2]) / 2; my = sm_[1] + (yy - tm_[1]) / R; ex = lambda a, b, y: a[0] + np.clip((y - a[1]) / (b[1] - a[1]), -.1, 1.1) * (b[0] - a[0])
    xs, xt = ex(cr[1], cr[2], my), ex(Q_[1], Q_[2], yy); w = 1 - sm(xx, xt + 14, xt + 190); mx = (sm_[0] + (xs - sm_[0]) * w) + (xx - (tm_[0] + (xt - tm_[0]) * w) + 3) / X; return tuple(cv2.remap(z, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for z in (g, d))
touch = np.array([float((cv2.dilate(f['a'], K(7)) & f['F']['terra']).sum()) for f in seq]); holds = touch > .35 * np.median(touch[:nA]); free = next((n for n in range(nA, len(seq)) if not holds[n:].any()), len(seq)); print('fingers leave the paper at', free, 'of', len(seq))
def over(n):                                        # how far the hand stands above the paper's far edge, over the paper (output pixels); and how much of it lies on the paper
    g_, d_ = follow(*whole(seq[n]), q[n]); d = cv2.warpAffine(d_, MAP, (OW, OH), borderMode=cv2.BORDER_CONSTANT, borderValue=-50); Q_ = quadO(q[n]); yy, xx = np.mgrid[0:OH, 0:OW]; top = Q_[0][1] + (Q_[1][1] - Q_[0][1]) * (xx - Q_[0][0]) / (Q_[1][0] - Q_[0][0]); m = (d > .5) & (xx > Q_[0][0]) & (xx < Q_[1][0] + 4 * sc); e_ = np.zeros((OH, OW), np.uint8); cv2.fillPoly(e_, [np.int32(Q_)], 1); e_ = cv2.erode(e_, K(9)) > 0
    return float((top - yy)[m].max()) if m.any() else -99., int(((d > .5) & e_).sum())
quads = []; nf = 0
if os.environ.get('MEASURE'):
    for n in range(0, len(seq), 1 if KIND == 's' else 3): print(n, 'free' if n >= free else '', *over(n))
    sys.exit()
def put(ga, sd, cr, h, shift=(0, 0), hold=True, low=0., under=0.):      # low: the opened hand sinks this much; under: 1 = the whole hand is behind the paper, nothing of it lies on it
    global nf
    M = MAP.copy(); M[:, 2] += sc * np.float32(shift); M[1, 2] += low; cr = cr + np.float32(shift) if h is not None and shift_env else cr
    g = cv2.warpAffine(ga, M, (OW, OH), flags=cv2.INTER_LINEAR if sc == 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); d = cv2.warpAffine(sd, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-50) * sc; g = np.clip(cv2.addWeighted(g, 1.18, B(g, 1.4), -.18, 0), 0, 255); aa = np.clip(d * .85 - .25, 0, 1)
    tn = 1 + .13 * h; ec, ea, qo = envelope(cr, tn); con = np.clip(.62 * B(cv2.warpAffine(aa, np.float32([[1, 0, -2], [0, 1, 7 * sc]]), (OW, OH), borderMode=cv2.BORDER_REPLICATE), 6 * sc), 0, .5); ec = ec * (1 - con * (1 - under))[..., None]
    al = aa + ea * (1 - aa); col = g * aa[..., None] + ec * (1 - aa)[..., None] if under < .5 else ec + g * (aa * (1 - ea))[..., None]; s = shadow(ea, aa, h)
    near = cv2.dilate((aa > .5).astype(np.uint8), K(13)) & cv2.dilate((ea > .5).astype(np.uint8), K(13)); shut = cv2.morphologyEx(np.pad((al > .5).astype(np.uint8), 12, mode='edge'), cv2.MORPH_CLOSE, K(9))[12:-12, 12:-12] & near & hold      # no slit between the paper and the fingers that hold it: the hand goes on under the paper, in its shade
    fill = np.maximum(B(shut.astype(np.float32), .7), 0) * (near > 0) * (1 - al); fill = np.where(shut > 0, 1 - al, fill * .5); col = col + (g * .66) * fill[..., None]; al = np.clip(al + fill, 0, 1)
    solid = (al > .97).astype(np.float32); o = np.where(solid[..., None] > 0, col, 0); done = solid > 0; c2 = col.copy()                       # colours go on past the outline (halved colour resolution of video cannot darken an edge)
    for s_ in (1.6, 4, 10): w = B(solid, s_); f_ = B(o * solid[..., None], s_) / np.maximum(w, 1e-4)[..., None]; t = ~done & (w > .01); c2 = np.where(t[..., None], f_, c2) if s_ == 1.6 else np.where((t & (al < .5))[..., None], f_, c2); done |= t
    c2 = np.where(done[..., None], c2, 40); S = np.zeros((OH // 2, OW), np.float32); S[:, :OW // 2] = cv2.resize(s, (OW // 2, OH // 2), interpolation=cv2.INTER_CUBIC) * 255
    cv2.imwrite('%s/f/%03d.png' % (out, nf), np.vstack([np.clip(c2, 0, 255), np.dstack([al * 255] * 3), np.dstack([S] * 3)]).astype(np.uint8)); nf += 1; quads.append((qo + np.float32([X0, Y0])).round(1).tolist())
hgt = lambda n: float(np.clip(1 - n / max(land, 1), 0, 1)) ** 1.2; T = lambda im: whole(im); cen = lambda f: (lambda y, x: np.float32([x.mean(), y.mean()]))(*np.nonzero((f['a'] > 0) & (f['c'].min(2) > 120)))
ax = np.float32([1, .23 if KIND == 'u' else .11]); ax /= np.hypot(*ax)
# in: while the film already lowers the envelope, the whole arm comes along its own line from the right and slows down: one movement
far = (W + 30 - q[0][:, 0].min()) / ax[0] if KIND == 'u' else ((2048 - X0) - quadO(q[0])[:, 0].min() + 20) / sc / ax[0]; N = C['nin']; shift_env = True; come = lambda m: ax * far * float(max(0, 1 - (m + 1) / N)) ** 2.2; print('in: way', round(far), 'pictures', N)
SINK = dict(u=34., s=22.)[KIND]; low = lambda n: SINK * float(sm(n, 35., 42.)); und = lambda n: float(sm(n, 37.2, 37.8))      # the opened hand sinks as it lets go, so no finger rises over the paper's far edge
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); prev = None; yy, xx = np.mgrid[0:EH, 0:EW].astype(np.float32)
for n, f in enumerate(seq):
    g, d = follow(*T(f), q[n])
    if prev is not None:
        fl = dis.calc(*[np.clip(np.where(d_ > 0, g_ @ np.float32([.114, .587, .299]), 128), 0, 255).astype(np.uint8) for g_, d_ in (prev, (g, d))], None); w = lambda z, h: cv2.remap(z, xx - h * fl[..., 0], yy - h * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); put((w(prev[0], .5) + w(g, -.5)) / 2, (w(prev[1], .5) + w(d, -.5)) / 2, (q[n - 1] + q[n]) / 2, hgt(n - .5), come(2 * n - 1), n < min(free, 38), low(n - .5), und(n - .5))
    put(g, d, q[n], hgt(n), come(2 * n), n < min(free, 38), low(n), und(n)); prev = (g, d)
v1 = cen(seq[-1]) - cen(seq[-2]); v1 = v1 / 2; N = C['nout']; shift_env = False; far = (W + 40 - np.nonzero(seq[-1]['a'].any(0))[0][0]) if KIND == 'u' else (OW - AO[0]) / sc + AU[0] - np.nonzero(seq[-1]['a'].any(0))[0][0] + 20; di = np.float32([1, np.clip(v1[1] / max(v1[0], 1), .1, .42)]); v1 = np.clip(v1[0], 3, far / N * .9); print('out: speed', round(float(v1), 1), 'way', round(float(far)))
for n in range(1, N + 1): s = v1 * n + (far - v1 * N) * (n / N) ** 2; put(g, d, LIE, 0., di * s, False, SINK, 1.)
for _ in range(4): put(g, d, LIE, 0., di * (far + 400), False, SINK, 1.)
json.dump(quads, open(out + '/' + C['name'].replace('.mp4', '.json'), 'w'), separators=(',', ':')); print('box', C['box'], 'pictures', nf, 's', nf / 32)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '32', '-i', out + '/f/%03d.png', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', '-g', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', out + '/' + C['name']], check=True); print(os.path.getsize(out + '/' + C['name']) // 1024, 'KB')
