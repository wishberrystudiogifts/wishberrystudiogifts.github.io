#!/usr/bin/env python3
# GALENTINE'S invitation "Love Is in the Air" (21 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# A colour-block card, printed in two inks on warm white stock:
#   - the top third is a CHERRY-RED block that ends in a SCALLOPED edge; tone-on-tone hearts lie in the red like a spot varnish;
#   - in it, small blush capitals "YOU'RE INVITED TO" (Figtree) and the big word "Galentine's" (Shrikhand) in warm white with a
#     hot-pink offset shadow (a two-colour print that is a hair out of register), a few small blush and pink hearts around it;
#   - at the foot a small blush "xoxo" (Shrikhand).
# Nothing of the scene is on the face (no gingham, no balloons, no glasses): the scene is a table, the face is a print.
# The buyer's words are set by the page under the scallops (zone y 276..622, x 70..410): the kind of party ("Brunch") in
# Shrikhand cherry, one script line (Oooh Baby, hot pink), the details in Figtree capitals (deep cherry).
# Card units 480 x 672 (x 3.125 = print px). Nothing that matters is closer than 0.3 in (29 units) to the edge.
# usage: build_face_gal.py OUT FONTDIR     -> face-bg.jpg (art without words), face-full.jpg (with SAMPLE words, for boards only)
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
W, H = 1500, 2100; K = W / 480.0; Q = 2
os.makedirs(OUT, exist_ok=True)
def noise(sig, seed, shape):
    n = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sig); return n / (n.std() + 1e-6)
def font(name, size_u, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), round(size_u * K * Q))
    if wght is not None: f.set_variation_by_axes([wght])
    return f
SHRI, FIG, OOH = 'Shrikhand-Regular.ttf', 'Figtree[wght].ttf', 'OoohBaby-Regular.ttf'
WHITE = np.array([253, 247, 242], np.float32); CHERRY = np.array([200, 34, 50], np.float32); PINK = np.array([236, 92, 136], np.float32)
BLUSH = np.array([250, 204, 214], np.float32); DEEP = np.array([96, 22, 38], np.float32); HOT = np.array([228, 66, 116], np.float32)
U = lambda v: v * K * Q
BLOCK = 232.0; SCR = 15.0                                   # the red block ends at y = BLOCK; scallops of radius SCR hang below it

# ---------- paper: warm white cotton stock - a fine tooth, a breath darker toward the edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
felt = 0.006 * noise(1.2, 1, (H, W)) + 0.007 * noise(0.6, 2, (H, W)) + 0.004 * noise(5, 3, (H, W)) + 0.005 * noise(90, 4, (H, W))
paper = WHITE[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.03 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None]

# ---------- masks (L, drawn at Q x, reduced)
def layer(): return Image.new('L', (W * Q, H * Q), 0)
def to_mask(im): return cv2.resize(np.asarray(im).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
def text_c(d, txt, f, cx, cy, track=0.0):
    wds = [f.getlength(c) + track * f.size for c in txt]; tw = sum(wds) - track * f.size
    x = U(cx) - tw / 2; b = f.getbbox('H'); y = U(cy) - (b[1] + b[3]) / 2
    for c, w_ in zip(txt, wds): d.text((x, y), c, font=f, fill=255); x += w_
    return tw / (K * Q)
def text_mid(d, txt, f, cx, cy, dx=0.0, dy=0.0):            # centred on the INK of the whole word
    b = f.getbbox(txt); d.text((U(cx + dx) - (b[0] + b[2]) / 2, U(cy + dy) - (b[1] + b[3]) / 2), txt, font=f, fill=255)
    return (b[2] - b[0]) / (K * Q), (b[3] - b[1]) / (K * Q)
def heart_pts(cx, cy, r, rot=0.0, n=90):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3; y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 2.5
        x, y = x / 16 * r, y / 16 * r; c, s = math.cos(rot), math.sin(rot)
        pts.append((U(cx + x * c - y * s), U(cy + x * s + y * c)))
    return pts

# the red block with its scalloped edge
blk = layer(); d = ImageDraw.Draw(blk)
d.rectangle([0, 0, W * Q, U(BLOCK)], fill=255)
NS = 16; sw = 480.0 / NS
for i in range(NS): d.ellipse([U(i * sw + sw / 2 - SCR), U(BLOCK - SCR), U(i * sw + sw / 2 + SCR), U(BLOCK + SCR)], fill=255)
blk_m = to_mask(blk)
# tone-on-tone hearts inside the block (spot varnish): a loose scatter, none under the words' middle line
rng = np.random.default_rng(21); var = layer(); d = ImageDraw.Draw(var); placed = []
for _ in range(600):
    if len(placed) >= 46: break
    cx, cy, r = rng.uniform(-6, 486), rng.uniform(-4, BLOCK + 4), rng.uniform(7, 13)
    if any((cx - a) ** 2 + (cy - b) ** 2 < (r + c + 9) ** 2 for a, b, c in placed): continue
    placed.append((cx, cy, r)); d.polygon(heart_pts(cx, cy, r, rng.uniform(-0.5, 0.5)), fill=255)
var_m = to_mask(var) * blk_m
# the words in the block
# 24 Dec (fresh eyes 1 and 2: "YOU'RE INVITED TO is faint on the red, xoxo is almost invisible"): larger, heavier, nearly white; the foot in rose
cap = layer(); fC = font(FIG, 13.0, 700); capw = text_c(ImageDraw.Draw(cap), 'YOU\u2019RE INVITED TO', fC, 240, 65, 0.30); print('capitals', round(capw, 1), 'units'); assert capw <= 300
HERO_Y, HERO_S = 138.0, 67.0
fH = font(SHRI, HERO_S)
hero = layer(); hw, hh = text_mid(ImageDraw.Draw(hero), 'Galentine\u2019s', fH, 240, HERO_Y)
shadow = layer(); text_mid(ImageDraw.Draw(shadow), 'Galentine\u2019s', fH, 240, HERO_Y, 2.6, 3.0)
print('hero ink', round(hw, 1), 'x', round(hh, 1), 'units; margins', round((480 - hw) / 2, 1))
assert (480 - hw) / 2 >= 30, 'hero too wide'
# accent hearts in the block (blush and pink)
acc_b = layer(); acc_p = layer()
for (cx, cy, r, rot, which) in ((62, 62, 7.5, -0.35, 0), (421, 70, 6.0, 0.30, 1), (86, 196, 6.5, 0.25, 1), (398, 190, 8.0, -0.2, 0), (240, 196, 5.2, 0.0, 0), (196, 199, 3.6, -0.3, 1), (284, 199, 3.6, 0.3, 1)):
    ImageDraw.Draw(acc_b if which == 0 else acc_p).polygon(heart_pts(cx, cy, r, rot), fill=255)
# the foot: "xoxo"
foot = layer(); text_mid(ImageDraw.Draw(foot), 'xoxo', font(SHRI, 17.5), 240, 633)

def printed(base, mask, ink, amt=0.94, seed=0, grain=0.045):
    m = mask if isinstance(mask, np.ndarray) else to_mask(mask)
    m = m * (1 - grain + grain * noise(0.8, 60 + seed, (H, W)))
    return base * (1 - amt * m[..., None]) + ink[None, None] * amt * m[..., None]
red_ink = CHERRY[None, None] * (1 + 0.016 * noise(1.0, 31, (H, W)) + 0.014 * noise(24, 32, (H, W)))[..., None]     # a flood of ink is never perfectly even
face = paper * (1 - 0.965 * blk_m[..., None]) + red_ink * 0.965 * blk_m[..., None]
face = face * (1 - 0.085 * var_m[..., None])                                   # varnish hearts: a little deeper
face = printed(face, cap, np.array([255, 236, 238], np.float32), 0.97, 1, grain=0.02)
face = printed(face, to_mask(shadow) * blk_m, HOT, 0.92, 2)
face = printed(face, hero, np.array([255, 248, 243], np.float32), 0.975, 3, grain=0.012)      # the big word: an even, opaque white (grain read as glitter)
face = printed(face, acc_b, BLUSH, 0.95, 4)
face = printed(face, acc_p, PINK, 0.95, 5)
face = printed(face, foot, np.array([226, 92, 132], np.float32), 0.92, 6)
# the scallops' paper edge: a hair of shadow under the red (ink has a body) - only a whisper
edge = cv2.GaussianBlur(blk_m, (0, 0), 2.2) * (1 - blk_m)
face = face * (1 - 0.05 * edge[..., None])
Image.fromarray(np.clip(face, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=94, subsampling=0)

# ---------- the card's BACK (24 Dec): the invitation lies FACE DOWN in the envelope - through the open throat the guest sees clean
# paper, not half a letter of the big word (fresh eye 2/2: "an S peeking out reads as a glitch") - and turns over as it rises.
# A printed back with no up or down (it lies on its side in the pocket): a loose scatter of small blush hearts, turned every
# way. (No line round the edge: in the open throat it lay parallel to the fold and read as one more line there.)
rngb = np.random.default_rng(77); bh_ = layer(); d = ImageDraw.Draw(bh_); placed = []
for _ in range(2000):
    if len(placed) >= 54: break
    cx, cy, r = rngb.uniform(34, 446), rngb.uniform(34, 638), rngb.uniform(6.5, 12.5)
    if any((cx - a) ** 2 + (cy - b) ** 2 < (r + c + 22) ** 2 for a, b, c in placed): continue
    placed.append((cx, cy, r)); d.polygon(heart_pts(cx, cy, r, rngb.uniform(0, 2 * math.pi)), fill=255)
back = printed(paper.copy(), bh_, np.array([249, 206, 216], np.float32), 0.80, 11, grain=0.03)
Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-back.jpg'), quality=93, subsampling=0)

# ---------- SAMPLE words (boards only; on the product the page sets them)
im = Image.open(os.path.join(OUT, 'face-bg.jpg')).convert('RGB'); big = im.resize((W * Q, H * Q), Image.LANCZOS); d = ImageDraw.Draw(big)
def put(txt, f, cy, col, track=0.0):
    wds = [f.getlength(c) + track * f.size for c in txt]; tw = sum(wds) - track * f.size
    x = U(240) - tw / 2; b = f.getbbox('Hg'); y = U(cy) - (b[1] + b[3]) / 2
    for c, w_ in zip(txt, wds): d.text((x, y), c, font=f, fill=col); x += w_
c3 = lambda a: tuple(int(v) for v in a)
put('Brunch', font(SHRI, 50), 300, c3(CHERRY))
put('bubbly, bites & my favorite girls', font(OOH, 27), 348, c3(HOT))
put('SATURDAY, FEBRUARY 13', font(FIG, 15.0, 700), 398, c3(DEEP), 0.16)
put('11:00 AM', font(FIG, 13.8, 600), 424, c3(DEEP), 0.16)
put('EMMA\u2019S PLACE \u00b7 24 MAPLE STREET, AUSTIN', font(FIG, 11.6, 600), 449, c3(DEEP), 0.14)
put('WEAR SOMETHING PINK', font(FIG, 10.6, 600), 484, c3(DEEP), 0.16)
put('bring your favorite bottle', font(OOH, 22), 515, c3(HOT))
put('RSVP TO EMMA BY FEBRUARY 6', font(FIG, 10.6, 600), 558, c3(DEEP), 0.16)
big.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, 'face-full.jpg'), quality=93, subsampling=0)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)))
