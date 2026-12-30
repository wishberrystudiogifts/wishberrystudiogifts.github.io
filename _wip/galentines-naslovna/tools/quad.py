"""The four corners of the blank white screen in a photographed phone, robust to a finger or a thumb lying over an edge:
each side is the line through the OUTERMOST run of edge points (anything on the screen only ever cuts inwards).
usage: quad.py PHOTO -> prints quad (TL,TR,BR,BL) and the screen's aspect (w/h)"""
import sys, json, numpy as np, cv2
def screen_mask(ph):
    g = ph.min(2); white = (g > 232).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    H, W = g.shape; best = None
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < .02 * H * W: continue
        cx, cy = x + w / 2, y + h / 2; score = a - 3 * a * (abs(cx / W - .5) + abs(cy / H - .5))   # the big white patch near the middle (not a window)
        if h > w and (best is None or score > best[0]): best = (score, k)
    m = (lab == best[1]).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), g
def quad_of(m):
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    def side(vertical, first):
        pts = []
        if vertical:
            for y in range(int(y0 + .12 * (y1 - y0)), int(y1 - .12 * (y1 - y0)), 3):
                r = np.nonzero(m[y])[0]
                if len(r): pts.append((y, r[0] if first else r[-1]))
        else:
            for x in range(int(x0 + .14 * (x1 - x0)), int(x1 - .14 * (x1 - x0)), 3):
                c = np.nonzero(m[:, x])[0]
                if len(c): pts.append((x, c[0] if first else c[-1]))
        P = np.asarray(pts, np.float32); sgn = -1 if first else 1; best = None      # (t, v): v = the edge's coordinate; outwards = sgn
        for i in range(0, len(P), 2):
            for j in range(i + 6, len(P), 2):
                k = (P[j, 1] - P[i, 1]) / (P[j, 0] - P[i, 0])
                if abs(k) > .35: continue
                r = (P[:, 1] - (P[i, 1] + k * (P[:, 0] - P[i, 0]))) * sgn                # > 0: beyond the line, outwards
                n = (np.abs(r) < 1.5).sum() - 4 * (r > 2.5).sum()
                if best is None or n > best[0]: best = (n, np.abs(r) < 1.5)
        Q = P[best[1]]; k, c = np.polyfit(Q[:, 0], Q[:, 1], 1)
        return (lambda t: k * t + c), vertical
    def meet(v, h):                                   # v: x = kv*y + cv ; h: y = kh*x + ch
        kv, cv_ = v[0](1) - v[0](0), v[0](0); kh, ch = h[0](1) - h[0](0), h[0](0)
        y = (kh * cv_ + ch) / (1 - kh * kv); return [kv * y + cv_, y]
    L, R, T, B = side(True, True), side(True, False), side(False, True), side(False, False)
    return np.float32([meet(L, T), meet(R, T), meet(R, B), meet(L, B)])
if __name__ == '__main__':
    ph = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB); m, g = screen_mask(ph); q = quad_of(m)
    w = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2; h = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    print(json.dumps({'quad': q.round(1).tolist(), 'aspect': round(float(w / h), 4), 'w': round(float(w)), 'h': round(float(h))}))
