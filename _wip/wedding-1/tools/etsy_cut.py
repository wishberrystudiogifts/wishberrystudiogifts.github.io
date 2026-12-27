"""Cuts the filmed guest path (film_wed.mjs frames) into silent pieces of at most 15 s for an Etsy listing video (Etsy: 5-15 s, sound removed, up to two videos a listing).
Usage: etsy_cut.py FRAMES_DIR OUT_DIR NAME 't0,t1,speed;t0,t1,speed' 'from_src,to_src,Caption|…'   -> OUT_DIR/NAME/0000.jpg…, events.json (taps and captions re-timed)"""
import sys, os, json, shutil
src, out, name, segs, caps = sys.argv[1:6]; ev = json.load(open(src + '/events.json')); fps = ev['fps']; d = os.path.join(out, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
segs = [tuple(float(x) for x in s.split(',')) for s in segs.split(';')]; frames = []; marks = []; o = 0.0
for a, z, sp in segs:
    marks.append((a, z, sp, o)); t = a
    while t < z - 1e-9: frames.append(int(round(t * fps))); t += sp / fps
    o = len(frames) / fps
def at(t):                                                                 # a moment of the film -> its moment in the cut (None when cut away)
    for a, z, sp, o0 in marks:
        if a <= t <= z: return o0 + (t - a) / sp
    return None
for i, f in enumerate(frames): os.symlink(os.path.abspath('%s/%04d.jpg' % (src, min(f, len(os.listdir(src)) - 2))), '%s/%04d.jpg' % (d, i))
taps = [[at(a), at(a) + (z - a), x, y] for a, z, x, y in ev['taps'] if at(a) is not None]
C = [[at(float(a)) if at(float(a)) is not None else 0, at(float(z)) if at(float(z)) is not None else o, t] for a, z, t in (c.split(',', 2) for c in caps.split('|'))]
json.dump({'fps': fps, 'end': o, 'tap': 0, 'send': 0, 'lead': 0, 'taps': taps, 'captions': C}, open(d + '/events.json', 'w')); print(name, len(frames), 'frames', round(o, 2), 's', C)
