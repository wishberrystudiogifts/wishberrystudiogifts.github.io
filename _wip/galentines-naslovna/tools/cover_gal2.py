"""Galentine's COVER 2 (30 Dec 2026): a woman's hand holds the phone at a get-together with her friends, her finger is about to tap; on the screen the REAL page
(frames_gal.js, VH=810 DSF=3, arrival 2.9 s): the heart balloon holds the red envelope by its ribbon. Our page is projected onto the blank white screen of our own
photograph (HF Z-Image, src/G-naslovna-foto-*.webp) and takes its light. Then the product's name and one reply of a guest as a small card.
usage: cover_gal2.py PHOTO FRAME.png OUT.jpg VARIANT(A|B|C) FONTS_DIR"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from quad import screen_mask, quad_of
photo, frame, out, V, FD = sys.argv[1:6]
CFG = {  # crop of the photo (x0, y0, width; 4:3), glass tint, title colours, veil, where the balloon behind begins (photo x)
 'A': dict(crop=(150, 120, 1420), tint=(1.0, .985, .955), title=(196, 30, 48), sub=(120, 24, 36), glow=(255, 250, 244), veil=None, stop=880),
 'B': dict(crop=(20, 0, 1420), tint=(1.0, .97, .92), title=(255, 244, 232), sub=(255, 220, 204), glow=(20, 10, 6), veil=(22, 12, 8), stop=1130),
 'C': dict(crop=(110, 20, 1420), tint=(.985, 1.0, .975), title=(255, 251, 244), sub=(255, 240, 230), glow=(34, 46, 38), veil=(44, 58, 48), stop=1190),
}[V]
ph = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = ph.shape[:2]
m, g = screen_mask(ph.astype(np.uint8)); quad = quad_of(m); quad = quad.mean(0) + (quad - quad.mean(0)) * 1.012
fr = Image.open(frame).convert('RGB'); CW = 936; CH = round(CW / .4815); fr = fr.crop((104, 93, 104 + CW, 93 + CH))      # the balloon and the envelope fill the screen; the seal sits just above the finger
sc = np.asarray(fr, np.float32); sh, sw = sc.shape[:2]; K = 3
big = cv2.resize(ph, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), quad * K)
warp = cv2.warpPerspective(sc, Mx, (W * K, H * K), flags=cv2.INTER_AREA)
md = cv2.dilate(m, np.ones((5, 5), np.uint8))
mk = cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(md.astype(np.float32), (0, 0), 1.6), (W * K, H * K), interpolation=cv2.INTER_CUBIC), (0, 0), K * .9)
mk = cv2.GaussianBlur(np.clip((mk - .5) * 9 + .5, 0, 1), (0, 0), K * .45)[..., None]
lum = cv2.resize(cv2.GaussianBlur(g.astype(np.float32), (0, 0), 25), (W * K, H * K))[..., None] / 255.
warp = cv2.GaussianBlur(warp, (0, 0), K * .40)
scr = warp * (.90 + .10 * lum) * np.array(CFG['tint'], np.float32) + 6
yy = np.linspace(0, 1, H * K, dtype=np.float32)[:, None, None]; xx = np.linspace(0, 1, W * K, dtype=np.float32)[None, :, None]
scr = scr + np.clip(1 - np.abs((xx * .6 + yy * .8) - .50) / .11, 0, 1) * 10                      # one soft band of the room's light on the glass
res = big * (1 - mk) + scr * mk; res = cv2.GaussianBlur(res, (0, 0), .7); res += np.random.default_rng(3).normal(0, 1.5, res.shape[:2])[..., None]
x0, y0, cw = CFG['crop']; chh = round(cw * .75); assert y0 + chh <= H and x0 + cw <= W; res = res[y0 * K:(y0 + chh) * K, x0 * K:(x0 + cw) * K]
OW, OH = 2700, 2025; im = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS)
im.save(out.replace('.jpg', '-bez-natpisa.jpg'), quality=92)
# ---- the name of the product and a guest's reply
def F(n, s):
    if isinstance(n, int):                                       # Figtree is one variable file: n = weight
        f = ImageFont.truetype(os.path.join(FD, 'Figtree[wght].ttf'), s); f.set_variation_by_axes([n]); return f
    return ImageFont.truetype(os.path.join(FD, n), s)
SHR = 'Shrikhand-Regular.ttf'; FG7 = 700; FG6 = 600
k = OW / cw; P = (quad - np.float32([x0, y0])) * k                      # the screen's corners in the picture
ptop = min(P[0][1], P[1][1]) - 34; pleft = lambda y: P[0][0] + (P[3][0] - P[0][0]) * (y - P[0][1]) / (P[3][1] - P[0][1]) - 40
if CFG['veil']:
    v = Image.new('L', (OW, OH), 0); dv = ImageDraw.Draw(v)
    for y in range(0, 620): dv.line((0, y, OW, y), fill=round(118 * (1 - y / 620) ** 1.2))
    v2 = Image.new('L', (OW, OH), 0); dv = ImageDraw.Draw(v2)
    for x in range(0, 1200): dv.line((x, 0, x, 1100), fill=round(92 * (1 - x / 1200) ** 1.2))
    v2 = Image.composite(v2, Image.new('L', (OW, OH), 0), Image.linear_gradient('L').resize((OW, OH)).point(lambda p: 255 if p < 100 else max(0, 255 - (p - 100) * 5)))
    im.paste(Image.new('RGB', (OW, OH), CFG['veil']), (0, 0), Image.fromarray(np.maximum(np.asarray(v), np.asarray(v2))))
txt = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); X = 372           # 372 = inside the square crop of the thumbnail too
def spaced(x, y, t, f, fill, sp):
    for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='ls'); x += d.textlength(ch, font=f) + sp
def swidth(t, f, sp): return sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1)
maxw = (CFG['stop'] - x0) * k - X - 50; s1 = 300
while d.textlength('Galentine\u2019s', font=F(SHR, s1)) > maxw or s1 * .80 + 86 > ptop - 30: s1 -= 2
base1 = 86 + s1 * .78; d.text((X - 6, base1), 'Galentine\u2019s', font=F(SHR, s1), fill=CFG['title'] + (255,), anchor='ls')
s2 = 96; y2 = base1 + 150
while swidth('INVITATION', F(FG7, s2), s2 * .2) > pleft(max(y2, ptop + 40)) - X - 30: s2 -= 2
spaced(X, y2, 'INVITATION', F(FG7, s2), CFG['title'] + (255,), s2 * .2)
s3 = 44; L3 = ['ANIMATED', 'OPENS ON HER PHONE', '+ YOUR GUEST LIST']
while max(swidth(t, F(FG7, s3), 7) for t in L3) > pleft(y2 + 330) - X - 40: s3 -= 1
for i, t in enumerate(L3): spaced(X + 2, y2 + 112 + i * s3 * 1.62, t, F(FG7, s3), CFG['sub'] + (255,), 7)
gl = txt.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda p: min(255, round(p * (1.0 if CFG['veil'] else 1.5))))
im.paste(Image.new('RGB', (OW, OH), CFG['glow']), (0, 0), gl); im.paste(txt, (0, 0), txt)
print('title', s1, 'invitation', s2, 'sub', s3, 'phone top', round(ptop))
# the reply card (what the host gets): "Who's bringing what" from the real guest list
cw_, ch_ = 930, 250; S = 3; CS = .72; cx = X; cy = 1700
card = Image.new('RGBA', (cw_ * S, ch_ * S), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
dc.rounded_rectangle((0, 0, cw_ * S - 1, ch_ * S - 1), radius=58 * S, fill=(255, 252, 248, 247))
dc.ellipse((40 * S, 55 * S, 180 * S, 195 * S), fill=(200, 34, 50, 255))
hx, hy, r = 110 * S, 122 * S, 27 * S                                                    # a small white heart
dc.ellipse((hx - 2 * r + 4 * S, hy - r - 6 * S, hx + 4 * S, hy + r - 6 * S), fill='white'); dc.ellipse((hx - 4 * S, hy - r - 6 * S, hx + 2 * r - 4 * S, hy + r - 6 * S), fill='white')
dc.polygon([(hx - 2 * r + 7 * S, hy + 4 * S), (hx + 2 * r - 7 * S, hy + 4 * S), (hx, hy + 2 * r + 2 * S)], fill='white')
dc.text((215 * S, 52 * S), 'Maya & Jess are coming!', font=F(FG7, 58 * S), fill=(52, 22, 28, 255), anchor='la')
dc.text((215 * S, 138 * S), 'bringing prosecco for mimosas', font=F(FG6, 47 * S), fill=(150, 60, 72, 255), anchor='la')
cw_, ch_ = round(cw_ * CS), round(ch_ * CS); card = card.resize((cw_, ch_), Image.LANCZOS)
shd = Image.new('RGBA', (cw_ + 240, ch_ + 240), (0, 0, 0, 0)); ImageDraw.Draw(shd).rounded_rectangle((120, 140, 120 + cw_, 140 + ch_), radius=46, fill=(30, 10, 10, 120)); shd = shd.filter(ImageFilter.GaussianBlur(34))
im.paste(shd, (cx - 120, cy - 120), shd); im.paste(card, (cx, cy), card)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((OW - OH) // 2, 0, (OW - OH) // 2 + OH, OH)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
print('ok', V, quad.round(0).tolist())
