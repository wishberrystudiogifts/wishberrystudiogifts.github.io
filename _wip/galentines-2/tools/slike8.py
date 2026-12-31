# listing pictures 2-8: whole phones with real screens (ekrani8.mjs) on the same wall as the cover.  slike8.py <screens> <out> [2 3 ...]
import sys
exec(open('/home/claude/gp/_wip/galentines-2/tools/tel7.py').read())
D,O=sys.argv[1:3];want=[int(x) for x in sys.argv[3:]] or list(range(2,9));C='file:///home/claude/ny/_wip/new-year/tools/okvir.css'
def wall():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H;l=1.0-.055*y-.05*np.clip(x-.55,0,1)+.02*np.exp(-((x-.3)**2+(y-.1)**2)/.12);o=np.array([222,233,246.])*l[...,None]
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),2.2);o+=(n/n.std()*.9)[...,None];return np.clip(o,0,255)
def ph(o,n,bw,x,y,pad=0):
    s=cv2.imread(f'{D}/{n}.png')
    if pad: s=np.vstack([np.repeat(s[4:5],pad,0),s])[:s.shape[0]]
    cv2.imwrite('/tmp/g2t/_s.png',s);F,A=phone('/tmp/g2t/_s.png',bw);return put(o,F,A,x,y)
def flat(o,path,w,x,y,deg):     # a photo strip lying on the wall
    s=cv2.imread(path,cv2.IMREAD_COLOR).astype(np.float32);s=cv2.resize(s,(w,int(s.shape[0]*w/s.shape[1])),interpolation=cv2.INTER_CUBIC);h=s.shape[0];M=cv2.getRotationMatrix2D((w/2,h/2),deg,1);p=140;M[:,2]+=p;R=cv2.warpAffine(s,M,(w+2*p,h+2*p),flags=cv2.INTER_CUBIC);A=cv2.warpAffine(np.ones((h,w),np.float32),M,(w+2*p,h+2*p));return put(o,R,A,x-p,y-p)
T='<h1 style="top:{}px;font-size:{}px;color:#8e0d22">{}</h1>';Q='<p style="top:{}px;font:400 {}px/1.2 f;color:#471525">{}</p>'
def steps(L,top,w=600,fs=39): return f'<div style="position:absolute;left:78px;top:{top}px;width:{w}px;font:400 {fs}px/1.28 f;color:#471525">'+''.join(f'<div style="display:flex;gap:22px;margin-bottom:28px"><b style="font:400 62px/1 g;color:#8e0d22;width:40px;flex:none">{i+1}</b><span>{t}</span></div>' for i,t in enumerate(L))+'</div>'
def rows(L,top,w,fs=36,gap=24,left=78): return f'<div style="position:absolute;left:{left}px;top:{top}px;width:{w}px;font:400 {fs}px/1.3 f;color:#471525">'+''.join(f'<div style="margin-bottom:{gap}px;padding-left:34px;position:relative"><i style="position:absolute;left:0;top:.48em;width:13px;height:13px;border-radius:50%;background:#8e0d22"></i>{t}</div>' for t in L)+'</div>'
HL='<h1 style="top:{}px;left:78px;right:auto;text-align:left;font-size:{}px;width:{}px;color:#8e0d22;line-height:1.05">{}</h1>'
S={}
def s2(o): 
    for i,n in enumerate(('ogledalo-Charlotte','ogledalo-Ava','ogledalo-Isabella')): o=ph(o,n,790,105+i*850,400)
    return o,T.format(20,92,'Every guest gets her own link')+Q.format(136,46,'with her name written in lipstick')
def s3(o):
    o=flat(o,'/home/claude/gp/_wip/galentines-2/site/assets/strip.webp',520,150,410,-4);o=ph(o,'traka',790,850,400);o=ph(o,'ogledalo-Olivia',790,1745,400);return o,T.format(20,92,'Your photos, one photo strip')+Q.format(136,46,'Add three photos and they land on the mirror')
def s4(o):
    o=ph(o,'kada',800,960,210);o=ph(o,'plan',800,1815,210);return o,HL.format(96,84,410,'All the details, one link')+rows(['Countdown','Add to calendar','Directions','The plan for the night','What to wear'],420,390,37,22)
def s5(o):
    for i,(n,p) in enumerate((('odgovor',0),('hvala',0),('spisak',60))): o=ph(o,n,790,105+i*850,400,p)
    return o,T.format(20,92,'RSVPs without the group chat')+Q.format(136,46,'See who’s in and what she’s bringing')
def s6(o):
    o=ph(o,'forma2',860,1650,150);return o,HL.format(90,92,680,'Ready in a few minutes')+steps(['Open your page with your Etsy order number','Type the details, add three photos if you like','Send each friend her own link by text or WhatsApp'],350,640)+'<div style="position:absolute;left:78px;top:850px;font:600 38px/1.3 f;color:#471525">No Canva, no app, no account</div>'
def s7(o):
    o=ph(o,'linkovi',800,960,210);o=ph(o,'ogledalo-grupa',800,1815,210);return o,HL.format(96,78,410,'One link each, or one for the chat')+rows(['A link with her name for every guest','Or one “Hey you” link for the whole group','Change the details any time, the links stay the same'],470,385,35,24)
def s8(o):
    o=ph(o,'koverta',860,1650,150);return o,HL.format(90,92,640,'What you get')+rows(['An animated invitation website with your details','A link with her name for each guest','Your photo strip on the mirror','A private guest list with every reply','An edit link, so you can change it later','A start here PDF with simple steps'],250,660,38,22)+'<div style="position:absolute;left:78px;top:830px;width:640px;font:400 32px/1.35 f;color:#76434e">Digital product, nothing is shipped.<br>Not a Canva template.</div>'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport=dict(width=1350,height=1012),device_scale_factor=2)
    for n in want:
        o,h=globals()[f's{n}'](wall());cv2.imwrite('/tmp/g2t/bg.png',np.clip(o,0,255).astype(np.uint8));open('/tmp/g2t/s.html','w').write(f'<!doctype html><meta charset=utf-8><link rel=stylesheet href="{C}"><body><img class=b src=bg.png>{h}');g.goto('file:///tmp/g2t/s.html');g.wait_for_timeout(400);g.screenshot(path='/tmp/g2t/s.png');cv2.imwrite(f'{O}/{n:02d}.jpg',cv2.imread('/tmp/g2t/s.png'),[1,92]);print(n)
    b.close()
