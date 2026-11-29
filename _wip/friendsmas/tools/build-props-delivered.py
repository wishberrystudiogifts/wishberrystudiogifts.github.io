# Friendsmas "Delivered": the finale's props for the page - the hat and the stickers at twice their display size,
# each with a soft shadow of its own baked in (they are slapped onto the invitation, so the shadow moves with them),
# and one more strip of paper tape.   python3 build-props-delivered.py <props dir> <assets out>
import sys, math, numpy as np, cv2
from PIL import Image
PROPS, OUT = sys.argv[1], sys.argv[2]
def bake(src, width, name, rot=0, sh=(5, 7, 5, 0.34), q=88):
    im = Image.open(src).convert('RGBA')
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox())
    h = round(im.height * width / im.width); im = im.resize((width, h), Image.LANCZOS)
    P = 22; a = np.zeros((h + 2 * P, width + 2 * P, 4), np.float32); a[P:P + h, P:P + width] = np.asarray(im).astype(np.float32)
    al = a[..., 3] / 255
    s = cv2.GaussianBlur(np.roll(np.roll(al, sh[1], 0), sh[0], 1), (0, 0), sh[2]) * sh[3]
    out = np.zeros_like(a); out[..., 3] = np.clip(np.maximum(al, s * (1 - al) + al), 0, 1) * 255
    out[..., :3] = a[..., :3] * al[..., None] / np.maximum(out[..., 3:4] / 255, 1e-3)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(OUT + '/' + name, quality=q, method=6)
    print(name, out.shape[1], out.shape[0])
bake(PROPS + '/hat.png', 400, 'hat.webp', rot=0, sh=(8, 12, 9, 0.36))
# a strip of striped paper tape, as if the invitation were taped to the screen
W, H = 300, 76; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx - W / 2; Y = yy - H / 2
zig = np.abs(np.mod(Y + 3, 9.0) / 9.0 - 0.5) * 2 * 7
d = np.maximum(np.abs(X) - (W / 2 - 10 - zig), np.abs(Y) - 25); al = np.clip(0.5 - d, 0, 1)
band = cv2.GaussianBlur((np.mod(X + Y * 0.9, 30.0) < 11.5).astype(np.float32), (0, 0), 0.9)
col = np.array([246, 240, 226], np.float32) * (1 - band[..., None]) + np.array([214, 62, 46], np.float32) * band[..., None]
n = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H, W)).astype(np.float32), (0, 0), 0.8); col *= (1 + 0.03 * n / n.std())[..., None]
Image.fromarray(np.dstack([col, al * 240]).astype(np.uint8), 'RGBA').save(PROPS + '/tape-strip.png')
bake(PROPS + '/tape-strip.png', 336, 'st-tape-a.webp', rot=-27, sh=(3, 4, 3, 0.26))
col2 = np.broadcast_to(np.array([236, 228, 206], np.float32), (H, W, 3)) * (1 + 0.035 * n / n.std())[..., None]
Image.fromarray(np.dstack([col2, al * 240]).astype(np.uint8), 'RGBA').save(PROPS + '/tape-strip2.png')
bake(PROPS + '/tape-strip2.png', 328, 'st-tape-b.webp', rot=38, sh=(3, 4, 3, 0.26))
