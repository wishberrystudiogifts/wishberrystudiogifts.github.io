#!/usr/bin/env python3
# Video smoothness check (19 Nov 2026; PRAVILA §2 "Video tečan").
# Usage: python3 check-video-smoothness.py <video.mp4> [more.mp4 ...]
# For every pair of neighbouring frames: mean absolute difference of small grey frames (0-255).
#   repeated frame  = difference < 0.02 (nothing changed: a dropped/duplicated frame, or a truly still moment)
#   jump            = difference > 2.2x the median of its 7 neighbours and > 0.3 (motion skipped ahead)
# A smooth video has 0 repeated frames and 0 jumps, except where the animation itself is still
# (e.g. a held last frame) or changes abruptly by design — look at those frames before deciding.
import json, subprocess, sys
import numpy as np


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_frames:format=duration', '-of', 'json', path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(num) / float(den), float(j['format']['duration'])


def grey_frames(path, w, h):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area,format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w).astype(np.int16)


for path in sys.argv[1:]:
    W, H, fps, dur = probe(path)
    w, h = (135, 240) if H > W else (240, 180)
    f = grey_frames(path, w, h)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    rep = np.where(d < 0.02)[0]
    med = np.array([np.median(d[max(0, i - 3):i + 4]) for i in range(len(d))])
    jumps = np.where((d > 2.2 * med) & (d > 0.3))[0]
    t = lambda idx: [round(float(i + 1) / fps, 2) for i in idx]
    audio = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', path],
                           capture_output=True, text=True).stdout.strip()
    print(f'{path}: {W}x{H} {fps:g} fps {dur:.2f} s frames={len(f)} audio={"yes" if audio else "no"} '
          f'repeated={len(rep)} at s={t(rep)[:30]} jumps={len(jumps)} at s={t(jumps)[:30]}')
