"""Layers for the third cover: warm glove without studio fringe, trimmed envelope, phone screen with a seamless status bar, table with real linen."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); D = '/home/claude/rad/n3/'; W1 = '/home/claude/naslovna/_wip/wedding-1/'
for n in ('hand-back', 'hand-thumb'):
    a = cv2.imread(D + n + '.png', -1).astype(np.float32); c, m = a[..., :3], a[..., 3] / 255
    core = cv2.erode((m > .985).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32); q = c.copy(); done = core > 0
    for s in (2, 5, 12): w = B(core, s); v = B(c * core[..., None], s) / np.maximum(w, 1e-4)[..., None]; t = ~done & (w > .01); q = np.where(t[..., None], v, q); done |= t      # rim colour from inside
    if n == 'hand-thumb': m2 = np.clip((B(m, 1.6) - .60) / .30, 0, 1); 
    else: m2 = np.clip((B(m, 1.3) - .55) / .32, 0, 1)
    if n == 'hand-back': m2[:, :26] = np.maximum(m2[:, :26], 0)
    m2 = np.clip((B(m, 1.3) - .50) / .32, 0, 1)
    if n == 'hand-thumb':
        t_ = (m > .5).astype(np.uint8); hh, ww = t_.shape; rows = np.arange(hh)
        top = np.array([np.argmax(t_[:, x]) if t_[:, x].any() else -1 for x in range(ww)], np.float32); bot = np.array([hh - 1 - np.argmax(t_[::-1, x]) if t_[:, x].any() else -1 for x in range(ww)], np.float32)
        ok = np.where((top >= 0) & ((np.arange(ww) < 158) | (np.arange(ww) > 200)) & (np.arange(ww) < 272))[0]; xs = np.arange(ok[0], 272); T_, B_ = np.interp(xs, ok, top[ok]), np.interp(xs, ok, bot[ok])
        sm1 = lambda v: np.where(xs > 120, cv2.GaussianBlur(v[None].astype(np.float32), (0, 0), 9, borderType=cv2.BORDER_REPLICATE)[0], v); T_, B_ = sm1(T_), sm1(B_)
        t2 = np.zeros((hh, ww), np.float32)
        for i, x in enumerate(xs): t2[:, x] = (rows >= T_[i] + 1.5) & (rows <= B_[i] - 1.5)
        m2 = cv2.GaussianBlur(t2, (0, 0), 1.2); m2 *= np.clip((270 - np.arange(ww)) / 60, 0, 1)[None]          # goes over into the hand behind it, far past the envelope's edge
    L = q.mean(2, keepdims=True); white = np.clip((L - 90) / 60, 0, 1)
    sat = q * (1 - white * .75) + L * white * .75                                              # blue studio cast out of the cotton
    warm = sat * (np.float32([.93, 1.035, 1.10]) * white + np.float32([.92, 1.0, 1.10]) * (1 - white))
    H = a.shape[0]; yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; warm = warm * (1.13 - .17 * yy)      # sun from upper left
    cv2.imwrite(D + n + '-w.png', np.dstack([np.clip(warm, 0, 255), m2 * 255]).astype(np.uint8))
e = cv2.imread(W1 + 'table/art/closed-SL.webp', -1).astype(np.float32)[12:-14, 12:-12]; h, w = e.shape[:2]
mk = np.zeros((h * 4, w * 4), np.uint8); r = 72; cv2.rectangle(mk, (r, 0), (w * 4 - r, h * 4), 255, -1); cv2.rectangle(mk, (0, r), (w * 4, h * 4 - r), 255, -1); [cv2.circle(mk, p, r, 255, -1) for p in ((r, r), (w * 4 - r, r), (r, h * 4 - r), (w * 4 - r, h * 4 - r))]
mk = cv2.resize(mk, (w, h), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ed = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)); lg = 1.10 - .16 * (xx / w * .4 + yy / h * .6)
pale = np.clip((e[..., 0] - 105) / 40, 0, 1) * (ed < 14); base = np.median(e[60:120, 200:1200, :3], (0, 1)); e[..., :3] = e[..., :3] * (1 - pale[..., None]) + base * pale[..., None]                # the torn pale rim is only wanted on the flap
cv2.imwrite(D + 'env.png', np.dstack([np.clip(e[..., :3] * lg[..., None] * (1 - .16 * np.exp(-ed / 5))[..., None], 0, 255), mk]).astype(np.uint8))
# phone screen
p = Image.open('/home/claude/rad/shots5/p-12-letter.png').convert('RGB'); w, h = p.size; bar = round(w * .115); s = Image.new('RGB', (w, h + bar)); top = p.crop((0, 0, w, 1)); s.paste(top.resize((w, bar + 2)), (0, 0)); s.paste(p, (0, bar))
d = ImageDraw.Draw(s); k = w / 360; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', round(14 * k)); d.text((44 * k, 23 * k), '9:41', font=f, fill='white', anchor='lm')
for i in range(4): d.rounded_rectangle(((272 + i * 5) * k, (26 - 2.4 * i) * k, (275.2 + i * 5) * k, 29 * k), k, fill='white')
d.rounded_rectangle((299 * k, 18 * k, 321 * k, 29 * k), 3 * k, outline='white', width=round(1.2 * k)); d.rounded_rectangle((301 * k, 20 * k, 316 * k, 27 * k), 1.6 * k, fill='white'); s.save(D + 'phone.png'); print(s.size, s.width / s.height)
# table and background
g = cv2.imread(W1 + 'src/T-golden-u-261212-rezerva.webp').astype(np.float32); W, H, HOR = 2700, 2025, 1500; k = W / 1152
far = cv2.resize(g[70:70 + int(H / k) + 1], (W, int((int(H / k) + 1) * k)), interpolation=cv2.INTER_CUBIC)[:H]; bg = B(far, 17)
c = g[1330:1330 + 230, 190:190 + 800]; z = W / 800; lin = cv2.resize(c, (W, round(230 * z)), interpolation=cv2.INTER_CUBIC); L = np.zeros((H, W, 3), np.float32); n_ = min(H - HOR + 30, lin.shape[0]); L[HOR - 30:HOR - 30 + n_] = lin[:n_]; L[:HOR - 30] = lin[:1]
yy = np.mgrid[0:H, 0:W][0].astype(np.float32); near = np.clip((yy - HOR) / 330, 0, 1)[..., None]; L = B(L, 9) * (1 - near) + B(L, 2.2) * near
L = L * .45 + B(L, 70) * .55; L = L * (1 + .10 * near); weave = B(np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32), 1.0); L += weave[..., None] * 8 * near
ed = np.clip((yy - (HOR - 16)) / 30, 0, 1); ed = (ed * ed * (3 - 2 * ed))[..., None]; o = bg * (1 - ed) + L * ed; o = 255 * np.clip(o / 255, 0, 1) ** .72; o = o * np.float32([.89, .985, 1.06]); t = np.clip(1 - yy / 420, 0, 1)[..., None] ** .8 * .62; o = o * (1 - t) + np.float32([222, 240, 254]) * t
cv2.imwrite(D + 'scena.png', np.clip(o, 0, 255).astype(np.uint8))

# oak stand for the phone: real wood from our own table photo
w_ = cv2.imread(W1 + 'table/ruka2/b-prvi.png').astype(np.float32)[335:560, 690:750]; w_ = cv2.rotate(w_.astype(np.uint8), cv2.ROTATE_90_CLOCKWISE).astype(np.float32); w_ = cv2.resize(w_, (760, 118), interpolation=cv2.INTER_CUBIC); w_ = 255 * np.clip(w_ / 255, 0, 1) ** .66 * np.float32([.86, .98, 1.10]); yy = np.linspace(0, 1, 118)[:, None, None]; w_ = w_ * (1.10 - .34 * yy); rg = np.random.default_rng(9).normal(0, 1, (118, 760)).astype(np.float32); gr = cv2.GaussianBlur(rg, (0, 0), sigmaX=46, sigmaY=.7) * 9 + cv2.GaussianBlur(rg[::-1], (0, 0), sigmaX=12, sigmaY=.6) * 3; w_ = B(w_, 9) + gr[..., None] * np.float32([.8, .95, 1.1]) * 9; top_ = w_[20:60][::-1] * 1.22 + 10; cv2.imwrite(D + 'stand-top.png', np.clip(top_, 0, 255).astype(np.uint8)); w_[:4] = np.minimum(w_[:4] * 1.25 + 12, 255)
cv2.imwrite(D + 'stand.png', np.clip(w_, 0, 255).astype(np.uint8))
