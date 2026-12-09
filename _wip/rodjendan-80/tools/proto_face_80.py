#!/usr/bin/env python3
# 80th "The Family Album" - PROTOTYPE of the card face (concept check next to the scene; the final face is built later
# with the series tool). Cream album page; a dark green cloth plaque "mounted" with four black photo corners carries the
# gold 80 and the years; text in dark green ink; the name in an old fountain-pen hand.
# usage: proto_face_80.py OUT.jpg FONTDIR   env: NAME, Y0, Y1, SCRIPT (mrs|mr)
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, F = sys.argv[1], sys.argv[2]
NAME = os.environ.get('NAME', 'Patricia'); Y0 = os.environ.get('Y0', '1947'); Y1 = os.environ.get('Y1', '2027')
SCR = {'mrs': 'mrs-saint-delafield-latin-400-normal.ttf', 'mr': 'mr-de-haviland-latin-400-normal.ttf'}[os.environ.get('SCRIPT', 'mrs')]
W, H = 1500, 2100
rng = np.random.default_rng(80)
def font(n, s): return ImageFont.truetype(os.path.join(F, n), s)
NUM = 'old-standard-tt-latin-700-normal.ttf'; IT = 'old-standard-tt-latin-400-italic.ttf'; RG = 'old-standard-tt-latin-400-normal.ttf'; SC = 'spectral-sc-latin-500-normal.ttf'
GREEN = (27, 58, 45); INK = (30, 60, 47)
# ---- paper: warm cream album page with soft fibre
n1 = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.2); n2 = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 40)
paper = np.array([247, 241, 228], np.float32)[None, None] + (n1 * 2.4 + n2 * 14)[..., None] * np.array([1, 1, 1.1], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.035 * (((xx / W - .5) * 2) ** 2 + ((yy / H - .5) * 2) ** 2)
img = Image.fromarray(np.clip(paper * vig[..., None], 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
def gold(size, seed=1):
    w, h = size; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (x * 0.55 + y) / (w * 0.55 + h)
    band = 0.5 + 0.5 * np.sin(t * 9.0 + 0.6) * 0.55 + 0.22 * np.sin(t * 31.0)
    n = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal((h, w)).astype(np.float32), (0, 0), 1.0)
    lo = np.array([150, 108, 44], np.float32); hi = np.array([244, 214, 140], np.float32)
    g = lo[None, None] + (hi - lo)[None, None] * np.clip(band + n * 0.05, 0, 1)[..., None]
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
def centered(txt, f, y, fill, sp=0, im=None):
    dd = d if im is None else ImageDraw.Draw(im)
    if sp:
        wds = [dd.textlength(c, font=f) for c in txt]; tw = sum(wds) + sp * (len(txt) - 1); x = (W - tw) / 2
        for c, cw in zip(txt, wds): dd.text((x, y), c, font=f, fill=fill); x += cw + sp
    else:
        tw = dd.textlength(txt, font=f); dd.text(((W - tw) / 2, y), txt, font=f, fill=fill)
# ---- frame: one fine old-gold keyline, like the ruled edge of an album page
gk = gold((W, H), 3); m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
md.rectangle([96, 96, W - 96, H - 96], outline=255, width=3); md.rectangle([108, 108, W - 108, H - 108], outline=150, width=1)
img.paste(gk, (0, 0), m); d = ImageDraw.Draw(img)
# ---- first line
centered('Please join us to celebrate', font(IT, 58), 196, INK)
# ---- the plaque: dark green book cloth, gold rule, gold 80, years
PW, PH = 640, 452; px, py = (W - PW) // 2, 318
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([px + 6, py + 12, px + PW + 6, py + PH + 14], fill=120)
sh = sh.filter(ImageFilter.GaussianBlur(11)); img.paste((70, 60, 40), (0, 0), sh)
cy, cx = np.mgrid[0:PH, 0:PW].astype(np.float32)
weave = (np.sin(cx * 2.1) * np.sin(cy * 2.1)) * 3.0 + cv2.GaussianBlur(rng.standard_normal((PH, PW)).astype(np.float32), (0, 0), 0.8) * 5
lightp = 1.0 + 0.10 * (1 - cy / PH) - 0.06 * (cx / PW)
cloth = (np.array(GREEN, np.float32)[None, None] + weave[..., None]) * lightp[..., None]
img.paste(Image.fromarray(np.clip(cloth, 0, 255).astype(np.uint8)), (px, py))
m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
md.rectangle([px + 22, py + 22, px + PW - 22, py + PH - 22], outline=255, width=3)
fn = font(NUM, 300); tw = md.textlength('80', font=fn); md.text(((W - tw) / 2, py + 22), '80', font=fn, fill=255)
fy = font(SC, 44); yrs = f'{Y0}  —  {Y1}'; wds = [md.textlength(c, font=fy) for c in yrs]; sp = 7; tw = sum(wds) + sp * (len(yrs) - 1); x = (W - tw) / 2
for c, cw in zip(yrs, wds): md.text((x, py + PH - 100), c, font=fy, fill=255); x += cw + sp
img.paste(gold((W, H), 5), (0, 0), m)
# photo corners (black album corners) at the four corners of the plaque
d = ImageDraw.Draw(img); c = 62
for (ax, ay, sx, sy) in [(px - 10, py - 10, 1, 1), (px + PW + 10, py - 10, -1, 1), (px - 10, py + PH + 10, 1, -1), (px + PW + 10, py + PH + 10, -1, -1)]:
    d.polygon([(ax, ay), (ax + sx * c, ay), (ax, ay + sy * c)], fill=(24, 22, 20))
    d.line([(ax + sx * (c - 9), ay + sy * 2), (ax + sx * 2, ay + sy * (c - 9))], fill=(70, 66, 60), width=2)
# ---- title + name
centered('Eighty Years of', font(RG, 84), 838, INK)
fs = font(SCR, 250 if 'mrs' in SCR else 230); tw = d.textlength(NAME, font=fs); d.text(((W - tw) / 2, 905), NAME, font=fs, fill=INK)
# ornament
gy = 1228; m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
md.line([(W / 2 - 120, gy), (W / 2 - 22, gy)], fill=255, width=3); md.line([(W / 2 + 22, gy), (W / 2 + 120, gy)], fill=255, width=3)
md.polygon([(W / 2, gy - 11), (W / 2 + 11, gy), (W / 2, gy + 11), (W / 2 - 11, gy)], fill=255); img.paste(gold((W, H), 7), (0, 0), m); d = ImageDraw.Draw(img)
# ---- details
centered('SATURDAY, MAY 15', font(SC, 64), 1272, INK, 7)
centered('3:00 PM', font(SC, 50), 1362, INK, 6)
centered('THE GARDEN ROOM, 12 ELM STREET, SAVANNAH', font(SC, 43), 1432, INK, 4)
for i, t in enumerate(['3:00 AFTERNOON TEA', '4:00 TOASTS & STORIES', '5:00 CAKE']): centered(t, font(SC, 39), 1522 + i * 52, INK, 4)
centered('Please bring a favorite photograph', font(IT, 56), 1702, INK)
centered('RSVP TO ANNA BY MAY 1', font(SC, 39), 1800, INK, 4)
centered('HOSTED BY ANNA, PETER & THE GRANDCHILDREN', font(SC, 39), 1852, INK, 4)
centered('+1 555 014 2233', font(SC, 39), 1904, INK, 4)
img.save(OUT, quality=92)
print('ok', OUT)
