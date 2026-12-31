"""Naslovna 10: dva ostra telefona ispred drugarica, bez ruku. Platno 2700x2024."""
import cv2,numpy as np
from chroma import comp
U='/mnt/user-data/uploads/ComfyUI-Shared/output/gal2/'; W,H=2700,2024
up=lambda a,s,i=cv2.INTER_LANCZOS4: cv2.resize(a,None,fx=s,fy=s,interpolation=i)
# --- telefon: leva polovina ivice (bez prstiju) preslikana i na desnu
ph=cv2.imread('d20bez.png'); x0,x1,y0,y1=505,973,186,1147; P=ph[y0:y1,x0:x1].copy(); n=62; P[:,-n:]=P[:,:n][:,::-1]
r0,r1,rr=9,P.shape[1]-9,72; m=np.zeros(P.shape[:2],np.uint8); a,b=10,P.shape[0]-10
cv2.rectangle(m,(r0+rr,a),(r1-rr,b),255,-1);cv2.rectangle(m,(r0,a+rr),(r1,b-rr),255,-1)
for cx in(r0+rr,r1-rr):
    for cy in(a+rr,b-rr): cv2.circle(m,(cx,cy),rr,255,-1,cv2.LINE_AA)
from chroma import quad
Q=quad(P,0)[0]; qx0,qx1=Q[[0,3],0].mean(),Q[[1,2],0].mean(); qy0,qy1=Q[[0,1],1].mean(),Q[[2,3],1].mean()
def phone(scr,S):
    F=up(P,S).astype(np.float32); h,w=F.shape[:2]; X0,X1,Y0,Y1=[v*S for v in(qx0,qx1,qy0,qy1)]
    k=4; y,x=np.mgrid[0:h,0:w].astype(np.float32); R=54*S
    def rbox(x0,x1,y0,y1,R): 
        qx=np.abs(x-(x0+x1)/2)-(x1-x0)/2+R; qy=np.abs(y-(y0+y1)/2)-(y1-y0)/2+R; return np.clip(.5-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-R),0,1)
    blk=rbox(X0-6*S,X1+6*S,Y0-6*S,Y1+6*S,R+4*S)[...,None]; F=F*(1-blk)+np.array([14,11,12])*blk
    sc=cv2.imread(scr); sh,sw=sc.shape[:2]; M=np.float32([[(X1-X0)/sw,0,X0],[0,(Y1-Y0)/sh,Y0]]); im=cv2.warpAffine(sc,M,(w,h),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32) if (X1-X0)/sw>.6 else cv2.warpAffine(cv2.resize(sc,(round(X1-X0),round(Y1-Y0)),interpolation=cv2.INTER_AREA),np.float32([[1,0,X0],[0,1,Y0]]),(w,h),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    sm=rbox(X0,X1,Y0,Y1,R)[...,None]; F=F*(1-sm)+im*sm
    cx=(X0+X1)/2; pw,phh=54*S,28*S; pl=rbox(cx-pw,cx+pw,Y0+9*S,Y0+9*S+phh,phh/2)[...,None]; F=F*(1-pl)+np.array([12,9,10])*pl
    lens=np.hypot(x-(cx+pw-phh/2),y-(Y0+9*S+phh/2)); F+=np.clip(1-lens/(6*S),0,1)[...,None]*np.array([46,26,20])
    return F,cv2.GaussianBlur(up(m,S,cv2.INTER_CUBIC).astype(np.float32)/255,(0,0),.9)
def put(out,o,al,x,y,rot,blur,k):
    h,w=al.shape; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1); M[:,2]+=(x,y)
    im=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC); aa=cv2.warpAffine(al,M,(W,H),flags=cv2.INTER_LINEAR)
    for dx,dy,sg,kk in((-34,46,blur,k),(-8,10,12,k*.7)):
        q=cv2.GaussianBlur(cv2.warpAffine(aa,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),(0,0),sg)[...,None]; out=out*(1-kk*q*np.array([.80,.88,.62]))
    return out*(1-aa[...,None])+im*aa[...,None]
# --- pozadina
exec(open('bg10.py').read())
o,al=phone('ekran-hvala2.png',1.34); bg=put(bg,o,al,1268,640,0,46,.42)
o,al=phone('ekran-d20.png',1.90); bg=put(bg,o,al,136,22,0,56,.5)
out=np.clip(bg+np.random.default_rng(3).normal(0,1.5,(H,W,1)),0,255).astype(np.uint8); cv2.imwrite('fs10.png',out)
