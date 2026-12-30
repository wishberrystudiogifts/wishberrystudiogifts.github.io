"""Save the Date cover photo (30 Dec 2026): the generated photo's wax seal carries made-up marks — OUR seal with the initials (from table/art/closed-SL.webp, the page's own
art) is laid over it, in the photo's perspective and light.  Usage: seal_on_photo.py PHOTO OUT.png   (written for src/T-std-sto-foto-301231.webp)"""
import sys, cv2, numpy as np
ph = cv2.imread(sys.argv[1]).astype(np.float32); H, W = ph.shape[:2]
hs = cv2.cvtColor(ph.astype(np.uint8), cv2.COLOR_BGR2HSV); mm = ((hs[..., 1] < 120) & (hs[..., 2] > 150) & (hs[..., 0] > 12) & (hs[..., 0] < 40)).astype(np.uint8); box = np.zeros_like(mm); box[880:1000, 980:1170] = 1; mm *= box
n, lab, st, cen = cv2.connectedComponentsWithStats(mm, 8); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); x, y, w, h, _ = st[k]; cx, cy = x + w / 2, y + h / 2; print('generated seal', x, y, w, h)
gm = (lab == k); tone = ph[gm].mean(0)                                   # the photo's light on the wax
E = cv2.imread('_wip/wedding-1/table/art/closed-SL.webp', -1).astype(np.float32) if False else cv2.imread(__file__.replace('tools/seal_on_photo.py', 'table/art/closed-SL.webp'), -1).astype(np.float32)
hsv = cv2.cvtColor(E[..., :3].astype(np.uint8), cv2.COLOR_BGR2HSV); m = ((hsv[..., 1] < 70) & (hsv[..., 2] > 170) & (E[..., 3] > 200)).astype(np.uint8)
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(m, 8); k2 = 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA])); sx, sy, sw, sh, _ = st2[k2]
sm = cv2.morphologyEx((lab2 == k2).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); sm = cv2.GaussianBlur(sm.astype(np.float32), (0, 0), 2.0)
seal = np.dstack([E[sy - 8:sy + sh + 8, sx - 8:sx + sw + 8, :3], sm[sy - 8:sy + sh + 8, sx - 8:sx + sw + 8] * 255])
K = 4; tw, th = int((w * 1.16) * K), int((h * 1.16) * K); s = cv2.resize(seal, (tw, th), interpolation=cv2.INTER_AREA)
col = s[..., :3]; a = s[..., 3:] / 255; col = col * (tone / col[a[..., 0] > .9].mean(0)) ; col = cv2.GaussianBlur(col, (0, 0), K * .35)
big = cv2.resize(ph, (W * K, H * K), interpolation=cv2.INTER_CUBIC); X0, Y0 = int(cx * K - tw / 2), int(cy * K - th / 2)
# a soft contact shadow under the seal, then the seal
shd = np.zeros((H * K, W * K), np.float32); cv2.ellipse(shd, (int(cx * K + 2 * K), int(cy * K + 3 * K)), (tw // 2, th // 2), 0, 0, 360, 1, -1); shd = cv2.GaussianBlur(shd, (0, 0), K * 2.2)[..., None]; big = big * (1 - .30 * shd)
big[Y0:Y0 + th, X0:X0 + tw] = big[Y0:Y0 + th, X0:X0 + tw] * (1 - a) + col * a
res = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); res += np.random.default_rng(7).normal(0, 1.2, (H, W))[..., None] * (cv2.resize(shd, (W, H))[..., None] > .2)
cv2.imwrite(sys.argv[2], np.clip(res, 0, 255).astype(np.uint8))
