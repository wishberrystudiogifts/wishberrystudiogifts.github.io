"""Cuts the flames out of a scene photo. Usage: make_sheet.py SCENE SPEC.json OUT.webp
Sheet: one row per flame, left = the scene without the flame, right = the flame itself, cut out with soft
edges so that flame over background = the photo, exactly.
The background behind a flame is rebuilt row by row from what is left and right of it (needs a soft background there)."""
import cv2, json, sys, numpy as np
scene, spec, out = sys.argv[1:4]
im = cv2.imread(scene); S = json.load(open(spec)); W, H, B = S['w'], S['h'], S['below']; foot = H-B
sheet = np.zeros((H*len(S['flames']), W*2, 4), np.uint8)
ramp = lambda n, e: np.clip(np.minimum(np.arange(n)+.5, n-np.arange(n)-.5)/e, 0, 1)
for i, f in enumerate(S['flames']):
    x0, y0 = round(f['x'])-W//2, round(f['y'])-foot
    o = im[y0:y0+H, x0:x0+W].astype(np.float32)
    L = o[:, :4].mean(1)
    R = o[:, -4:].mean(1); L, R = (cv2.GaussianBlur(v[:, None], (1, 21), 0, sigmaY=4)[:, 0] for v in (L, R))
    t = np.linspace(0, 1, W)[None, :, None]; c = L[:, None]*(1-t)+R[:, None]*t
    c += np.random.default_rng(7).normal(0, .8, (H, W, 1))                     # the photo's own fine grain
    a = np.tile(ramp(W, 6)[None, :], (H, 1)); a *= np.clip((np.arange(H)+.5)/8, 0, 1)[:, None]
    a *= np.clip(foot+1-np.arange(H), 0, 1)[:, None]; a = a[..., None]          # from the wick's foot down: the photo
    c = np.minimum(c*a+o*(1-a), o).round().astype(np.uint8)
    d = o-c; al = np.clip(d.max(2, keepdims=True)/np.maximum(255-c.min(2, keepdims=True), 1)*1.08, 0, 1); al = np.maximum(al, (d/np.maximum(255-c, 1)).max(2, keepdims=True)); al[al < 1/255] = 0
    fl = np.where(al > 0, c+d/np.maximum(al, 1e-3), 0)
    sheet[i*H:(i+1)*H, :W] = np.dstack([c, np.full((H, W), 255, np.uint8)]); sheet[i*H:(i+1)*H, W:] = np.dstack([np.clip(fl, 0, 255), al[..., 0]*255]).round().astype(np.uint8)
cv2.imwrite(out, sheet, [cv2.IMWRITE_WEBP_QUALITY, 101]); cv2.imwrite(out.replace('.webp', '-view.png'), cv2.resize((sheet[..., :3]*(sheet[..., 3:]/255.)).astype(np.uint8), None, fx=5, fy=5, interpolation=cv2.INTER_CUBIC))
