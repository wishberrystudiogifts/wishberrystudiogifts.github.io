#!/usr/bin/env python3
# Surprise 40th "Top Secret": storyboard for Nikola (four moments on the real scene) + the face with sample words.
# The words are set here with PIL only to SHOW the design - on the product the page sets them (zone y 270..590, x 78..402).
# usage: storyboard_s40.py SCENE_U ENVDIR FACEDIR STAMP.png FONTDIR OUTDIR
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SCENE, ENV, FACE, STAMP, FONTS, OUT = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
K = 3.125
def font(n, u): return ImageFont.truetype(os.path.join(FONTS, n), round(u * K))
MONO, PEN = 'CutiveMono-Regular.ttf', 'ReenieBeanie.ttf'
TYPE, RED, NAVY = (42, 36, 34), (184, 36, 30), (30, 42, 82)
def words(bars=0.0, name='Sarah'):
    """text layer 1500 x 2100 RGBA; bars: 1 = the times and the place are still blacked out, 0 = gone, between = sliding off"""
    im = Image.new('RGBA', (1500, 2100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def line(txt, f, cy, col, track=0.0):
        wds = [f.getlength(c) + track * f.size for c in txt]; tw = sum(wds) - track * f.size; x = 240 * K - tw / 2; b = f.getbbox('H'); y = cy * K - (b[1] + b[3]) / 2
        for c, w_ in zip(txt, wds): d.text((x, y), c, font=f, fill=col + (235,)); x += w_
        return (240 * K - tw / 2, cy * K - f.size * 0.46, 240 * K + tw / 2, cy * K + f.size * 0.46)
    def pen(txt, u, cy, deg, underline=False):
        f = font(PEN, u); tw = f.getlength(txt); t = Image.new('RGBA', (int(tw + 80), int(f.size * 1.8)), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        td.text((40, f.size * 0.3), txt, font=f, fill=RED + (240,))
        if underline:
            pts = [(40 + i * tw / 24, f.size * 1.34 + math.sin(i * 0.9) * 2.5 + i * 0.25) for i in range(25)]; td.line(pts, fill=RED + (230,), width=5, joint='curve')
        t = t.rotate(deg, resample=Image.BICUBIC, expand=True); im.alpha_composite(t, (round(240 * K - t.size[0] / 2), round(cy * K - t.size[1] / 2)))
    line('YOU ARE CLEARED TO ATTEND', font(MONO, 10.4), 284, TYPE, 0.10)
    pen('Shhh\u2026 it\u2019s a surprise!', 46, 318, 2.5)
    line(name + '\u2019s 40th', font('AlfaSlabOne-Regular.ttf', 37), 366, NAVY, 0.01)
    for i in range(-6, 7): d.line([(240 + i * 9 - 2.6) * K, 398 * K, (240 + i * 9 + 2.6) * K, 398 * K], fill=TYPE + (200,), width=3)
    line('SATURDAY \u00b7 FEBRUARY 13', font(MONO, 14.2), 422, TYPE, 0.06)
    boxes = [line('GUESTS ARRIVE BY 6:30 PM', font(MONO, 12.8), 449, TYPE, 0.04),
             line(name.upper() + ' WALKS IN AT 7:00 PM', font(MONO, 12.8), 472, TYPE, 0.04),
             line('THE BLUE ROOM, 12 KING ST, AUSTIN', font(MONO, 11.4), 497, TYPE, 0.02)]
    pen('Don\u2019t tell ' + name + '!', 42, 536, -2.0, True)
    line('RSVP BY FEB 5 \u00b7 HOSTED BY EMMA', font(MONO, 10.6), 575, TYPE, 0.06)
    if bars > 0:
        for i, (x0, y0, x1, y1) in enumerate(boxes):
            w = (x1 - x0) + 26; off = (1 - bars) * (w + 60) * (1.15 if i % 2 else 0.85); a = int(255 * min(1, bars * 3))
            bar = Image.new('RGBA', (int(w), int(y1 - y0 + 12)), (18, 16, 16, a)).rotate((0.5, -0.4, 0.3)[i], resample=Image.BICUBIC, expand=True)
            im.alpha_composite(bar, (int(x0 - 13 + off), int(y0 - 6)))
    return im
def face(bars, stamp=True):
    f = Image.open(os.path.join(FACE, 'face-full.jpg' if stamp else 'face-bg.jpg')).convert('RGBA'); f.alpha_composite(words(bars)); return f
def tilt(im, wpx, squash=0.60, narrow=0.055):
    """lay a flat picture on the desk: scaled to wpx wide, foreshortened, the far edge a little narrower"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); h, w = a.shape[:2]; k = wpx / w; H2 = h * k * squash
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dx = wpx * narrow
    dst = np.float32([[dx, 0], [wpx - dx, 0], [wpx, H2], [0, H2]])
    a[..., :3] *= a[..., 3:] / 255
    o = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (int(wpx), int(H2)), flags=cv2.INTER_AREA)
    al = np.maximum(o[..., 3:], 1e-3) / 255; o[..., :3] = np.clip(o[..., :3] / al, 0, 255)
    return Image.fromarray(o.astype(np.uint8), 'RGBA')
def veil(sc, amt):
    a = np.asarray(sc).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - amt * (0.55 + 0.45 * np.clip(np.hypot((xx - w / 2) / (w * 0.8), (yy - h * 0.6) / (h * 0.6)), 0, 1))
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))
def shadow(size, box, blur, alpha, off=(0, 0)):
    s = Image.new('L', size, 0); ImageDraw.Draw(s).rectangle([box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]], fill=int(255 * alpha))
    return s.filter(ImageFilter.GaussianBlur(blur))
scene = Image.open(SCENE).convert('RGB'); SW, SH = scene.size
EW = 700; ECX, ECY = 564, 1240
def env_panel(name, stamp_y=None, mark=True, opened=False):
    sc = scene.copy().convert('RGBA')
    if opened:
        e = Image.open(os.path.join(ENV, 'open.png')); ew = EW * e.size[0] / 1290
    else:
        e = Image.new('RGBA', (1290, 936), (0, 0, 0, 0))
        for n in ['env-back.webp', 'env-pocket.webp'] + (['env-mark.webp'] if mark else []) + ['env-flapshadow.png', 'env-flap.webp', name]:
            e.alpha_composite(Image.open(os.path.join(ENV, n)).convert('RGBA'))
        ew = EW
    t = tilt(e, ew); x0 = round(ECX - t.size[0] / 2); y0 = round(ECY + (936 / 1290 * EW * 0.60) / 2 - t.size[1])
    sh = shadow(sc.size, (x0 + 20, y0 + (t.size[1] - 936 / 1290 * EW * 0.60) + 14, x0 + t.size[0] - 4, y0 + t.size[1] + 10), 16, 0.55, (-10, 10))
    sc.paste((3, 5, 12), (0, 0), sh); sc.alpha_composite(t, (x0, y0))
    if stamp_y is not None:
        st = Image.open(STAMP).convert('RGBA'); k = 150 / st.size[0]; st = st.resize((150, round(st.size[1] * k)), Image.LANCZOS)
        seal_y = ECY - 152 + 168 / 312 * 304.7; sx = ECX - 75; sy = round(seal_y - st.size[1] + 16 - stamp_y)
        hs = shadow(sc.size, (ECX - 62 - stamp_y * 0.5, ECY - 8, ECX + 62 - stamp_y * 0.5, ECY + 30), 10 + stamp_y * 0.06, 0.5 - min(0.3, stamp_y * 0.001))
        sc.paste((3, 5, 12), (0, 0), hs); sc.alpha_composite(st, (round(sx), sy))
    return sc.convert('RGB')
def card_panel(bars, stamp):
    sc = veil(scene, 0.42).convert('RGBA'); f = face(bars, stamp); cw, ch = 640, 896; f = f.resize((cw, ch), Image.LANCZOS)
    x0, y0 = 576 - cw // 2, 1679 - ch
    sc.paste((2, 3, 8), (0, 0), shadow(sc.size, (x0, y0, x0 + cw, y0 + ch), 34, 0.75, (-14, 26))); sc.paste((2, 3, 8), (0, 0), shadow(sc.size, (x0, y0, x0 + cw, y0 + ch), 6, 0.5, (-2, 4)))
    sc.alpha_composite(f, (x0, y0)); return sc.convert('RGB')
P = [('1  Pecatnik utiskuje vosak', env_panel('env-wax0.webp', stamp_y=70, mark=False)),
     ('2  Zig TOP SECRET lupi', env_panel('env-seal.webp')),
     ('3  Otvaranje: postava', env_panel('env-seal.webp', opened=True)),
     ('4  Crne trake klize, zig na dosijeu', card_panel(0.72, False)),
     ('5  Kraj: sve se cita', card_panel(0.0, True))]
for i, (_, im) in enumerate(P): im.save(os.path.join(OUT, 'sb-%d.jpg' % (i + 1)), quality=90)
face(0.0).convert('RGB').save(os.path.join(OUT, 'face-sample.jpg'), quality=92)
