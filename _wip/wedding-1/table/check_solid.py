"""Is the hand solid in every picture? python3 check_solid.py DIR H   (H = height of the colour part). Prints pictures with points inside the outline that are not fully covered."""
import cv2, numpy as np, glob, sys
H = int(sys.argv[2]); bad = []; j = []; fs = sorted(glob.glob(sys.argv[1] + '/f/*.png'))
for n, p in enumerate(fs):
    x = cv2.imread(p); a = x[H:2 * H, :, 0]; m = cv2.morphologyEx(np.pad((a > 40).astype(np.uint8), 12, mode='edge'), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); e = cv2.erode(m, np.ones((9, 9), np.uint8))[12:-12, 12:-12]; b = (e > 0) & (a < 245); c = x[:H]; w = (c.min(2) > 150) & (a > 250) & (c.max(2).astype(int) - c.min(2) < 30); j.append(c[w].mean() if w.sum() > 3000 else np.nan)
    if b.sum() > 12: bad.append((n, int(b.sum())))
print(len(fs), 'pictures | not solid:', bad or 'none', '| largest step in the glove\'s brightness', np.nanmax(np.abs(np.diff(j))).round(1))
