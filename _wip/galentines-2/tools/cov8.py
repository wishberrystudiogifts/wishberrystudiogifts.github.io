# cover 8 (2 Jan 2027): cover 7 with the real mirror, and nothing cut in the square crop (x 380-2320 of 2700).  cov8.py <frames dir> <opening frame> <last frame> <out.jpg> <A|B>
#   A: three equal phones side by side.  B: the finished mirror large in the middle, the envelope and the opening half behind it.
import sys,os
NY='/home/claude/ny/_wip/new-year/tools/'
exec(open('/home/claude/gp/_wip/galentines-2/tools/tel7.py').read())
D,OP,LA,OUT,V=sys.argv[1:6]
def wall():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H
    l=1.0-.055*y-.05*np.clip(x-.55,0,1)+.02*np.exp(-((x-.3)**2+(y-.1)**2)/.12);o=np.array([222,233,246.])*l[...,None]
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),2.2);o+=(n/n.std()*.9)[...,None];return np.clip(o,0,255)
def tel(o,png,bw,x,y): F,A=phone(png,bw);return put(o,F,A,x,y)
def frame(n):
    i=cv2.imread(f'{D}/{n}.jpg');p=f'/tmp/k7/{n}.png';cv2.imwrite(p,i);return p
o=wall()
if V=='A':
    for i,f in enumerate(('0005',OP,LA)): o=tel(o,frame(f),636,378+i*654,566)
    T='<h1 style="top:52px;font-size:112px;color:#8e0d22">Galentine’s<br>Invitation</h1>';T='<h1 style="top:34px;font-size:104px;color:#8e0d22">Galentine’s Invitation</h1><p style="top:160px;font:600 50px/1 f;color:#471525">Editable party website + RSVPs</p>'
else:
    o=tel(o,frame('0005'),668,372,560);o=tel(o,frame(OP),668,1660,560);o=tel(o,frame(LA),784,958,366)
    T='<h1 style="top:14px;font-size:98px;color:#8e0d22">Galentine’s Invitation</h1><p style="top:126px;font:600 47px/1 f;color:#471525">Editable party website + RSVPs</p>'
cv2.imwrite('/tmp/k7/bg.png',np.clip(o,0,255).astype(np.uint8))
open('/tmp/k7/c.html','w').write(f'<!doctype html><meta charset=utf-8><link rel=stylesheet href="file://{NY}okvir.css"><body><img class=b src=bg.png>{T}')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport=dict(width=1350,height=1012),device_scale_factor=2)
    g.goto('file:///tmp/k7/c.html');g.wait_for_timeout(500);g.screenshot(path='/tmp/k7/c.png');b.close()
cv2.imwrite(OUT,cv2.imread('/tmp/k7/c.png'),[1,93])
