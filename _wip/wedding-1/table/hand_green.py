"""The waiter's hand from the film shot in front of a green wall (28 Dec 2026). Reads a clip's frames, gives for every frame:
arm = what is glove, cuff or sleeve (solid, smooth outline, no green, colours carried out over the rim), q = the four corners of the envelope. The envelope itself is drawn from the page's own art.
Used by hand_film.py.   Frames: 832 x 608, corner of the picture = (320, 1290) of the upright scene."""
import cv2, numpy as np
B = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); H, W = 608, 832; O = np.float32([320, 1290]); LIE = np.float32([[375, 1581], [715, 1569], [739, 1741], [363, 1755]]) - O
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def largest(m, n):
    q, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); r = np.zeros(m.shape, np.uint8)
    for i in range(1, q):
        if st[i, 4] > n: r[lb == i] = 1
    return r
def read(p):
    g = cv2.imread(p).astype(np.float32); b, gr, r = cv2.split(g); d = gr - np.maximum(r, b)                          # how green
    wall = np.median(d[:60, :60]); fg = 1 - sm(B(d, .7), 12, wall * .62)                                             # a solid thing in front of the wall
    lab = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); la, lb = lab[..., 1] - 128, lab[..., 2] - 128
    terra = (la > 12) & (lb > 8) & (r > gr + 22) & (r > b + 26); terra = largest(cv2.morphologyEx(terra.astype(np.uint8), cv2.MORPH_OPEN, K(3)), 900)
    hull = np.zeros((H, W), np.uint8)
    if terra.any():
        cs, _ = cv2.findContours(terra, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = cv2.convexHull(np.vstack(cs)); cv2.fillConvexPoly(hull, c, 1)
    return dict(g=g, d=d, fg=fg, lab=lab, terra=terra, hull=hull)
def corners(F):                                      # four straight sides from the paper's own outline, away from the glove
    if not F['terra'].any(): return None, 0
    t = F['terra'] | (F['hull'] & (F['fg'] > .9) & (cv2.erode(F['hull'], K(41)) > 0)); t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, K(7)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); o = max(cs, key=cv2.contourArea)[:, 0].astype(np.float32); h = cv2.convexHull(o)
    p = cv2.approxPolyDP(h, .02 * cv2.arcLength(h, True), True)[:, 0].astype(np.float32); n = len(p); sides = sorted(sorted(range(n), key=lambda i: -np.hypot(*(p[(i + 1) % n] - p[i])))[:4]); ln = []
    wall = cv2.dilate((F['fg'] < .5).astype(np.uint8), K(7)); edge = (o[:, 0] < 3) | (o[:, 0] > W - 4) | (o[:, 1] < 3) | (o[:, 1] > H - 4); good = (wall[o[:, 1].astype(int), o[:, 0].astype(int)] > 0) & ~edge
    for i in sides:
        a, b = p[i], p[(i + 1) % n]; L = np.hypot(*(b - a)); u = (b - a) / L; s = (o - a) @ u; d = np.abs((o - a) @ np.array([-u[1], u[0]])); ok = good & (s > .07 * L) & (s < .93 * L) & (d < 5); pts = o[ok] if ok.sum() > 14 else np.array([a, b]); vx, vy, x, y = cv2.fitLine(pts.astype(np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel(); ln.append((np.array([x, y]), np.array([vx, vy]), ok.sum() / max(L, 1)))
    if len(ln) < 4: return None, 0
    cr = []
    for i in range(4):
        (p0, d0, _), (p1, d1, _) = ln[i - 1], ln[i]; M = np.array([d0, -d1]).T
        if abs(np.linalg.det(M)) < .05: return None, 0
        cr.append(p0 + d0 * np.linalg.solve(M, p1 - p0)[0])
    cr = np.array(cr); m = cr.mean(0); cr = cr[np.argsort(np.arctan2(cr[:, 1] - m[1], cr[:, 0] - m[0]))]; cr = np.roll(cr, -int(np.argmin(cr[:, 0] * .5 + cr[:, 1])), 0); return cr.astype(np.float32), min(l[2] for l in ln)
def arm(F, q=None):
    g, fg, hull, terra = F['g'], F['fg'], F['hull'], F['terra']; L, la, lb = F['lab'][..., 0], F['lab'][..., 1] - 128, F['lab'][..., 2] - 128
    wax = np.zeros((H, W), np.uint8)
    if q is not None:                                # the wax is where the seal is on the paper: never part of the hand
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [430, 0], [430, 307], [0, 307]]), q); s = cv2.perspectiveTransform(np.float32([[[214 + 62 * np.cos(t), 158 + 57 * np.sin(t)] for t in np.linspace(0, 6.28, 40)]]), M); cv2.fillPoly(wax, [np.round(s[0]).astype(np.int32)], 1)
    a = (fg > .5) & (terra == 0) & (wax == 0); inside = cv2.erode(hull, K(5)) > 0; paper = inside & ~((L > 128) & (la < 9) & (lb < 9))            # inside the paper's outline only what is really white is the glove
    a = a & ~paper; a = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, K(5)); a = largest(a, 1200); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, K(7)); cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0; cv2.drawContours(a, cs, -1, 1, -1)
    c = g.copy(); lim = (c[..., 0] + c[..., 2]) / 2 * 1.004; c[..., 1] = np.minimum(c[..., 1], lim); core = cv2.erode(a, K(5)).astype(np.float32); o = c.copy(); done = core > 0                # no green light on the glove; colours of the rim come from inside
    for s in (1.6, 4, 10, 26):
        w = B(core, s); f = B(c * core[..., None], s) / np.maximum(w, 1e-5)[..., None]; t = ~done & (w > .004); o[t] = f[t]; done |= t
    sd = cv2.distanceTransform(a, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - a, cv2.DIST_L2, 5); return a, o, B(sd.astype(np.float32), 1.2)
