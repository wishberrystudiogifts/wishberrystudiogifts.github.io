#!/usr/bin/env python3
# Birthday series, 40th "The Greatest Hits" (11 Dec 2026) - the invitation's FACE, 5 x 7 in portrait (1500 x 2100).
# A warm CREAM cotton card (no frame - every other card of the series has one). At the top a printed VINYL RECORD in glossy
# black (spot gloss) with a TANGERINE label: a big cream "40" (Righteous, OFL - the AI never draws digits), a fine cream ring
# and a small curved line "THE GREATEST HITS * SIDE A * 33 1/3 RPM" in petrol teal (Space Grotesk, OFL). Words below in petrol
# teal, one script line in tangerine (Grand Hotel), the name in Young Serif. On the guest page the record SPINS and slows to
# a stop (finale) - so the record is its own picture (disc.webp), with a motion-blurred twin (disc-blur.webp) and a STATIC
# sheen (vsheen.webp: the lamp's two opposed wedges on the grooves do not turn with the record - that is what makes it read
# as vinyl). num-40.webp = the number alone (mask for the one sweep of light when the record has stopped).
# Card units 480 x 672 (x 3.125 = print px). Record: centre (240, 158), diameter 224 -> box x 128..352, y 46..270.
# Record pictures: 672 x 672 px = the box in card units at 3 px per unit.
# usage: build_face_40.py OUT FONTDIR   env: AGE (40)
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT, FONTS = sys.argv[1], sys.argv[2]
AGE = os.environ.get('AGE', '40')
W, H = 1500, 2100; K = W / 480.0
os.makedirs(OUT, exist_ok=True)
def noise(sig, seed, shape):
    n = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sig); return n / (n.std() + 1e-6)
def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
NUMF, CAPSF = 'righteous-latin-400-normal.ttf', 'space-grotesk-latin-600-normal.ttf'
CREAM = np.array([244, 236, 222], np.float32)
TANG = np.array([214, 99, 46], np.float32); TEAL = np.array([20, 62, 68], np.float32); NUMC = np.array([247, 238, 224], np.float32)

# ---------- paper: warm cream cotton, a fine tooth, faint pale fibres, a breath warmer toward the edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
felt = 0.006 * noise(1.2, 1, (H, W)) + 0.007 * noise(0.6, 2, (H, W)) + 0.003 * noise(5, 3, (H, W)) + 0.005 * noise(90, 4, (H, W))
paper = CREAM[None, None] * (1 + felt)[..., None]
paper *= (1.0 - 0.030 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2))[..., None] * np.array([1.0, 0.996, 0.986], np.float32)
Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'face-bg.jpg'), quality=94, subsampling=0)

# ---------- the record, drawn at 6 px per unit (1344 px), saved at 3 px per unit (672 px)
RS = 6; D = 224.0; N = int(D * RS); R = D / 2
py, px = np.mgrid[0:N, 0:N].astype(np.float32)
u, v = (px + .5) / RS - R, (py + .5) / RS - R          # units from the centre
r = np.hypot(u, v); th = np.arctan2(v, u)
def aa(d): return np.clip(0.5 - d * RS, 0, 1)
LAB = 0.50 * R                                          # a big label: the number must read on a phone
disc_a = aa(r - (R - 0.15)) * (1 - aa(r - 1.9) * 0)     # the whole disc
hole = np.zeros_like(r)                                 # no spindle hole (it read as a decimal point between 4 and 0)
# grooves: a fine ripple of brightness by radius; four quiet track gaps; the lead-in at the rim; the run-out near the label
rr = r * RS
groove = 0.5 + 0.5 * np.sin(rr * 2 * np.pi / 2.2)
tracks = [R * f for f in (0.60, 0.70, 0.79, 0.88)]
gap = np.zeros_like(r)
for t_ in tracks: gap = np.maximum(gap, np.clip(1 - np.abs(r - t_) / 0.9, 0, 1))
lead = np.clip((r - (R - 3.2)) / 1.0, 0, 1)
runout = np.clip(((LAB + 4.0) - r) / 1.0, 0, 1) * (r > LAB)
smooth = np.maximum(np.maximum(gap, lead), runout)
vin = 17.0 + 7.0 * groove * (1 - smooth) + 3.0 * noise(1.0, 31, (N, N)) * (1 - smooth)
vin += 9.0 * np.clip(1 - np.abs(r - (R - 0.6)) / 0.6, 0, 1)            # the rolled rim catches a little light
rgb = np.dstack([vin, vin, vin * 1.06])
# label: tangerine paper, a fine cream ring near its edge, the curved line, the number
lab_a = aa(r - LAB)
ltex = 1 + 0.018 * noise(0.8, 41, (N, N)) + 0.012 * noise(6, 42, (N, N))
lrgb = TANG[None, None] * ltex[..., None] * (1 - 0.05 * np.clip(r / LAB, 0, 1) ** 4)[..., None]
ring = aa(np.abs(r - (LAB - 4.2)) - 0.32)
lrgb = lrgb * (1 - ring[..., None]) + NUMC * ring[..., None]
def text_layer(draw_fn):
    im = Image.new('L', (N, N), 0); draw_fn(ImageDraw.Draw(im), im); return np.asarray(im).astype(np.float32) / 255
# the number: optical centre = centre of its ink, a touch above the label's centre (room for the curved line below)
NUM_SIZE = 64.0; NUM_DY = -6.0     # no spindle hole: any dot near the number read as '4.0' (11 Dec); room below for the year
fN = font(NUMF, round(NUM_SIZE * RS))
def draw_num(d, im):
    b = fN.getbbox(AGE); d.text((N / 2 - (b[0] + b[2]) / 2, N / 2 - (b[1] + b[3]) / 2 + NUM_DY * RS), AGE, font=fN, fill=255)
num = text_layer(draw_num)
# curved line along the bottom of the label (reads left to right), and "SIDE A" small at the top
fC = font(CAPSF, round(5.2 * RS))
def curved(txt, radius, centre_ang, bottom=True, track=0.20):
    im = Image.new('L', (N, N), 0)
    widths = [fC.getlength(c) + track * fC.size for c in txt]; total = sum(widths) - track * fC.size
    span = total / (radius * RS)
    a = centre_ang + (span / 2 if bottom else -span / 2)
    for c, w_ in zip(txt, widths):
        da = (w_ / 2) / (radius * RS); a_c = a - da if bottom else a + da
        g = Image.new('L', (int(fC.size * 2), int(fC.size * 2)), 0); gd = ImageDraw.Draw(g)
        b = fC.getbbox(c); gd.text((fC.size - (b[0] + b[2]) / 2, fC.size - (b[1] + b[3]) / 2), c, font=fC, fill=255)
        rot = math.degrees(a_c) - 90 if bottom else math.degrees(a_c) + 90
        g = g.rotate(-rot, resample=Image.BICUBIC)
        cx, cy = N / 2 + math.cos(a_c) * radius * RS, N / 2 + math.sin(a_c) * radius * RS
        im.paste(255, (int(cx - g.size[0] / 2), int(cy - g.size[1] / 2)), g)
        a = a - 2 * da if bottom else a + 2 * da
    return np.asarray(im).astype(np.float32) / 255
cline = curved('THE GREATEST HITS · SIDE A · 33 1/3 RPM', LAB - 10.5, math.pi / 2, True)
lrgb = lrgb * (1 - cline[..., None] * 0.92) + TEAL * cline[..., None] * 0.92
lrgb = lrgb * (1 - num[..., None]) + NUMC * num[..., None]
rgb = rgb * (1 - lab_a[..., None]) + lrgb * lab_a[..., None]
alpha = disc_a * (1 - hole)
def save(rgb_, a_, name, size=672):
    im = Image.fromarray(np.dstack([np.clip(rgb_, 0, 255), np.clip(a_, 0, 1) * 255]).astype(np.uint8), 'RGBA')
    im = im.resize((size, size), Image.LANCZOS); im.save(os.path.join(OUT, name), 'WEBP' if name.endswith('.webp') else 'PNG', **(dict(quality=90, method=6, alpha_quality=95) if name.endswith('.webp') else {}))
    return im
disc_im = save(rgb, alpha, 'disc.png'); save(rgb, alpha, 'disc.webp')
# motion-blurred twin (the record turning fast): average of the picture turned through a small arc
acc = np.zeros((N, N, 4), np.float32); src = np.dstack([rgb * alpha[..., None], alpha * 255])
for k_ in range(24):
    M = cv2.getRotationMatrix2D((N / 2, N / 2), (k_ - 11.5) * 1.6, 1.0)
    acc += cv2.warpAffine(src, M, (N, N), flags=cv2.INTER_LINEAR)
acc /= 24; ab = acc[..., 3] / 255; brgb = acc[..., :3] / np.maximum(ab[..., None], 1e-4)
save(brgb, ab, 'disc-blur.webp')
# static sheen: two opposed soft wedges of the lamp's light on the grooves (upper left / lower right), none on the label
wedge = (0.5 + 0.5 * np.cos(2 * (th - math.radians(-128)))) ** 9
sheen_a = wedge * 0.30 * np.clip((r - LAB - 1.0) / 6.0, 0, 1) * np.clip(((R - 0.4) - r) / 1.5, 0, 1)
sheen_a *= 0.75 + 0.25 * (0.5 + 0.5 * np.sin(rr * 2 * np.pi / 2.2))
save(np.zeros((N, N, 3), np.float32) + np.array([255, 244, 226], np.float32), sheen_a, 'vsheen.webp')
save(np.zeros((N, N, 3), np.float32) + NUMC, num * lab_a, 'num-%s.webp' % AGE)

# ---------- composed face without words (thumbnail / checks) and with the record only
DX0, DY0 = 128.0 * K, 46.0 * K
full = Image.open(os.path.join(OUT, 'face-bg.jpg')).convert('RGBA')
dprint = disc_im.resize((round(D * K), round(D * K)), Image.LANCZOS)
sh = Image.open(os.path.join(OUT, 'vsheen.webp')).resize(dprint.size, Image.LANCZOS)
full.alpha_composite(dprint, (round(DX0), round(DY0))); full.alpha_composite(sh, (round(DX0), round(DY0)))
full.convert('RGB').save(os.path.join(OUT, 'face-full.jpg'), quality=93, subsampling=0)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)))
