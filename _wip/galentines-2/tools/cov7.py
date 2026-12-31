# cover 7: three WHOLE phones: the envelope with the bow, the envelope opening over the whole screen, the mirror with her name and the photo strip.
# Screens are real frames of the page (hd7.py: hd.py that keeps chosen frames). usage: cov7.py <frames dir> <opening frame> <out.jpg> [order]
import sys,os
NY='/home/claude/ny/_wip/new-year/tools/'
exec(open('/home/claude/gp/_wip/galentines-2/tools/tel7.py').read())
D,OP,OUT=sys.argv[1:4]
def wall():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H
    l=1.0-.055*y-.05*np.clip(x-.55,0,1)+.02*np.exp(-((x-.3)**2+(y-.1)**2)/.12);o=np.array([222,233,246.])*l[...,None]
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),2.2);o+=(n/n.std()*.9)[...,None]
    f=cv2.GaussianBlur(rng.normal(0,1,(H//30+1,W//30+1)).astype(np.float32),(0,0),9);f=cv2.resize(f/f.std(),(W,H),interpolation=cv2.INTER_CUBIC);return np.clip(o+f[...,None]*1.6,0,255)
def tel(o,png,bw,x,y): F,A=phone(png,bw);return put(o,F,A,x,y)
o=wall();B=790
for i,f in enumerate((f'{D}/0014.png',f'{D}/{OP}',f'{D}/0420.png')): o=tel(o,f,B,105+i*850,400)
cv2.imwrite('/tmp/k7/bg.png',np.clip(o,0,255).astype(np.uint8))
open('/tmp/k7/c.html','w').write(f'''<!doctype html><meta charset=utf-8><link rel=stylesheet href="file://{NY}okvir.css"><body><img class=b src=bg.png>
<h1 style="top:18px;font-size:105px;color:#8e0d22">Galentine’s Invitation</h1><p style="top:138px;font:600 50px/1 f;color:#471525">Editable party website + RSVPs</p>''')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport=dict(width=1350,height=1012),device_scale_factor=2)
    g.goto('file:///tmp/k7/c.html');g.wait_for_timeout(500);g.screenshot(path='/tmp/k7/c.png');b.close()
i=cv2.imread('/tmp/k7/c.png');cv2.imwrite(OUT,i,[1,93]);print(i.shape)
