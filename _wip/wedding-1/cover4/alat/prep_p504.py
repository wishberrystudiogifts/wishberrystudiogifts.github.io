"""Sky above the photograph P-drzi-311504 continued by 76 px: clean sky colour, the right cypress gets its tip."""
import cv2, numpy as np
im = cv2.imread('P504.webp').astype(np.float32); h, w = im.shape[:2]; T = 76
raw = im[:6].mean(0); lum = cv2.GaussianBlur(raw.mean(1)[None], (0, 0), sigmaX=4)[0]; x = np.arange(w); dark = lum < 178; print('dark cols', np.nonzero(dark)[0][[0, -1]] if dark.any() else None)
wide = cv2.dilate(dark.astype(np.uint8)[None], np.ones((1, 61), np.uint8))[0] > 0; ok = ~wide
skyrow = np.stack([np.interp(x, x[ok], raw[ok, c]) for c in range(3)], 1); skyrow = cv2.GaussianBlur(skyrow[None].astype(np.float32), (0, 0), sigmaX=14)
top = np.repeat(skyrow, T, 0)
patch = im[:60, 200:1500]; n = patch - cv2.GaussianBlur(patch, (0, 0), 4); n = np.vstack([n, n[::-1]])[:T]; n = np.hstack([n, n[:, ::-1]])[:, :w]; top = top + n
x1, x2 = np.nonzero(dark)[0][[0, -1]]; cs, hw = (x1 + x2) / 2, (x2 - x1) / 2 + 1; al = np.zeros((T, w), np.float32)
for d in range(1, T + 1):
    k = max(1 - (d / 62) ** 1.3, 0); al[T - d] = np.clip((hw * k - np.abs(x - cs - 1.2 * np.sin(d / 5))) / 3 + .5, 0, 1) if k > 0 else 0
al = cv2.GaussianBlur(al, (0, 0), 3.4)[..., None]; core = im[:12, int(cs) - 8:int(cs) + 9].mean((0, 1))[None, None]; top = top * (1 - al) + (core + n * .5) * al
e = np.vstack([top, im]); b = cv2.GaussianBlur(e, (0, 0), 4); k = np.clip(1 - np.abs(np.arange(h + T) - T) / 14, 0, 1)[:, None, None]; e = e * (1 - k) + b * k
cv2.imwrite('P504x.png', np.clip(e, 0, 255).astype(np.uint8))
