"""S-koverta-na-stolu-311711: 90 px of sky added on top, cypress gets its tip; laptop page crop without the cut sentence."""
import cv2, numpy as np
from PIL import Image
im=cv2.imread('S711b.png').astype(np.float32);h,w=im.shape[:2];T=90;x=np.arange(w)
raw=im[:6].mean(0);lum=raw.mean(1);bgmed=np.median(lum);dark=(lum<bgmed-35)&(x>1400);xs=np.nonzero(dark)[0];x1,x2=xs[0],xs[-1];print('cypress',x1,x2,'sky',bgmed)
ok=np.ones(w,bool);ok[max(0,x1-45):min(w,x2+45)]=False
row=np.stack([np.interp(x,x[ok],raw[ok,c]) for c in range(3)],1);row=cv2.GaussianBlur(row[None].astype(np.float32),(0,0),sigmaX=16)
top=np.repeat(row,T,0);p=im[:50,100:700];n=p-cv2.GaussianBlur(p,(0,0),4);n=np.vstack([n,n[::-1]])[:T];n=np.hstack([n,n[:,::-1],n])[:,:w];top=top+n
r0=im[:4,1500:].mean((0,2));mm=(bgmed+r0.min())/2;q=np.nonzero(r0<mm)[0]+1500;al=np.zeros((T,w),np.float32);cs,hw=(q[0]+q[-1])/2,(q[-1]-q[0])/2*1.13;print('half depth',q[0],q[-1])
for d in range(1,T+1):
    k=max(1-d/88,0)**.72
    if k>0: al[T-d]=np.clip((hw*k-np.abs(x-cs-(1.6*np.sin(d/7)+1.1*np.sin(d/2.9))*min(1,d/8)))/3+.5,0,1)
al=cv2.GaussianBlur(np.vstack([al,al[-1:].repeat(20,0)]),(0,0),5)[:T][...,None];core=im[:14,int(cs)-6:int(cs)+7].mean((0,1))[None,None];top=top*(1-al)+(core+n*.6)*al
e=np.vstack([top,im]);b=cv2.GaussianBlur(e,(0,0),4);k=np.clip(1-np.abs(np.arange(h+T)-T)/14,0,1)[:,None,None];e=e*(1-k)+b*k
cv2.imwrite('S711bx.png',np.clip(e,0,255).astype(np.uint8))
Image.open('lap-crop.png').crop((160,75,1635,1085)).save('lap-u.png');Image.open('phone-r.webp').convert('RGB').save('phone-r.png')
