"""Save the Date cover photo (30 Dec 2026): the lower fingertip beside the phone came out of the generator with a fingernail on the wrong side
(a pale rim and a rough cap) — repainted as plain skin from the skin around it.  Usage: retouch_std_hand.py SRC.webp OUT.png"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); x0, y0, x1, y1 = 690, 640, 830, 860; roi = im[y0:y1, x0:x1].copy(); h, w = roi.shape[:2]
hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV).astype(np.int32); S, V = hsv[..., 1], hsv[..., 2]; yy, xx = np.mgrid[0:h, 0:w]
fing = ((((xx - 74) / 36.0) ** 2 + ((yy - 140) / 52.0) ** 2) < 1) & (xx < 92)          # the fingertip, left of the phone's edge
mask = (fing & (((S < 62) & (V > 105)) | ((yy < 122) & (S < 95)))).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=2); mask[~fing] = 0
out = cv2.inpaint(roi, mask, 5, cv2.INPAINT_TELEA); bl = cv2.GaussianBlur(out, (0, 0), 2.0); m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.2)[..., None]; m[:, 92:] = 0
im[y0:y1, x0:x1] = (out * (1 - m) + bl * m).astype(np.uint8); cv2.imwrite(sys.argv[2], im)
