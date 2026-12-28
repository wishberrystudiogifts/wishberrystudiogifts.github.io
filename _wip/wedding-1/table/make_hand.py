"""The waiter's hand as two still pictures (28 Dec 2026): hand-back.webp (the whole empty hand, sleeve carried on to the right) and hand-thumb.webp (only what lies in front of the envelope).
Source: ruka4/ruka-281411.webp (Z-Image-Turbo, seed 281411, 1728 x 1296), cut-out ruka4/obris.png (isnet-general-use). The page moves them; nothing here is ever half transparent inside its outline.
Usage: make_hand.py OUTDIR      hand coordinates: pixels of the source picture; the card's right edge is x = 915"""
import cv2, numpy as np, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ruka4'); OUT = sys.argv[1]; EXT, S = 2100, .8
im = cv2.imread(D + '/ruka-281411.webp').astype(np.float32); a = cv2.imread(D + '/obris.png', 0).astype(np.float32) / 255; H, W = a.shape
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
sm = lambda x, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((x - lo) / (hi - lo), 0, 1))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
a = sm(a, .30, .80)
orange = im[..., 2] - im[..., 0]                                            # the card: far from white
card = sm(B(orange, .8), 38, 62) * (xx < 921); body = (card < .5) & (a > .5) & (xx < 918) & (yy > 540) & (yy < 668)
n, lab, st, _ = cv2.connectedComponentsWithStats(body.astype(np.uint8)); k = max(range(1, n), key=lambda i: st[i, 4]); thumb = cv2.morphologyEx((lab == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cn = max(cv2.findContours(thumb, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len); thumb = cv2.drawContours(np.zeros((H, W), np.uint8), [cn], -1, 1, -1).astype(np.float32); th = sm(B(thumb, 1.6), .42, .78)
# the glove is white: whatever orange the card threw on it goes
grey = im @ np.float32([.114, .587, .299]); warm = np.clip((orange - 6) / 26, 0, 1)[..., None] * (xx < 1010)[..., None]; g = im * (1 - warm) + (grey[..., None] * np.float32([1.0, .985, .985]) * (1 + .06 * warm)) * warm
# the forefinger behind the card: from the knuckle at the card's edge round to its own tip under the card
pts = np.float32([[930, 452], [905, 455], [872, 466], [838, 490], [812, 528], [797, 575], [791, 630], [791, 690], [794, 745], [799, 790], [806, 822], [820, 840], [836, 845], [858, 838], [876, 822], [886, 800], [900, 800], [930, 800]])
t = np.arange(len(pts)); f = np.linspace(0, len(pts) - 1, 400); w = lambda c: np.interp(f, t, B(pts[:, c:c + 1], .8).ravel()); poly = np.stack([w(0), w(1)], 1); fill = np.zeros((H, W), np.uint8); cv2.fillPoly(fill, [np.round(poly * 8).astype(np.int32)], 1, cv2.LINE_8, 3)
hole = (fill > 0) & (((orange > 24) & (xx < 921)) | (a < .6)) & (yy < 803) & (thumb < 1); hole = cv2.dilate(hole.astype(np.uint8), np.ones((5, 5), np.uint8)) * (xx < 922) * (fill > 0) > 0
d = cv2.distanceTransform(fill, cv2.DIST_L2, 5); lx = np.interp(yy[:, 0], [452, 490, 575, 690, 800, 845], [905, 838, 797, 791, 800, 836])[:, None]; u = np.clip((xx - lx) / 96, 0, 1.4)      # across the finger, from its outer side
shade = 233 + 20 * np.sin(np.clip(u, 0, 1) * np.pi * .82 + .25) - 40 * sm(u, .90, 1.2) - 46 * sm(-d, -9, 0) - 6 * sm(yy, 600, 700); shade -= 24 * np.exp(-((yy - 676 - (xx - 850) * .06) / 20) ** 2) * (yy > 640)       # the thumb's own shade on it
tex = grey[600:760, 1150:1330]; tex = tex - B(tex, 7); tex = np.tile(np.vstack([np.hstack([tex, tex[:, ::-1]]), np.hstack([tex, tex[:, ::-1]])[::-1]]), (5, 6))[:H, :W]
seam = -26 * np.exp(-((u - .72 - .05 * np.sin(yy / 40)) / .022) ** 2) + 10 * np.exp(-((u - .76 - .05 * np.sin(yy / 40)) / .02) ** 2); new = (shade + tex * .9 + seam)[..., None] * np.float32([1.0, .985, .985])
# it meets the photographed parts without a step: the difference at the seam fades out over the new part
sg = cv2.GaussianBlur(g, (0, 0), 2.0); dr = (sg[:, 926] - cv2.GaussianBlur(new.astype(np.float32), (0, 0), 2.0)[:, 920]); dr = np.clip(dr, -26, 26); dr[(yy[:, 0] > 535) & (yy[:, 0] < 668)] = 0; dr = cv2.GaussianBlur(dr[:, None], (0, 0), 5)[:, 0]
new = new + dr[:, None] * np.exp(-np.clip(922 - xx, 0, None) / 26)[..., None]; db = sg[809] - cv2.GaussianBlur(new.astype(np.float32), (0, 0), 2.0)[800]; db[(xx[0] < 802) | (xx[0] > 912)] = 0; db = cv2.GaussianBlur(db[:, None], (0, 0), 5)[:, 0]; new = new + db[None] * np.exp(-np.clip(803 - yy, 0, None) / 34)[..., None]
g = np.where(hole[..., None], new, g); strip_ = (np.abs(xx - 919) < 6) & (yy > 455) & (yy < 800); sg = cv2.GaussianBlur(g, (0, 0), 3.0, sigmaY=.6); g = np.where(strip_[..., None], sg, g); strip_ = (np.abs(yy - 803) < 5) & (xx > 806) & (xx < 912); sg = cv2.GaussianBlur(g, (0, 0), .6, sigmaY=3.0); g = np.where(strip_[..., None], sg, g)
full = np.maximum(np.where(xx < 918, 0, a), np.maximum(th, sm(B(fill.astype(np.float32), 1.3), .3, .7))); low = a * (yy > 801) * (card < .5); full = np.maximum(full, low); full[456:800, 900:926] = 1; full[796:806, 806:880] = 1
spot = ((g.mean(2) < 186) & (xx > 912) & (xx < 960) & (yy > 444) & (yy < 500)).astype(np.uint8); g = np.where(cv2.dilate(spot, np.ones((9, 9), np.uint8))[..., None] > 0, cv2.inpaint(np.clip(g, 0, 255).astype(np.uint8), cv2.dilate(spot, np.ones((7, 7), np.uint8)), 6, cv2.INPAINT_TELEA).astype(np.float32), g)
g = np.where(hole[..., None], cv2.bilateralFilter(g.astype(np.float32), 5, 12, 2), g)
# outline colours: taken from inside, so no grey studio and no card is left in the rim
solid = (full > .97) & (cv2.erode((full > .97).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
def bleed(c, m):
    o = np.where(m[..., None], c, 0); done = m.copy(); res = c.copy()
    for s in (1.5, 4, 12): q = B(m.astype(np.float32), s); v = B(o.astype(np.float32), s) / np.maximum(q, 1e-4)[..., None]; t_ = ~done & (q > .01); res = np.where(t_[..., None], v, res); done |= t_
    return res
tip = (sm(-xx, -905, -880) * sm(yy, 796, 806) * (xx > 780))[..., None]; g = g * (1 + .10 * tip)          # the fingertip as light as the finger
g = bleed(g, solid)
# the sleeve goes on
x0 = 1716; L = np.zeros((H, W + EXT, 3), np.float32); A = np.zeros((H, W + EXT), np.float32); L[:, :x0] = g[:, :x0]; A[:, :x0] = full[:, :x0]
strip = g[:, 1500:x0][:, ::-1]; n_ = strip.shape[1]; top = np.argmax(full[:, x0 - 4] > .5); bot = H - np.argmax(full[::-1, x0 - 4] > .5); mid = (top + bot) / 2; h0 = (bot - top) / 2
sl = B(strip, 5) * .8 + strip * .2
for i in range(x0, W + EXT):
    e = i - x0; q_ = 260 * (1 - np.exp(-e / 260)); tp, bt = top - .118 * q_ - .012 * e, bot - .07 * q_ + .05 * max(0, e - 60) * min(1, e / 400); hh = (bt - tp) / 2; y0 = (bt + tp) / 2; p = e % (2 * n_); c = sl[:, p if p < n_ else 2 * n_ - 1 - p]; v = (np.arange(H) - y0) / hh; src = np.clip(mid + v * (h0 - 7), 0, H - 1).astype(np.float32); L[:, i] = cv2.remap(c[:, None], np.zeros((H, 1), np.float32), src[:, None], cv2.INTER_LINEAR)[:, 0]; A[:, i] = np.clip((hh - np.abs(np.arange(H) - y0)) + .5, 0, 1)
ex = np.mgrid[0:H, 0:W + EXT][1]; ey = np.mgrid[0:H, 0:W + EXT][0]; fold = 9 * np.sin((ex + ey * .55) / 61.) * np.sin((ex - ey * .3) / 173. + 1) * sm(ex.astype(np.float32), 1480, 1760); rim = 15 * np.exp(-((ey - (mid - h0) - 26) / 24.) ** 2) * sm(ex.astype(np.float32), 1440, 1600); L += (fold + rim)[..., None] * (ex > 1430)[..., None] * np.float32([1.06, 1, .98])
# evening light: a touch warmer on top, cooler and darker below; the glove stays clearly lighter than the linen
lum = 1.0 - .06 * sm(ey.astype(np.float32), 560, 860); L = L * lum[..., None] * np.float32([.90, .915, .935]); L += np.float32([10, 6, 5]) * (ex > 1400)[..., None] * (L.mean(2) < 70)[..., None]
X0, Y0, X1, Y1 = 770, 400, W + EXT, 980
def save(name, col, al, x1=X1, q=88):
    c, m = col[Y0:Y1, X0:x1], al[Y0:Y1, X0:x1]; N = (round((x1 - X0) * S), round((Y1 - Y0) * S)); m2 = cv2.resize(m, N, interpolation=cv2.INTER_AREA); c2 = cv2.resize(c * m[..., None], N, interpolation=cv2.INTER_AREA) / np.maximum(m2, .02)[..., None]
    cv2.imwrite(OUT + '/%s.png' % name, np.dstack([np.clip(c2, 0, 255), m2 * 255]).round().astype(np.uint8)); from PIL import Image; Image.open(OUT + '/%s.png' % name).save(OUT + '/%s.webp' % name, quality=q, method=6, alpha_quality=100); print(name, N, os.path.getsize(OUT + '/%s.webp' % name) // 1024, 'KB')
save('hand-back', L, A); tm = np.zeros_like(A); bar = np.zeros((H, W), np.uint8); cv2.fillPoly(bar, [np.int32([[905, 549], [918, 548], [960, 539], [1000, 533], [1000, 642], [975, 649], [918, 657], [905, 657]])], 1); tm[:, :W] = np.maximum(th, B(bar.astype(np.float32), 1.) * (xx > 906)) * (xx < 1000); save('hand-thumb', L, tm, 1010)
# the thumb's shade on the paper
s = np.zeros_like(A); s[:, :W] = (xx < 916) * np.clip(.62 * B(np.roll(np.roll(thumb, 9, 0), 5, 1), 9) + .34 * B(np.roll(thumb, 20, 0), 24), 0, .72); Z = np.zeros_like(L) + np.float32([8, 20, 44]); save('hand-shade', Z, s, 1010, 70)
# the arm's own soft shadow on the table
b = cv2.copyMakeBorder(A[Y0:Y1, X0:X1], 160, 160, 160, 0, cv2.BORDER_CONSTANT); b = cv2.resize(b, None, fx=.16, fy=.16, interpolation=cv2.INTER_AREA); b = B(b, 6.5); o = np.zeros(b.shape + (4,), np.uint8); o[..., :3] = (14, 17, 26); o[..., 3] = (b * 255).astype(np.uint8)
from PIL import Image; Image.fromarray(o[..., [2, 1, 0, 3]]).save(OUT + '/hand-shadow.webp', quality=60, method=6); print('hand-shadow', b.shape[::-1], os.path.getsize(OUT + '/hand-shadow.webp') // 1024, 'KB')
