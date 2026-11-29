# Friendsmas "Delivered": pictures for the listing images, composed from the product's own layers (no page needed).
#   python3 listing-assets-delivered.py <gen dir> <build dir> <out dir>
#   box-open.png   the base of the pizza box with the OPEN envelope in it, the invitation half out, the hat on its corner
#   box-closed.png the base with the closed, taped envelope
#   lid.png        the closed lid with the stamp;   env-closed.png / env-open.png  the envelope alone (5x)
# All RGBA with their own soft shadows, at about 2x the scene's pixels.
import sys, numpy as np, cv2
from PIL import Image
GEN, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
E = B + '/env5/'; ES = 5
def L(p): return Image.open(p).convert('RGBA')
def canvas(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def shadow(im, dx, dy, sig, k):
    a = np.asarray(im)[..., 3].astype(np.float32) / 255
    s = cv2.GaussianBlur(np.roll(np.roll(a, dy, 0), dx, 1), (0, 0), sig) * k
    return Image.fromarray(np.dstack([np.zeros(a.shape + (3,), np.uint8), (np.clip(s, 0, 1) * 255).astype(np.uint8)]), 'RGBA')
def place(dst, im, cx, cy, scale=1.0, rot=0.0, sh=None):
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    lay = canvas(*dst.size); lay.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    if sh: dst.alpha_composite(shadow(lay, *sh))
    dst.alpha_composite(lay)
# ---- envelope alone (5x = 1560 x 2150), closed and open (flap up, invitation half out)
W, H = 312 * ES, 430 * ES
closed = canvas(W, H)
for n in ('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp', 'env-tape2.webp', 'env-tape3.webp', 'env-tape4.webp', 'env-tape5.webp', 'env-tape1.webp'): closed.alpha_composite(L(E + n))
closed.save(OUT + '/env-closed.png')
def env_open(face, out_frac=0.62):
    FB = L(E + 'env-flapin.webp'); top = FB.height
    im = canvas(W + 24 * ES, H + top + 900)
    ox, oy = 12 * ES, top + 900
    im.alpha_composite(L(E + 'env-back.webp'), (ox, oy)); im.alpha_composite(FB, (0, oy - top))
    card = L(face); cw = round(281 * ES); ch = round(cw * card.height / card.width); card = card.resize((cw, ch), Image.LANCZOS)
    cy = oy + 424 * ES - ch - round(356 * ES * out_frac)
    lay = canvas(*im.size); lay.paste(card, (ox + (W - cw) // 2, cy)); im.alpha_composite(shadow(lay, 6, 10, 8, 0.35)); im.alpha_composite(lay)
    im.alpha_composite(L(E + 'env-pocket.webp'), (ox, oy))
    return im, (ox + (W - cw) // 2, cy, cw, ch)
for key in 'abc':
    eo, box = env_open(B + '/faces3/face-sample-%s.png' % key)
    if key == 'a':
        hat = L(B + '/props/hat.png'); hw = round(box[2] * 0.42); hat = hat.resize((hw, round(hw * hat.height / hat.width)), Image.LANCZOS)
        lay = canvas(*eo.size); lay.paste(hat, (box[0] - round(hw * 0.34), box[1] - round(hat.height * 0.44)), hat)
        eo.alpha_composite(shadow(lay, 8, 12, 9, 0.38)); eo.alpha_composite(lay)
    bb = eo.getbbox(); eo.crop(bb).save(OUT + '/env-open-%s.png' % key)
# ---- the base of the box, cut from our picture (with the crumbs and the grease marks)
bg = cv2.imread(B + '/assets/bg.jpg'); Hh, Ww = bg.shape[:2]
hsv = cv2.cvtColor(bg, cv2.COLOR_BGR2HSV)
card = ((hsv[..., 0] > 6) & (hsv[..., 0] < 26) & (hsv[..., 1] > 62) & (hsv[..., 2] > 60)).astype(np.uint8) * 255
m = np.zeros((Hh, Ww), np.uint8); m[485:1120, 215:895] = card[485:1120, 215:895]
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
q = np.zeros((Hh, Ww), np.uint8); cv2.fillPoly(q, [np.array([(252, 496), (862, 496), (878, 1098), (228, 1098)], np.int32)], 255); m = cv2.bitwise_and(m, q)
x, y, w, h = cv2.boundingRect(m)
a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
base = Image.fromarray(cv2.cvtColor(np.dstack([bg, a])[y:y + h, x:x + w], cv2.COLOR_BGRA2RGBA)).resize((w * 2, h * 2), Image.LANCZOS)
base = Image.fromarray(np.asarray(base)); 
def box(inner, name, scale, rot, dy=0):
    P = 700; im = canvas(base.width + 2 * P, base.height + 2 * P + 500)
    lay = canvas(*im.size); lay.paste(base, (P, P + 500)); im.alpha_composite(shadow(lay, 14, 18, 14, 0.36)); im.alpha_composite(lay)
    place(im, inner, P + base.width / 2 + 4, P + 500 + base.height / 2 + dy, scale, rot, sh=(8, 11, 9, 0.4))
    im.crop(im.getbbox()).save(OUT + '/' + name)
env_px = 2 * (0.68 / 0.64) / ES                      # the envelope's size in the box, as on the page
box(closed, 'box-closed.png', env_px * 1.0, 5)
eo = L(OUT + '/env-open-a.png'); box(eo, 'box-open.png', env_px, 5, dy=-(eo.height * env_px - 430 * ES * env_px) / 2)
lid = L(B + '/assets/lid-out.webp'); lid = lid.resize((lid.width * 2, lid.height * 2), Image.LANCZOS)
P = 80; im = canvas(lid.width + 2 * P, lid.height + 2 * P); lay = canvas(*im.size); lay.paste(lid, (P, P)); im.alpha_composite(shadow(lay, 14, 18, 14, 0.36)); im.alpha_composite(lay); im.save(OUT + '/lid.png')
# ---- the whole open box lying sideways for wide pictures: lid on the left (turned a quarter), base with the invitation on the right
from PIL import ImageDraw, ImageFont
import math
lp = L(B + '/lid-in-plain.png').rotate(-90, resample=Image.BICUBIC, expand=True); lp = lp.resize((lp.width * 2, lp.height * 2), Image.LANCZOS)
note = Image.new('L', lp.size, 0); d = ImageDraw.Draw(note); cx, cy, size = lp.width * 0.47, lp.height * 0.44, 176
f1 = ImageFont.truetype('fonts/ttf/covered-by-your-grace-400.ttf', size); f2 = ImageFont.truetype('fonts/ttf/covered-by-your-grace-400.ttf', int(size * 0.6))
d.text((cx, cy - size * 0.55), 'sorry,', font=f1, fill=255, anchor='mm'); d.text((cx, cy + size * 0.42), "it's not pizza.", font=f1, fill=255, anchor='mm'); d.text((cx + size * 0.3, cy + size * 1.42), "(it's better)", font=f2, fill=255, anchor='mm')
pts = [(cx - size * 1.2 + t * size * 3.6, cy + size * 2.5 + 30 * math.sin(t * 5.2)) for t in [i / 24 for i in range(25)]]; d.line(pts, fill=255, width=13, joint='curve')
ex, ey = pts[-1]; d.line([(ex - size * 0.3, ey - size * 0.26), (ex, ey), (ex - size * 0.34, ey + size * 0.2)], fill=255, width=13, joint='curve')
note = note.rotate(-5, resample=Image.BICUBIC, center=(cx, cy))
a = np.asarray(note).astype(np.float32) / 255 * 0.88; arr = np.asarray(lp).astype(np.float32)
arr[..., :3] = arr[..., :3] * (1 - a[..., None]) + np.array([40, 50, 52], np.float32) * a[..., None] * 0.55 + arr[..., :3] * a[..., None] * 0.2
lp = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
bo = L(OUT + '/box-open.png'); bw = base.width
P = 80; full = canvas(lp.width + bo.width + P, max(lp.height, bo.height) + 2 * P)
lay = canvas(*full.size); ly = full.height - lp.height - P - 6; lay.paste(lp, (P, ly)); full.alpha_composite(shadow(lay, 14, 18, 14, 0.36)); full.alpha_composite(lay)
full.alpha_composite(bo, (P + lp.width - 40, full.height - bo.height - P + 40))
full.crop(full.getbbox()).save(OUT + '/box-full.png')
print('listing assets done')
