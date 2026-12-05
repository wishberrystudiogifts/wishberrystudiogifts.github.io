#!/usr/bin/env python3
# 50th: the bottle's label must carry no lettering (the model writes pseudo-words). Inside the given box, whatever is
# clearly darker than the label around it is painted over from its surroundings (inpaint), then softened a little.
# usage: fix_label.py IN OUT x0 y0 x1 y1 [x0 y0 x1 y1 ...]
import sys, numpy as np, cv2
im = cv2.imread(sys.argv[1]); v = [int(x) for x in sys.argv[3:]]
for i in range(0, len(v), 4):
    x0, y0, x1, y1 = v[i:i + 4]; roi = im[y0:y1, x0:x1]
    g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(np.float32); base = cv2.medianBlur(g.astype(np.uint8), 31).astype(np.float32)
    m = (np.abs(g - base) > 5).astype(np.uint8); m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    out = cv2.inpaint(roi, m * 255, 5, cv2.INPAINT_TELEA)
    sm = cv2.GaussianBlur(out, (0, 0), 2.5); w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]; w = np.clip(w * 2, 0, 1)
    im[y0:y1, x0:x1] = (out * (1 - w) + sm * w).astype(np.uint8)
cv2.imwrite(sys.argv[2], im); print('label cleaned', sys.argv[2])
