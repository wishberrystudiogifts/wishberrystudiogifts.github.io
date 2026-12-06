# 50th: the disco-ball light spot (5 Dec 2026, Opus - finish pass). A spot thrown by one mirror facet lying on the table:
# a small, fairly crisp, horizontally stretched patch (the table is seen at an angle), warm white in the middle with a thin
# prism fringe (rose on one side, a cool lilac-blue on the other) - so it reads as refracted light, never as a round soft
# white flake (snow is taken: Christmas). Tinted warm blush-peach (the lamplight of the scene); the page turns every third one gold or lilac. The page stretches it 1.7:1 and scatters it in rows like the facets of a ball.
# Version C (Nikola, 5 Dec 2026 ~21:00, of A large soft patches / B arcs of tiny specks / C medium warm ovals): soft 0.22.
# usage: make_spot_50.py OUT.webp
import sys, numpy as np
from PIL import Image
S = 96; y, x = np.mgrid[0:S, 0:S].astype(float); c = (S - 1) / 2
def blob(dx, rad=0.30, soft=0.22):
    # a crisp oval speck (second version after the fresh eye: soft patches still read as snow): a mirror facet, softened at the edge only
    u = (x - c - dx * S) / (S * rad); v = (y - c) / (S * rad)
    d = np.hypot(u, v)
    return np.clip((1 - d) / soft + 0.5, 0, 1)
core = blob(0); red = (blob(-0.03) - core).clip(0); blue = (blob(0.03) - core).clip(0)
halo = np.clip(1 - np.hypot(x - c, y - c) / (S * 0.46), 0, 1) ** 2.2 * 0.22
def mix(cc, fr, fb, hh): return core * cc[0] + red * fr + blue * fb + halo * hh
r = np.clip(mix((255,), 255, 190, 255), 0, 255); g = np.clip(mix((198,), 150, 175, 190), 0, 255); b = np.clip(mix((168,), 180, 255, 160), 0, 255)
a = np.clip(core + red * 0.7 + blue * 0.7 + halo, 0, 1) * 255
Image.fromarray(np.dstack([r, g, b, a]).astype(np.uint8), 'RGBA').save(sys.argv[1], quality=92, method=6)
