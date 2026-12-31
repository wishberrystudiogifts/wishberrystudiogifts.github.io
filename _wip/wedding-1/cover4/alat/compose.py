"""Third-round cover: our real pages on the blank screens of ONE photograph, our S-L seal over the generated one, title.
usage: compose.py CONFIG.json OUT.jpg   config: photo, crop?[x0,y0,x1,y1], screens:[{seed:[x,y],img,cover?}], seal:{c:[x,y],r:[rx,ry],rot}, title:{...}"""
import sys, json, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
C = json.load(open(sys.argv[1])); out = sys.argv[2]; W, H = 2700, 2025
ph = cv2.imread(C['photo']).astype(np.float32); h0, w0 = ph.shape[:2]
if 'crop' in C: a, b, c, d = C['crop']
else: a, b, c, d = 0, 0, w0, h0
for hx, hy, hr in C.get('heal', []):
    mm = np.zeros((h0, w0), np.uint8); cv2.circle(mm, (hx, hy), hr, 255, -1); ph = cv2.inpaint(ph.astype(np.uint8), mm, 5, cv2.INPAINT_TELEA).astype(np.float32)
if 'press' in C:
    z = C['press']; mm = np.zeros((h0, w0), np.uint8); cv2.ellipse(mm, tuple(z['c']), tuple(z['r']), z.get('rot', 0), 0, 360, 255, -1); fl = cv2.inpaint(ph.astype(np.uint8), mm, 7, cv2.INPAINT_TELEA).astype(np.float32); fl = cv2.GaussianBlur(fl, (0, 0), 3)
    gm = cv2.GaussianBlur(mm.astype(np.float32) / 255, (0, 0), 1.5)[..., None]; ph = ph * (1 - gm) + fl * gm
if 'seal' in C:          # the generated seal and its glow go out first; ours comes in at the end
    z = C['seal']; mm = np.zeros((h0, w0), np.uint8); p = z.get('pad', 7); cv2.ellipse(mm, (int(z['c'][0]), int(z['c'][1])), (int(z['gr'][0] + p), int(z['gr'][1] + p)), z.get('rot', 0), 0, 360, 255, -1)
    ph = cv2.inpaint(ph.astype(np.uint8), mm, 9, cv2.INPAINT_TELEA).astype(np.float32); gm = cv2.GaussianBlur(mm.astype(np.float32) / 255, (0, 0), 1.2)[..., None]; ph = ph + cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h0, w0)).astype(np.float32), (0, 0), .9)[..., None] * 7 * gm
S = W / (c - a); T = np.float32([[S, 0, -a * S], [0, S, -b * S], [0, 0, 1]])
big = cv2.warpPerspective(ph, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
bl = cv2.GaussianBlur(big, (0, 0), 1.6); big = np.clip(big + (big - bl) * .55, 0, 255)
for (x0, y0, x1, y1, sx, sy) in C.get('clone', []):     # rectangle in photo px filled from the patch shifted by (sx,sy)
    pass
g = big.min(2)
def ransac(P, horiz, tol=1.6):
    P = np.asarray(P, np.float64); rng = np.random.default_rng(1); best = (0, None)
    for _ in range(1500):
        i, j = rng.choice(len(P), 2, False); v = P[j] - P[i]; n = np.hypot(*v)
        if n < 40: continue
        v /= n
        if (abs(v[1]) if horiz else abs(v[0])) > .42: continue
        r = np.abs((P[:, 0] - P[i, 0]) * v[1] - (P[:, 1] - P[i, 1]) * v[0]); k = (r < tol).sum()
        if k > best[0]: best = (k, r < tol)
    vx, vy, px, py = cv2.fitLine(P[best[1]].astype(np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel(); return np.array([px, py]), np.array([vx, vy]), best[0] / len(P)
def meet(p, q): t = np.linalg.solve(np.array([p[1], -q[1]]).T, q[0] - p[0]); return p[0] + p[1] * t[0]
res = big.copy(); info = []
for s in C['screens']:
    th = s.get('th', 232); wm = (g > th).astype(np.uint8); px, py = [(s['seed'][0] - a) * S, (s['seed'][1] - b) * S]
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(wm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), 4); m = (lab == lab[int(py), int(px)]).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); ys, xs = np.nonzero(m); X0, X1, Y0, Y1 = xs.min(), xs.max(), ys.min(), ys.max()
    if s.get('rect'):
        (rcx, rcy), (rw, rh), ra = cv2.minAreaRect(np.argwhere(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)))[:, ::-1].astype(np.float32)); bx = cv2.boxPoints(((rcx, rcy), (rw, rh), ra)); i = np.argsort(bx[:, 1]); tp = bx[i[:2]]; bt = bx[i[2:]]
        if np.linalg.norm(tp[0] - tp[1]) > np.linalg.norm(np.sort(bx[:, 1])[2:].mean() - np.sort(bx[:, 1])[:2].mean()) * 1.0: pass
        tp = tp[np.argsort(tp[:, 0])]; bt = bt[np.argsort(bt[:, 0])]; q = np.float32([tp[0], tp[1], bt[1], bt[0]]); info.append(('rect', round(ra, 1), round(rw), round(rh)))
    elif 'quad' in s: q = np.float32([[(x - a) * S, (y - b) * S] for x, y in s['quad']])
    else:
        L, R, Tp, B = [], [], [], []
        for y in range(Y0 + 30, Y1 - 30, 3):
            r = np.nonzero(m[y])[0]
            if len(r): L.append((r[0], y)); R.append((r[-1], y))
        for x in range(X0 + 30, X1 - 30, 3):
            r = np.nonzero(m[:, x])[0]
            if len(r): Tp.append((x, r[0])); B.append((x, r[-1]))
        l, r_, t, bo = ransac(L, False), ransac(R, False), ransac(Tp, True), ransac(B, True); q = np.float32([meet(l, t), meet(r_, t), meet(r_, bo), meet(l, bo)]); info.append(('fit', [round(z[2], 2) for z in (l, r_, t, bo)]))
    q = q.mean(0) + (q - q.mean(0)) * s.get('grow', 1.006); info.append(q.round().tolist())
    im = cv2.imread(s['img']).astype(np.float32); ih, iw = im.shape[:2]
    ar = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) * s.get('ar', 1)
    if iw / ih > ar: nw = ih * ar; x = (iw - nw) * s.get('ax', .5); im = im[:, int(x):int(x + nw)]
    else: nh = iw / ar; y = (ih - nh) * s.get('ay', 0); im = im[int(y):int(y + nh)]
    ih, iw = im.shape[:2]; f = max(1, iw / (np.linalg.norm(q[1] - q[0]) * 1.15)); im = cv2.GaussianBlur(im, (0, 0), .38 * f) if f > 1.05 else im
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [iw, 0], [iw, ih], [0, ih]]), q); wp = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    md = cv2.dilate(m, np.ones((s.get('dil', 7),) * 2, np.uint8)).astype(np.float32); mk = cv2.GaussianBlur(md, (0, 0), 3.2); mk = np.clip((mk - .5) * 3.2 + .5, 0, 1); mk = cv2.GaussianBlur(mk, (0, 0), .9 + s.get('blur', 0))[..., None]
    qm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(qm, np.round(q).astype(np.int32), 255, cv2.LINE_AA); mk = mk * cv2.GaussianBlur(qm.astype(np.float32) / 255, (0, 0), .8 + s.get('blur', 0))[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = ((xx - q[:, 0].min()) / np.ptp(q[:, 0]) * .75 + (yy - q[:, 1].min()) / np.ptp(q[:, 1]) * .55)[..., None]
    gl = np.clip(1 - np.abs(u - .30) / .20, 0, 1) ** 1.5 * s.get('glare', 12); wp = wp * s.get('gain', .97) * np.float32([.975, .995, 1.01]) + 5 + gl
    if s.get('blur'): wp = cv2.GaussianBlur(wp, (0, 0), s['blur'])
    warm = np.float32(s.get('tint', [1, 1, 1])); wp = wp * warm; res = res * (1 - mk) + np.clip(wp, 0, 255) * mk
if 'seal' in C:
    z = C['seal']; E = cv2.imread('/home/claude/closed-SL.webp', -1).astype(np.float32); hv = cv2.cvtColor(E[..., :3].astype(np.uint8), cv2.COLOR_BGR2HSV); m = ((hv[..., 1] < 70) & (hv[..., 2] > 170) & (E[..., 3] > 200)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); k = 1 + int(np.argmax(st[1:, 4])); x, y, w, h, _ = st[k]; am = cv2.GaussianBlur(cv2.morphologyEx((lab == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 2)
    sl = np.dstack([E[..., :3], am])[y - 8:y + h + 8, x - 8:x + w + 8]; hh, ww = sl.shape[:2]; cx, cy = (z['c'][0] - a) * S, (z['c'][1] - b) * S
    if 'q' in z: dst = np.float32([[(X - a) * S, (Y - b) * S] for X, Y in z['q']])          # tl,tr,br,bl of the seal's box in photo px
    else:
        rx, ry, t = z['r'][0] * S, z['r'][1] * S, np.deg2rad(z.get('rot', 0)); R = np.float32([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); dst = (np.float32([[-rx, -ry], [rx, -ry], [rx, ry], [-rx, ry]]) @ R.T + [cx, cy]).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), dst); f = max(1, ww / np.linalg.norm(dst[1] - dst[0])); sl = cv2.GaussianBlur(sl, (0, 0), .4 * f) if f > 1.05 else sl
    pm = sl.copy(); pm[..., :3] *= pm[..., 3:]; wq = cv2.warpPerspective(pm, M, (W, H), flags=cv2.INTER_CUBIC); al = np.clip(wq[..., 3:], 0, 1); col = wq[..., :3] / np.maximum(al, 1e-3)
    ymn = int(max(0, dst[:, 1].min() + .3 * np.ptp(dst[:, 1]))); reg = al[..., 0] > .95; tone = np.float32(z['tone'][::-1]); col = col * (tone / np.percentile(col[reg], 62, axis=0)) * z.get('gain', 1)
    lo = cv2.GaussianBlur(big, (0, 0), 26); lg = (lo.mean(2) / lo[reg].mean())[..., None]; col = col * np.clip(lg, .82, 1.15) ** z.get('light', .6)
    sh = cv2.GaussianBlur(np.roll(al[..., 0], z.get('sh', [5, 6]), (1, 0)), (0, 0), 9)[..., None]; res = res * (1 - z.get('shs', .45) * sh * (1 - al)); col = col + cv2.GaussianBlur(np.random.default_rng(8).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.3)[..., None] * 9; res = res * (1 - al) + col * al
if 'press' in C:
    z = C['press']; K = 6; tw, thh = 600, 600; tm = Image.new('L', (tw, thh), 0); dd = ImageDraw.Draw(tm); f = ImageFont.truetype('/home/claude/DR.ttf', 250); dd.text((300, 300), 'S\u00b7L', font=f, fill=255, anchor='mm', stroke_width=5)
    tm = np.asarray(tm).astype(np.float32) / 255; cx, cy = (z['c'][0] - a) * S, (z['c'][1] - b) * S; kx, ky = z['r'][0] * S * z.get('k', 1.12) / 300, z['r'][1] * S * z.get('k', 1.12) / 300 * z.get('ky', 1.12); t = np.deg2rad(z.get('rot', 0)); sh_ = z.get('shear', 0)
    A = np.float32([[kx * np.cos(t), -ky * np.sin(t) + sh_ * ky, 0], [kx * np.sin(t), ky * np.cos(t), 0]]); A[:, 2] = np.array([cx, cy]) - A[:, :2] @ [300, 300]; tm = cv2.warpAffine(cv2.GaussianBlur(tm, (0, 0), 1.2 / kx), A, (W, H), flags=cv2.INTER_AREA)
    lx, ly = z.get('light', [2.2, -1.6]); sf = lambda dx, dy: cv2.warpAffine(tm, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)); em = cv2.GaussianBlur(sf(-lx, -ly) - sf(lx, ly), (0, 0), .8); q_ = z.get('amp', 46)
    res = res + (em * q_)[..., None] * np.float32([.9, 1, 1.02]) - (cv2.GaussianBlur(tm, (0, 0), 1) * z.get('deep', 16))[..., None] * np.float32([1.25, 1.05, .9])
t = C.get('title')
if t:
    v = t.get('veil', 0)
    if v: yy = np.linspace(0, 1, H)[:, None, None]; al = np.clip(1 - yy / t.get('veil_h', .24), 0, 1) ** .9 * v; res = res * (1 - al) + np.float32(t.get('veil_c', [226, 238, 248])) * al
rng = np.random.default_rng(3); res = res + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)[..., None] * 2.0
im = Image.fromarray(np.clip(res[..., ::-1], 0, 255).astype(np.uint8))
if t:
    d = ImageDraw.Draw(im)
    for l in t['lines']:
        f = ImageFont.truetype('/home/claude/DR.ttf', l['s']); sp = l.get('sp', 6); w = sum(d.textlength(ch, font=f) for ch in l['t']) + sp * (len(l['t']) - 1); x = l.get('x', W / 2) - w / 2
        for ch in l['t']: d.text((x, l['y']), ch, font=f, fill=tuple(l['c']), anchor='ls', stroke_width=l.get('st', 2), stroke_fill=tuple(l['c'])); x += d.textlength(ch, font=f) + sp
im.save(out, quality=94, subsampling=0); im.resize((900, 675), Image.LANCZOS).save(out[:-4] + '-900.jpg', quality=90); im.resize((190, 143), Image.LANCZOS).save(out[:-4] + '-190.jpg', quality=92); im.crop((337, 0, 2362, 2025)).resize((190, 190), Image.LANCZOS).save(out[:-4] + '-sq190.jpg', quality=92); print(info)
