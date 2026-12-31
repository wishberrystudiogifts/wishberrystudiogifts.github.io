"""Retouch of the chosen photograph (H-odozgo-311424): thumb tip rounded, specks out, canvas extended without a visible mirror."""
import cv2, numpy as np
im = cv2.imread('H424.webp').astype(np.float32); h, w = im.shape[:2]
def soft(m, s): return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)[..., None]
# thumb: outside the rounded outline the envelope paper shows
P = np.array([[1131,949],[1125.5,937],[1123.6,928],[1125,920],[1130,913.5],[1138,908.8],[1147,906.6],[1156,907],[1166,909.8],[1178,914.6],[1192,921]], np.float64)
t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, 400); k = 4; cx = np.polyfit(t, P[:, 0], 5); cy = np.polyfit(t, P[:, 1], 5); C = np.c_[np.polyval(cx, tt), np.polyval(cy, tt)]
Z = 8; big = np.zeros((h // 1, w), np.uint8); poly = np.vstack([C, [[1210, 921], [1215, 885], [1105, 885], [1105, 949]]]); cv2.fillPoly(big, [np.round(poly * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
zone = np.zeros((h, w), np.uint8); cv2.fillPoly(zone, [np.int32([[1114, 952], [1112, 896], [1180, 892], [1190, 912], [1175, 913], [1160, 950]])], 255)
m = cv2.GaussianBlur(np.minimum(big, zone).astype(np.float32) / 255, (0, 0), .7)[..., None]
near = np.zeros((h, w), np.uint8); d = ((im[..., 0] - im[..., 2]) > -90).astype(np.uint8) * 255; near = cv2.dilate(d, np.ones((5, 5), np.uint8)); m = m * (cv2.GaussianBlur(near.astype(np.float32) / 255, (0, 0), 1.2)[..., None])
src = np.roll(im, (4, 62), (0, 1))
im = im * (1 - m) + src * m
def clone(cx, cy, r, dx, dy, xmax=9999):
    global im
    z = np.zeros((h, w), np.uint8); cv2.circle(z, (cx, cy), r, 255, -1); z[:, xmax:] = 0; a = soft(z, 1.0); a[:, xmax:] = 0; im = im * (1 - a) + np.roll(im, (dy, dx), (0, 1)) * a
clone(290, 251, 7, 0, 18, 293)
for x, y, r in [(1597, 419, 6), (1684, 340, 11), (1672, 345, 7), (1689, 330, 5)]:
    z = np.zeros((h, w), np.uint8); cv2.circle(z, (x, y), r, 255, -1); f = cv2.inpaint(im.astype(np.uint8), z, 6, cv2.INPAINT_TELEA).astype(np.float32); a = soft(z, 1.2); im = im * (1 - a) + f * a
# canvas: 60 px left, 85 px top; mirrored linen, but shifted along the edge and cross-faded so that no butterfly pattern shows
L, T = 60, 85; e = cv2.copyMakeBorder(im, T, 0, L, 0, cv2.BORDER_REFLECT); H2, W2 = e.shape[:2]
def lowmatch(a, b): return a - cv2.GaussianBlur(a, (0, 0), 30) + cv2.GaussianBlur(b, (0, 0), 30)
alt = np.vstack([e[1:371][::-1], e[:-370]]); alt = lowmatch(alt, e); r = np.clip((L + 18 - np.arange(W2)) / 36, 0, 1)[None, :, None]; r = r * r * (3 - 2 * r); e = e * (1 - r) + alt * r
alt = e.copy(); alt[:, 520:] = e[:, :-520]; alt[:, :520] = e[:, 520:1040][:, ::-1]; alt = lowmatch(alt, e); r = np.clip((T - 4 - np.arange(H2)) / 30, 0, 1)[:, None, None]; r = r * r * (3 - 2 * r); e = e * (1 - r) + alt * r
cv2.imwrite('H424x.png', np.clip(e, 0, 255).astype(np.uint8)); print(e.shape)
