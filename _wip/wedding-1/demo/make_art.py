"""PROVISIONAL envelope for the preview film only: our own 60th envelope in terracotta, an ivory wax seal with initials, a painted Tuscan liner."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, cv2, subprocess, os
R='../../../product/'; A=R+'birthday-60-invitation-1-2026-12-02/assets/'
def tint(im, k=(.70,.425,.335), g=1.15):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); rgb=(a[...,:3]/255)**g; a[...,:3]=np.clip(rgb*np.array(k)*1.06,0,1)*255; return Image.fromarray(a.astype(np.uint8))
for n in ('env-back','env-flap','env-pocket'): tint(Image.open(A+n+'.webp')).save('art/'+n+'.webp',quality=92)
bk=np.asarray(Image.open(A+'env-back.webp').convert('RGBA')).astype(np.float32); rr=((bk[...,0]-bk[...,2]>14)&(bk[...,1]<110)&(bk[...,3]>200)).astype(np.uint8)*255   # the 60th's burgundy inside -> warm evening paper
rr=cv2.GaussianBlur(cv2.morphologyEx(rr,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)),(0,0),1.2)[...,None]/255.; lm=cv2.GaussianBlur(bk[...,0],(0,0),9)[...,None]/130.
nb=np.asarray(Image.open('art/env-back.webp').convert('RGBA')).astype(np.float32); nb[...,:3]=nb[...,:3]*(1-rr)+np.clip(np.array([214,182,160])*(.45+.45*np.clip(lm,0,1.2)),0,255)*rr; Image.fromarray(nb.astype(np.uint8)).save('art/env-back.webp',quality=92)
fi=Image.open(A+'env-flapin.webp').convert('RGBA'); a=np.asarray(fi).astype(np.float32); r,g,b,al=[a[...,i] for i in range(4)]
paper=np.asarray(tint(fi)).copy(); W,H=fi.size
big=np.zeros((H,W),np.uint8); red=((r-b>40)&(b<95)&(al>200)).astype(np.uint8)*255
cnt,_=cv2.findContours(cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=max(cnt,key=cv2.contourArea); cv2.drawContours(big,[c],-1,255,-1)
sc=cv2.imread('../src/T-terrace-u-261223.webp'); sc=sc[205:205+int(840*H/W),190:1030]
sc=cv2.resize(sc,(W,H),interpolation=cv2.INTER_AREA); sc=cv2.stylization(cv2.edgePreservingFilter(sc,flags=1,sigma_s=40,sigma_r=.45),sigma_s=60,sigma_r=.5)
sc=cv2.cvtColor(sc,cv2.COLOR_BGR2RGB).astype(np.float32); sc=np.clip(sc*.86+np.array([250,238,214])*.16,0,255); m=(cv2.GaussianBlur(big,(0,0),1.2)/255.)[...,None]
paper=paper.astype(np.float32); paper[...,:3]=paper[...,:3]*(1-m)+sc*m; Image.fromarray(paper.astype(np.uint8)).save('art/env-flapin.webp',quality=92)
w=Image.open(R+'birthday-40-invitation-1-2026-12-11/assets/env-wax0.webp').convert('RGBA'); w=w.crop(w.getchannel('A').getbbox()).resize((440,int(440*158/147)),Image.LANCZOS)
wa=np.asarray(w).astype(np.float32); L=wa[...,:3].max(2)/255; body=wa[...,3]>250; lo,hi=np.percentile(L[body],[2,99]); t=np.clip((L-lo)/(hi-lo),0,1)**.55
col=np.stack([150+102*t,132+112*t,104+124*t],2); out=np.dstack([np.where((wa[...,3:]>235),col,wa[...,:3]*.3),wa[...,3]]).astype(np.uint8); w=Image.fromarray(out)
woff='../../../product/wedding-tuscany-1-2026-12-26/fonts/della-respira-latin-400-normal.woff2'
from fontTools.ttLib import TTFont
f=TTFont(woff); f.flavor=None; f.save('/tmp/dr.ttf')
S=w.size; mask=Image.new('L',S,0); d=ImageDraw.Draw(mask); ft=ImageFont.truetype('/tmp/dr.ttf',118); cx,cy=S[0]//2-6,S[1]//2-6
d.text((cx,cy+4),'S\u00b7L',font=ft,fill=255,anchor='mm'); d.ellipse((cx-138,cy-138,cx+138,cy+138),outline=255,width=6)
h=cv2.GaussianBlur(np.asarray(mask).astype(np.float32),(0,0),2.2)/255; gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)
o=np.asarray(w).astype(np.float32); sh=(gx+gy)*62-h*20; o[...,:3]=np.clip(o[...,:3]+sh[...,None],0,255); Image.fromarray(o.astype(np.uint8)).save('art/seal.webp',quality=94)
