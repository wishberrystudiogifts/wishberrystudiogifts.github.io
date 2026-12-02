#!/usr/bin/env python3
# 60th "Zdravica": storyboard of the whole story on the tall scene, made from the real layers (a check of the ART as one
# piece before the page is built; not a product file). Frames: landed - wax drop - stamp - sealed + name - open, card
# coming out - the card upright and the toast.
# usage: storyboard_toast.py SCENE ENVDIR FACE STAMP.png GLASS.png FONTDIR OUTDIR
import sys, os, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SCENE, ENV, FACE, STAMP, GLASS, FONTS, OUT = sys.argv[1:8]; os.makedirs(OUT, exist_ok=True)
G = json.load(open(os.path.join(ENV, 'geom.json'))); S = G['S']; W, H = G['W'], G['H']
bg0 = np.asarray(Image.open(SCENE).convert('RGB')).astype(np.float32); SH, SW = bg0.shape[:2]
CX, CY, WD, RATIO, KP = 564.0, 1240.0, 700.0, 0.71, 0.045            # where the envelope lies (scene px) and the table's perspective
hg = WD * H / W * RATIO
HOM = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]),
      np.float32([[CX - WD / 2 * (1 - KP), CY - hg / 2], [CX + WD / 2 * (1 - KP), CY - hg / 2], [CX + WD / 2 * (1 + KP), CY + hg / 2], [CX - WD / 2 * (1 + KP), CY + hg / 2]]))
def unit_to_px(x, y):
    p = HOM @ np.array([x, y, 1.0]); return p[0] / p[2], p[1] / p[2]
def rgba(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def warp_units(img, ox=0.0, oy=0.0, scale=None):
    """img: RGBA layer whose pixel (0,0) sits at unit (ox, oy), `scale` px per unit"""
    sc = scale or S; T = np.array([[1 / sc, 0, ox], [0, 1 / sc, oy], [0, 0, 1]], np.float64)
    return cv2.warpPerspective(img, HOM @ T, (SW, SH), flags=cv2.INTER_AREA)
def over(dst, src, op=1.0):
    a = src[..., 3:] / 255 * op; dst[..., :3] = dst[..., :3] * (1 - a) + src[..., :3] * a; return dst
def paste(dst, spr, cx, by, wpx, rot=0.0, op=1.0, blur=0.0, anchor='bottom'):
    """a sprite standing in the scene: its bottom centre (or centre) at (cx, by), width wpx"""
    sc = wpx / spr.shape[1]; s2 = cv2.resize(spr, (max(1, round(spr.shape[1] * sc)), max(1, round(spr.shape[0] * sc))), interpolation=cv2.INTER_AREA)
    if rot:
        h, w = s2.shape[:2]; d = int(np.hypot(h, w)) + 4; pad = np.zeros((d, d, 4), np.float32); pad[(d - h) // 2:(d - h) // 2 + h, (d - w) // 2:(d - w) // 2 + w] = s2
        s2 = cv2.warpAffine(pad, cv2.getRotationMatrix2D((d / 2, d / 2), rot, 1.0), (d, d), flags=cv2.INTER_LINEAR)
    if blur: s2 = cv2.GaussianBlur(s2, (0, 0), blur)
    h, w = s2.shape[:2]; x0 = round(cx - w / 2); y0 = round(by - h) if anchor == 'bottom' and not rot else round(by - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(SW, x0 + w), min(SH, y0 + h)
    if xb <= xa or yb <= ya: return dst
    sub = s2[ya - y0:yb - y0, xa - x0:xb - x0]; a = sub[..., 3:] / 255 * op
    dst[ya:yb, xa:xb, :3] = dst[ya:yb, xa:xb, :3] * (1 - a) + sub[..., :3] * a; return dst
def shadow(dst, alpha_px, dx, dy, sig, amt):
    sh = cv2.GaussianBlur(np.roll(np.roll(alpha_px, int(dy), 0), int(dx), 1), (0, 0), sig) * amt
    dst[..., :3] *= (1 - np.clip(sh, 0, 0.9))[..., None]; return dst
L = {n: rgba(os.path.join(ENV, n)) for n in ('env-back.webp', 'env-pocket.webp', 'env-flap.webp', 'env-flapshadow.png', 'env-flapin.webp', 'env-wax0.webp', 'env-seal.webp', 'env-sprig.webp') if os.path.exists(os.path.join(ENV, n))}
body = np.zeros((H * S, W * S, 4), np.float32); body[..., 3] = 255
BODYA = warp_units(body)[..., 3] / 255
def base():
    f = np.dstack([bg0.copy(), np.full((SH, SW), 255, np.float32)])
    f = shadow(f, BODYA, 4, 15, 17, 0.55); f = shadow(f, BODYA, 1, 3, 2.5, 0.5); return f
def closed(f, wax=None):
    for n in ('env-pocket.webp', 'env-flapshadow.png', 'env-flap.webp', 'env-sprig.webp'):
        if n in L: f = over(f, warp_units(L[n]))
    if wax: f = over(f, warp_units(L[wax]))
    return f
def name_layer(txt):
    K = S; im = Image.new('L', (W * K, H * K), 0); f = ImageFont.truetype(os.path.join(FONTS, 'monsieur-la-doulaise-latin.ttf'), round(42 * K)); bx = f.getbbox(txt)
    ImageDraw.Draw(im).text((W * K / 2 - (bx[0] + bx[2]) / 2, 247 * K - (bx[1] + bx[3]) / 2), txt, fill=255, font=f)
    m = np.asarray(im).astype(np.float32); col = np.zeros((H * K, W * K, 4), np.float32); col[..., :3] = np.array([150, 104, 40], np.float32); col[..., 3] = m * 0.92
    return col
def cam(f, zoom, cx=CX, cy=CY - 20, ow=576, oh=1024):
    w = SW / zoom; h = w * oh / ow; x0 = int(np.clip(cx - w / 2, 0, SW - w)); y0 = int(np.clip(cy - h / 2, 0, SH - h))
    return Image.fromarray(np.clip(f[y0:int(y0 + h), x0:int(x0 + w), :3], 0, 255).astype(np.uint8)).resize((ow, oh), Image.LANCZOS)
frames = []
# 1 landed, bare flap (whole scene)
f = closed(base()); frames.append(cam(f, 1.0, SW / 2, SH / 2))
# 2 the drop of wax
f = closed(base(), 'env-wax0.webp'); frames.append(cam(f, 1.5))
# 3 the stamp comes down on it
f = closed(base(), 'env-wax0.webp'); st = rgba(STAMP); sx, sy = unit_to_px(G['seal']['cx'], G['seal']['cy'])
sa = np.zeros((SH, SW), np.float32); cv2.ellipse(sa, (int(sx + 6), int(sy + 16)), (52, 30), 0, 0, 360, 1.0, -1)
f = shadow(f, sa, 0, 0, 9, 0.55); f = paste(f, st, sx, sy + 26, 118); frames.append(cam(f, 1.5))
# 4 sealed; the guest's name in gold ink
f = closed(base(), 'env-seal.webp'); f = over(f, warp_units(name_layer('The Hendersons'))); frames.append(cam(f, 1.5))
# 5 open: the flap lies back, the card half out (it lies sideways in the landscape envelope)
f = base(); fin = L['env-flapin.webp']; gi = G['flapin']
fa = warp_units(fin, -gi['padX'], -(gi['rows'] + gi['padY']))
f = over(f, fa); f = over(f, warp_units(L['env-back.webp']))
face = np.asarray(Image.open(FACE).convert('RGB').rotate(90, expand=True)).astype(np.float32)        # top of the card to the left
cw, ch = 0.93 * W, 0.93 * W * face.shape[0] / face.shape[1]
card = np.dstack([face, np.full(face.shape[:2], 255, np.float32)]); pk = warp_units(L['env-pocket.webp'])
def opened(rise):
    f = base(); f = over(f, fa); f = over(f, warp_units(L['env-back.webp']))
    cardw = warp_units(card, (W - cw) / 2, (H - ch) / 2 - rise, scale=face.shape[1] / cw)
    f = shadow(f, cardw[..., 3] / 255 * (1 - pk[..., 3] / 255), 2, 6, 5, 0.35); f = over(f, cardw); f = over(f, pk); return f
frames.append(cam(opened(0.0), 1.4, CX, CY - 110)); frames.append(cam(opened(112.0), 1.4, CX, CY - 110))
# 6 the card upright, the table dimmed, the toast
f = base(); f = over(f, fa); f = over(f, warp_units(L['env-back.webp'])); f = over(f, pk)
f[..., :3] = f[..., :3] * 0.34 + np.array([10, 6, 5], np.float32) * 0.66 * 0.5
fc = np.asarray(Image.open(FACE).convert('RGB')).astype(np.float32); fw = 0.80 * SW; fh = fw * fc.shape[0] / fc.shape[1]
c2 = cv2.resize(fc, (round(fw), round(fh)), interpolation=cv2.INTER_AREA); x0, y0 = round((SW - fw) / 2), round(SH * 0.575 - fh / 2)
# the toast happens BEHIND the card (guests across the table raise their glasses): bowls above its top edge, stems hidden
if os.path.exists(GLASS):
    gl = rgba(GLASS); ys, xs = np.where(gl[..., 3] > 30); gl = gl[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    gl[..., :3] *= np.array([1.0, 0.95, 0.86], np.float32)                                  # candle light on the glass
    gw = 0.31 * SW; gh = gw * gl.shape[0] / gl.shape[1]; TILT = 8.0; sn, cs = np.sin(np.deg2rad(TILT)), np.cos(np.deg2rad(TILT))
    by = y0 - 0.25 * gh                                                                    # bowl centre: the whole bowl clears the card's top edge
    for d in (-1, 1):                                                                       # -1: the left glass, leaning right
        g = gl if d < 0 else gl[:, ::-1]; bx = SW / 2 + d * 0.128 * SW
        f = paste(f, g, bx + d * 0.24 * gh * sn, by + 0.24 * gh * cs, gw, rot=d * TILT, blur=0.8, anchor='c')
    tmp = np.zeros((SH, SW, 4), np.float32); cv2.circle(tmp, (int(SW / 2), int(by - 0.02 * gh)), 24, (255, 238, 205, 255), -1); tmp = cv2.GaussianBlur(tmp, (0, 0), 20); f = over(f, tmp, 0.95)
ca = np.zeros((SH, SW), np.float32); ca[y0:y0 + c2.shape[0], x0:x0 + c2.shape[1]] = 1
f = shadow(f, ca, 0, 26, 30, 0.6)
yy = np.linspace(0, 1, c2.shape[0], dtype=np.float32)[:, None, None]
f[y0:y0 + c2.shape[0], x0:x0 + c2.shape[1], :3] = c2 * (1.03 - 0.10 * yy) * np.array([1.0, 0.975, 0.93], np.float32)       # candle light from above
frames.append(cam(f, 1.0, SW / 2, SH / 2))
sheet = Image.new('RGB', (586 * len(frames) - 10, 1024), (12, 12, 12))
for i, fr in enumerate(frames): sheet.paste(fr, (i * 586, 0)); fr.save(os.path.join(OUT, f'kadar-{i + 1}.jpg'), quality=90)
sheet.resize((round(sheet.width * 0.45), round(1024 * 0.45)), Image.LANCZOS).save(os.path.join(OUT, 'storyboard.jpg'), quality=88)
sheet.save(os.path.join(OUT, 'storyboard-full.jpg'), quality=88)
print('ok', len(frames))
