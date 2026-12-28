"""Clears the fork and the knife from the guest's own place (28 Dec 2026: the knife's white, round tip beside the glove read as a finger that vanishes and comes back).
python3 clear_place.py IN u|s OUT.png - linen from right beside each piece, joined so that light and weave go on."""
import cv2, sys, numpy as np
src, kind, out = sys.argv[1:4]; a = cv2.imread(src); r = a.copy(); H, W = a.shape[:2]
P = dict(u=[([(303, 1528), (346, 1528), (346, 1630), (322, 1680), (306, 1772), (240, 1772), (244, 1735), (282, 1625)], 98), ([(750, 1532), (795, 1532), (815, 1640), (860, 1790), (800, 1796), (786, 1700), (752, 1610)], -108)],
         s=[([(634, 922), (692, 922), (690, 1000), (662, 1030), (654, 1084), (594, 1084), (596, 1052), (630, 1000)], 86), ([(1060, 926), (1108, 926), (1128, 1000), (1164, 1070), (1160, 1086), (1100, 1086), (1086, 1010), (1060, 970)], -92)])[kind]
for poly, dx in P:
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); m |= np.roll(m, 16 if kind == 'u' else 10, 0)
    s = np.roll(a, -dx, 1); y, x = np.nonzero(m); r = cv2.seamlessClone(s, r, m, (int((x.min() + x.max() + 1) // 2), int((y.min() + y.max() + 1) // 2)), cv2.NORMAL_CLONE)
cv2.imwrite(out, r)
