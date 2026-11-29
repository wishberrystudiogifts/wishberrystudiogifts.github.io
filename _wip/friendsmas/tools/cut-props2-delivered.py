# Friendsmas "Delivered" v2 (29 Nov): props for the relaxed table - bottles, glasses, a plate with the last two slices,
# a pine twig with a bauble. Pictures from ComfyUI on Nikola's computer (Z-Image-Turbo, folder output/friendsmas-29nov).
# Every prop was photographed on a white table, so it is kept as a MULTIPLY layer: ratio = picture / empty table
# (the glass stays see-through and the prop's own soft shadow comes along). Saved as PNG: RGB = ratio x 255, A = where.
#   python3 cut-props2-delivered.py <gen2 dir> <out dir> [--list]
import sys, numpy as np, cv2, json
G, OUT = sys.argv[1], sys.argv[2]
def ratio_of(path):
    im = cv2.imread(path).astype(np.float32)
    hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV)
    table = (hsv[..., 2] > 150) & (hsv[..., 1] < 40)                       # bright and colourless = the table
    table = cv2.erode(table.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    # the empty table = smooth fill of the table pixels (normalised blur)
    w = table.astype(np.float32); k = 61
    num = cv2.GaussianBlur(im * w[..., None], (0, 0), k); den = cv2.GaussianBlur(w, (0, 0), k)[..., None] + 1e-4
    bg = num / den
    bg = np.maximum(bg, cv2.GaussianBlur(bg, (0, 0), 25))
    r = np.clip(im / np.maximum(bg, 1), 0, 1.0)
    return im, r, table
def comps(r, table):
    dark = (r.min(2) < 0.9).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    return [(i, st[i].tolist()) for i in range(1, n) if st[i][4] > 1500], lab
def cut(name, src, box, grow=30, feather=15):
    im, r, table = ratio_of(G + '/' + src)
    x0, y0, x1, y1 = box
    rr = r[y0:y1, x0:x1].copy()
    m = (rr.min(2) < 0.93).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, np.ones((grow, grow), np.uint8)).astype(np.float32)
    f = 44; edge = np.zeros_like(m); edge[f:-f, f:-f] = 1; edge = cv2.GaussianBlur(edge, (0, 0), 16)   # fades out well before the cut's own border
    a = cv2.GaussianBlur(m, (0, 0), feather) * edge
    if name == 'pivo': a[400:, 165:] = 0; a = cv2.GaussianBlur(a, (0, 0), 3)      # the rim of the next glass stays out
    out = np.dstack([np.clip(rr * 255, 0, 255), a * 255]).astype(np.uint8)
    cv2.imwrite('%s/%s.png' % (OUT, name), out); print(name, out.shape)
if '--list' in sys.argv:
    for f in ('flase_00001_', 'flase_00002_', 'case_00001_', 'case_00002_', 'tanjir_00001_', 'tanjir_00002_'):
        im, r, table = ratio_of(G + '/%s.png' % f); c, lab = comps(r, table)
        print(f, [(i, s[:4], s[4]) for i, s in c])
        cv2.imwrite('%s/_ratio_%s.jpg' % (OUT, f), cv2.resize((r * 255).astype(np.uint8), (512, 512)))
    sys.exit()
cut('boce', 'flase_00002_.png', (130, 180, 630, 790))            # brown + green bottle, two caps
cut('boca-braon', 'flase_00002_.png', (140, 236, 438, 700))
cut('boca-zelena', 'flase_00002_.png', (440, 220, 610, 610))
cut('pivo', 'case_00001_.png', (550, 60, 1000, 478))             # tall beer glass, almost empty
cut('viski', 'case_00002_.png', (80, 585, 610, 940))            # tumbler with a little drink and ice
cut('casa-pomorandza', 'case_00002_.png', (630, 604, 1000, 950))
cut('vino', 'case_00002_.png', (270, 120, 600, 582))
cut('tanjir', 'tanjir_00002_.png', (20, 190, 1004, 900))         # paper plate with the last two slices, napkins, twig with a bauble
cut('grancica', 'tanjir_00001_.png', (760, 270, 1024, 720))
