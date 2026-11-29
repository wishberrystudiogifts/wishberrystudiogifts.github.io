#!/usr/bin/env python3
# Print package from a 1500x2100 (5x7 @300dpi) face:
#   <name>-5x7-bleed.pdf (1575x2175 + trim marks), <name>-5x7.pdf, <name>.jpg, <name>.png
# Usage: python3 make-print.py <face.png> <outdir> <name>
import sys, os
from PIL import Image, ImageOps, ImageDraw

face_p, outdir, name = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
im = Image.open(face_p).convert('RGB')
assert im.size == (1500, 2100), 'expected 1500x2100, got %s' % (im.size,)

B = 38  # 0.125in bleed and under at 300dpi (37.5 -> 38)
W, H = 1500 + 2*B, 2100 + 2*B
bleed = Image.new('RGB', (W, H))
bleed.paste(im, (B, B))
bleed.paste(ImageOps.mirror(im.crop((0, 0, B, 2100))), (0, B))
bleed.paste(ImageOps.mirror(im.crop((1500-B, 0, 1500, 2100))), (1500+B, B))
bleed.paste(ImageOps.flip(bleed.crop((0, B, W, 2*B))), (0, 0))
bleed.paste(ImageOps.flip(bleed.crop((0, H-2*B, W, H-B))), (0, H-B))

MK = 30
marked = Image.new('RGB', (W + 2*MK, H + 2*MK), (255, 255, 255))
marked.paste(bleed, (MK, MK))
d = ImageDraw.Draw(marked)
for tx in (MK + B, MK + B + 1500):
    d.line([(tx, 4), (tx, MK - 6)], fill=(0, 0, 0), width=2)
    d.line([(tx, H + 2*MK - 4), (tx, H + MK + 6)], fill=(0, 0, 0), width=2)
for ty in (MK + B, MK + B + 2100):
    d.line([(4, ty), (MK - 6, ty)], fill=(0, 0, 0), width=2)
    d.line([(W + 2*MK - 4, ty), (W + MK + 6, ty)], fill=(0, 0, 0), width=2)

marked.save(os.path.join(outdir, name + '-5x7-bleed.pdf'), resolution=300.0)
im.save(os.path.join(outdir, name + '-5x7.pdf'), resolution=300.0)
im.save(os.path.join(outdir, name + '.jpg'), quality=95)
im.save(os.path.join(outdir, name + '.png'))
print('print package:', name, '->', outdir)
