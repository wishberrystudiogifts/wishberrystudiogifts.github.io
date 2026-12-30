"""Galentine's COVER 3 (30 Dec 2026, after the fresh eye: "publish the evening one; make the offer readable at thumbnail size, simplify the hands, seat the
screen, lift the background"). The evening photograph (src/G-naslovna-foto-B-301242.webp, HF Z-Image, seed 301242): a woman's hand holds the phone at a girls' night,
her finger is on the envelope. On the screen the REAL page (frames_gal.js, VH=810 DSF=3, arrival 2.9 s). The name and the offer stand ABOVE the phone
(the photo is extended upwards over the blurred wall), and the guest's reply is a speech bubble that comes out of the phone: "Count me in!" is the page's own button.
usage: cover_gal3.py PHOTO FRAME.png OUT.jpg FONTS_DIR"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from quad import screen_mask, quad_of
photo, frame, out, FD = sys.argv[1:5]
PAD = 175; X0, Y0, CW = 20, 5, 1560                       # rows added above; the crop of the extended photo (4:3)
ph0 = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB).astype(np.float32); H0, W = ph0.shape[:2]
m0, g0 = screen_mask(ph0.astype(np.uint8)); quad = quad_of(m0)
# 1) one nail too many (fresh eye: "another red nail at the bottom right; at a glance one hand with too many fingers"): the nail of the curled finger under the phone becomes skin
for bx in ((1205, 915, 1330, 1030), (640, 940, 770, 1060)):                   # the curled finger at the bottom right; the fingertip under the phone's left corner
    reg = ph0[bx[1]:bx[3], bx[0]:bx[2]]; nail = ((reg[..., 1] < .36 * reg[..., 0]) & (reg[..., 0] > 26)).astype(np.uint8)
    nail = cv2.dilate(cv2.morphologyEx(nail, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((11, 11), np.uint8))
    fix = cv2.inpaint(reg.astype(np.uint8), nail * 255, 11, cv2.INPAINT_TELEA).astype(np.float32); soft = cv2.GaussianBlur(nail.astype(np.float32), (0, 0), 2)[..., None]
    ph0[bx[1]:bx[3], bx[0]:bx[2]] = cv2.GaussianBlur(fix, (0, 0), 2.4) * soft + reg * (1 - soft)
# 2) the room: the left side lifted and turned a little towards rose, so that the friends and the glasses read as a party (not over the hands or the phone)
xs = np.arange(W, dtype=np.float32)[None, :]; ys = np.arange(H0, dtype=np.float32)[:, None]
wl = np.clip((560 - xs) / 260 + np.clip((ys - 600) / 500, 0, 1) * .35, 0, 1)[..., None] * np.clip((1000 - ys) / 200, 0, 1)[..., None]
ph0 = ph0 * (1 + .34 * wl) + wl * np.array([16, 3, 9], np.float32)
bl = np.exp(-(((xs - 1315) / 250) ** 2 + ((ys - 215) / 270) ** 2) * 1.1)[..., None]; soft = cv2.GaussianBlur(ph0, (0, 0), 5)
ph0 = ph0 * (1 - bl) + (soft * .80 + np.array([4, 2, 3], np.float32)) * bl
hand = np.clip((xs - 520) / 200, 0, 1)[..., None] * np.clip((ys - 150) / 150, 0, 1)[..., None]          # roughly where the phone and the hands are: left as photographed
ph0 = ph0 * (1 + .07 * (1 - hand)) * (1 - (1 - hand) * (1 - np.array([1.03, .99, 1.02], np.float32))) + (1 - hand) * np.array([6, 1, 5], np.float32)
# 3) more wall above: the top rows of the blurred wall are drawn out upwards (nothing in them but the wall and the curtain)
top = cv2.GaussianBlur(ph0[:26], (0, 0), 6).mean(0, keepdims=True); grad = np.linspace(.90, 1, PAD, dtype=np.float32)[:, None, None]
ext = np.repeat(top, PAD, 0) * grad; ext = cv2.GaussianBlur(ext, (0, 0), 9)
ph = np.concatenate([ext, ph0], 0); ph[PAD - 30:PAD + 30] = cv2.GaussianBlur(ph, (0, 0), 7)[PAD - 30:PAD + 30]
H = H0 + PAD; quad = quad + np.float32([0, PAD]); m = np.concatenate([np.zeros((PAD, W), np.uint8), m0], 0); g = ph.min(2)
qc = quad.mean(0) + (quad - quad.mean(0)) * 1.017
# ---- the screen: the real page; the edge is the fitted straight screen (round corners), the photo's white only cuts out what lies over it (finger, speaker)
fr = Image.open(frame).convert('RGB'); CWs = 860; CHs = round(CWs / .4815); fr = fr.crop((128, 58, 128 + CWs, 58 + CHs))      # closer (fresh eye 2: "the finger misses the envelope"): the nail now lies on the envelope, under the seal
sc = np.asarray(fr, np.float32); sh, sw = sc.shape[:2]; K = 3
big = cv2.resize(ph, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), qc * K)
warp = cv2.warpPerspective(sc, Mx, (W * K, H * K), flags=cv2.INTER_AREA)
rr = Image.new('L', (sw, sh), 0); ImageDraw.Draw(rr).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=round(sw * .125), fill=255)
geo = cv2.warpPerspective(np.asarray(rr, np.float32) / 255., Mx, (W * K, H * K), flags=cv2.INTER_LINEAR)
occ = cv2.resize(cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2.0), (W * K, H * K), interpolation=cv2.INTER_CUBIC)
occ = np.clip((occ - .5) * 7 + .5, 0, 1); mk = cv2.GaussianBlur(geo * occ, (0, 0), K * .5)[..., None]
warp = cv2.GaussianBlur(warp, (0, 0), K * .42)
yy = np.linspace(0, 1, H * K, dtype=np.float32)[:, None, None]; xx = np.linspace(0, 1, W * K, dtype=np.float32)[None, :, None]
scr = warp * .90 * np.array([1.0, .955, .90], np.float32) + 5                                         # a phone in a candlelit room: warmer and a little dimmer
scr = scr + np.clip(1 - np.abs((xx * .62 + yy * .78) - .455) / .075, 0, 1) * np.array([30, 23, 14], np.float32)   # the string lights' glow on the glass
scr = scr + np.clip(1 - np.abs((xx * .62 + yy * .78) - .60) / .03, 0, 1) * np.array([8, 6, 4], np.float32)
near = cv2.GaussianBlur(geo * (1 - occ), (0, 0), K * 4.5)[..., None]; cut = (geo[..., None] > .98) * yy.clip(0, 1) * 0 + 1
scr = scr * (1 - .42 * np.clip(near * 1.6, 0, 1) * (yy > (qc[:, 1].min() + .25 * (qc[:, 1].max() - qc[:, 1].min())) / H))     # the finger's soft contact shadow on the glass (not under the speaker)
res = big * (1 - mk) + scr * mk
# the screen lights what is near it: fingers, thumb, the bezel
spill = cv2.GaussianBlur(scr * mk, (0, 0), K * 16)                      # (already weighted by the screen's area)
res = res + spill * .20 * (1 - mk)
res = cv2.GaussianBlur(res, (0, 0), .7); res += np.random.default_rng(3).normal(0, 1.6, res.shape[:2])[..., None]
CHH = round(CW * .75); assert Y0 + CHH <= H and X0 + CW <= W, (Y0 + CHH, H)
res = res[Y0 * K:(Y0 + CHH) * K, X0 * K:(X0 + CW) * K]
OW, OH = 2700, 2025; im = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS); im.save(out.replace('.jpg', '-bez-natpisa.jpg'), quality=92)
k = OW / CW; P = (qc - np.float32([X0, Y0])) * k; ptop = min(P[0][1], P[1][1]) - 36
# ---- words
def F(n, s):
    if isinstance(n, int): f = ImageFont.truetype(os.path.join(FD, 'Figtree[wght].ttf'), s); f.set_variation_by_axes([n]); return f
    return ImageFont.truetype(os.path.join(FD, n), s)
v = Image.new('L', (OW, OH), 0); dv = ImageDraw.Draw(v)
for y in range(0, 760): dv.line((0, y, OW, y), fill=round(150 * (1 - y / 760) ** 1.25))
im.paste(Image.new('RGB', (OW, OH), (20, 10, 8)), (0, 0), v)
txt = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); X = 372; CREAM = (255, 245, 233); ROSE = (255, 205, 196)
def spaced(x, y, t, f, fill, sp):
    for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='ls'); x += d.textlength(ch, font=f) + sp
def swidth(t, f, sp): return sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1)
S1 = 292; d.text((X - 8, 318), 'Galentine\u2019s', font=F('Shrikhand-Regular.ttf', S1), fill=CREAM + (255,), anchor='ls')
w1 = d.textlength('Galentine\u2019s', font=F('Shrikhand-Regular.ttf', S1)) - 14
S2 = 184; spaced(X, 318 + 178, 'INVITATION', F(800, S2), CREAM + (255,), S2 * .13)
S3 = 90; spaced(X + 2, 318 + 178 + 116, 'ANIMATED  \u00b7  WITH RSVP LIST', F(800, S3), (255, 214, 204, 255), S3 * .10)
assert 318 + 178 + 116 + 10 < ptop, (ptop,)
gl = txt.split()[3].filter(ImageFilter.GaussianBlur(15)).point(lambda p: min(255, round(p * .95))); im.paste(Image.new('RGB', (OW, OH), (16, 8, 6)), (0, 0), gl); im.paste(txt, (0, 0), txt)
# ---- the guest's reply comes out of the phone
S = 3; bw, bh = 640, 190; pl = lambda y: P[0][0] + (P[3][0] - P[0][0]) * (y - P[0][1]) / (P[3][1] - P[0][1])
by = 1610; bx_ = X; tipx, tipy = round(pl(by + 100)) - 30, by + 100
b = Image.new('RGBA', ((bw + 140) * S, bh * S), (0, 0, 0, 0)); db = ImageDraw.Draw(b); WH = (255, 250, 245, 250)
db.rounded_rectangle((0, 0, bw * S - 1, bh * S - 1), radius=66 * S, fill=WH)
db.polygon([((bw - 8) * S, 58 * S), ((bw - 8) * S, 138 * S), ((tipx - bx_) * S, (tipy - by) * S)], fill=WH)
db.text((46 * S, 34 * S), 'Count me in!', font=F(800, 100 * S), fill=(176, 26, 44, 255), anchor='la')
# (fresh eye 2: the second line was dead weight at thumbnail size; only the page's own button stays)
b = b.resize((bw + 140, bh), Image.LANCZOS); sd = Image.new('RGBA', (b.width + 240, b.height + 240), (0, 0, 0, 0)); sd.paste((20, 6, 4, 150), (120, 138), b.split()[3]); sd = sd.filter(ImageFilter.GaussianBlur(30))
im.paste(sd, (bx_ - 120, by - 120), sd); im.paste(b, (bx_, by), b)
im.save(out, quality=93); im.resize((900, 675), Image.LANCZOS).save(out.replace('.jpg', '-900.jpg'), quality=88); im.resize((190, 143), Image.LANCZOS).save(out.replace('.jpg', '-190.jpg'), quality=90)
im.crop(((OW - OH) // 2, 0, (OW - OH) // 2 + OH, OH)).resize((190, 190), Image.LANCZOS).save(out.replace('.jpg', '-sq190.jpg'), quality=90)
print('ok ptop', round(ptop), 'title width', round(w1), 'tail', tipx, tipy)
