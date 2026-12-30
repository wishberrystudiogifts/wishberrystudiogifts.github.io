#!/usr/bin/env python3
"""Cover of the WEDDING WEBSITE listing (30 Dec 2026): the photographed laptop + phone + gloved hand with the envelope (cover2/src/C-…301203.webp),
with OUR real pages projected onto both blank screens, OUR S·L seal over the generated one, and the product's name over the sky.
  cover_site.py quads PHOTO                                   -> prints both screen quads and their aspect (for the size of the screenshots)
  cover_site.py make PHOTO PHONE.png LAPTOP.png OUT.jpg [x0,y0,x1,y1 crop of the photo] [--plain]
PHONE.png / LAPTOP.png: screenshots of the real guest page (the phone one gets a status bar here).  Same family look as the Save the Date cover (cover_std_e.py)."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, '..', 'fonts-ttf')
mode, photo = sys.argv[1:3]
ph = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = ph.shape[:2]; g = ph.min(2)
n, lab, st, _ = cv2.connectedComponentsWithStats((g > 236).astype(np.uint8), 8); order = 1 + np.argsort(st[1:, cv2.CC_STAT_AREA])[::-1]
LAP, PHN = [(lab == k).astype(np.uint8) for k in order[:2]]

def fit(pts): vx, vy, px, py = cv2.fitLine(np.asarray(pts, np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel(); return np.array([px, py]), np.array([vx, vy])
def meet(a, b): (p, d), (q, e) = a, b; t = np.linalg.solve(np.array([d, -e]).T, q - p); return p + d * t[0]
def quad_of(m, rows=(.2, .8), cols=(.2, .8), lrows=None, bcols=None, tcols=None):
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); fy = lambda a: int(y0 + a * (y1 - y0)); fx = lambda a: int(x0 + a * (x1 - x0))
    def v(first, rr): return fit([((np.nonzero(m[y])[0][0] if first else np.nonzero(m[y])[0][-1]), y) for y in range(fy(rr[0]), fy(rr[1]), 3)])
    def h(first, cc):      # cc: one (from, to) share of the width, or several (the phone's top side is read left and right of the camera notch)
        cc = cc if isinstance(cc[0], tuple) else (cc,); return fit([(x, (np.nonzero(m[:, x])[0][0] if first else np.nonzero(m[:, x])[0][-1])) for a_, b_ in cc for x in range(fx(a_), fx(b_), 2)])
    L, R, T, B = v(True, lrows or rows), v(False, rows), h(True, tcols or cols), h(False, bcols or cols)
    q = np.float32([meet(L, T), meet(R, T), meet(R, B), meet(L, B)]); return q
# the phone stands in front of the laptop's lower left corner: the laptop's left side is read above the phone, its bottom side to the right of it
QL = quad_of(LAP, lrows=(.08, .45), bcols=(.25, .9), tcols=(.1, .9)); QP = quad_of(PHN, rows=(.12, .9), tcols=((.10, .19), (.72, .84)), bcols=(.18, .9))
def asp(q): return ((np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2) / ((np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2)
if mode == 'quads': print('laptop', QL.round(1).tolist(), 'aspect %.4f' % asp(QL)); print('phone', QP.round(1).tolist(), 'aspect %.4f' % asp(QP)); sys.exit()

phone_png, laptop_png, out = sys.argv[3:6]; crop = [float(v) for v in sys.argv[6].split(',')] if len(sys.argv) > 6 and ',' in sys.argv[6] else [0, 0, W, H]; plain = '--plain' in sys.argv

# 1) our seal over the generated one (the photo's wax carries a made-up mark)
hs = cv2.cvtColor(ph.astype(np.uint8), cv2.COLOR_RGB2HSV); mm = ((hs[..., 1] < 125) & (hs[..., 2] > 150) & (hs[..., 0] > 10) & (hs[..., 0] < 42)).astype(np.uint8); box = np.zeros_like(mm); box[1000:1130, 1010:1180] = 1; mm *= box
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(mm, 8); k = 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA])); sx, sy, sw, sh, _ = st2[k]; scx, scy = sx + sw / 2, sy + sh / 2; tone = ph[lab2 == k].mean(0); print('generated seal', sx, sy, sw, sh)
S = cv2.cvtColor(cv2.imread(os.path.join(HERE, '..', 'table', 'art', 'seal-SL.webp'), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)
K = 3; big = cv2.resize(ph, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
tw, th = int(sw * 1.13 * K), int(sh * 1.17 * K); s = cv2.resize(S, (tw, th), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(s[..., 3], (0, 0), K * .5)[..., None] / 255
col = s[..., :3] * (tone / s[..., :3][s[..., 3] > 230].mean(0)); col = cv2.GaussianBlur(col, (0, 0), K * .45)
X0, Y0 = int(scx * K - tw / 2), int(scy * K - th / 2 - .6 * K)
shd = np.zeros((H * K, W * K), np.float32); cv2.ellipse(shd, (int(scx * K - 1 * K), int(scy * K + 3 * K)), (tw // 2, th // 2), 0, 0, 360, 1, -1); shd = cv2.GaussianBlur(shd, (0, 0), K * 2.0)[..., None]; big = big * (1 - .28 * shd)
big[Y0:Y0 + th, X0:X0 + tw] = big[Y0:Y0 + th, X0:X0 + tw] * (1 - a) + col * a

# 2) our pages on the two screens
def status(shot):      # the phone's status bar above the page
    w, h = shot.size; k = w / 780; b = round(96 * k); im = Image.new('RGB', (w, h + b)); im.paste(shot.crop((0, 0, w, 6)).resize((w, b)), (0, 0)); im.paste(shot, (0, b)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', round(34 * k)); d.text((70 * k, 50 * k), '9:41', font=f, fill='white', anchor='lm')
    for i in range(4): d.rounded_rectangle(((592 + i * 11) * k, (62 - 5 * i - 6) * k, (598 + i * 11) * k, 64 * k), 2 * k, fill='white')
    d.rounded_rectangle((658 * k, 40 * k, 708 * k, 64 * k), 7 * k, outline='white', width=max(2, round(2 * k))); d.rounded_rectangle((662 * k, 44 * k, 700 * k, 60 * k), 4 * k, fill='white'); return im
lum = cv2.resize(cv2.GaussianBlur(g, (0, 0), 25), (W * K, H * K))[..., None] / 255.
xx = np.linspace(0, 1, W * K, dtype=np.float32)[None, :, None]; yy = np.linspace(0, 1, H * K, dtype=np.float32)[:, None, None]
def project(big, m, quad, shot, grow, soft, glare_at):
    sc = np.asarray(shot.convert('RGB')).astype(np.float32); sh_, sw_ = sc.shape[:2]; q = quad.mean(0) + (quad - quad.mean(0)) * grow
    warp = cv2.warpPerspective(sc, cv2.getPerspectiveTransform(np.float32([[0, 0], [sw_, 0], [sw_, sh_], [0, sh_]]), q * K), (W * K, H * K), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)      # the page's own edge fills any hair of the screen the quad misses (fresh eye: a pale sliver in the laptop's lower right corner)
    md = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((5, 5), np.uint8))
    mk = cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(md.astype(np.float32), (0, 0), 1.6), (W * K, H * K), interpolation=cv2.INTER_CUBIC), (0, 0), K * .9); mk = cv2.GaussianBlur(np.clip((mk - .5) * 9 + .5, 0, 1), (0, 0), K * .45)[..., None]
    warp = cv2.GaussianBlur(warp, (0, 0), K * soft)       # a screen in a photograph is never sharper than the device around it
    scr = warp * (.90 + .10 * lum) * np.array([1.0, .987, .965], np.float32) + 6
    scr = scr + np.clip(1 - np.abs((xx * .6 + yy * .8) - glare_at) / .11, 0, 1) * 10                                   # one soft band of sky on the glass
    return big * (1 - mk) + scr * mk
big = project(big, LAP, QL, Image.open(laptop_png), 1.014, .40, .50)
big = project(big, PHN, QP, status(Image.open(phone_png)), 1.014, .36, .47)
res = cv2.GaussianBlur(big, (0, 0), .7); res += np.random.default_rng(3).normal(0, 1.5, res.shape[:2])[..., None]
a_, b_, c_, d_ = [int(v * K) for v in crop]; res = res[b_:d_, a_:c_]
im = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).resize((2700, 2025), Image.LANCZOS)

# 3) the product's name over the sky (as on the Save the Date cover)
if not plain:
    TW, TH = 2700, 2025; TITLE = lambda s_: ImageFont.truetype(os.path.join(FD, 'della-respira-latin-400-normal.ttf'), s_); IV = (253, 247, 236)
    veil = Image.new('L', (TW, TH), 0); dv = ImageDraw.Draw(veil)
    for y in range(0, 470): dv.line((0, y, TW, y), fill=round(180 * (1 - y / 470) ** 1.05))
    im.paste(Image.new('RGB', (TW, TH), (18, 17, 26)), (0, 0), veil)
    txt = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    def spaced(cx, y, t, f, fill, sp):
        w = sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1); x = cx - w / 2
        for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='ls'); x += d.textlength(ch, font=f) + sp
    T1, T2 = os.environ.get('T1', 'WEDDING WEBSITE'), os.environ.get('T2', 'ANIMATED INVITATION  ·  RSVP  ·  SAVE THE DATE')
    # both lines stay inside the middle square (Etsy also shows a square crop): the name is 1,9xx px wide, not the full 2,700
    spaced(TW / 2, 222, T1, TITLE(170), IV + (255,), 7)
    f2 = TITLE(int(os.environ.get('T2S', 62))); w2 = sum(d.textlength(ch, font=f2) for ch in T2) + 6 * (len(T2) - 1); x = TW / 2 - w2 / 2
    for ch in T2: d.text((x, 332), ch, font=f2, fill=(255, 232, 210, 255), anchor='ls', stroke_width=1, stroke_fill=(255, 232, 210, 255)); x += d.textlength(ch, font=f2) + 6      # a hair bolder: it has to survive the small view
    shw = txt.split()[3].filter(ImageFilter.GaussianBlur(13)).point(lambda v: min(255, round(v * .85))); im.paste(Image.new('RGB', (TW, TH), (8, 8, 12)), (0, 0), shw); im.paste(txt, (0, 0), txt)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((2700 - 2025) // 2, 0, (2700 - 2025) // 2 + 2025, 2025)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
print('laptop', QL.round(1).tolist(), 'phone', QP.round(1).tolist())
